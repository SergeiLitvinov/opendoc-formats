"""One-byte TrueType with independent Unicode, glyph, width and matrix checks."""

import opendoc_model as od
import pymupdf
import pytest

from opendoc_formats import ImportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed import _source_pages
from opendoc_formats.native.pdf_fixed_simple import _inspection_copy
from opendoc_formats.writers.pdf_fixed_cmap import emit
from tests.writers.test_pdf_fixed_revisions import _cycles, original
from tests.writers.test_pdf_neutral import GROUP
from tests.writers.test_pdf_structure import GATE, tagged
from tests.writers.test_pdf_unicode import _font

OPTIONS = ImportOptions(pdf_fixed_layout=True)


def build(path, fault=''):
    pytest.importorskip('fontTools')
    from fontTools.ttLib import TTFont

    ttf = path.with_suffix('.ttf')
    _font(ttf)
    with TTFont(ttf) as font:
        font['OS/2'].fsType = 2 if fault == 'restricted' else 0
        font.save(ttf)
    program = ttf.read_bytes()
    with pymupdf.open() as pdf:
        def add(body, data=None):
            ref = pdf.get_new_xref()
            pdf.update_object(ref, '<<'+body+'>>')
            if data is not None:
                pdf.update_stream(ref, data)
            return ref

        file = add(f'/Length1 {len(program)}', program)
        desc = add('/Type /FontDescriptor /FontName /OwnLigature-Regular /FontFamily (OwnLigature) '
                   '/FontStretch /Normal /FontBBox [0 -200 500 800] /Ascent 800 /Descent -200 /Flags 32 '
                   f'/StemV 80 /CapHeight 650 /XHeight 500 /FontWeight 400 /ItalicAngle 0 /FontFile2 {file} 0 R')
        mapping = {32: ' ', 102: 'f', 105: 'i', 116: 't'}
        if fault == 'unicode':
            mapping[102] = 't'
        data = emit(mapping, cid=False, simple=fault != 'wide')
        cmap = add('', data)
        widths = [500 if code in mapping else 0 for code in range(32, 117)]
        if fault == 'width':
            widths[-1] = 700
        width_ref = add('')
        pdf.update_object(width_ref, str(widths).replace(',', ''))
        face = add('/Type /Font /Subtype /TrueType /BaseFont /OwnLigature-Regular /Encoding /WinAnsiEncoding '
                   f'/FirstChar 32 /LastChar 116 /Widths {width_ref} 0 R /ToUnicode {cmap} 0 R /FontDescriptor {desc} 0 R')
        for scale in ('14.04', '16'):
            page = pdf.new_page(width=400, height=500)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            resources = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
            pdf.xref_set_key(resources, 'Font/F', f'{face} 0 R')
            matrix = f'{scale} 0 0 {scale} 30 430 Tm' if fault != 'skew' else '16 1 0 16 30 430 Tm'
            word = 'z' if fault == 'unknown' else 'f'
            ref = add('', f'BT /F 1 Tf 0.002 Tw 0.001 Tc {matrix} [({word}) 15 (it)] TJ '
                      '0 Tc 0 Tw ( fi) Tj ET\n'.encode())
            pdf.xref_set_key(page.xref, 'Contents', f'{ref} 0 R')
            page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
        pdf.save(path, deflate=True)
    return program


def test_simple_font(tmp_path):
    path = tmp_path/'control.pdf'
    program = build(path)
    _cycles(path, original, 30, 0, OPTIONS)
    for cycle in range(2):
        with pymupdf.open(tmp_path/f'cycle{cycle}.pdf') as pdf:
            assert pdf[0].get_fonts()[0][0] == pdf[1].get_fonts()[0][0]
            face, = pdf[0].get_fonts()
            assert face[2] == 'TrueType' and pdf.extract_font(face[0])[3] == program
            assert pdf[0].get_text().strip() == 'fit fi'


@pytest.mark.parametrize('fault', ['width', 'unicode', 'wide', 'restricted', 'skew', 'unknown'])
def test_invalid_font(tmp_path, fault):
    path = tmp_path/'control.pdf'
    build(path, fault)
    if fault != 'unknown':
        with pytest.raises(ValueError):
            _source_pages(path.read_bytes(), od.DocumentLimits(), edges=True)
    target = tmp_path/'unsafe.pdf'
    target.write_bytes(b'keep')
    report = write_document(read_document(path, options=OPTIONS).document, target, options=GATE)
    assert not report.success and target.read_bytes() == b'keep'


def test_overlap(tmp_path):
    data = bytearray(build(tmp_path/'control.pdf'))
    data[36:40] = data[20:24]
    with pytest.raises(ValueError, match='overlapping'):
        _inspection_copy(bytes(data))


def test_inherited_font_and_scaled_lines(tmp_path):
    path = tmp_path/'lines.pdf'
    build(path)
    with pymupdf.open(path) as pdf:
        page = pdf[0]
        ref, = (n for n in page.get_contents() if b'BT' in pdf.xref_stream(n))
        pdf.update_stream(ref, b'BT /F 1 Tf 12 0 0 12 30 430 Tm (fit) Tj 0 -2 TD (fi) Tj ET\n'
                          b'q BT /F 9 Tf 30 360 Td (fit) Tj ET Q\n'
                          b'BT 16 0 0 16 30 320 Tm (fi) Tj ET\n')
        pdf.saveIncr()
    _cycles(path, original, 30, 0, OPTIONS)


def test_page_artifact_and_empty_properties(tmp_path):
    path = tmp_path/'tagged.pdf'
    tagged(path)
    with pymupdf.open(path) as pdf:
        ref = pdf[0].get_contents()[1]
        pdf.update_stream(ref, pdf.xref_stream(ref).replace(
            b'/Artifact BMC', b'/Artifact <</Type /Page>> BDC\n/TH <<>> BDC')+b'EMC\n')
        pdf.saveIncr()
    _cycles(path, tagged, 30, 0, OPTIONS)
    for cycle in range(2):
        with pymupdf.open(tmp_path/f'cycle{cycle}.pdf') as pdf:
            data = pdf[0].read_contents()
            assert b'/Artifact <</Type /Page>> BDC' in data and b'/TH <<>> BDC' in data


def test_clip_diagnostic(tmp_path):
    path = tmp_path/'clip.pdf'
    build(path)
    with pymupdf.open(path) as pdf:
        ref, = (n for n in pdf[0].get_contents() if b'BT' in pdf.xref_stream(n))
        pdf.update_stream(ref, b'q 31 400 50 40 re W n '+pdf.xref_stream(ref)+b' Q\n')
        pdf.saveIncr()
    target = tmp_path/'clipped.pdf'
    report = write_document(read_document(path, options=OPTIONS).document, target, options=GATE)
    assert not report.success and not target.exists()
    assert any(issue.feature == 'export.graphics-scopes' for issue in report.issues), report.issues
    with pytest.raises(ValueError, match='rectangular clip W at Contents byte 20'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), edges=True)
