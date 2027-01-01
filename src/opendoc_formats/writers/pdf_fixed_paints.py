"""Compare a closed subset of PDF paint operations, without executing source content."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from opendoc_formats.native.pdf_fixed_icc import Ink, Profile
from opendoc_formats.native.pdf_fixed_paints import FONTS as FONTS
from opendoc_formats.native.pdf_fixed_paints import Embedded as Embedded
from opendoc_formats.native.pdf_fixed_paints import TextSpacing, _check, _dash_array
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


def install_profiles(page: Any, operations: list[tuple[Any, ...]], installed: dict[Profile, int]) -> None:
    pdf = page.parent
    aliases = {}
    for op in operations:
        ink = op[2] if op[0] == 'rect' else op[3]
        if not isinstance(ink, Ink):
            continue
        profile = ink.profile
        if profile not in installed:
            ref = pdf.get_new_xref()
            pdf.update_object(ref, f'<</N {profile.channels}>>')
            pdf.update_stream(ref, profile.data)
            installed[profile] = ref
        ref = installed[profile]
        aliases[ref] = f'/ICC{ref} [/ICCBased {ref} 0 R]'
    if aliases:
        kind, value = pdf.xref_get_key(page.xref, 'Resources')
        _check(kind == 'xref')
        pdf.xref_set_key(int(value.split()[0]), 'ColorSpace', '<<'+' '.join(aliases.values())+'>>')


def ink_command(ink: Ink, profiles: dict[Profile, int] | None) -> str:
    if not profiles or ink.profile not in profiles:
        raise ValueError('Missing verified PDF ICC resource')
    values = ' '.join(format(Decimal(str(v)), 'f') for v in ink.components)
    return f'/ICC{profiles[ink.profile]} cs {values} scn '


def text_stream(operation: tuple[Any, ...], resource: str, profiles: dict[Profile, int] | None = None,
                *, inherit_ink: bool = False) -> bytes:
    """Emit only validated operands. No original PDF tokens enter the output."""
    _, (_, size), (x, y), color, parts = operation[:5]
    _check(isinstance(color, Ink) or color == (0., 0., 0.))

    def number(value: float) -> str:
        return format(Decimal(str(value)), 'f')

    def operand(part: bytes | float | TextSpacing) -> str:
        if isinstance(part, TextSpacing):
            return f'] TJ {number(part.word)} Tw {number(part.char)} Tc ['
        return '<'+part.hex()+'>' if isinstance(part, bytes) else number(part)

    array = ' '.join(operand(part) for part in parts)
    spacing = ''
    clip = ''
    position = f'{number(x)} {number(y)} Td'
    if len(operation) >= 6 and (len(operation) == 6 or operation[5] != (0., 0.) or operation[6]):
        word, char = operation[5][:2]
        if len(operation[5]) >= 3:
            scale = number(operation[5][2])
            position = f'{scale} 0 0 {scale} {number(x)} {number(y)} Tm'
        if len(operation[5]) == 6:
            bounds, relative, _ = operation[5][3:]
            if bounds:
                rect, even = bounds
                clip = ' '.join(map(number, rect)) + (' re W* n ' if even else ' re W n ')
            if relative:
                position = ' '.join(map(number, relative))+' Td'
        spacing = f'{number(word)} Tw {number(char)} Tc '
    ink = ink_command(color, profiles) if isinstance(color, Ink) else ('0 g ' if profiles else '')
    if inherit_ink:
        ink = ''
    data = f'\nq {clip}BT /{resource} {number(size)} Tf {position} {ink}{spacing}[{array}] TJ ET Q\n'.encode()
    _check(len(data) <= 65536)
    return data


def show(page: Any, operation: tuple[Any, ...], resource: str, profiles: dict[Profile, int] | None = None) -> None:
    data = text_stream(operation, resource, profiles)
    append_stream(page, data)


def append_stream(page: Any, data: bytes) -> None:
    pdf = page.parent
    ref = pdf.get_new_xref()
    pdf.update_object(ref, '<<>>')
    pdf.update_stream(ref, data)
    refs = ' '.join(f'{key} 0 R' for key in [*page.get_contents(), ref])
    pdf.xref_set_key(page.xref, 'Contents', f'[{refs}]')
