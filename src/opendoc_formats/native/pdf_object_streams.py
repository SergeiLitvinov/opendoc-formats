"""Physical xref-addressed ObjStm containers; historical candidates are never active resolution."""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Iterator
from typing import TYPE_CHECKING, Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_current_parameters import Key, Parameters, assess_context
from opendoc_formats.native.pdf_object_links import declared_object_links
from opendoc_formats.native.pdf_source_integers import (
    INTEGER_OPTIONS,
    DifferentParametersError,
    PendingContainerError,
    SourceIntegers,
)
from opendoc_formats.native.pdf_stream_decode import decode
from opendoc_formats.native.pdf_syntax import Name, Parser, Reference, SyntaxBudget, finish_stream
from opendoc_formats.support.cancellation import checkpoint

if TYPE_CHECKING:
    from opendoc_formats.anatomy import AnatomyLimits, BinaryItem


def member_ranges(decoded: bytes | bytearray, count: int, start: int, part_limit: int,
                  budget: SyntaxBudget) -> Iterator[tuple[int, int, int, int]]:
    """Yield physical index, object number and decoded bounds without selecting a revision."""
    if not 0 <= start <= len(decoded) or count < 0:
        raise InvalidDocumentError('Invalid ObjStm First or N')
    header = Parser(decoded, 0, part_limit, budget, stop=start)
    pairs: list[tuple[int, int]] = []
    numbers = set()
    for index in range(count):
        checkpoint()
        member, relative = header.take('integer').value, header.take('integer').value
        if member <= 0 or member in numbers or relative < 0:
            raise InvalidDocumentError('invalid/duplicate ObjStm header entry')
        if (index == 0 and relative != 0) or (pairs and relative <= pairs[-1][1]):
            raise InvalidDocumentError('ObjStm offsets must start at zero and strictly increase')
        numbers.add(member)
        pairs.append((member, relative))
    if header.take().kind != 'eof':
        raise InvalidDocumentError('extra tokens before ObjStm First')
    if not pairs and start != len(decoded):
        raise InvalidDocumentError('unexpected body in empty ObjStm')
    for index, (member, relative) in enumerate(pairs):
        checkpoint()
        begin = start+relative
        stop = start+pairs[index+1][1] if index+1 < len(pairs) else len(decoded)
        if not start <= begin < stop <= len(decoded):
            raise InvalidDocumentError('ObjStm member range outside decoded container')
        yield index, member, begin, stop


def _candidate_end(parser: Parser, value: Any, location: str,
                    stream_length: Callable[[], int]) -> tuple[int, dict[str, int]]:
    """Bound an ordinary candidate without decoding or searching its stream bytes."""
    token = parser.take()
    if token.value == b'endobj':
        return parser.pos, {}
    if token.value != b'stream' or not isinstance(value, dict):
        raise InvalidDocumentError(location+'expected endobj or dictionary stream')
    length = stream_length()
    try:
        extent = finish_stream(parser, length)
    except InvalidDocumentError as error:
        raise InvalidDocumentError(location+str(error)) from error
    return parser.pos, extent


def inspect_object_streams(data: bytes, sections: list[dict[str, Any]], limits: AnatomyLimits, capture: bool,
                           budget: SyntaxBudget, remaining_items: int,
                           remaining_bytes: int, *, info_member: tuple[int, int, int] | None = None,
                           capture_scalar_members: bool = False, transitive_refs: bool = False,
                           page_members: dict[str, Any] | None = None,
                           ) -> tuple[tuple[BinaryItem, ...], dict[str, Any]]:
    from opendoc_formats.anatomy import BinaryItem

    references: list[dict[str, int]] = []
    wanted = set()
    for section in sections:
        checkpoint()
        if section['encrypted_declared']:
            raise UnsupportedDocumentError('pdf:source: object-stream inspection does not decrypt encrypted PDFs')
        for entry in section['entries']:
            checkpoint()
            if entry.get('entry_type') == 2:
                wanted.add(entry['object_stream'])
                references.append({'xref_offset': section['offset'], 'object': entry['object'],
                                   'object_stream': entry['object_stream'], 'index': entry['object_stream_index']})
    candidates: dict[tuple[int, int, int], set[int]] = {}
    for section in sections:
        for entry in section['entries']:
            checkpoint()
            if entry['object'] in wanted and entry['in_use'] is True and 'offset_or_next_free' in entry:
                key = (entry['object'], entry['generation'], entry['offset_or_next_free'])
                candidates.setdefault(key, set()).add(section['offset'])
    items: list[BinaryItem] = []
    from opendoc_formats.native.pdf_extends import additional_collections, discover_current_extends, discover_extends

    extends_details = discover_extends(data, sections, candidates, budget, remaining_items, limits.max_part_bytes)
    historical_contexts = {key: sorted(contexts) for key, contexts in candidates.items()}
    remaining_items -= extends_details['object_stream_extends_work_items']
    extends_details['object_stream_current_extends_assessed'] = False
    collection_links = [('historical', row) for row in extends_details['object_stream_extends_links']]
    integers = SourceIntegers(data, sections, limits.max_part_bytes, budget)
    # Keep the declaration history rooted at physical type-2 records intact.
    # Unreferenced streams belong to the selected revision projections.
    declarations = {(row['source_object'], row['source_generation'], row['source_offset'])
                    for _, row in collection_links}
    additional = additional_collections(data, sections, declarations, budget, limits.max_part_bytes)
    if collection_links or additional:
        declarations.update(additional)
        current_details = discover_current_extends(data, sections, candidates, budget, remaining_items,
                                                  limits.max_part_bytes, declarations=declarations)
        remaining_items -= current_details['object_stream_current_extends_work_items']
        extends_details['object_stream_extends_work_items'] += current_details['object_stream_current_extends_work_items']
        extends_details.update(current_details)
        collection_links.extend(('current', row) for row in current_details['object_stream_current_extends_links'])
        # A revision can change only a parent or a parameter, without re-declaring
        # either the child stream or the type-2 record that selects it.
        contexts = sorted({integers.primary_for(at) for at in integers.primary_contexts})
        for primary in contexts:
            if primary == sections[0]['offset'] or (primary == contexts[0] and not additional):
                continue
            checkpoint()
            projection = discover_current_extends(data, sections, candidates, budget, remaining_items,
                                                  limits.max_part_bytes, declarations=declarations, primary=primary)
            cost = projection['object_stream_current_extends_work_items']
            remaining_items -= cost
            extends_details['object_stream_extends_work_items'] += cost
            for row in projection['object_stream_current_extends_links']:
                if primary == contexts[0]:
                    if (row['source_object'], row['source_generation'], row['source_offset']) in additional:
                        collection_links.append(('initial', row))
                else:
                    collection_links.append(('intermediate', row))
    used_bytes, used_items, decoded_count, non_containers = 0, 0, 0, 0
    member_reference_items = 0
    decoded_numbers: set[int] = set()
    parameter_references: dict[str, Parameters] = {}
    # Keep successful views separate from the physical candidate index.
    split: dict[Key, list[int]] = {}
    attempted: dict[tuple[Key, int], str] = {}
    base_keys: list[Key] = []
    verified: dict[tuple[Key, int], int] = {}
    checking: set[Key] = set()
    # Include cached subtrees in the depth even when providers were decoded first.
    heights = [1]

    def verify_provider(key: Key, primary: int, item_limit: int, byte_limit: int, location: str) -> None:
        if key in checking:
            raise InvalidDocumentError(location+'cyclic ObjStm parameter dependency')
        height = verified.get((key, primary), 1)
        view = integers.view(key, primary)
        if view in parameter_references and (key, primary) not in verified:
            if len(heights) >= budget.depth:
                raise ResourceLimitError(location+'max_pdf_depth exceeded by parameter validation')
            if len(heights) >= 96:
                raise ResourceLimitError(location+'ObjStm parameter validation stack limit exceeded')
            checking.add(key)
            heights.append(1)
            try:
                assessment = assess_context(parameter_references[view], integers, primary, item_limit=item_limit,
                                            byte_limit=byte_limit, scope='provider')
                if assessment['status'] != 'matched-decoded-parameters':
                    raise UnsupportedDocumentError(location+f'ObjStm {key[0]} provider: '+assessment['status'])
                height = verified[key, primary] = heights[-1]
            finally:
                heights.pop()
                checking.remove(key)
        if len(heights)+height > budget.depth:
            raise ResourceLimitError(location+'max_pdf_depth exceeded by ObjStm dependency')
        heights[-1] = max(heights[-1], 1+height)

    integers.verify_provider = verify_provider

    def inspect_candidate(identity: Key, revision: int | None = None) -> None:
        nonlocal used_items, used_bytes, decoded_count, non_containers, member_reference_items
        number, generation, offset = identity
        source_sections = candidates[identity]
        checkpoint()
        # Current Extends discovery may revisit a historical physical container.
        # Its current parameters are assessed separately, never merged into the
        # historical interpretation used to decode these physical member items.
        parameter_contexts = set(historical_contexts.get((number, generation, offset), ())) or source_sections
        view = f'pdf:source-objstm={offset}'
        if revision is not None:
            parameter_contexts = {revision}
            if view in parameter_references:
                view += f'/xref={revision}'
        location = view+': '
        if used_items+integers.items >= remaining_items:
            raise ResourceLimitError(location+'max_items exceeded by candidate')
        if not 0 <= offset < len(data):
            raise InvalidDocumentError(location+'container offset outside source')
        parser = Parser(data, offset, limits.max_part_bytes, budget)
        first = parser.take('integer')
        if (first.start != offset or first.value != number or parser.take('integer').value != generation
                or parser.take().value != b'obj'):
            raise InvalidDocumentError(location+'xref container header mismatch')
        syntax_kind = parser.peek().kind
        dictionary = parser.value()
        integer_sources: dict[str, list[dict[str, Any]]] = {}
        decoded_parameters: Parameters = {}

        def resolve_integer(key: str, reference: Reference) -> int:
            read = integers.read_length if key == 'Length' else integers.read
            resolved, evidence = read(reference, parameter_contexts, item_limit=remaining_items-used_items,
                                      byte_limit=remaining_bytes-used_bytes, location=location+key+': ')
            integer_sources[key] = evidence
            decoded_parameters[key] = reference, resolved
            return resolved

        def integer(key: str) -> int:
            value = dictionary.get(key) if isinstance(dictionary, dict) else None
            if isinstance(value, Reference):
                return resolve_integer(key, value)
            if type(value) is not int or value < 0:
                raise UnsupportedDocumentError(location+key+' must be a nonnegative integer or supported source reference')
            return value

        if not isinstance(dictionary, dict) or dictionary.get('Type') != Name('ObjStm'):
            end, stream_range = _candidate_end(parser, dictionary, location, lambda: integer('Length'))
            physical = end-offset
            if used_items+integers.items+1 > remaining_items:
                raise ResourceLimitError(location+'max_items exceeded by ordinary candidate')
            if physical > limits.max_part_bytes or used_bytes+integers.bytes+physical > remaining_bytes:
                raise ResourceLimitError(location+'max_part_bytes/max_total_bytes exceeded by ordinary candidate')
            payload = memoryview(data)[offset:end]
            declared_type = dictionary.get('Type') if isinstance(dictionary, dict) else None
            candidate_details: dict[str, Any] = {'object': number, 'generation': generation, 'offset': offset, 'end': end,
                       'syntax_kind': syntax_kind, 'candidate_status': 'not-object-stream',
                       'declared_type': declared_type.value if isinstance(declared_type, Name) else None,
                       'xref_sections': sorted(source_sections), 'historical_xref_contexts': historical_contexts.get(
                           (number, generation, offset), []), 'active_resolution': False,
                       'ownership_proven': False, **stream_range}
            if integer_sources:
                candidate_details['source_integer_observations'] = integer_sources
            items.append(BinaryItem(f'pdf:source-objstm={offset}', 'pdf-non-object-stream-candidate', physical,
                                    hashlib.sha256(payload).hexdigest(), details=tuple(candidate_details.items()),
                                    payload=bytes(payload) if capture else None))
            used_bytes += physical
            used_items += 1
            non_containers += 1
            return
        if generation != 0:
            raise InvalidDocumentError(location+'object stream container generation must be zero')
        count, start, length = (integer(key) for key in ('N', 'First', 'Length'))
        if used_items+integers.items+count+1 > remaining_items:
            raise ResourceLimitError(location+'max_items exceeded by container/members')
        if dictionary.get('F') is not None:
            raise UnsupportedDocumentError(location+'external object streams are not opened')
        extends = dictionary.get('Extends')
        if extends is not None and not isinstance(extends, Reference):
            raise InvalidDocumentError(location+'Extends must be an indirect reference')
        if parser.take().value != b'stream' or data[parser.pos:parser.pos+1] not in (b'\r', b'\n'):
            raise InvalidDocumentError(location+'missing stream line ending')
        encoded_start = parser.pos+(2 if data[parser.pos:parser.pos+2] == b'\r\n' else 1)
        encoded_end = encoded_start+length
        if encoded_end > len(data):
            raise InvalidDocumentError(location+'Length outside source')
        if encoded_end-offset > limits.max_part_bytes:
            raise ResourceLimitError(location+'max_part_bytes exceeded by container')
        closing = Parser(data, encoded_end, limits.max_part_bytes, budget)
        if closing.take().value != b'endstream' or closing.take().value != b'endobj':
            raise InvalidDocumentError(location+'Length does not end before endstream/endobj')
        end = closing.pos
        physical = end-offset
        filters = dictionary.get('Filter')
        options = dictionary.get('DecodeParms')

        def filter_name(value: Any, path: str) -> Any:
            checkpoint()
            if not isinstance(value, Reference):
                return value
            resolved, evidence = integers.read_filter(value, parameter_contexts, item_limit=remaining_items-used_items,
                                                    byte_limit=remaining_bytes-used_bytes, location=location+path+': ')
            integer_sources[path] = evidence
            decoded_parameters[path] = value, resolved
            if path != 'Filter' and isinstance(resolved, list):
                raise UnsupportedDocumentError(location+path+': nested Filter arrays are unsupported')
            return resolved

        def filter_parameters(values: Any, path: str) -> Any:
            checkpoint()
            if isinstance(values, Reference):
                resolved, evidence = integers.read_parameters(
                    values, parameter_contexts, item_limit=remaining_items-used_items,
                    byte_limit=remaining_bytes-used_bytes, location=location+path+': ',
                )
                integer_sources[path] = evidence
                decoded_parameters[path] = values, resolved
                if path != 'DecodeParms' and isinstance(resolved, list):
                    raise UnsupportedDocumentError(location+path+': nested DecodeParms arrays are unsupported')
                values = resolved
            if not isinstance(values, dict):
                return values
            result = values.copy()
            for key in INTEGER_OPTIONS:
                if isinstance(reference := values.get(key), Reference):
                    result[key] = resolve_integer(path+'/'+key, reference)
            return result

        filters = filter_name(filters, 'Filter')
        if isinstance(filters, list):
            filters = [filter_name(value, f'Filter[{index}]') for index, value in enumerate(filters)]
        options = filter_parameters(options, 'DecodeParms')
        if isinstance(options, list):
            options = [filter_parameters(stage, f'DecodeParms[{index}]') for index, stage in enumerate(options)]
        if used_items+integers.items+count+1 > remaining_items:
            raise ResourceLimitError(location+'max_items exceeded by container/members/filter parameters')
        available = remaining_bytes-used_bytes-integers.bytes-physical
        if physical > limits.max_part_bytes or available < 0 or start > available:
            raise ResourceLimitError(location+'max_part_bytes/max_total_bytes exceeded')
        used_bytes += physical

        def charge_output(size: int) -> None:
            nonlocal used_bytes
            used_bytes += size

        decoded, decode_info = decode(memoryview(data)[encoded_start:encoded_end], filters,
                                      options, source_start=encoded_start, charge_output=charge_output,
                                      part_limit=limits.max_part_bytes, byte_limit=available, location=location, budget=budget)
        if start > len(decoded):
            raise InvalidDocumentError(location+'First outside decoded container')
        member_items: list[BinaryItem] = []
        member_values: dict[tuple[str, int], tuple[Any, dict[str, Any]]] = {}
        page_values: dict[str, Any] = {}
        reference_items = 0
        try:
            for index, member, begin, stop in member_ranges(decoded, count, start, limits.max_part_bytes, budget):
                member_references: list[dict[str, Any]] = []

                def observe(reference: Reference, reference_start: int, reference_end: int) -> None:
                    nonlocal reference_items
                    checkpoint()
                    if used_items+integers.items+count+1+reference_items >= remaining_items:
                        raise ResourceLimitError('max_items exceeded by member references')
                    reference_items += 1
                    digest = hashlib.sha256(memoryview(decoded)[reference_start:reference_end]).hexdigest()
                    member_references.append({'object': reference.object, 'generation': reference.generation,
                                              'decoded_start': reference_start, 'decoded_end': reference_end,
                                              'sha256': digest})

                body = Parser(decoded, begin, limits.max_part_bytes, budget, stop=stop, reference_observer=observe)
                kind = body.peek().kind
                is_info = (offset, index, member) == info_member
                # The metadata reader compares repeated top-level entries from raw bytes.
                value = body.value(allow_duplicate_keys=is_info)
                if body.take().kind != 'eof':
                    raise InvalidDocumentError('extra tokens/stream in compressed object')
                payload = memoryview(decoded)[begin:stop]
                details: dict[str, Any] = {'object': member, 'generation': 0, 'index': index, 'object_stream': number,
                           'container_offset': offset, 'container_locator': view,
                           'decoded_start': begin, 'decoded_end': stop,
                           'source_byte_range': None, 'syntax_kind': kind, 'active_resolution': False}
                if type(value) is int and value >= 0:
                    details['nonnegative_integer'] = value
                if member_references:
                    details['indirect_references'] = member_references
                keep_payload = capture or is_info or (
                    capture_scalar_members and (kind == 'string' or isinstance(value, Reference)))
                locator = f'{view}/index={index}/object={member}'
                if page_members is not None and (
                    type(value) is int
                    or (isinstance(value, list) and all(isinstance(child, Reference) for child in value))
                    or (isinstance(value, dict) and value.get('Type') in (Name('Catalog'), Name('Pages'), Name('Page')))
                ):
                    page_values[locator] = value
                digest = hashlib.sha256(payload).hexdigest()
                if not is_info and isinstance(value, (int, Name, list, dict)):
                    member_values[view, index] = value, {
                        'object': member, 'generation': 0, 'object_stream': number, 'index': index,
                        'container_offset': offset, 'member_locator': locator, 'source_byte_range': None,
                        'decoded_range': {'start': begin, 'end': stop}, 'sha256': digest, 'ownership_proven': False,
                    }
                member_items.append(BinaryItem(locator,
                                               'pdf-compressed-object', len(payload), digest,
                                               details=tuple(details.items()),
                                               payload=bytes(payload) if keep_payload else None))
        except (InvalidDocumentError, ResourceLimitError) as error:
            raise type(error)(location+'decoded syntax: '+str(error)) from error
        container = memoryview(data)[offset:end]
        details = {'object': number, 'generation': generation, 'offset': offset, 'end': end,
                   'encoded_start': encoded_start, 'encoded_end': encoded_end, 'decoded_bytes': len(decoded),
                   'first': start, 'members': count,
                   'xref_sections': sorted(source_sections), 'historical_xref_contexts': historical_contexts.get(
                       (number, generation, offset), []), 'active_resolution': False,
                   'ownership_proven': False, 'extends_resolved': False,
                   'extends': {'object': extends.object, 'generation': extends.generation} if extends else None, **decode_info}
        if integer_sources:
            details['source_integer_observations'] = integer_sources
            details['parameter_xref_contexts'] = sorted(parameter_contexts)
            parameter_references[view] = decoded_parameters
            for observation in next(iter(integer_sources.values())):
                integers.views[identity, observation['primary_xref']] = view
        if identity not in integers.providers and view == f'pdf:source-objstm={offset}':
            base_keys.append(identity)
        items.append(BinaryItem(view, 'pdf-object-stream', len(container),
                                hashlib.sha256(container).hexdigest(), details=tuple(details.items()),
                                payload=bytes(container) if capture else None))
        integers.members.update(member_values)
        if page_members is not None:
            page_members.update(page_values)
        items.extend(member_items)
        used_items += count+1+reference_items
        member_reference_items += reference_items
        decoded_count += 1
        decoded_numbers.add(number)

    # An unresolved provider suspends only the header pass, before any stream
    # decoding or output. Retries still consume the shared token/item budgets.
    for root in sorted(candidates):
        pending = [root]
        active = {root}
        while pending:
            checkpoint()
            candidate = pending[-1]
            if candidate not in integers.providers:
                try:
                    if candidate not in split:
                        try:
                            inspect_candidate(candidate)
                        except DifferentParametersError:
                            split[candidate] = list(reversed(historical_contexts.get(candidate)
                                                             or sorted(candidates[candidate])))
                    if candidate in split:
                        revisions = split[candidate]
                        while revisions:
                            revision = revisions[-1]
                            try:
                                inspect_candidate(candidate, revision)
                            except InvalidDocumentError as error:
                                raise InvalidDocumentError(f'pdf:xref={revision}: {error}') from error
                            revisions.pop()
                except PendingContainerError as needed:
                    if needed.key not in candidates:
                        raise InvalidDocumentError(str(needed)+'missing ObjStm parameter provider') from None
                    if needed.key in active:
                        raise InvalidDocumentError(str(needed)+'cyclic ObjStm parameter dependency') from None
                    if len(pending) >= budget.depth:
                        raise ResourceLimitError(str(needed)+'max_pdf_depth exceeded by ObjStm dependency') from None
                    pending.append(needed.key)
                    active.add(needed.key)
                    continue
                integers.providers.add(candidate)
            active.remove(pending.pop())

    integers.discovery_complete = True

    # A primary may inherit both the physical container and the type-2 entry,
    # changing only an indirect parameter. Recheck providers before consumers.
    primaries = sorted(integers.primary_contexts)
    for identity in base_keys:
        base_view = f'pdf:source-objstm={identity[2]}'
        if base_view not in parameter_references:
            continue
        for primary in primaries:
            checkpoint()
            if (identity, primary) in integers.views:
                continue
            _, index = integers.selection(primary, item_limit=remaining_items-used_items,
                                          location=base_view+': ', explicit_primary=True)
            selected = index.get(identity[0])
            if not selected or (selected.get('offset'), selected['generation']) != (identity[2], 0):
                continue
            check = assess_context(parameter_references[base_view], integers, primary,
                                   item_limit=remaining_items-used_items, byte_limit=remaining_bytes-used_bytes,
                                   scope='historical')
            if check['status'] != 'changed-from-decoded-parameters':
                continue
            try:
                inspect_candidate(identity, primary)
            except (InvalidDocumentError, UnsupportedDocumentError) as error:
                # The physical declaration remains usable in its own revision.
                attempted[identity, primary] = str(error)
            else:
                verified.pop((identity, primary), None)

    from opendoc_formats.native.pdf_current_parameters import assess

    current_parameters = assess(parameter_references, integers, item_limit=remaining_items-used_items,
                                byte_limit=remaining_bytes-used_bytes)
    links = declared_object_links(sections, references, items, budget, remaining_items-used_items-integers.items,
                                  current_parameters=current_parameters, parameters=parameter_references,
                                  integers=integers, byte_limit=remaining_bytes-used_bytes, transitive_refs=transitive_refs,
                                  collection_links=collection_links)
    # Release the callback and its captured inspection state before returning.
    integers.verify_provider = None
    return tuple(items), {'object_streams_requested': True, 'object_streams_decoded': bool(decoded_count),
                          'decoded_object_streams': len(base_keys), 'decoded_object_stream_views': decoded_count,
                          'non_object_stream_candidates': non_containers,
                          'object_stream_work_bytes': (used_bytes+integers.bytes+links['object_stream_target_header_work_bytes']
                                                       +links['object_stream_target_body_work_bytes']
                                                       +links.get('object_stream_revision_work_bytes', 0)),
                          'source_integer_work_bytes': integers.bytes, 'source_integer_work_items': integers.items,
                          'object_stream_member_reference_items': member_reference_items,
                          'object_stream_revision_refusals': [
                              {'object': key[0], 'offset': key[2], 'primary_xref': primary, 'error': reason}
                              for (key, primary), reason in attempted.items()],
                          'compressed_object_references': references,
                          'unresolved_container_numbers': sorted(wanted-decoded_numbers),
                          'object_stream_reference_links_assessed': False, **links, **extends_details}
