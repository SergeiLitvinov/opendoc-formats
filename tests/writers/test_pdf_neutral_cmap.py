"""C-PDF-02: finite Type 0 encodings and multi-scalar glyphs."""

from pathlib import Path

import pymupdf as fitz
import pytest

from opendoc_formats import ExportOptions, read_document, write_document
from tests.writers.test_pdf_neutral import GROUP


def _original(path):
    pytest.importorskip('fontTools')
    from tests.writers.test_pdf_unicode import _font

    own = path.with_suffix('.ttf')
    _font(own)
    cff = Path(__file__).parents[1]/'native/data/own-cff.otf'
    with fitz.open() as pdf:
        for index in range(2):
            page = pdf.new_page(width=400, height=500)
            ref = page.insert_font(fontname='U', fontfile=str(cff if index == 0 else own))
            page.insert_text((30, 70), 'ABBA' if index == 0 else 'fit', fontname='U', fontsize=13)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            if index != 1:
                page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
            if index == 0:
                continue
            cmap = int(pdf.xref_get_key(ref, 'ToUnicode')[1].split()[0])
            header = pdf.xref_stream(cmap).split(b'4 beginbfchar')[0]
            footer = b'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n'
            if index == 1:
                pdf.update_stream(cmap, header+b'2 beginbfchar\n<0005> <00660069>\n<0006> <00740069>\nendbfchar\n'+footer)
                pdf.update_stream(page.get_contents()[0], b'BT /U 13 Tf 30 430 Td [<0005> -15.5 <0006>] TJ ET')
        pdf.save(path, garbage=4, deflate=True)


def _custom(path, defect=''):
    if not path.exists():
        _original(path)
    with fitz.open(path) as pdf:
        page = pdf[1]
        ref = page.get_fonts()[0][0]
        cmap = int(pdf.xref_get_key(ref, 'ToUnicode')[1].split()[0])
        header = pdf.xref_stream(cmap).split(b'2 beginbfchar')[0]
        footer = b'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n'
        enc = pdf.get_new_xref()
        pdf.update_object(enc, '<</Type/CMap/CMapName/Own-H/WMode 0'
                          '/CIDSystemInfo<</Registry(Adobe)/Ordering(Identity)/Supplement 0>>>>')
        codes = (header.replace(b'(UCS)', b'(Identity)').replace(b'Type 2', b'Type 1')
                 .replace(b'Adobe-Identity-UCS', b'Own-H') +
                 b'1 begincidrange\n<8101> <8102> 4\nendcidrange\n1 begincidchar\n<8103> 6\nendcidchar\n'+footer)
        mapping = header+b'1 beginbfrange\n<8101> <8103> [<0074> <00660069> <00740069>]\nendbfrange\n'+footer
        if defect == 'name':
            pdf.xref_set_key(enc, 'CMapName', '/Other')
        elif defect == 'overlap':
            codes = codes.replace(b'<8103>', b'<8102>')
        elif defect == 'vertical':
            pdf.xref_set_key(enc, 'WMode', '1')
        elif defect == 'hidden':
            mapping += b'/Unknown gs'
        elif defect == 'surrogate':
            mapping = mapping.replace(b'00660069', b'd800')
        elif defect == 'unsupported':
            mapping = mapping.replace(b'00660069', b'00660074')
        elif defect == 'wrong-cid':
            codes = codes.replace(b'<8103> 6', b'<8103> 5')
        elif defect == 'overflow':
            codes = codes.replace(b'<8102> 4', b'<ffff> 4')
        elif defect == 'cff':
            font = pdf[0].get_fonts()[0][0]
            child = int(pdf.xref_get_key(font, 'DescendantFonts')[1].strip('[]').split()[0])
            desc = int(pdf.xref_get_key(child, 'FontDescriptor')[1].split()[0])
            program = int(pdf.xref_get_key(desc, 'FontFile3')[1].split()[0])
            pdf.xref_set_key(program, 'Subtype', '/CIDFontType0C')
        pdf.update_stream(enc, codes)
        pdf.update_stream(cmap, mapping)
        pdf.xref_set_key(ref, 'Encoding', f'{enc} 0 R')
        pdf.update_stream(page.get_contents()[0], b'BT /U 13 Tf 30 430 Td [<8102> 30 <81018103>] TJ ET')
        return pdf.tobytes(garbage=4, deflate=True)


@pytest.mark.parametrize('custom', [False, True])
def test_cff_and_ligatures_two_cycles(tmp_path, custom):
    source = path = tmp_path/'own.pdf'
    if custom:
        source.write_bytes(_custom(source))
    else:
        _original(source)
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    with fitz.open(source) as expected:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            model = read_document(transport).document
            path = transport.with_suffix('.pdf')
            report = write_document(model, path, options=gate)
            assert report.success and report.metrics['pdf_neutral_page_groups'] == 2, report.issues
            with fitz.open(path) as output:
                assert output[0].get_text().strip() == 'ABBA'
                assert output[1].get_text().strip() == ('fitti' if custom else 'fiti')
                for a, b in zip(expected, output, strict=True):
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    assert expected.extract_font(a.get_fonts()[0][0])[3] == output.extract_font(b.get_fonts()[0][0])[3]
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('defect', [
    'overlap', 'vertical', 'hidden', 'surrogate', 'unsupported', 'wrong-cid', 'overflow', 'cff', 'name',
])
def test_untrusted_maps_preserve_destination(tmp_path, defect):
    source, output = tmp_path/'source.pdf', tmp_path/'prior.pdf'
    base = tmp_path/'base.pdf'
    source.write_bytes(_custom(base))
    model = read_document(source).document
    model.resources['pdf-original-source'].data = _custom(base, defect)
    output.write_bytes(b'prior')
    report = write_document(model, output)
    assert not report.success and any(issue.feature == 'pdf-vector-unsupported' for issue in report.issues)
    assert output.read_bytes() == b'prior'
