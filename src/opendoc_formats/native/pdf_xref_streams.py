"""Bounded, opt-in decoding of physical PDF xref records, never object streams."""

from __future__ import annotations

from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_stream_decode import decode
from opendoc_formats.native.pdf_syntax import Parser, Reference, SyntaxBudget
from opendoc_formats.support.cancellation import checkpoint


def hybrid_length(data: bytes, reference: Reference, table: dict[str, Any], *,
                  seen: dict[int, dict[str, Any]], part_limit: int,
                  budget: SyntaxBudget) -> dict[str, int] | None:
    """Resolve a hybrid or primary stream length without consulting its own records."""
    location = f"pdf:xref={table['offset']}: "
    standalone = table['kind'] == 'stream'

    def charge() -> None:
        checkpoint()
        budget.tokens += 1
        if budget.tokens > budget.maximum:
            raise ResourceLimitError(location+'max_pdf_tokens exceeded by xref Length lookup')

    def read(entry: dict[str, Any], source: dict[str, Any], primary: dict[str, Any]) -> dict[str, int]:
        if (not entry['in_use'] or entry.get('entry_type', 1) != 1
                or entry['generation'] != reference.generation):
            raise UnsupportedDocumentError(location+'indirect xref Length requires a matching in-use entry')
        offset = entry['offset_or_next_free']
        if not 0 <= offset < len(data) or (offset and data[offset-1:offset].isdigit()):
            raise InvalidDocumentError(location+'indirect xref Length header mismatch')
        parser = Parser(data, offset, part_limit, budget)
        first = parser.take('integer')
        if (first.start != offset or first.value != reference.object or parser.take('integer').value != reference.generation
                or parser.take().value != b'obj'):
            raise InvalidDocumentError(location+'indirect xref Length header mismatch')
        length = parser.take('integer').value
        if length < 0 or parser.take().value != b'endobj':
            raise InvalidDocumentError(location+'indirect xref Length must contain one nonnegative integer')
        if offset < table['end'] and parser.pos > table['offset']:
            raise InvalidDocumentError(location+'indirect xref Length overlaps its declaring table')
        result = {'object': reference.object, 'generation': reference.generation, 'offset': offset,
                  'end': parser.pos, 'value': length,
                  ('primary_xref' if standalone else 'table'): table['offset']}
        if source is not table:
            # A linearized first section can precede its own objects. The
            # full inventory must still prove that pair and the scalar.
            boundary = primary['offset']
            if primary['prev'] is not None and primary['prev'] > boundary:
                boundary = primary['prev']
            if (parser.pos > min(boundary, table['offset'] if standalone else table['xref_stream'])
                    or (offset < source['end'] and parser.pos > source['offset'])):
                raise InvalidDocumentError(location+'invalid inherited xref Length range')
            result['selected_xref'] = source['offset']
        return result

    section = table
    if standalone:
        if table['prev'] not in seen:
            return None
        section = seen[table['prev']]
    visited = set()
    while True:
        charge()
        address = section['offset']
        if address in visited:
            raise InvalidDocumentError(location+'cyclic xref Length dependency')
        visited.add(address)
        # A previous hybrid revision contributes both sections in lookup order.
        group = [section]
        if section is not table and section['xref_stream'] is not None:
            supplement = seen.get(section['xref_stream'])
            if supplement is None:
                return None
            if section['kind'] != 'table' or supplement['xref_stream'] is not None:
                raise UnsupportedDocumentError(location+'nested hybrid xref Length dependency')
            group.append(supplement)
        match = None
        for source in group:
            for entry in source['entries']:
                charge()
                if entry['object'] == reference.object:
                    if not standalone:
                        return read(entry, source, section)
                    if match is not None:
                        raise UnsupportedDocumentError(location+'ambiguous inherited xref Length')
                    match = (entry, source)
        if match is not None:
            return read(*match, section)
        if section['prev'] is None:
            raise UnsupportedDocumentError(location+'indirect xref Length requires an in-use entry')
        if section['prev'] not in seen:
            return None
        section = seen[section['prev']]


def decode_xref(data: bytes, start: int, dictionary: dict[str, Any], *, part_limit: int,
                byte_limit: int, item_limit: int, budget: SyntaxBudget,
                isolate_self: int | None = None,
                length_source: dict[str, int] | None = None) -> tuple[list[dict[str, Any]], int, dict[str, Any]]:
    """Return records, physical endobj end and stream evidence."""
    location = f'pdf:byte={start}: '

    def invalid(message: str) -> InvalidDocumentError:
        return InvalidDocumentError(location+message)

    size, widths, index, length = (dictionary.get(key) for key in ('Size', 'W', 'Index', 'Length'))
    if length_source is not None:
        length = length_source['value']
    if type(size) is not int or size <= 0:
        raise invalid('xref Size must be a positive direct integer')
    if (not isinstance(widths, list) or len(widths) != 3
            or any(type(value) is not int or value < 0 for value in widths)):
        raise invalid('xref W must contain three nonnegative direct integers')
    if max(widths) > 8 or sum(widths) == 0:
        raise UnsupportedDocumentError(location+'xref field widths outside the 1..24-byte record profile')
    if index is None:
        index = [0, size]
    if (not isinstance(index, list) or not index or len(index) % 2
            or any(type(value) is not int or value < 0 for value in index)):
        raise invalid('xref Index must contain direct nonnegative start/count pairs')
    ranges: list[tuple[int, int]] = []
    amount = 0
    for position in range(0, len(index), 2):
        checkpoint()
        first, count = index[position:position+2]
        if not count or (first+count > size and isolate_self is None):
            raise invalid('xref Index range outside Size or empty')
        # Index completely determines which numbers are declared, including
        # free and unknown records. Reject circular dependencies before decode.
        if (length_source is not None and 'selected_xref' in length_source
                and first <= length_source['object'] < first+count):
            role = 'primary stream' if 'primary_xref' in length_source else 'supplement'
            raise invalid(f'{role} shadows inherited xref Length')
        ranges.append((first, first+count))
        amount += count
        if amount > item_limit:
            raise ResourceLimitError(location+'max_items exceeded by xref stream records')
    ordered = sorted(ranges)
    if any(left[1] > right[0] for left, right in zip(ordered, ordered[1:])):
        raise invalid('overlapping xref Index ranges')
    expected = amount*sum(widths)
    if expected > part_limit or expected > byte_limit:
        raise ResourceLimitError(location+'decoded xref exceeds max_part_bytes/max_total_bytes')
    if type(length) is not int or length < 0:
        raise UnsupportedDocumentError(location+'xref decoding requires a direct nonnegative Length')
    if length > part_limit or length+expected > byte_limit:
        raise ResourceLimitError(location+'encoded/decoded xref exceeds byte budget')
    end = start+length
    if end > len(data):
        raise invalid('xref stream Length outside source')
    if dictionary.get('F') is not None:
        raise UnsupportedDocumentError(location+'external xref streams are not opened')
    parser = Parser(data, end, part_limit, budget)
    if parser.take().value != b'endstream' or parser.take().value != b'endobj':
        raise invalid('xref Length does not end before endstream/endobj')
    decoded, decode_info = decode(memoryview(data)[start:end], dictionary.get('Filter'), dictionary.get('DecodeParms'),
                                  source_start=start, part_limit=part_limit, byte_limit=byte_limit-(parser.pos-start),
                                  expected=expected, location=location, budget=budget)
    entries: list[dict[str, Any]] = []
    cursor = 0
    for first, stop in ranges:
        for number in range(first, stop):
            checkpoint()
            record_start = cursor
            fields = []
            for width in widths:
                fields.append(int.from_bytes(decoded[cursor:cursor+width], 'big'))
                cursor += width
            kind, target, generation = fields
            if widths[0] == 0:
                kind = 1
            entry: dict[str, Any] = {'object': number, 'entry_type': kind,
                                     'decoded_start': record_start, 'decoded_end': cursor}
            if kind in (0, 1):
                if generation > 65535:
                    raise invalid('xref generation exceeds 65535')
                entry.update(generation=generation, offset_or_next_free=target, in_use=kind == 1)
            elif kind == 2:
                if target == 0 or target >= size:
                    raise invalid('compressed object stream number outside Size')
                entry.update(generation=0, in_use=True, object_stream=target, object_stream_index=generation)
            else:
                # Future types are retained, never reinterpreted as byte offsets.
                entry.update(in_use=None, raw_fields=fields)
            entries.append(entry)
    isolated = {}
    if isolate_self is not None:
        if (size != 1 or index != [isolate_self, 1] or isolate_self < size or len(entries) != 1
                or entries[0]['entry_type'] != 1 or entries[0]['offset_or_next_free'] != 0
                or entries[0]['generation'] != 0):
            raise invalid('unsupported out-of-range xref record')
        isolated = {'excluded_record': entries.pop(), 'exclusion_reason': 'index-outside-size-and-zero-offset'}
    return entries, parser.pos, {**isolated, 'encoded_start': start, 'encoded_end': end, 'decoded_bytes': expected,
                                'record_widths': widths, 'index': index, **decode_info}
