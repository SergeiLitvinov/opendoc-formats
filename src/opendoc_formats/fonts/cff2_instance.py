"""Validate CFF2 variation metadata and prepare an explicit face before PDF layout."""

from __future__ import annotations

import math
import struct
from collections.abc import Mapping
from io import BytesIO
from typing import Any

from opendoc_formats.support.cancellation import checkpoint


def _check(ok: object) -> None:
    if not ok:
        raise ValueError('Invalid or unsupported CFF2 variation data')


def check_avar(data: bytes, axes: int) -> None:
    _check(len(data) >= 8 and struct.unpack_from('>4H', data) in ((1, 0, 0, axes), (2, 0, 0, axes)))
    pos = 8
    for _ in range(axes):
        checkpoint()
        _check(pos+2 <= len(data))
        count = int.from_bytes(data[pos:pos+2], 'big')
        pos += 2
        end = pos+4*count
        _check(3 <= count <= 4096 and end <= len(data))
        points = list(struct.iter_unpack('>hh', data[pos:end]))
        _check(points[0] == (-16384, -16384) and points[-1] == (16384, 16384) and (0, 0) in points)
        _check(all(a < c and b <= d for (a, b), (c, d) in zip(points, points[1:], strict=False)))
        pos = end
    if data[1] == 1:
        _check(pos == len(data))
        return
    _check(pos+8 <= len(data))
    mapping, base = struct.unpack_from('>II', data, pos)
    if not base:
        _check(mapping == 0 and pos+8 == len(data))
        return
    _tables(data, axes, axes, pos+8, base, (mapping,), avar=True)


def check_hvar(data: bytes, axes: int, glyphs: int) -> None:
    """HVAR v1, advance width and sidebearing mappings."""
    _check(len(data) >= 28)
    version, base, mapping, left, right = struct.unpack_from('>5I', data)
    _check(version == 65536)
    _tables(data, axes, glyphs, 20, base, (mapping, left, right), avar=False)


def check_vvar(data: bytes, axes: int, glyphs: int) -> None:
    """VVAR v1, vertical advance, top/bottom bearings and vertical origin."""
    _check(len(data) >= 32)
    version, base, advance, top, bottom, origin = struct.unpack_from('>6I', data)
    _check(version == 65536)
    _tables(data, axes, glyphs, 24, base, (advance, top, bottom, origin), avar=False)


def _tables(data: bytes, axes: int, glyphs: int, start_at: int, base: int, maps: tuple[int, ...], *, avar: bool) -> None:
    _check(start_at <= base <= len(data)-8)
    sizes, end = _store(data, axes, base)
    if not maps[0]:
        _check(sizes[0] >= glyphs)
    spans = [(base, end)]
    for mapping in set(maps) - {0}:
        _check(start_at <= mapping < len(data))
        spans.append((mapping, _mapping(data, mapping, sizes, glyphs, avar)))
    for start, stop in sorted(spans):
        _check(start == start_at)
        start_at = stop
    _check(start_at == len(data))


def _store(data: bytes, axes: int, base: int) -> tuple[list[int], int]:
    fmt, offset, blocks = struct.unpack_from('>HIH', data, base)
    pos = base+offset
    _check(fmt == 1 and 0 < blocks <= 256 and offset == 8+4*blocks and pos+4 <= len(data))
    n, count = struct.unpack_from('>HH', data, pos)
    end = pos+4+6*n*count
    _check(n == axes and 0 < count <= 4096 and end <= len(data))
    for start, peak, stop in struct.iter_unpack('>hhh', data[pos+4:end]):
        checkpoint()
        _check(-16384 <= start <= peak <= stop <= 16384 and not (start < 0 < stop and peak))
    sizes = []
    for i in range(blocks):
        checkpoint()
        at = base+struct.unpack_from('>I', data, base+8+4*i)[0]
        _check(at == end and at+6 <= len(data))
        rows, flags, length = struct.unpack_from('>HHH', data, at)
        words = flags & 32767
        stride = (length+words)*(2 if flags & 32768 else 1)
        end = at+6+2*length+rows*stride
        _check(words <= length <= count and end <= len(data))
        indices = struct.unpack_from(f'>{length}H', data, at+6)
        _check(all(index < count for index in indices) and len(set(indices)) == length)
        sizes.append(rows)
    return sizes, end


def _mapping(data: bytes, mapping: int, sizes: list[int], glyphs: int, avar: bool) -> int:
    _check(mapping+4 <= len(data))
    kind, entry, entries = struct.unpack_from('>BBH', data, mapping)
    first = mapping+4
    if kind == 1:
        _check(first+2 <= len(data))
        entries = int.from_bytes(data[mapping+2:first+2], 'big')
        first += 2
    width, bits = 1+(entry >> 4), 1+(entry & 15)
    end = first+width*entries
    _check(kind in (0, 1) and width <= 4 and bits <= 8*width and 0 < entries <= glyphs and end <= len(data))
    for at in range(first, end, width):
        checkpoint()
        value = int.from_bytes(data[at:at+width], 'big')
        outer = value >> bits
        if avar and value == 0xffffffff and bits == 16:
            continue
        _check(outer < len(sizes) and (value & ((1 << bits)-1)) < sizes[outer])
    return int(end)


def _bearings(font: Any, pinned: Any, values: dict[str, float]) -> None:
    if 'HVAR' not in font:
        return
    from fontTools.misc.roundTools import otRound
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.varLib.varStore import VarStoreInstancer

    table = font['HVAR'].table
    if not table.LsbMap and not table.RsbMap:
        return
    location = font.normalizeLocation(values)
    store = VarStoreInstancer(table.VarStore, font['fvar'].axes, location)
    old, new = font.getGlyphSet(), pinned.getGlyphSet()

    def width(glyphs: Any, name: str) -> float:
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        return float(pen.bounds[2]-pen.bounds[0]) if pen.bounds else 0.

    metrics = pinned['hmtx'].metrics
    for name in font.getGlyphOrder():
        checkpoint()
        advance, left = font['hmtx'].metrics[name]
        updated = metrics[name][0]
        if table.LsbMap:
            shift = otRound(store[table.LsbMap.mapping[name]])
        else:
            shift = 0
        if table.RsbMap:
            right = otRound(store[table.RsbMap.mapping[name]])
            implied = updated-advance-right-otRound(width(new, name)-width(old, name))
            if table.LsbMap:
                _check(abs(implied-shift) <= 1)
            else:
                shift = implied
        _check(-32768 <= left+shift <= 32767)
        metrics[name] = updated, left+shift


def _vertical(font: Any, pinned: Any, values: dict[str, float]) -> None:
    if 'VVAR' not in font:
        return
    from fontTools.misc.roundTools import otRound
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.varLib.varStore import VarStoreInstancer

    table = font['VVAR'].table
    store = VarStoreInstancer(table.VarStore, font['fvar'].axes, font.normalizeLocation(values))
    old, new = font.getGlyphSet(), pinned.getGlyphSet()

    def extent(glyphs: Any, name: str) -> tuple[int, int]:
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        if not pen.bounds:
            return 0, 0
        return otRound(pen.bounds[3]), otRound(pen.bounds[3]-pen.bounds[1])

    def delta(mapping: Any, name: str) -> int:
        return int(otRound(store[mapping.mapping[name]]))

    for gid, name in enumerate(font.getGlyphOrder()):
        checkpoint()
        advance, top = font['vmtx'].metrics[name]
        height = advance + (delta(table.AdvHeightMap, name) if table.AdvHeightMap else otRound(store[gid]))
        _check(0 <= height <= 65535)
        old_max, old_size = extent(old, name)
        new_max, new_size = extent(new, name)
        shifts = []
        if table.TsbMap:
            shifts.append(delta(table.TsbMap, name))
        if table.BsbMap:
            shifts.append(height-advance-(new_size-old_size)-delta(table.BsbMap, name))
        if table.VOrgMap:
            shifts.append(delta(table.VOrgMap, name)-(new_max-old_max))
        shift = shifts[0] if shifts else 0
        _check(all(abs(s-shift) <= 1 for s in shifts) and -32768 <= top+shift <= 32767)
        pinned['vmtx'].metrics[name] = height, top+shift
        if 'VORG' in font:
            change = delta(table.VOrgMap, name) if table.VOrgMap else new_max-old_max+shift
            origin = font['VORG'][name]+change
            _check(-32768 <= origin <= 32767)
            pinned['VORG'][name] = origin


def instantiate_cff2(data: bytes, coordinates: Mapping[str, float]) -> bytes:
    """Pin design coordinates for PDF creation. Unspecified axes retain their defaults."""
    from opendoc_formats.fonts.fixed_cff import check_opentype

    _check(isinstance(data, bytes) and isinstance(coordinates, Mapping))
    check_opentype(data)
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import AxisLimits, instantiateVariableFont

    checkpoint()
    with TTFont(BytesIO(data), recalcTimestamp=False) as font:
        _check('fvar' in font and 'CFF2' in font)
        axes = font['fvar'].axes
        _check(len(coordinates) <= len(axes))
        values = {}
        for axis in axes:
            value = coordinates.get(axis.axisTag, axis.defaultValue)
            _check(type(value) in (float, int) and axis.minValue <= value <= axis.maxValue and math.isfinite(value))
            values[axis.axisTag] = value
        _check(set(coordinates) <= values.keys())
        if 'avar' in font and font['avar'].majorVersion == 2:
            from fontTools.varLib.models import normalizeLocation

            raw = normalizeLocation(values, font['fvar'].getAxes())
            remap = getattr(font['avar'], 'renormalizeLocation', None)
            if not callable(remap):
                raise ValueError('This fontTools version cannot apply avar 2.0')
            expected = remap(raw, font, dropZeroes=False)
            actual = AxisLimits(values).limitAxesAndPopulateDefaults(font).normalize(font).pinnedLocation()
            _check(expected == actual)
        # The generic instancer drops VVAR without updating VORG. Apply all
        # vertical deltas together, exactly once, from the original store.
        vertical = font.get('VVAR')
        if vertical is not None:
            del font['VVAR']
        pinned = instantiateVariableFont(font, values, inplace=False)
        if vertical is not None:
            font['VVAR'] = vertical
        checkpoint()
        _check(not any(tag in pinned for tag in ('fvar', 'HVAR', 'VVAR', 'avar'))
               and pinned.getGlyphOrder() == font.getGlyphOrder())
        _bearings(font, pinned, values)
        _vertical(font, pinned, values)
        output = BytesIO()
        pinned.save(output)
    result = output.getvalue()
    check_opentype(result)
    return result
