"""Finite horizontal PDF CMaps. Never run or forward a source PostScript program."""

from __future__ import annotations

from typing import Any

from opendoc_formats.errors import ResourceLimitError
from opendoc_formats.native.pdf_syntax import Name, Parser, SyntaxBudget, string_bytes
from opendoc_formats.pdf_graphics import finite_number
from opendoc_formats.support.cancellation import checkpoint


def _check(valid: object) -> None:
    if not valid:
        raise ValueError('Unverified fixed PDF character mapping')


def _charge(count: int, budget: SyntaxBudget) -> None:
    budget.tokens += count
    if budget.tokens > budget.maximum:
        raise ResourceLimitError('PDF expanded font mapping exceeds shared syntax budget')


def validate_gids(mapping: bytes, program: bytes, budget: SyntaxBudget,
                  widths: dict[int, float]) -> None:
    from opendoc_formats.native.sfnt import inspect_sfnt

    _check(2 <= len(mapping) <= 131072 and len(mapping) % 2 == 0)
    tables = {t.tag: t for t in inspect_sfnt(program).tables}
    maximum = tables['maxp']
    _check(maximum.length >= 6)
    count = int.from_bytes(program[maximum.offset+4:maximum.offset+6], 'big')
    rounded = truncated = True
    head, hhea, hmtx = tables['head'], tables['hhea'], tables['hmtx']
    _check(head.length >= 54 and hhea.length >= 36)
    units = int.from_bytes(program[head.offset+18:head.offset+20], 'big')
    metrics = int.from_bytes(program[hhea.offset+34:hhea.offset+36], 'big')
    _check(16 <= units <= 16384 and 1 <= metrics <= count and hmtx.length >= 2*(metrics+count))
    offset = hmtx.offset
    _charge(len(mapping)//2, budget)
    for pos in range(0, len(mapping), 2):
        if pos % 512 == 0:
            checkpoint()
        gid = int.from_bytes(mapping[pos:pos+2], 'big')
        _check(gid < count)
        if gid:
            # Beyond numberOfHMetrics, only bearings vary. Require one
            # consistent conversion to thousandths across the entire font.
            at = offset+4*min(gid, metrics-1)
            scaled = 1000*int.from_bytes(program[at:at+2], 'big')
            value = widths.get(pos//2, 1000.)
            rounded = rounded and (value*units == scaled or (float(value).is_integer() and abs(value*units-scaled)*2 <= units))
            truncated = truncated and value == scaled//units
            _check(rounded or truncated)


def width_table(values: list[Any], budget: SyntaxBudget) -> dict[int, float]:
    result: dict[int, float] = {}
    i = 0
    while i < len(values):
        checkpoint()
        start, item = values[i:i+2]
        i += 2
        _check(type(start) is int and (type(item) is int or isinstance(item, list)))
        if isinstance(item, list):
            count = len(item)
        else:
            count = item-start+1
        if not 0 <= start < start+count <= 65536 or len(result)+count > 65536:
            raise ValueError('Invalid PDF width range')
        _charge(count, budget)
        if not isinstance(item, list):
            _check(i < len(values))
            item = [values[i]]*count
            i += 1
        for cid, value in enumerate(item, start):
            if cid % 256 == 0:
                checkpoint()
            if cid in result:
                raise ValueError('Overlapping PDF width ranges')
            result[cid] = finite_number(value)
    return result


def parse(data: bytes, budget: SyntaxBudget, *, cid: bool = False,
          name: Name | None = None, simple: bool = False) -> dict[int, int | str]:
    p = Parser(data, 0, len(data), budget, stop=len(data), content_strings=True)

    def word(expected: bytes) -> None:
        _check(p.take('keyword').value == expected)

    def hex_value(*, source: bool = False) -> bytes:
        token = p.take('string')
        raw = data[token.start:token.end]
        _check(raw.startswith(b'<') and ((source and simple and len(raw) == 4)
               or (6 <= len(raw) <= 66 and len(raw) % 4 == 2))
               and not any(c in b' \t\n\r\f\0' for c in raw))
        return string_bytes(raw)

    def code() -> int:
        raw = hex_value(source=True)
        _check(len(raw) == (1 if simple else 2))
        return int.from_bytes(raw, 'big')

    _check(p.take('name').value == Name('CIDInit') and p.take('name').value == Name('ProcSet'))
    word(b'findresource')
    word(b'begin')
    _check(1 <= p.take('integer').value <= 64)
    word(b'dict')
    word(b'begin')
    word(b'begincmap')
    fields: dict[str, Any] = {}
    while p.peek().kind == 'name':
        key = p.take().value.value
        _check(key in ('CIDSystemInfo', 'CMapName', 'CMapType', 'WMode') and key not in fields)
        fields[key] = p.value()
        word(b'def')
    _check(name is None or fields['CMapName'] == name)
    info = fields['CIDSystemInfo']
    _check(isinstance(fields['CMapName'], Name) and type(fields['CMapType']) is int
           and fields['CMapType'] == (1 if cid else 2)
           and fields.get('WMode', 0) == 0 and info['Registry'] == b'Adobe'
           and info['Ordering'] in ((b'Identity',) if cid else (b'UCS', b'Identity'))
           and info['Supplement'] == 0 and len(info) == 3)
    _check(p.take('integer').value == 1)
    word(b'begincodespacerange')
    if simple:
        # Some producers declare the entire 16-bit space for a one-byte font.
        # Accept only that exact envelope or a one-byte range. Each mapping
        # must still have exactly one source byte.
        left, right = hex_value(source=True), hex_value(source=True)
        _check(not cid and (len(left) == len(right) == 1 or (left, right) == (b'\0\0', b'\xff\xff')))
        low, high = left[0], right[0]
    else:
        low, high = code(), code()
    word(b'endcodespacerange')
    result: dict[int, int | str] = {}
    while p.peek().kind == 'integer':
        count = p.take().value
        op = p.take('keyword').value
        prefix = b'begincid' if cid else b'beginbf'
        _check(1 <= count <= 100 and op in (prefix+b'char', prefix+b'range'))
        for _ in range(count):
            first = code()
            last = code() if op.endswith(b'range') else first
            _check(low <= first <= last <= high and len(result)+last-first < 16384)
            budget.tokens += last-first+1
            if budget.tokens > budget.maximum:
                raise ResourceLimitError('PDF expanded CMap exceeds shared syntax budget')
            array = not cid and op.endswith(b'range') and p.peek().kind == '['
            raw = b''
            if array:
                p.take()
            elif cid:
                start = p.take('integer').value
            else:
                raw = hex_value()
                _check(first == last or len(raw) == 2)
            for key in range(first, last+1):
                checkpoint()
                _check(key not in result)
                if cid:
                    target = start+key-first
                    _check(0 < target <= 65535)
                    result[key] = target
                else:
                    _check(array or first == last or int.from_bytes(raw, 'big')+last-first <= 65535)
                    value = hex_value() if array else (int.from_bytes(raw, 'big')+key-first).to_bytes(len(raw), 'big')
                    text = value.decode('utf-16-be')
                    _check(text and '\ufffd' not in text)
                    result[key] = text
            if array:
                p.take(']')
        word(b'end'+op[5:])
    for keyword in b'endcmap CMapName currentdict'.split():
        word(keyword)
    _check(p.take('name').value == Name('CMap'))
    for keyword in b'defineresource pop end end'.split():
        word(keyword)
    _check(result and not data[p.pos:].strip())
    return result


def unicode_signature(data: bytes, budget: SyntaxBudget) -> bytes | dict[int, int | str]:
    # Some engine-generated maps contain non-UTF16 destinations outside
    # the used alphabet. Only exact regeneration may preserve such a map.
    try:
        return parse(data, budget)
    except ResourceLimitError:
        raise
    except (ValueError, KeyError, TypeError, IndexError, AttributeError):
        return data
