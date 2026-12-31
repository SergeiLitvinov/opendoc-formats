"""Compare a closed subset of PDF paint operations, without executing source content."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from opendoc_formats.native.pdf_fixed_paints import FONTS as FONTS
from opendoc_formats.native.pdf_fixed_paints import Embedded as Embedded
from opendoc_formats.native.pdf_fixed_paints import _check, _dash_array
from opendoc_formats.native.pdf_fixed_paints import paints as paints
from opendoc_formats.native.pdf_syntax import Parser, SyntaxBudget
from opendoc_formats.pdf_graphics import finite_number


def stroke_dashes(value: str, expected: tuple[tuple[float, ...], float]) -> str | None:
    """Check the imported pattern independently and serialize only source numbers."""
    if not isinstance(value, str) or len(value) > 8192:
        raise ValueError('Invalid PDF stroke pattern')
    data = value.encode('ascii')
    parser = Parser(data, 0, len(data), SyntaxBudget(270, 2), stop=len(data))
    _check(parser.take().kind == '[')
    lengths = _dash_array(parser)
    phase = parser.take()
    _check(phase.kind in ('integer', 'real') and parser.take().kind == 'eof'
           and (lengths, finite_number(phase.value)) == expected)
    if not lengths:
        return None
    numbers = ' '.join(format(Decimal(str(n)), 'f') for n in lengths)
    return f'[{numbers}] {Decimal(str(expected[1])):f}'


def text_stream(operation: tuple[Any, ...], resource: str) -> bytes:
    """Emit only validated operands. No original PDF tokens enter the output."""
    _, (_, size), (x, y), color, parts = operation[:5]
    _check(color == (0., 0., 0.))

    def number(value: float) -> str:
        return format(Decimal(str(value)), 'f')

    array = ' '.join('<'+part.hex()+'>' if isinstance(part, bytes) else number(part) for part in parts)
    spacing = ''
    if len(operation) >= 6 and (len(operation) == 6 or operation[5] != (0., 0.) or operation[6]):
        word, char = operation[5]
        spacing = f'{number(word)} Tw {number(char)} Tc '
    data = f'\nq BT /{resource} {number(size)} Tf {number(x)} {number(y)} Td {spacing}[{array}] TJ ET Q\n'.encode()
    _check(len(data) <= 65536)
    return data


def show(page: Any, operation: tuple[Any, ...], resource: str) -> None:
    data = text_stream(operation, resource)
    pdf = page.parent
    ref = pdf.get_new_xref()
    pdf.update_object(ref, '<<>>')
    pdf.update_stream(ref, data)
    refs = ' '.join(f'{key} 0 R' for key in [*page.get_contents(), ref])
    pdf.xref_set_key(page.xref, 'Contents', f'[{refs}]')
