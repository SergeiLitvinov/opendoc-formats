"""Finite horizontal PDF CMaps. Never run or forward a source PostScript program."""

from __future__ import annotations

from typing import Any

from opendoc_formats.fonts.sfnt_ligatures import read_ligature_mapping
from opendoc_formats.native.pdf_fixed_cmap import _check, parse
from opendoc_formats.native.pdf_syntax import SyntaxBudget
from opendoc_formats.support.cancellation import checkpoint


def emit(mapping: dict[int, int | str], *, cid: bool) -> bytes:
    kind = 'cidchar' if cid else 'bfchar'
    order = 'Identity' if cid else 'UCS'
    lines = ['/CIDInit /ProcSet findresource begin', '12 dict begin', 'begincmap',
             f'/CIDSystemInfo <</Registry(Adobe)/Ordering({order})/Supplement 0>> def',
             f'/CMapName /Fixed-{order} def', f'/CMapType {1 if cid else 2} def',
             '1 begincodespacerange', '<0000> <FFFF>', 'endcodespacerange']
    items = sorted(mapping.items())
    for i in range(0, len(items), 100):
        checkpoint()
        rows = items[i:i+100]
        lines.append(f'{len(rows)} begin{kind}')
        for key, value in rows:
            dest = str(value) if isinstance(value, int) else '<'+value.encode('utf-16-be').hex()+'>'
            lines.append(f'<{key:04x}> {dest}')
        lines.append('end'+kind)
    lines.extend(['endcmap', 'CMapName currentdict /CMap defineresource pop', 'end', 'end', ''])
    output = '\n'.join(lines).encode()
    _check(len(output) <= 65536)
    return output


def install(pdf: Any, xref: int, program: bytes, unicode_map: bytes, encoding: bytes, budget: SyntaxBudget) -> None:
    from opendoc_formats.fonts.fixed_cff import charset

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
        if not encoding and generated == unicode_map and not cids:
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
        gid = codes[key] if encoding else key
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
