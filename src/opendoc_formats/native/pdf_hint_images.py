"""Physical JPEG segments and T.4/T.6 scan lines in PDF inline image data."""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Callable
from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError
from opendoc_formats.support.cancellation import checkpoint


def jpeg_end(raw: memoryview) -> int:
    """Measure through EOI, skipping metadata payloads and entropy-coded scans."""
    if bytes(raw[:2]) != b'\xff\xd8':
        raise InvalidDocumentError('missing JPEG SOI')
    pos = 2
    scan = frame = started = False
    while pos < len(raw):
        checkpoint()
        if scan:
            while pos < len(raw) and raw[pos] != 255:
                if pos % 4096 == 0:
                    checkpoint()
                pos += 1
        if pos >= len(raw) or raw[pos] != 255:
            break
        while pos < len(raw) and raw[pos] == 255:
            if pos % 4096 == 0:
                checkpoint()
            pos += 1
        if pos == len(raw):
            break
        marker = raw[pos]
        pos += 1
        if scan and (marker == 0 or 208 <= marker <= 215):
            continue
        if marker == 217 and started:
            return pos
        if marker < 192 or 208 <= marker <= 217 or pos+2 > len(raw):
            break
        size = raw[pos]*256+raw[pos+1]
        if size < 2 or pos+size > len(raw):
            break
        if 192 <= marker <= 207 and marker not in (196, 200, 204):
            if size < 11 or size != 8+3*raw[pos+7]:
                break
            frame = True
        if marker == 218:
            if not frame or size < 8 or size != 6+2*raw[pos+2]:
                break
            started = True
        scan = marker == 218 or (scan and marker == 220)
        pos += size
    raise InvalidDocumentError('unconfirmed JPEG extent')


def _codes(terminal: str, makeup: str) -> dict[str, int]:
    table = dict(zip(terminal.split(), range(64), strict=True))
    table.update(zip(makeup.split(), range(64, 1729, 64), strict=True))
    extra = '00000001000 00000001100 00000001101 000000010010 000000010011 000000010100 000000010101 ' \
            '000000010110 000000010111 000000011100 000000011101 000000011110 000000011111'
    table.update(zip(extra.split(), range(1792, 2561, 64), strict=True))
    return table


_WHITE = _codes("""
00110101 000111 0111 1000 1011 1100 1110 1111
10011 10100 00111 01000 001000 000011 110100 110101
101010 101011 0100111 0001100 0001000 0010111 0000011 0000100
0101000 0101011 0010011 0100100 0011000 00000010 00000011 00011010
00011011 00010010 00010011 00010100 00010101 00010110 00010111 00101000
00101001 00101010 00101011 00101100 00101101 00000100 00000101 00001010
00001011 01010010 01010011 01010100 01010101 00100100 00100101 01011000
01011001 01011010 01011011 01001010 01001011 00110010 00110011 00110100
""", """
11011 10010 010111 0110111 00110110 00110111 01100100 01100101 01101000
01100111 011001100 011001101 011010010 011010011 011010100 011010101
011010110 011010111 011011000 011011001 011011010 011011011 010011000
010011001 010011010 011000 010011011
""")
_BLACK = _codes("""
0000110111 010 11 10 011 0011 0010 00011
000101 000100 0000100 0000101 0000111 00000100 00000111 000011000
0000010111 0000011000 0000001000 00001100111 00001101000 00001101100 00000110111 00000101000
00000010111 00000011000 000011001010 000011001011 000011001100 000011001101 000001101000 000001101001
000001101010 000001101011 000011010010 000011010011 000011010100 000011010101 000011010110 000011010111
000001101100 000001101101 000011011010 000011011011 000001010100 000001010101 000001010110 000001010111
000001100100 000001100101 000001010010 000001010011 000000100100 000000110111 000000111000 000000100111
000000101000 000001011000 000001011001 000000101011 000000101100 000001011010 000001100110 000001100111
""", """
0000001111 000011001000 000011001001 000001011011 000000110011 000000110100 000000110101
0000001101100 0000001101101 0000001001010 0000001001011 0000001001100 0000001001101
0000001110010 0000001110011 0000001110100 0000001110101 0000001110110 0000001110111
0000001010010 0000001010011 0000001010100 0000001010101 0000001011010 0000001011011
0000001100100 0000001100101
""")
_MODE = {'1': 0, '011': 1, '010': -1, '000011': 2, '000010': -2, '0000011': 3, '0000010': -3,
         '001': 4, '0001': 5}


class _Fax:
    def __init__(self, raw: memoryview) -> None:
        self.raw, self.pos = raw, 0

    def bit(self) -> int:
        if self.pos >= len(self.raw)*8:
            raise InvalidDocumentError('truncated CCITT data')
        self.pos += 1
        return (self.raw[(self.pos-1)//8] >> ((-self.pos) % 8)) & 1

    def eol(self) -> bool:
        start = self.pos
        while not self.bit():
            if self.pos % 4096 == 0:
                checkpoint()
        if self.pos-start >= 12:
            return True
        self.pos = start
        return False

    def code(self, table: dict[str, int]) -> int:
        key = ''
        for _ in range(13):
            key += '1' if self.bit() else '0'
            if key in table:
                return table[key]
        raise InvalidDocumentError('unknown CCITT code')

    def run(self, black: int) -> int:
        length = 0
        while True:
            checkpoint()
            part = self.code(_BLACK if black else _WHITE)
            length += part
            if part < 64:
                return length

    def line(self, width: int, previous: list[int], simple: bool) -> list[int]:
        changes: list[int] = []
        x = 0
        while x < width:
            checkpoint()
            old = x
            color = len(changes) % 2
            mode = 6 if simple else self.code(_MODE)
            if mode >= 4 and mode != 5:
                x += self.run(color)
                changes.append(x)
                if mode == 4:
                    x += self.run(1-color)
                    changes.append(x)
            else:
                j = bisect_right(previous, x if x or changes else -1)
                if j % 2 != color:
                    j += 1
                if mode == 5:
                    x = previous[j+1]
                else:
                    x = previous[j]+mode
                    changes.append(x)
            if x > width or x < old or (x == old and (old or len(changes) != 1)):
                raise InvalidDocumentError('invalid CCITT line progression')
        changes.extend([width]*3)
        return changes


def fax_end(raw: memoryview, params: dict[str, Any], width: int, height: int,
            maximum: int, charge: Callable[[int], None]) -> int:
    k, columns, rows = params.get('K', 0), params.get('Columns', 1728), params.get('Rows', 0)
    block, align, eol = params.get('EndOfBlock', True), params.get('EncodedByteAlign', False), params.get('EndOfLine', False)
    if (any(type(n) is not int for n in (k, columns, rows)) or columns != width
            or any(type(flag) is not bool for flag in (block, align, eol))
            or rows not in (0, height) or (not block and not rows)):
        raise InvalidDocumentError('unsupported CCITT layout')
    amount = ((width+7)//8)*height
    if amount > maximum or width > 1_000_000:
        raise ResourceLimitError('pdf:inline: CCITT decoded image exceeds byte or scanline limit')
    fax = _Fax(raw)
    previous = [width]*3
    charge(amount)
    for row in range(height):
        checkpoint()
        if align:
            fax.pos = (fax.pos+7)//8*8
        if k >= 0 and not fax.eol() and eol:
            raise InvalidDocumentError('missing CCITT EOL')
        simple = k == 0 or (k > 0 and bool(fax.bit()))
        if row == 0 and k > 0 and not simple:
            raise InvalidDocumentError('missing initial CCITT reference line')
        previous = fax.line(width, previous, simple)
    if block:
        for _ in range(2 if k < 0 else 6):
            if not fax.eol() or (k > 0 and not fax.bit()):
                raise InvalidDocumentError('missing CCITT EOFB or RTC')
    return (fax.pos+7)//8
