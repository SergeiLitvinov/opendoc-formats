"""Finite horizontal PDF CMaps. Never run or forward a source PostScript program."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from opendoc_formats.fonts.sfnt_ligatures import read_ligature_mapping
from opendoc_formats.native.pdf_fixed_cmap import _check, parse, width_table
from opendoc_formats.native.pdf_fixed_paints import Embedded
from opendoc_formats.native.pdf_syntax import Parser, SyntaxBudget
from opendoc_formats.support.cancellation import checkpoint


def emit(mapping: dict[int, int | str], *, cid: bool, simple: bool = False) -> bytes:
    kind = 'cidchar' if cid else 'bfchar'
    order = 'Identity' if cid else 'UCS'
    lines = ['/CIDInit /ProcSet findresource begin', '12 dict begin', 'begincmap',
             f'/CIDSystemInfo <</Registry(Adobe)/Ordering({order})/Supplement 0>> def',
             f'/CMapName /Fixed-{order} def', f'/CMapType {1 if cid else 2} def',
             '1 begincodespacerange', '<00> <FF>' if simple else '<0000> <FFFF>', 'endcodespacerange']
    items = sorted(mapping.items())
    for i in range(0, len(items), 100):
        checkpoint()
        rows = items[i:i+100]
        lines.append(f'{len(rows)} begin{kind}')
        for key, value in rows:
            dest = str(value) if isinstance(value, int) else '<'+value.encode('utf-16-be').hex()+'>'
            lines.append(f'<{key:02x}> {dest}' if simple else f'<{key:04x}> {dest}')
        lines.append('end'+kind)
    lines.extend(['endcmap', 'CMapName currentdict /CMap defineresource pop', 'end', 'end', ''])
    output = '\n'.join(lines).encode()
    _check(len(output) <= 65536)
    return output


def install_simple(page: Any, alias: str, face: Embedded, installed: dict[int, Embedded]) -> None:
    pdf = page.parent
    font = face.simple
    if font is None:
        raise ValueError('Missing simple TrueType data')

    def add(body: str, payload: bytes | None = None) -> int:
        ref = pdf.get_new_xref()
        pdf.update_object(ref, '<<'+body+'>>')
        if payload is not None:
            pdf.update_stream(ref, payload)
        return int(ref)

    ref = next((key for key, known in installed.items() if known == face), None)
    if ref is None:
        program = add(f'/Length1 {len(face.program)}', face.program)
        cmap = add('', emit(dict(font.mapping), cid=False, simple=True))
        metrics = ' '.join(f'/{key} {value}' for key, value in font.metrics)
        bbox = ' '.join(map(str, font.bbox))
        descriptor = add(f'/Type /FontDescriptor /FontName /{font.name} /FontFamily <{font.family.hex()}> '
                         f'/FontStretch /Normal /FontBBox [{bbox}] /FontFile2 {program} 0 R {metrics}')
        widths = ' '.join(map(str, font.widths))
        ref = add(f'/Type /Font /Subtype /TrueType /BaseFont /{font.name} /Encoding /WinAnsiEncoding '
                  f'/FirstChar {font.first} /LastChar {font.first+len(font.widths)-1} /Widths [{widths}] '
                  f'/ToUnicode {cmap} 0 R /FontDescriptor {descriptor} 0 R')
        installed[ref] = face
    kind, value = pdf.xref_get_key(page.xref, 'Resources')
    _check(kind == 'xref')
    pdf.xref_set_key(int(value.split()[0]), 'Font/'+alias, f'{ref} 0 R')


def generated_widths(pdf: Any, ref: int, budget: SyntaxBudget) -> dict[int, float]:
    """Resolve the generated Type 0 descendant's two /W forms once per font."""
    def read(data: str) -> Any:
        raw = data.encode('ascii')
        return Parser(raw, 0, len(raw), budget).value()

    child, = read(pdf.xref_get_key(ref, 'DescendantFonts')[1])
    widths = read(pdf.xref_get_key(child.object, 'W')[1])
    values = read(pdf.xref_object(widths.object))
    return width_table(values, budget)


def _install_gids(pdf: Any, xref: int, face: Embedded, budget: SyntaxBudget) -> None:
    child = int(pdf.xref_get_key(xref, 'DescendantFonts')[1].strip('[] ').split()[0])
    _check(pdf.xref_get_key(child, 'Subtype') == ('name', '/CIDFontType2'))
    if not face.gid_map:
        pdf.xref_set_key(child, 'CIDToGIDMap', '/Identity')
        return
    # Native validation already checked each CID against hmtx. Preserve the
    # source's rounding policy instead of copying the engine's GID-indexed /W.
    values = [list(v) if isinstance(v, tuple) else v for v in face.cid_widths]
    width_table(values, budget)
    # Rebuild only numeric arrays. Never forward PDF syntax from the source.
    def numbers(items: list[Any]) -> str:
        return '['+' '.join(numbers(v) if isinstance(v, list) else format(Decimal(str(v)), 'f') for v in items)+']'

    widths_ref = pdf.get_new_xref()
    pdf.update_object(widths_ref, numbers(values))
    pdf.xref_set_key(child, 'W', f'{widths_ref} 0 R')
    stream = pdf.get_new_xref()
    pdf.update_object(stream, '<<>>')
    pdf.update_stream(stream, face.gid_map)
    pdf.xref_set_key(child, 'CIDToGIDMap', f'{stream} 0 R')


def install(pdf: Any, xref: int, program: bytes, face: Embedded, budget: SyntaxBudget) -> None:
    from opendoc_formats.fonts.fixed_cff import charset

    unicode_map, encoding = face.unicode_map, face.encoding
    if face.gid_map is not None:
        _check(program == face.program)
        _install_gids(pdf, xref, face, budget)
    raw = program.startswith(b'\x01\x00')
    collection: list[tuple[str, int]] = []
    cids, names = charset(program, collection=collection) if raw else ({}, {})
    if collection and collection[0][0] != 'Identity':
        _check(not encoding)
        ordering, supplement = collection[0]
        child = int(pdf.xref_get_key(xref, 'DescendantFonts')[1].strip('[] ').split()[0])
        pdf.xref_set_key(child, 'CIDSystemInfo',
                         f'<</Registry(Adobe)/Ordering({ordering})/Supplement {supplement}>>')
    kind, ref_text = pdf.xref_get_key(xref, 'ToUnicode')
    if kind == 'null' and cids:
        target = pdf.get_new_xref()
        pdf.update_object(target, '<<>>')
        pdf.xref_set_key(xref, 'ToUnicode', f'{target} 0 R')
        defaults: dict[int, int | str] = {}
    else:
        _check(kind == 'xref')
        target = int(ref_text.split()[0])
        generated = pdf.xref_stream(target)
        if not face.gid_map and not encoding and generated == unicode_map and not cids:
            return
        defaults = parse(generated, budget)
    original = parse(unicode_map, budget)
    codes = parse(encoding, budget, cid=True) if encoding else {}
    if encoding:
        _check(codes.keys() == original.keys())
    substitutions = {}
    if any(len(str(v)) > 1 for v in original.values()):
        if program.startswith(b'\x01\x00'):
            # Standalone CFF has no GSUB. Check presentation forms or explicit components.
            forms = dict(zip('ﬀﬁﬂﬃﬄ', ('ff', 'fi', 'fl', 'ffi', 'ffl'), strict=True))
            substitutions = {gid: forms[str(v)] for gid, v in defaults.items() if str(v) in forms}
            components = set(defaults.values())
            for glyph, sequence in names.items():
                checkpoint()
                if glyph not in defaults and all(ch in components for ch in sequence):
                    substitutions[glyph] = sequence
        else:
            substitutions = read_ligature_mapping(program, fixed_cff=program.startswith(b'OTTO'))
    for key, value in original.items():
        checkpoint()
        gid = face.glyph(key)
        if not isinstance(gid, int) or not isinstance(value, str) or not gid:
            raise ValueError('Invalid glyph identity')
        if cids:
            # MuPDF exposes CID in the trace for a keyed CFF. Verify the
            # physical charset independently. Never infer text from GID.
            _check(gid in cids and len(value) == 1 and value.isprintable())
        else:
            _check((substitutions if len(value) > 1 else defaults).get(gid) == value)
    if encoding:
        ref = pdf.get_new_xref()
        pdf.update_object(ref, '<</Type/CMap/CMapName/Fixed-Identity'
                          '/CIDSystemInfo<</Registry(Adobe)/Ordering(Identity)/Supplement 0>>/WMode 0>>')
        pdf.update_stream(ref, emit(codes, cid=True))
        pdf.xref_set_key(xref, 'Encoding', f'{ref} 0 R')
    pdf.update_stream(target, emit(original, cid=False))
