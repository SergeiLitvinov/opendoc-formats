"""Context-specific declared ObjStm links, without claiming source ownership or active bodies."""

from __future__ import annotations

import hashlib
from collections.abc import Iterator
from itertools import chain
from typing import TYPE_CHECKING, Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_current_parameters import Key, Parameters, assess_context
from opendoc_formats.native.pdf_revision_inventory import RevisionInventory, Witness
from opendoc_formats.native.pdf_syntax import Name, Parser, Reference, SyntaxBudget, finish_stream
from opendoc_formats.native.pdf_xref_state import resolve_xrefs
from opendoc_formats.support.cancellation import checkpoint

if TYPE_CHECKING:
    from opendoc_formats.anatomy import BinaryItem
    from opendoc_formats.native.pdf_source_integers import SourceIntegers


def declared_object_links(sections: list[dict[str, Any]], references: list[dict[str, int]],
                          items: list[BinaryItem], budget: SyntaxBudget, maximum: int, *,
                          current_parameters: dict[Key, dict[str, Any]], parameters: dict[str, Parameters],
                          integers: SourceIntegers, byte_limit: int, transitive_refs: bool = False,
                          collection_links: list[tuple[str, dict[str, Any]]]) -> dict[str, Any]:
    """Match each occurrence only against its own unambiguous primary xref context."""
    location = 'pdf:object-links: '

    def work() -> None:
        checkpoint()
        budget.tokens += 1
        if budget.tokens > budget.maximum:
            raise ResourceLimitError(location+'max_pdf_tokens exceeded by declared object links')

    conflicts = integers.conflicts
    containers = {}
    members = {}
    member_slots = {}
    has_references = False
    for item in items:
        work()
        info = dict(item.details)
        if item.kind in ('pdf-object-stream', 'pdf-non-object-stream-candidate'):
            containers[item.locator] = item
        elif item.kind == 'pdf-compressed-object':
            members[item.locator] = item
            member_slots[info['container_locator'], info['index']] = item
            has_references = has_references or bool(info.get('indirect_references'))
    indexes: dict[int, dict[int, dict[str, Any]]] = {}
    used = 0
    links: list[dict[str, Any]] = []
    provisional: list[dict[str, Any]] = []
    current_links: list[dict[str, Any]] = []
    historical_parameters: dict[tuple[Key, int], dict[str, Any]] = {}
    ordinary_targets: dict[tuple[Key, int | None, int | None], dict[str, Any]] = {}
    nested: dict[int, list[dict[str, Any]]] = {}
    header_bytes = body_bytes = 0

    def reserve_graph() -> None:
        nonlocal used
        if used >= maximum:
            raise ResourceLimitError(location+'max_items exceeded by transitive references')
        used += 1

    current = sections[0]['offset'] if sections else None

    def occurrences() -> Iterator[tuple[dict[str, int], int | None]]:
        nonlocal used
        for reference in references:
            yield reference, None
        if current is None or not references:
            return
        if current not in indexes:
            selected = resolve_xrefs(sections, current, maximum-used, budget=budget)['effective_xref_entries']
            used += len(selected)
            indexes[current] = {entry['object']: entry for entry in selected}
        for entry in indexes[current].values():
            work()
            if entry['state'] == 'compressed':
                yield {'xref_offset': entry['xref_offset'], 'object': entry['object'],
                       'object_stream': entry['object_stream'], 'index': entry['index']}, current

    def match_member(reference: dict[str, int], row: dict[str, Any], primary: int,
                     current_context: int | None, *, pending_bytes: int = 0) -> None:
        nonlocal maximum
        index = indexes[primary]
        own = index.get(reference['object'])
        if (own is None or own['xref_offset'] != reference['xref_offset'] or own['state'] != 'compressed'
                or own['object_stream'] != reference['object_stream'] or own['index'] != reference['index']):
            row['status'] = 'shadowed-reference'
            return
        row['reference_record_range'] = own['record_range']
        container = index.get(reference['object_stream'])
        if container is None or container['state'] in ('free', 'unknown-null'):
            row['status'] = 'missing-container'
            return
        row['container_xref'] = container['xref_offset']
        row['container_record_range'] = container['record_range']
        if container['state'] != 'uncompressed':
            row['status'] = 'container-not-uncompressed'
            return
        row['container_offset'] = container['offset']
        row['container_generation'] = container['generation']
        if container['generation'] != 0:
            row['status'] = 'nonzero-container-generation'
            return
        key = reference['object_stream'], container['generation'], container['offset']
        physical = containers.get(integers.view(key, primary))
        if physical is None:
            row['status'] = 'container-not-inspected'
            return
        if physical.kind != 'pdf-object-stream':
            row['status'] = 'container-not-object-stream'
            return
        row['container_locator'] = physical.locator
        row['container_sha256'] = physical.sha256
        observations = dict(physical.details).get('source_integer_observations', {})
        if current_context is None:
            for values in observations.values():
                for observation in values:
                    work()
                    scalar_record = index.get(observation['object'])
                    if (scalar_record is not None and scalar_record['state'] == 'uncompressed'
                            and scalar_record['generation'] == observation['generation']
                            and scalar_record['offset'] == observation.get('offset')):
                        break
                else:
                    cache_key = key, primary
                    if cache_key not in historical_parameters:
                        before = integers.items
                        historical_parameters[cache_key] = assess_context(
                            parameters[physical.locator], integers, primary, item_limit=before+maximum-used,
                            byte_limit=byte_limit-header_bytes-body_bytes-pending_bytes, scope='historical')
                        maximum -= integers.items-before
                    historical = historical_parameters[cache_key]
                    row['historical_parameters'] = historical
                    if historical['status'] != 'matched-decoded-parameters':
                        row['status'] = 'container-'+historical['status']
                    break
            if 'status' in row:
                return
        assessment = current_parameters.get(key) if current_context is not None else None
        if assessment is not None:
            row['current_parameters'] = assessment
            if assessment['status'] != 'matched-decoded-parameters':
                row['status'] = 'container-'+assessment['status']
                return
        elif current_context is not None and any(
            not any(observation['primary_xref'] == current_context for observation in values)
            for values in observations.values()
        ):
            row['status'] = 'container-parameters-not-assessed-in-current-context'
            return
        member = member_slots.get((physical.locator, reference['index']))
        if member is None:
            row['status'] = 'index-out-of-range'
            return
        info = dict(member.details)
        row['member_object'] = info['object']
        if info['object'] != reference['object']:
            row['status'] = 'object-number-mismatch'
            return
        row.update(status='matched-declared-member', member_locator=member.locator, member_sha256=member.sha256,
                   decoded_range={'start': info['decoded_start'], 'end': info['decoded_end']})

    for reference, current_context in occurrences():
        location = f'pdf:xref={reference["xref_offset"]}/object={reference["object"]}: '
        work()
        if used >= maximum:
            raise ResourceLimitError(location+'max_items exceeded by declared object links')
        used += 1
        row: dict[str, Any] = {**reference, 'generation': 0, 'ownership_proven': False, 'object_resolved': False}
        (links if current_context is None else current_links).append(row)
        if current_context is not None:
            row['context_xref'] = current_context
        context = reference['xref_offset']
        candidates = integers.parents.get(context, set())
        if current_context is None and context in conflicts:
            row['status'] = 'ambiguous-primary-context'
            if context not in integers.provisional:
                continue
            if used >= maximum:
                raise ResourceLimitError(location+'max_items exceeded by xref role checks')
            used += 1
            primary = conflicts[context]
            row = {**reference, 'generation': 0, 'ownership_proven': False, 'object_resolved': False}
            provisional.append(row)
        else:
            primary = current_context if current_context is not None else next(iter(candidates)) if candidates else context
        primary = integers.primary_for(primary)
        row['primary_xref'] = primary
        if primary not in indexes:
            selected = resolve_xrefs(sections, primary, maximum-used, budget=budget)['effective_xref_entries']
            used += len(selected)
            indexes[primary] = {entry['object']: entry for entry in selected}
        match_member(reference, row, primary, current_context)
    # A target is useful only if its member was checked in the same projection.
    member_links: dict[tuple[str, int, int], dict[str, Any]] = {}
    if has_references:
        for link in chain(links, provisional, current_links):
            work()
            if 'primary_xref' in link and link['status'] != 'shadowed-reference':
                scope = 'current' if 'context_xref' in link else 'historical'
                member_links[scope, link['primary_xref'], link['object']] = link

    def compressed_candidate(target: dict[str, Any], primary: int, current_context: int | None,
                             *, pending_bytes: int = 0) -> dict[str, Any]:
        nonlocal used
        scope = 'current' if current_context is not None else 'historical'
        key = scope, primary, target['object']
        candidate = member_links.get(key)
        if candidate is None:
            if used >= maximum:
                raise ResourceLimitError(location+'max_items exceeded by inherited member checks')
            used += 1
            candidate = {}
            reference = {'xref_offset': target['xref_offset'], 'object': target['object'],
                         'object_stream': target['object_stream'], 'index': target['index']}
            match_member(reference, candidate, primary, current_context, pending_bytes=pending_bytes)
            member_links[key] = candidate
        return candidate

    def read_stream_length(reference: Reference, primary: int, current_context: int | None,
                           prefix_bytes: int) -> tuple[int, dict[str, Any]]:
        nonlocal maximum
        target = indexes[primary].get(reference.object)
        if target is not None and target['state'] == 'compressed':
            if reference.generation != 0:
                raise InvalidDocumentError(location+'Length: compressed scalar generation must be zero')
            candidate = compressed_candidate(target, primary, current_context, pending_bytes=prefix_bytes)
            if candidate['status'] != 'matched-declared-member':
                raise InvalidDocumentError(location+'Length: '+candidate['status'])
            member = members[candidate['member_locator']]
            value = dict(member.details).get('nonnegative_integer')
            if type(value) is not int:
                raise UnsupportedDocumentError(location+'Length: compressed scalar must be a nonnegative direct integer')
            return value, {'object': reference.object, 'generation': 0, 'value': value,
                           'primary_xref': primary, 'selected_xref': target['xref_offset'],
                           'record_range': target['record_range'], 'member_locator': member.locator,
                           'container_locator': candidate['container_locator'], 'container_xref': candidate['container_xref'],
                           'decoded_range': candidate['decoded_range'], 'sha256': member.sha256,
                           'ownership_proven': False}
        before = integers.items
        try:
            value, observations = integers.read(reference, {primary}, item_limit=before+maximum-used,
                                                byte_limit=byte_limit-header_bytes-body_bytes-prefix_bytes,
                                                location=location+'Length: ', explicit_primary=True)
        finally:
            maximum -= integers.items-before
        return value, observations[0]

    def ordinary_target(number: int, generation: int, offset: int, primary: int,
                        current_context: int | None) -> dict[str, Any]:
        nonlocal header_bytes, body_bytes, used
        identity = number, generation, offset
        cached = ordinary_targets.get((identity, None, None)) or ordinary_targets.get((identity, primary, current_context))
        if cached is not None:
            return cached
        context = None
        if used >= maximum:
            raise ResourceLimitError(location+'max_items exceeded by target header checks')
        used += 1
        data = integers.data
        if not 0 <= offset < len(data):
            result: dict[str, Any] = {'target_header_status': 'offset-outside-source'}
        else:
            remaining = byte_limit-integers.bytes-header_bytes-body_bytes
            if remaining <= 0:
                raise ResourceLimitError(location+'max_total_bytes exceeded by target header checks')
            window = min(integers.part_limit, remaining)
            observed: list[dict[str, Any]] = []

            def observe(ref: Reference, start: int, end: int) -> None:
                work()
                reserve_graph()
                observed.append({'object': ref.object, 'generation': ref.generation, 'offset': start,
                                 'length': end-start, 'sha256': hashlib.sha256(memoryview(data)[start:end]).hexdigest()})

            parser = Parser(data, offset, window, budget, reference_observer=observe if transitive_refs else None,
                            window_quota='max_total_bytes' if remaining < integers.part_limit else 'max_part_bytes')
            try:
                first = parser.take('integer')
                second = parser.take('integer')
                keyword = parser.take('keyword')
                if first.start != offset or first.value != number or second.value != generation or keyword.value != b'obj':
                    result = {'target_header_status': 'header-mismatch'}
                else:
                    result = {'target_header_status': 'matched-header',
                              'target_header_range': {'offset': offset, 'length': keyword.end-offset},
                              'target_header_sha256': hashlib.sha256(memoryview(data)[offset:keyword.end]).hexdigest()}
            except InvalidDocumentError:
                result = {'target_header_status': 'invalid-header-syntax'}
            header_cost = parser.pos-offset+int(parser.pos < parser.end)
            header_bytes += header_cost
            if result['target_header_status'] == 'matched-header':
                try:
                    value = parser.value()
                    closing = parser.take()
                    if closing.value == b'endobj':
                        status = 'matched-ordinary-body'
                    elif closing.value == b'stream' and isinstance(value, dict):
                        length = value.get('Length')
                        if 'F' in value:
                            status = 'external-stream-not-assessed'
                        elif isinstance(length, Reference):
                            context = primary
                            prefix_cost = parser.pos-offset+int(parser.pos < parser.end)
                            before_bytes = integers.bytes
                            try:
                                if (value.get('Type') in (Name('ObjStm'), Name('XRef'))
                                        and indexes[primary].get(length.object, {}).get('state') == 'compressed'):
                                    raise UnsupportedDocumentError(location+'compressed Length for structural stream')
                                length, evidence = read_stream_length(length, primary, current_context, prefix_cost-header_cost)
                            except (InvalidDocumentError, UnsupportedDocumentError) as error:
                                status = ('invalid-indirect-stream-length' if isinstance(error, InvalidDocumentError)
                                          else 'unsupported-indirect-stream-length')
                                result['target_stream_length_error'] = str(error)
                            else:
                                result['target_stream_length_observation'] = evidence
                                remaining -= integers.bytes-before_bytes
                                parser.end = min(parser.end, offset+remaining)
                                if remaining < integers.part_limit:
                                    parser.window_quota = 'max_total_bytes'
                                result['target_stream_extent'] = finish_stream(parser, length)
                                status = 'matched-stream-body'
                        elif type(length) is not int or length < 0:
                            status = 'invalid-stream-length'
                        else:
                            result['target_stream_extent'] = finish_stream(parser, length)
                            status = 'matched-stream-body'
                    else:
                        status = 'missing-endobj'
                    result['target_body_status'] = status
                    if status in {'matched-ordinary-body', 'matched-stream-body'}:
                        if observed:
                            nested[offset] = observed
                        result.update(target_object_range={'offset': offset, 'length': parser.pos-offset},
                                      target_object_sha256=hashlib.sha256(memoryview(data)[offset:parser.pos]).hexdigest())
                except InvalidDocumentError:
                    result['target_body_status'] = 'invalid-body-syntax'
                body_bytes += parser.pos-offset+int(parser.pos < parser.end)-header_cost
        ordinary_targets[identity, context, current_context if context is not None else None] = result
        return result

    def resolve(row: dict[str, Any], current_context: int | None) -> None:
        primary, reference = row['primary_xref'], row['reference']
        target = indexes[primary].get(reference['object'])
        if target is None:
            row['status'] = 'missing-target'
            return
        row.update(target_xref=target['xref_offset'], target_record_range=target['record_range'],
                   target_state=target['state'])
        if target['state'] in {'free', 'unknown-null'}:
            row['status'] = 'free-target' if target['state'] == 'free' else 'unknown-target'
            return
        generation = 0 if target['state'] == 'compressed' else target['generation']
        row['target_generation'] = generation
        if reference['generation'] != generation:
            row['status'] = 'generation-mismatch'
            return
        row['status'] = 'matched-'+target['state']+'-declaration'
        if target['state'] == 'compressed':
            row.update(target_object_stream=target['object_stream'], target_index=target['index'])
            candidate = compressed_candidate(target, primary, current_context)
            row['target_member_status'] = candidate['status']
            if candidate['status'] == 'matched-declared-member':
                row.update(target_container_locator=candidate['container_locator'],
                           target_container_xref=candidate['container_xref'],
                           target_member_locator=candidate['member_locator'],
                           target_member_sha256=candidate['member_sha256'],
                           target_decoded_range=candidate['decoded_range'])
        else:
            row['target_offset'] = target['offset']
            row.update(ordinary_target(reference['object'], generation, target['offset'], primary,
                                       current_context))

    reference_links = []
    for source in chain(links, provisional, current_links):
        work()
        if source['status'] != 'matched-declared-member':
            continue
        member_details = dict(members[source['member_locator']].details)
        for reference in member_details.get('indirect_references', ()):
            location = f'pdf:{source["member_locator"]}:reference={reference["decoded_start"]}: '
            work()
            if used >= maximum:
                raise ResourceLimitError(location+'max_items exceeded by member reference declarations')
            used += 1
            row = {'source_member_locator': source['member_locator'], 'source_xref': source['xref_offset'],
                   'primary_xref': source['primary_xref'],
                   'source_container_locator': source['container_locator'],
                   'source_container_xref': source['container_xref'],
                   'source_context': 'current' if 'context_xref' in source else 'historical',
                   'reference': reference, 'target_body_resolved': False, 'ownership_proven': False}
            reference_links.append(row)
            if transitive_refs:
                row['source_object'] = source['object']
            resolve(row, source.get('context_xref'))

    # Equal ranges can describe the same object (for example, an xref stream).
    # Compare distinct ranges and keep one overlap witness per range.
    target_ranges: dict[tuple[int, int], list[tuple[dict[str, Any], str]]] = {}
    for row in reference_links:
        work()
        if (span := row.get('target_object_range')) is not None:
            start = span['offset']
            target_ranges.setdefault((start, start+span['length']), []).append((row, 'target_range'))
        observation = row.get('target_stream_length_observation')
        if observation is not None and 'offset' in observation:
            scalar_span = observation['offset'], observation['end']
            target_ranges.setdefault(scalar_span, []).append((row, 'target_stream_length_range'))
    overlaps: dict[tuple[int, int], tuple[int, int]] = {}
    if target_ranges:
        known = set(target_ranges)
        for section in sections:
            work()
            known.add((section['offset'], section['end']))
        for item in containers.values():
            work()
            info = dict(item.details)
            known.add((info['offset'], info['end']))
        for scalar in integers.scalars.values():
            work()
            known.add((scalar['offset'], scalar['end']))
        active = (-1, -1)
        for span in sorted(known):
            work()
            if span[0] < active[1]:
                overlaps.setdefault(span, active)
                overlaps.setdefault(active, span)
            if span[1] > active[1]:
                active = span
        for span, rows in target_ranges.items():
            overlap = overlaps.get(span)
            for row, field in rows:
                work()
                row[field+'_status'] = 'overlap' if overlap is not None else 'disjoint-from-inspected-ranges'
                if overlap is not None:
                    row[field+'_overlap'] = {'offset': overlap[0], 'length': overlap[1]-overlap[0]}
    inventory_details: dict[str, Any] = {}
    if collection_links or reference_links or integers.linear or conflicts or any('length_source' in s for s in sections):
        assessments: dict[tuple[str, int], dict[str, Any]] = {}
        for _, edge in collection_links:
            work()
            if 'primary_xref' not in edge:
                continue
            primary = integers.primary_for(edge['primary_xref'])
            if primary not in indexes:
                records = resolve_xrefs(sections, primary, maximum-used, budget=budget)['effective_xref_entries']
                used += len(records)
                indexes[primary] = {entry['object']: entry for entry in records}
            for side in ('source', 'target'):
                if side+'_offset' not in edge:
                    continue
                identity = edge[side+'_object'], edge[side+'_generation'], edge[side+'_offset']
                locator = integers.view(identity, primary)
                if locator in parameters and (locator, primary) not in assessments:
                    before = integers.items
                    assessment = assess_context(parameters[locator], integers, primary,
                                                item_limit=before+maximum-used,
                                                byte_limit=byte_limit-header_bytes-body_bytes, scope='collection')
                    maximum -= integers.items-before
                    assessments[locator, primary] = assessment

        def compressed_length(ref: Reference, primary: int, pending: set[Witness]) -> int | None:
            """Record every physical dependency before trusting a provisional stream boundary."""
            index = indexes[primary]
            verified: set[str] = set()

            def bind(reference: Reference, depth: int) -> Any:
                work()
                entry = index.get(reference.object)
                if not entry or entry['generation'] != reference.generation:
                    return None
                if entry['state'] == 'uncompressed':
                    scalar = integers.scalars.get((reference.object, reference.generation, entry['offset']))
                    if scalar is None:
                        return None
                    pending.add((reference.object, reference.generation, entry['offset'], scalar['end'],
                                 entry['xref_offset'], None))
                    return scalar['parsed']
                if entry['state'] != 'compressed':
                    return None
                number = entry['object_stream']
                provider = index.get(number)
                if not provider or provider['state'] != 'uncompressed' or provider['generation'] != 0:
                    return None
                locator = integers.view((number, 0, provider['offset']), primary)
                member = integers.members.get((locator, entry['index']))
                if member is None or member[1]['object'] != reference.object:
                    return None
                if depth >= min(budget.depth, 96):
                    raise ResourceLimitError('pdf:revision inventory: max_pdf_depth exceeded by length dependencies')
                if locator not in verified:
                    for child, expected in parameters.get(locator, {}).values():
                        actual = bind(child, depth+1)
                        if type(actual) is not type(expected) or actual != expected:
                            return None
                    info = dict(containers[locator].details)
                    pending.add((number, 0, provider['offset'], info['end'], provider['xref_offset'], info['encoded_end']))
                    verified.add(locator)
                return member[0]

            result = bind(ref, 0)
            return result if type(result) is int and result >= 0 else None

        compressed: dict[int, list[tuple[dict[str, Any], Any]]] = {}
        if integers.linear:
            extents: dict[str, tuple[int, int]] = {}
            for link in chain(links, provisional):
                checkpoint()
                if link.get('primary_xref') != integers.linear['first']:
                    continue
                value = None
                if link['status'] == 'matched-declared-member':
                    locator = link['container_locator']
                    if locator not in extents:
                        details = dict(containers[locator].details)
                        extents[locator] = details['end'], details['members']
                    link = {**link, 'container_end': extents[locator][0], 'container_count': extents[locator][1]}
                    parsed = integers.members.get((locator, link['index']))
                    if parsed is not None and parsed[1]['member_locator'] == link['member_locator']:
                        value = parsed[0]
                compressed.setdefault(link['object_stream'], []).append((link, value))
        inventory = RevisionInventory(integers.data, sections, budget, integers.part_limit, maximum-used,
                                      byte_limit-integers.bytes-header_bytes-body_bytes, indexes,
                                      integers.scalars, integers.linear, compressed, declared_links=links,
                                      compressed_length=compressed_length)
        used += inventory.items
        inventory_details = {'object_stream_revision_ranges': list(inventory.revisions.values()),
                             'object_stream_revision_stop_reason': inventory.stop_reason or None,
                             'object_stream_revision_work_bytes': inventory.bytes,
                             'object_stream_revision_work_items': inventory.items}

        if inventory.length_sources:
            owners = []
            for offset, witness in inventory.length_sources.items():
                work()
                if used >= maximum:
                    raise ResourceLimitError(location+'max_items exceeded by xref length owners')
                used += 1
                standalone = 'primary_xref' in witness
                table = witness['primary_xref'] if standalone else witness['table']
                selected = witness.get('selected_xref', table)
                owner = inventory.owner(witness['offset'], witness['end'], witness['object'],
                                        witness['generation'], selected, table)
                section = inventory.by_offset[offset]
                role_matches = (inventory.xref_roles.get(offset) == 'primary' if standalone else
                                inventory.revisions.get(table, {}).get('supplement_xref') == offset)
                if not role_matches or inventory.stream_ends.get(offset) != section['encoded_end']:
                    owner = None
                owner_context = {'primary_xref': offset} if standalone else {'table': table, 'supplement_xref': offset}
                owners.append({**owner_context, 'selected_xref': selected,
                               'object': witness['object'], 'generation': witness['generation'],
                               'offset': witness['offset'], 'revision_xref': owner,
                               'ownership_proven': owner is not None})
            inventory_details['xref_length_owners'] = owners

        if inventory.hint_report is not None:
            inventory_details['linearization_hints'] = inventory.hint_report

        if conflicts:
            roles = []
            for context, primary in conflicts.items():
                work()
                tables = integers.parents[context]
                if used+len(tables)+1 > maximum:
                    raise ResourceLimitError(location+'max_items exceeded by xref roles')
                used += len(tables)+1
                confirmed = primary in inventory.revisions and inventory.aliases.get(context, context) == primary
                roles.append({'xref': context, 'primary_role': context in integers.primary_contexts,
                              'supplement_of': sorted(tables), 'candidate_xref': primary,
                              'revision_xref': primary if confirmed else None})
            inventory_details['object_stream_xref_roles'] = roles
            inventory_details['compressed_object_role_checks'] = provisional

        checked: dict[tuple[str, int], int | None] = {}

        def container_owner(locator: str, declared: int, primary: int, depth: int = 0) -> int | None:
            work()
            key = locator, primary
            if key in checked:
                return checked[key]
            if depth >= min(budget.depth, 96):
                raise ResourceLimitError('pdf:revision inventory: parameter depth exceeded')
            checked[key] = None
            info = dict(containers[locator].details)
            owner = inventory.owner(info['offset'], info['end'], info['object'], info['generation'], declared, primary)
            if owner is None or inventory.stream_ends.get(info['offset']) != info['encoded_end']:
                return None
            index = indexes[primary]
            for ref, _ in parameters.get(locator, {}).values():
                work()
                entry = index.get(ref.object)
                if not entry or entry['generation'] != ref.generation:
                    return None
                if entry['state'] == 'uncompressed':
                    scalar = integers.scalars.get((ref.object, ref.generation, entry['offset']))
                    if not scalar or inventory.owner(entry['offset'], scalar['end'], ref.object, ref.generation,
                                                     entry['xref_offset'], primary) is None:
                        return None
                elif entry['state'] == 'compressed':
                    provider = index.get(entry['object_stream'])
                    if not provider or provider['state'] != 'uncompressed' or provider['generation'] != 0:
                        return None
                    view = integers.view((entry['object_stream'], 0, provider['offset']), primary)
                    member = member_slots.get((view, entry['index']))
                    if not member or dict(member.details)['object'] != ref.object:
                        return None
                    if container_owner(view, provider['xref_offset'], primary, depth+1) is None:
                        return None
                else:
                    return None
            checked[key] = owner
            return owner

        if collection_links:
            from opendoc_formats.native.pdf_extends import collection_members, confirm_collections

            # A paired inner table has no independent footer or revision view.
            inner_tables = {r['inner_xref'] for r in inventory.revisions.values() if 'inner_xref' in r}
            if inner_tables:
                base = next(iter(inventory.revisions))
                initial = inventory.revisions[base].get('inner_xref')
                physical = {edge.get('source_offset') for scope, edge in collection_links
                            if scope == 'historical' and edge.get('primary_xref') == base}
                projected = []
                for scope, edge in collection_links:
                    work()
                    if edge.get('primary_xref') in inner_tables:
                        continue
                    if initial is not None and scope == 'intermediate' and edge.get('primary_xref') == base:
                        if edge.get('source_offset') in physical:
                            continue
                        scope = 'initial'
                    projected.append((scope, edge))
                collection_links = projected
            inventory_details['object_stream_extends_revisions'] = confirm_collections(
                collection_links, indexes, containers, integers, assessments, container_owner, work, reserve_graph)
            inventory_details['object_stream_extends_members'] = collection_members(
                inventory_details['object_stream_extends_revisions'], indexes, member_slots,
                inventory.revisions, inventory.aliases, work, reserve_graph)

        def confirm(row: dict[str, Any], source_owner: int | None) -> None:
            work()
            primary = row['primary_xref']
            row['source_revision_xref'] = source_owner
            target_owner = None
            if 'target_member_locator' in row:
                target_owner = container_owner(row['target_container_locator'], row['target_container_xref'], primary)
            elif 'target_object_range' in row:
                extent = row['target_object_range']
                end = extent['offset']+extent['length']
                if (extent['offset'], end) not in overlaps:
                    target_owner = inventory.owner(extent['offset'], end, row['reference']['object'],
                                                   row['target_generation'], row['target_xref'], primary)
                stream = row.get('target_stream_extent')
                if stream is not None and inventory.stream_ends.get(extent['offset']) != stream['encoded_end']:
                    target_owner = None
            length_witness = row.get('target_stream_length_observation')
            if target_owner is not None and length_witness is not None:
                if 'member_locator' in length_witness:
                    length_owner = container_owner(length_witness['container_locator'],
                                                    length_witness['container_xref'], primary)
                else:
                    length_owner = inventory.owner(length_witness['offset'], length_witness['end'],
                                                   length_witness['object'], length_witness['generation'],
                                                   length_witness['selected_xref'], primary)
                selected = length_witness['selected_xref']
                declaration = inventory.aliases.get(selected, selected)
                if declaration not in inventory.revisions or declaration > primary:
                    length_owner = None
                row['target_stream_length_observation'] = dict(length_witness, revision_xref=length_owner,
                                                                ownership_proven=length_owner is not None)
                if length_owner is None:
                    target_owner = None
            if target_owner is not None and 'target_object_range' in row:
                role = inventory.xref_roles.get(row['target_object_range']['offset'])
                if role is not None:
                    row['target_xref_stream_role'] = role
            row['target_revision_xref'] = target_owner
            if source_owner is None:
                row['resolution_status'] = 'unconfirmed-source-revision'
            elif target_owner is None:
                row['resolution_status'] = 'unconfirmed-target-revision'
            else:
                row.update(ownership_proven=True, target_body_resolved=True, resolution_status='resolved-body',
                           target_inherited=target_owner != primary)

        for row in reference_links:
            primary = row['primary_xref']
            source_owner = container_owner(row['source_container_locator'], row['source_container_xref'], primary)
            declaration = inventory.aliases.get(row['source_xref'], row['source_xref'])
            if declaration not in inventory.revisions or declaration > primary:
                source_owner = None
            confirm(row, source_owner)

        # Any additional reads must fit in the remainder after the sequential scan.
        byte_limit -= inventory.bytes

    if transitive_refs:
        from opendoc_formats.native.pdf_reference_graph import walk

        def children(parent: dict[str, Any]) -> Iterator[dict[str, Any]]:
            nonlocal location
            locator = parent.get('target_member_locator')
            if locator is not None:
                refs = dict(members[locator].details).get('indirect_references', ())
            else:
                refs = nested.get(parent['target_offset'], ())
            primary = parent['primary_xref']
            scope = parent['source_context']
            number = parent['reference']['object']
            for ref in refs:
                location = f'pdf:xref={primary}/transitive-source={number}: '
                work()
                reserve_graph()
                child = {'source_context': scope, 'primary_xref': primary, 'source_object': number,
                         'source_generation': parent['target_generation'], 'source_xref': parent['target_xref'],
                         'reference': ref, 'ownership_proven': False, 'target_body_resolved': False}
                if locator is not None:
                    child['source_member_locator'] = locator
                else:
                    child['source_offset'] = parent['target_offset']
                resolve(child, primary if scope == 'current' else None)
                confirm(child, parent['target_revision_xref'])
                yield child

        inventory_details['transitive_references'] = walk(reference_links, children, work, reserve_graph, budget.depth)
    return {**inventory_details, 'compressed_object_links': links, 'object_stream_declared_links_assessed': True,
            'compressed_member_reference_declarations': reference_links,
            'object_stream_bound_member_reference_declarations_assessed': True,
            'compressed_object_current_links': current_links,
            'object_stream_current_declared_links_assessed': current is not None,
            'object_stream_current_links_xref': current,
            'object_stream_link_work_items': used, 'object_stream_target_header_work_bytes': header_bytes,
            'object_stream_target_body_work_bytes': body_bytes}
