"""ISO 32000-1 F.4 hint columns and independent physical layout checks."""

from __future__ import annotations

import struct
from collections.abc import Callable
from typing import Any

from opendoc_formats.errors import InvalidDocumentError
from opendoc_formats.native.pdf_syntax import Name, Reference
from opendoc_formats.support.cancellation import checkpoint


class _Columns:
    def __init__(self, data: bytearray, start: int, end: int) -> None:
        self.data, self.pos, self.end = data, start, end

    def read(self, count: int, width: int, base: int = 0) -> list[int]:
        if not 0 <= width <= 32:
            raise InvalidDocumentError('hint width outside 0..32')
        stop = self.pos + (count*width+7)//8
        if stop > self.end:
            raise InvalidDocumentError(f'truncated hint column at decoded byte {self.pos}')
        result = []
        # Each column starts on a byte boundary. Never borrow bits from the next table.
        bits = word = 0
        for _ in range(count):
            checkpoint()
            while bits < width:
                word = (word << 8) | self.data[self.pos]
                self.pos += 1
                bits += 8
            bits -= width
            result.append(base + (word >> bits))
            word &= (1 << bits)-1
        return result

    def signature(self) -> str:
        if self.pos+16 > self.end:
            raise InvalidDocumentError('truncated shared group signature')
        self.pos += 16
        return self.data[self.pos-16:self.pos].hex()


def _optional(data: bytearray, table: dict[str, Any], pages: int, id_bits: int,
              reserve: Callable[[int], None]) -> dict[str, Any]:
    """Decode ISO 32000-1 F.7–F.12 within the individual table boundary."""
    key = table['key']
    columns = _Columns(data, table['start'], table['end'])

    def header(fmt: str) -> tuple[Any, ...]:
        size = struct.calcsize(fmt)
        if columns.pos+size > columns.end:
            raise InvalidDocumentError('truncated optional hint header')
        columns.pos += size
        return struct.unpack_from(fmt, data, columns.pos-size)

    rows: list[dict[str, Any]] = []
    if key == 'T':
        kind = 'thumbnails'
        (number, offset, n, gap_bits, minimum, size_bits, least, count_bits,
         shared_number, shared_offset, shared_count, shared_size) = header('>IIIHIHIHIIII')
        if n > pages:
            raise InvalidDocumentError('thumbnail count exceeds page count')
        reserve(n+1)
        gaps = columns.read(n, gap_bits)
        counts = columns.read(n, count_bits, least)
        sizes = columns.read(n, size_bits, minimum)
        page = -1
        for gap, count, size in zip(gaps, counts, sizes, strict=True):
            checkpoint()
            page += gap+1
            if page >= pages:
                raise InvalidDocumentError('thumbnail page outside document')
            rows.append({'page_index': page, 'first_object': number, 'offset': offset,
                         'object_count': count, 'length': size})
            number += count
            offset += size
        if shared_count or shared_size:
            rows.append({'thumbnail_shared': True, 'first_object': shared_number, 'offset': shared_offset,
                         'object_count': shared_count, 'length': shared_size})
    elif key == 'B':
        kind = 'embedded-files'
        number, offset, n, obj_bits, count_bits, size_bits, ref_bits = header('>IIIHHHH')
        reserve(n)
        files = columns.read(n, obj_bits)
        counts = columns.read(n, count_bits)
        sizes = columns.read(n, size_bits)
        refs = columns.read(n, ref_bits)
        reserve(sum(refs))
        ids = columns.read(sum(refs), id_bits)
        cursor = 0
        for obj, count, size, amount in zip(files, counts, sizes, refs, strict=True):
            checkpoint()
            if not obj or (amount and (count or size)) or (not amount and (not count or not size)):
                raise InvalidDocumentError('invalid embedded file group shape')
            rows.append({'file_object': obj, 'first_object': number if count else None,
                         'offset': offset if count else None, 'object_count': count,
                         'length': size, 'shared': ids[cursor:cursor+amount]})
            cursor += amount
            number += count
            offset += size
    else:
        kind = 'extended' if key in ('V', 'C', 'R') else 'generic'
        number, offset, count, size = header('>IIII')
        reserve(1)
        links = []
        if kind == 'extended':
            amount, width = header('>IH')
            reserve(amount)
            links = columns.read(amount, width)
        rows.append({'first_object': number, 'offset': offset, 'object_count': count, 'length': size, 'shared': links})
    return {'kind': kind, 'rows': rows, 'tail_bytes': columns.end-columns.pos}


def decode_records(data: bytearray, tables: list[dict[str, Any]], n: int, p: dict[str, int],
                   s: dict[str, int], reserve: Callable[[int], None]) -> dict[str, Any]:
    groups = s['total_entries']
    reserve(n+groups)
    page = _Columns(data, 36, tables[0]['end'])
    table = next(t for t in tables if t['key'] == 'S')
    shared = _Columns(data, table['start']+24, table['end'])
    counts = page.read(n, p['object_count_bits'], p['min_objects'])
    lengths = page.read(n, p['page_length_bits'], p['min_page_bytes'])
    refs = page.read(n, p['shared_count_bits'])
    total = sum(refs)
    reserve(total)
    width = p['shared_id_bits']
    ids = page.read(total, width) if width else []
    nums = page.read(total, p['numerator_bits']) if p['numerator_bits'] else []
    offsets = page.read(n, p['content_offset_bits'], p['min_content_offset'])
    sizes = page.read(n, p['content_length_bits'], p['min_content_bytes'])
    spans = shared.read(groups, s['group_length_bits'], s['min_group_bytes'])
    flags = shared.read(groups, 1)
    signatures = []
    for flag in flags:
        checkpoint()
        signatures.append(shared.signature() if flag else None)
    amounts = shared.read(groups, s['group_count_bits'], 1)
    pages = []
    cursor = 0
    for i in range(n):
        checkpoint()
        links = []
        # A zero-bit identifier has one possible value. Never expand an
        # impossible count into synthetic uses of group zero.
        excess = refs[i] > 1 << width
        if not excess:
            for j in range(cursor, cursor+refs[i]):
                checkpoint()
                links.append({'group': ids[j] if ids else 0, 'numerator': nums[j] if nums else 0})
        else:
            reserve(1)
        cursor += refs[i]
        pages.append({'object_count': counts[i], 'length': lengths[i], 'shared': links,
                      'content_offset': offsets[i], 'content_length': sizes[i]})
        if excess:
            pages[-1]['shared_id_excess'] = {'declared': refs[i], 'bits': width, 'capacity': 1 << width}
    rows = []
    for i in range(groups):
        checkpoint()
        rows.append({'object_count': amounts[i], 'length': spans[i], 'signature': signatures[i]})
    optional: dict[str, Any] = {}
    for entry in tables:
        checkpoint()
        if entry['key'] in ('page', 'S'):
            continue
        try:
            optional[entry['key']] = _optional(data, entry, n, p['shared_id_bits'], reserve)
        except InvalidDocumentError as error:
            optional[entry['key']] = {'status': 'invalid', 'error': str(error)}
    return {'pages': pages, 'groups': rows, 'optional': optional, 'page_tail_bytes': page.end-page.pos,
            'shared_tail_bytes': shared.end-shared.pos}


def _tree(root: Any, values: dict[int, Any], order: list[int]) -> str:
    """Compare the base trailer's tree in document order without recursive descent."""
    if not isinstance(root, Reference) or root.generation:
        return 'unconfirmed'
    catalog = values.get(root.object)
    if not isinstance(catalog, dict) or catalog.get('Type') != Name('Catalog'):
        return 'unconfirmed'
    stack: list[tuple[Any, Reference | None, int | None]] = [(catalog.get('Pages'), None, None)]
    seen: set[int] = set()
    index = 0
    queued = 1
    while stack:
        checkpoint()
        ref, parent, expected = stack.pop()
        if expected is not None:
            if index != expected:
                return 'mismatch'
            continue
        if not isinstance(ref, Reference) or ref.generation or ref.object not in values:
            return 'unconfirmed'
        node = values[ref.object]
        if ref.object in seen or not isinstance(node, dict) or (parent and node.get('Parent') != parent):
            return 'mismatch'
        seen.add(ref.object)
        if node.get('Type') == Name('Page') and parent:
            if index >= len(order) or order[index] != ref.object:
                return 'mismatch'
            index += 1
            continue
        kids, count = node.get('Kids'), node.get('Count')
        if isinstance(kids, Reference):
            if kids.generation or kids.object not in values:
                return 'unconfirmed'
            kids = values[kids.object]
        if isinstance(count, Reference):
            if count.generation or count.object not in values:
                return 'unconfirmed'
            count = values[count.object]
        if node.get('Type') != Name('Pages') or not isinstance(kids, list) or type(count) is not int:
            return 'mismatch'
        queued += len(kids)
        if count < 0 or index+count > len(order):
            return 'mismatch'
        if queued > len(values)+1:
            return 'unconfirmed'
        stack.append((ref, None, index+count))
        for child in reversed(kids):
            checkpoint()
            stack.append((child, ref, None))
    return 'matched' if index == len(order) else 'mismatch'


def _structure_offset(report: dict[str, Any], split: int, selected: dict[int, int],
                      positions: list[int], slots: dict[int, int],
                      objects: dict[int, tuple[int, int, int, int]], reserve: Callable[[int], None]) -> None:
    """Corroborate a nonstandard C address without replacing the declared range."""
    tables = report['optional']
    if not {'V', 'C', 'I'} <= tables.keys() or tables['C']['status'] != 'mismatch':
        return
    cursor = report['pages'][-1]['end']
    for i in range(split, len(report['groups'])):
        checkpoint()
        cursor += report['groups'][i]['length']
    shifts = set()
    for key in ('O', 'V', 'C', 'I'):
        if key not in tables:
            continue
        table = tables[key]
        if table['status'] == 'invalid' or table['tail_bytes'] or len(table['rows']) != 1:
            return
        row = table['rows'][0]
        number = row['first_object']
        address = selected.get(number)
        if address is None:
            return
        shifts.add(address-row['offset'])
        if key == 'I':
            break
        count = row['object_count']
        slot = slots.get(cursor)
        if (address != cursor or slot is None or count <= 0 or slot+count >= len(positions)
                or positions[slot+count] != cursor+row['length']):
            return
        reserve(count)
        for j in range(count):
            checkpoint()
            at = positions[slot+j]
            if selected.get(number+j) != at or objects[at][:2] != (number+j, 0):
                return
        cursor += row['length']
    row = tables['C']['rows'][0]
    if len(shifts) == 1 and cursor != row['end']:
        shift = shifts.pop()
        tables['C']['offset_evidence'] = {'mode': 'absolute' if shift == 0 else 'shifted',
                                          'delta': shift, 'start': cursor-row['length'], 'end': cursor}


def verify_records(report: dict[str, Any], pair: dict[str, Any], p: dict[str, int], s: dict[str, int],
                   objects: dict[int, tuple[int, int, int, int]], values: dict[int, Any],
                   streams: set[int], containers: dict[int, dict[str, Any]], reserve: Callable[[int], None]) -> None:
    pages, groups = report['pages'], report['groups']
    start, size = pair['hints'][:2]
    selected = pair['selected']
    positions = list(objects) + [pair['main']]
    slots = {offset: i for i, offset in enumerate(positions)}
    errors = []
    if pages[0]['shared'] or 'shared_id_excess' in pages[0]:
        errors.append('first-page-shared-references')
    first = pair['page_index']
    if type(first) is not int or not 0 <= first < len(pages):
        errors.append('page-index')
        first = 0
    if report['page_tail_bytes'] or report['shared_tail_bytes']:
        errors.append('trailing-data')

    def contents(page: dict[str, Any], value: Any) -> str:
        a = page['start']+page['content_offset']
        b = a+page['content_length']
        if b > page['end']:
            page['content_range_issue'] = 'past-page'
            return 'mismatch'
        if (isinstance(value, Reference) and not value.generation and value.object in values
                and selected.get(value.object) not in streams):
            page['content_array_object'] = value.object
            value = values[value.object]
            if not isinstance(value, list):
                return 'mismatch'
        if value is None or value == []:
            return 'absent' if a == b else 'mismatch'
        array = isinstance(value, list)
        refs = value if array else [value]
        if array:
            reserve(len(refs))
        parts = []
        previous = None
        adjacent = True
        for ref in refs:
            checkpoint()
            if not isinstance(ref, Reference):
                return 'mismatch'
            at = selected.get(ref.object)
            if ref.generation or at is None or at not in objects:
                return 'unconfirmed'
            if at not in streams or at in containers or objects[at][:2] != (ref.object, 0):
                return 'mismatch'
            end = objects[at][2]
            parts.append({'object': ref.object, 'start': at, 'end': end})
            if previous is not None and previous != at:
                adjacent = False
            previous = positions[slots[at]+1]
        if array:
            page['content_streams'] = parts
        lo = min(part['start'] for part in parts)
        hi = max(part['end'] for part in parts)
        page.update(stream_start=lo, stream_end=hi)
        if not a <= lo < hi <= b:
            page['content_range_issue'] = 'outside'
            return 'mismatch'
        if a == page['start'] and b == page['end']:
            return 'whole-page'
        if a == lo and previous is not None and b <= previous and adjacent:
            return 'exact'
        if array and not adjacent:
            return 'covered'
        page['content_range_issue'] = 'excess'
        return 'mismatch'

    def span(row: dict[str, Any], pos: int, number: int) -> int:
        stop: int = pos+row['length']
        begin = pos + (size if pos >= start else 0)
        end = stop + (size if stop > start else 0)
        row.update(start=begin, end=end, first_object=number)
        slot = slots.get(begin)
        count = row['object_count']
        if (slot is None or count <= 0 or end <= begin or slot+count >= len(positions)
                or positions[slot+count] != end or (begin < start < end)):
            row['errors'].append('object-boundaries')
        else:
            for j in range(count):
                checkpoint()
                at = positions[slot+j]
                if at in containers:
                    info = containers[at]
                    reserve(1+len(info['members']))
                    row.setdefault('object_streams', []).append(info)
                    if info['status'] == 'mismatch':
                        row['errors'].append('compressed-member')
                if objects[at][:2] != (number+j, 0) or selected.get(number+j) != at:
                    row['errors'].append('object-number-or-xref')
                    break
        return stop

    cursor = p['first_object_offset']
    number = pair['page']
    order = [0]*len(pages)
    partial = False
    for i, page in enumerate(pages):
        checkpoint()
        index = first if not i else i-1 if i <= first else i
        order[index] = number
        page.update(page_index=index, errors=[])
        cursor = span(page, cursor, number)
        issues = page['errors']
        if not i and (page['start'] != pair['page_offset'] or page['end'] != pair['page_end']):
            issues.append('first-page')
        if 'shared_id_excess' in page:
            issues.append('shared-id-capacity')
        for link in page['shared']:
            checkpoint()
            if link['group'] >= len(groups) or not p['denominator']:
                issues.append('shared-reference')
                break
        obj = values.get(number)
        if not isinstance(obj, dict) or obj.get('Type') != Name('Page'):
            issues.append('page-object')
            obj = {}
        status = contents(page, obj.get('Contents'))
        page['content_status'] = status
        # A bad /Contents hint need not obscure the xref-confirmed page streams.
        if not issues and 'stream_end' in page and page['start'] <= page['stream_start'] < page['stream_end'] <= page['end']:
            tail = page['stream_end']
            page['trailing_objects'] = []
            for n in range(number, number+page['object_count']):
                checkpoint()
                if selected[n] >= tail:
                    page['trailing_objects'].append(n)
        if status == 'mismatch':
            issues.append('content-range')
        partial |= status in ('unconfirmed', 'whole-page', 'covered')
        number = 1 if not i else number+page['object_count']
    pages_end = pages[-1]['end']
    cursor, number = p['first_object_offset'], pair['page']
    split = s['first_page_entries']
    # Some writers put streams before /O within the first shared-object run.
    # Verify the entire physical sequence before using its numbering for S.
    begin = cursor + (size if cursor >= start else 0)
    slot = slots.get(begin)
    page_slot = slots.get(pair['page_offset'])
    count = pages[0]['object_count']
    if (slot is not None and page_slot is not None and slot < page_slot < slot+count
            and slot+count < len(positions) and positions[slot+count] == pair['page_end']
            and pages[0]['end'] == pair['page_end'] and 0 < split <= len(groups)
            and not (begin < start < pair['page_end'])):
        candidate = number-(page_slot-slot)
        consumed = distance = 0
        for i in range(split):
            checkpoint()
            consumed += groups[i]['object_count']
            distance += groups[i]['length']
            if consumed > count or positions[slot+consumed] != begin+distance:
                consumed = 0
                break
        if candidate > 0 and consumed == count:
            for j in range(count):
                checkpoint()
                at = positions[slot+j]
                if (objects[at][:2] != (candidate+j, 0) or selected.get(candidate+j) != at
                        or (slot+j < page_slot and at not in streams)):
                    break
            else:
                number = candidate
                report['first_group_object'] = number
    first_group = number
    if not split:
        errors.append('missing-first-page-groups')
    for i, group in enumerate(groups):
        checkpoint()
        if i == split:
            cursor, number = s['first_offset'], s['first_object']
        group.update(errors=[], first_page=i < split)
        cursor = span(group, cursor, number)
        number += group['object_count']
        if i+1 == split and (group['end'] != pair['page_end'] or number != first_group+pages[0]['object_count']):
            group['errors'].append('first-page-coverage')
        if i == split and group['start'] != pages_end:
            group['errors'].append('shared-section-start')
    for rows in (pages, groups):
        for row in rows:
            checkpoint()
            partial |= any(c['status'] != 'matched' for c in row.get('object_streams', []))
    for key, table in report['optional'].items():
        if table.get('status') == 'invalid':
            errors.append('optional-'+key)
            continue
        invalid = bool(table['tail_bytes'])
        incomplete = False
        for row in table['rows']:
            checkpoint()
            row['errors'] = []
            if not row.get('file_object') or row['object_count']:
                span(row, row['offset'], row['first_object'])
            incomplete |= any(c['status'] != 'matched' for c in row.get('object_streams', []))
            for index in row.get('shared', []):
                checkpoint()
                if index >= len(groups) or groups[index]['errors']:
                    row['errors'].append('shared-reference')
                    break
            if 'page_index' in row:
                leaf = values.get(order[row['page_index']])
                if not isinstance(leaf, dict):
                    incomplete = True
                elif leaf.get('Thumb') != Reference(row['first_object'], 0):
                    row['errors'].append('thumbnail-reference')
                image = values.get(row['first_object'])
                if (row['start'] not in streams or not isinstance(image, dict)
                        or image.get('Subtype') != Name('Image')):
                    row['errors'].append('thumbnail-image')
            if 'file_object' in row:
                obj = row['file_object']
                address = selected.get(obj)
                attrs = values.get(obj)
                if isinstance(attrs, dict) and attrs.get('Type') is None:
                    incomplete = True
                if (address not in streams or objects[address][:2] != (obj, 0) or not isinstance(attrs, dict)
                        or attrs.get('Type') not in (None, Name('EmbeddedFile')) or attrs.get('Subtype') == Name('Form')):
                    row['errors'].append('embedded-stream')
                elif row['object_count']:
                    if not row['start'] <= address < row['end']:
                        row['errors'].append('embedded-range')
                elif not any(index < len(groups) and groups[index]['start'] <= address < groups[index]['end']
                             for index in row['shared']):
                    row['errors'].append('embedded-shared-range')
            invalid |= bool(row['errors'])
        partial |= incomplete
        table['status'] = 'mismatch' if invalid else 'partial' if incomplete else 'matched'
        if invalid:
            errors.append('optional-'+key)
    _structure_offset(report, split, selected, positions, slots, objects, reserve)
    tree = _tree(pair['root'], values, order)
    if tree == 'mismatch':
        errors.append('page-tree')
    mismatch = bool(errors) or any(row['errors'] for row in pages) or any(row['errors'] for row in groups)
    status = 'mismatch' if mismatch else 'partial' if partial or tree != 'matched' else 'matched'
    report.update(status=status, errors=errors, page_tree=tree)
