"""Bounded CFF inventories for unchanged PDF programs, without interpreting charstrings."""

from __future__ import annotations

from opendoc_formats.support.cancellation import checkpoint


def _need(ok: object) -> None:
    if not ok:
        raise ValueError('Unsupported fixed PDF CFF program')


def _index(data: bytes, pos: int, width: int) -> tuple[int, int, int]:
    _need(0 <= pos <= len(data)-width)
    count = int.from_bytes(data[pos:pos+width], 'big')
    pos += width
    _need(0 < count <= 65535 and pos < len(data))
    size = data[pos]
    pos += 1
    start = pos+(count+1)*size
    _need(1 <= size <= 4 and start <= len(data))
    previous = 1
    for i in range(count+1):
        checkpoint()
        offset = int.from_bytes(data[pos:pos+size], 'big')
        _need(previous <= offset <= len(data)-start+1 and (i or offset == 1))
        previous = offset
        pos += size
    return count, start, start+previous-1


def _fields(top: bytes, two: bool) -> dict[int, tuple[int, ...]]:
    # Reject synthetic bases and embedded PostScript (including FSType declarations).
    pos = 0
    result: dict[int, tuple[int, ...]] = {}
    operands: list[int | None] = []
    seen = set()
    while pos < len(top):
        checkpoint()
        op = top[pos]
        pos += 1
        if 32 <= op <= 246:
            operands.append(op-139)
        elif 247 <= op <= 254:
            _need(pos < len(top))
            operands.append(((op-247) * 256+top[pos]+108) if op <= 250 else -((op-251)*256+top[pos]+108))
            pos += 1
        elif op in (28, 29):
            size = 2 if op == 28 else 4
            _need(pos+size <= len(top))
            operands.append(int.from_bytes(top[pos:pos+size], 'big', signed=True))
            pos += size
        elif op == 30:
            while True:
                _need(pos < len(top))
                part = top[pos]
                pos += 1
                if part >> 4 == 15 or part & 15 == 15:
                    break
            operands.append(None)
        else:
            if op == 12:
                _need(pos < len(top))
                op = 1200+top[pos]
                pos += 1
            _need(op not in seen and operands)
            _need(op in (15, 17, 24, 25, 1207, 1236, 1237) if two else
                  (op in (*range(6), *range(13, 19), *range(1200, 1209), 1222, *range(1230, 1239))))
            seen.add(op)
            if op in (15, 17, 24, 1230, 1234):
                _need(len(operands) == (3 if op == 1230 else 1) and None not in operands)
                result[op] = tuple(x for x in operands if x is not None)
            operands.clear()
        _need(len(operands) <= 48)
    _need(not operands and 17 in result)
    return result


def _layout(data: bytes, two: bool) -> tuple[int, int, dict[int, tuple[int, ...]]]:
    if two:
        _need(len(data) >= 5 and data[:3] == b'\x02\x00\x05')
        start, end = 5, 5+int.from_bytes(data[3:5], 'big')
    else:
        _need(len(data) >= 4 and data[:2] == b'\x01\x00' and data[2] >= 4 and 1 <= data[3] <= 4)
        names, first, after = _index(data, data[2], 2)
        _need(names == 1 and first < after)
        count, start, end = _index(data, after, 2)
        _need(count == 1)
    _need(start < end <= len(data))
    fields = _fields(data[start:end], two)
    offset = fields[17][0]
    _need(offset >= end)
    return _index(data, offset, 4 if two else 2)[0], end, fields


def glyph_count(data: bytes, *, two: bool = False, axes: int = 0) -> int:
    count, end, fields = _layout(data, two)
    _need(bool(axes) == (24 in fields))
    if axes:
        _store(data, fields[24][0], axes, end, fields[17][0])
    return count


def check_opentype(data: bytes) -> None:
    from opendoc_formats.native.sfnt import _base_metrics, inspect_sfnt
    from opendoc_formats.support.cancellation import cancellation_requested

    inventory = inspect_sfnt(data, cancelled=cancellation_requested)
    tables = {t.tag: t for t in inventory.tables}
    two = 'CFF2' in tables
    axes = 0
    if two and 'fvar' in tables:
        from opendoc_formats.native.fvar import inspect_fvar_table

        fvar = tables['fvar']
        profile = inspect_fvar_table(data[fvar.offset:fvar.offset+fvar.length], cancelled=cancellation_requested)
        axes = len(profile.axes)
        _need(axes and all(a.minimum <= a.default <= a.maximum and a.minimum < a.maximum for a in profile.axes))
    allowed = {'CFF2', 'fvar', 'avar', 'HVAR', 'VVAR'} if axes else ({'CFF2'} if two else set())
    _need(inventory.sfnt_version == '4f54544f' and ('CFF ' in tables) != two and 'glyf' not in tables
          and set(inventory.variation_tables) <= allowed)
    _need(not _base_metrics(data, tables, cancellation_requested).fs_type & 0x0202)
    table = tables['CFF2' if two else 'CFF ']
    count = glyph_count(data[table.offset:table.offset+table.length], two=two, axes=axes)
    if axes:
        from opendoc_formats.fonts.cff2_instance import check_avar, check_hvar, check_vvar

        if 'avar' in tables:
            av = tables['avar']
            check_avar(data[av.offset:av.offset+av.length], axes)
        if 'HVAR' in tables:
            hv = tables['HVAR']
            check_hvar(data[hv.offset:hv.offset+hv.length], axes, count)
        if 'VVAR' in tables:
            _need('vmtx' in tables and 'vhea' in tables)
            vv = tables['VVAR']
            check_vvar(data[vv.offset:vv.offset+vv.length], axes, count)
    offset = tables['maxp'].offset
    _need(data[offset:offset+4] == bytes.fromhex('00005000')
          and count == int.from_bytes(data[offset+4:offset+6], 'big'))


def _store(data: bytes, pos: int, axes: int, lower: int, upper: int) -> None:
    # Preserve the default design coordinates. CFF2 carries the deltas in
    # charstrings, so the store must only contain region indices.
    import struct

    _need(lower <= pos and pos+10 <= upper <= len(data))
    size, version, offset, blocks = struct.unpack_from('>HHIH', data, pos)
    base = pos+2
    end = base+size
    _need(version == 1 and 0 < blocks <= 256 and 8+blocks*4 <= offset <= size-4 and end <= upper)
    region = base+offset
    n, count = struct.unpack_from('>HH', data, region)
    after = region+4+6*n*count
    _need(n == axes and 0 < count <= 4096 and after <= end)
    for start, peak, stop in struct.iter_unpack('>hhh', data[region+4:after]):
        checkpoint()
        _need(-16384 <= start <= peak <= stop <= 16384 and not (start < 0 < stop and peak))
    for i in range(blocks):
        checkpoint()
        at = base+struct.unpack_from('>I', data, base+8+4*i)[0]
        _need(at == after and at+6 <= end)
        rows, words, length = struct.unpack_from('>HHH', data, at)
        after = at+6+2*length
        _need(rows == words == 0 and 0 < length <= count and after <= end)
        indices = struct.unpack_from(f'>{length}H', data, at+6)
        _need(max(indices) < count and len(set(indices)) == length)
    _need(after == end)


def _components(name: bytes) -> str | None:
    import re

    if not 3 <= len(name) <= 127:
        return None
    scalars = []
    for part in name.split(b'_'):
        if re.fullmatch(rb'[A-Za-z]', part):
            scalars.append(part[0])
        elif re.fullmatch(rb'uni(?:[0-9A-F]{4})+', part):
            scalars.extend(int(part[i:i+4], 16) for i in range(3, len(part), 4))
        elif re.fullmatch(rb'u[0-9A-F]{4,6}', part):
            scalars.append(int(part[1:], 16))
        else:
            return None
    if not 2 <= len(scalars) <= 16 or any(c > 0x10ffff or 0xd800 <= c <= 0xdfff or c == 0xfffd for c in scalars):
        return None
    text = ''.join(map(chr, scalars))
    return text if text.isprintable() and len(text.encode('utf-16-be')) <= 32 else None


def charset(data: bytes, *, collection: list[tuple[str, int]] | None = None) -> tuple[dict[int, int], dict[int, str]]:
    """Return CID to physical GID or explicit component names for a single CFF1."""
    count, end, fields = _layout(data, False)
    keyed = 1230 in fields
    pos = fields.get(15, (0,))[0]
    _need(pos >= 0)
    if pos <= 2:
        _need(not keyed)
        return {}, {}
    limit = fields[17][0]
    _need(end <= pos < limit)
    names: dict[int, bytes] = {}
    if data[end:end+2] != b'\0\0':
        total, first, last = _index(data, end, 2)
        _need(last <= pos)
        size = data[end+2]
        prev = first
        for i in range(total):
            checkpoint()
            k = end+3+(i+1)*size
            following = first+int.from_bytes(data[k:k+size], 'big')-1
            names[i+391] = data[prev:following]
            prev = following
    if keyed:
        registry, ordering, supplement = fields[1230]
        order = names.get(ordering, b'').decode('ascii')
        _need(names.get(registry) == b'Adobe' and order in ('Identity', 'Japan1', 'Korea1', 'GB1', 'CNS1')
              and 0 <= supplement <= 65535 and (order != 'Identity' or supplement == 0))
        if collection is not None:
            collection.append((order, supplement))
    kind = data[pos]
    pos += 1
    _need(kind <= 2)
    ids: dict[int, int] = {}
    sequences: dict[int, str] = {}
    maximum = fields.get(1234, (8720,))[0] if keyed else 65536
    while len(ids) < count-1:
        checkpoint()
        _need(pos+2+kind <= limit)
        first = int.from_bytes(data[pos:pos+2], 'big')
        length = 1+int.from_bytes(data[pos+2:pos+2+kind], 'big')
        pos += 2+kind
        _need(0 < first and first+length <= min(maximum, 65536) and len(ids)+length < count)
        for sid in range(first, first+length):
            _need(sid not in ids)
            gid = len(ids)+1
            ids[sid] = gid
            if gid % 256 == 0:
                checkpoint()
            name = names.get(sid, b'')
            if not keyed and (sequence := _components(name)):
                sequences[gid] = sequence
    return (ids if keyed else {}), sequences
