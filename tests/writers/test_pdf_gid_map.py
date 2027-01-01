"""Exercise the PDF code -> CID -> TrueType glyph chain independently of text extraction."""

import pymupdf as fitz
import pytest

from opendoc_formats import read_document, write_document
from tests.writers.test_pdf_neutral import GROUP
from tests.writers.test_pdf_structure import GATE
from tests.writers.test_pdf_unicode import _font


def _child(pdf, ref):
    return int(pdf.xref_get_key(ref, 'DescendantFonts')[1].strip('[] ').split()[0])


def _source(path, mode):
    pytest.importorskip('fontTools')
    from fontTools.ttLib import TTFont

    font = path.with_suffix('.ttf')
    _font(font)
    with TTFont(font) as tt:
        tt['hmtx'].metrics['f'] = (620, 0)
        tt['hmtx'].metrics['i'] = (430, 0)
        if mode in ('floor', 'mixed'):
            tt['head'].unitsPerEm = 2048
            tt['hmtx'].metrics['f'] = (1038, 0)
            tt['hmtx'].metrics['i'] = (1038, 0)
        tt['glyf']['i'].coordinates[1] = (195, 0)
        tt.save(font)
    with fitz.open() as pdf:
        for index in range(2):
            page = pdf.new_page(width=280, height=180)
            page.insert_text((30, 60), 'fit', fontfile=str(font), fontname='U', fontsize=18)
            ref = page.get_fonts()[0][0]
            child = _child(pdf, ref)
            if not index:
                if mode == 'identity':
                    pdf.xref_set_key(child, 'CIDToGIDMap', '/Identity')
                else:
                    stream = pdf.get_new_xref()
                    pdf.update_object(stream, '<<>>')
                    mapping = bytes.fromhex('0000 0001 0003 0002 0004')
                    if mode == 'codes':
                        mapping += bytes.fromhex('0006 0005')
                    if mode == 'sparse':
                        mapping = bytes(2*65533)+bytes.fromhex('0002 0003 0004')
                    mapping = {'odd': mapping+b'x', 'bounds': mapping+b'\x00\x07',
                               'missing': mapping[:-2], 'wrong': bytes.fromhex('0000 0001 0002 0003 0004')}.get(mode, mapping)
                    pdf.update_stream(stream, mapping)
                    pdf.xref_set_key(child, 'CIDToGIDMap', f'{stream} 0 R')
                    pdf.xref_set_key(child, 'W', '[0 1 500 2 [430 620 500]]' if mode != 'width' else '[0 4 500]')
                    if mode == 'codes':
                        pdf.xref_set_key(child, 'W', '[0 1 500 2 [430 620 500 500 500]]')
                    if mode == 'wrong':
                        pdf.xref_set_key(child, 'W', '[0 1 500 2 [620 430 500]]')
                    if mode == 'sparse':
                        pdf.xref_set_key(child, 'W', '[65533 [620 430 500]]')
                    if mode in ('floor', 'mixed'):
                        widths = '506 506' if mode == 'floor' else '506 507'
                        pdf.xref_set_key(child, 'W', f'[0 1 244 2 [{widths} 244]]')
                    cmap = int(pdf.xref_get_key(ref, 'ToUnicode')[1].split()[0])
                    raw = pdf.xref_stream(cmap)
                    raw = raw[:raw.index(b'endcodespacerange')]+b'endcodespacerange\n'
                    if mode == 'codes':
                        enc = pdf.get_new_xref()
                        pdf.update_object(enc, '<</Type/CMap/CMapName/Own-H/WMode 0'
                                          '/CIDSystemInfo<</Registry(Adobe)/Ordering(Identity)/Supplement 0>>>>')
                        header = raw.replace(b'(UCS)', b'(Identity)').replace(b'Type 2', b'Type 1')
                        pdf.update_stream(enc, header.replace(b'Adobe-Identity-UCS', b'Own-H')+
                                          b'2 begincidchar\n<8101> 6\n<8102> 4\nendcidchar\n'
                                          b'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n')
                        pdf.xref_set_key(ref, 'Encoding', f'{enc} 0 R')
                        raw += b'2 beginbfchar\n<8101> <00660069>\n<8102> <0074>\nendbfchar\n'
                    elif mode == 'sparse':
                        raw += b'3 beginbfchar\n<fffd> <0066>\n<fffe> <0069>\n<ffff> <0074>\nendbfchar\n'
                    else:
                        raw += b'3 beginbfchar\n<0002> <0069>\n<0003> <0066>\n<0004> <0074>\nendbfchar\n'
                    pdf.update_stream(cmap, raw+b'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n')
            if mode == 'codes':
                pdf.update_stream(page.get_contents()[0], b'BT /U 18 Tf 30 120 Td [<8101> 12 <8102>] TJ ET')
            elif mode == 'sparse':
                pdf.update_stream(page.get_contents()[0], b'BT /U 18 Tf 30 120 Td [<fffd> 12 <fffeffff>] TJ ET')
            elif mode != 'identity':
                pdf.update_stream(page.get_contents()[0], b'BT /U 18 Tf 30 120 Td [<0003> 12 <00020004>] TJ ET')
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            page.draw_rect((25, 65, 160, 66), color=None, fill=(0, 0, 0))
        pdf.save(path, garbage=4, deflate=True)


@pytest.mark.parametrize('mode', ['identity', 'stream', 'codes', 'sparse', 'floor'])
def test_gid_two_cycles(tmp_path, mode):
    source = path = tmp_path/'source.pdf'
    _source(source, mode)
    with fitz.open(source) as expected:
        for cycle in range(2):
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(read_document(path).document, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                for a, b in zip(expected, output, strict=True):
                    child = _child(output, b.get_fonts()[0][0])
                    kind, value = output.xref_get_key(child, 'CIDToGIDMap')
                    if mode == 'identity':
                        assert (kind, value) == ('name', '/Identity')
                    else:
                        mapping = bytes.fromhex('0000 0001 0003 0002 0004')
                        if mode == 'codes':
                            mapping += bytes.fromhex('0006 0005')
                        if mode == 'sparse':
                            mapping = bytes(131066)+bytes.fromhex('0002 0003 0004')
                        assert output.xref_stream(int(value.split()[0])) == mapping
                    assert b.get_text().strip() == 'fit'
                    gids = [5, -1, 4] if mode == 'codes' else [2, 3, 4]
                    assert [c[1] for c in b.get_texttrace()[0]['chars']] == gids
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('mode', ['odd', 'bounds', 'missing', 'wrong', 'width', 'mixed'])
def test_bad_gid_is_atomic(tmp_path, mode):
    source, output = tmp_path/'input.pdf', tmp_path/'prior.pdf'
    _source(source, mode)
    output.write_bytes(b'prior')
    report = write_document(read_document(source).document, output, options=GATE)
    assert not report.success and any(i.feature == 'pdf-vector-unsupported' for i in report.issues)
    assert output.read_bytes() == b'prior'


def test_gid_and_widths_share_budget(tmp_path):
    from opendoc_formats.errors import ResourceLimitError
    from opendoc_formats.native.pdf_fixed_cmap import validate_gids, width_table
    from opendoc_formats.native.pdf_syntax import SyntaxBudget

    pytest.importorskip('fontTools')
    font = tmp_path/'own.ttf'
    _font(font)
    budget = SyntaxBudget(6, 8)
    validate_gids(bytes.fromhex('0000 0002 0003'), font.read_bytes(), budget, {1: 500., 2: 500.})
    assert width_table([0, 2, 500], budget) == {0: 500, 1: 500, 2: 500}
    with pytest.raises(ResourceLimitError):
        width_table([0, 65535, 500], budget)


@pytest.mark.parametrize('kind', ['contents', 'oversize', 'shared'])
def test_full_gid_limit_is_exclusive(tmp_path, kind):
    import opendoc_model as od

    from opendoc_formats.errors import ResourceLimitError
    from opendoc_formats.native.pdf_fixed import _source_pages

    source = tmp_path/'source.pdf'
    _source(source, 'sparse')
    with fitz.open(source) as pdf:
        page = pdf[0]
        child = _child(pdf, page.get_fonts()[0][0])
        ref = int(pdf.xref_get_key(child, 'CIDToGIDMap')[1].split()[0])
        if kind == 'contents':
            pdf.update_stream(page.get_contents()[0], b' '*65537)
        elif kind == 'oversize':
            pdf.update_stream(ref, bytes(131074))
        else:
            pdf.xref_set_key(page.xref, 'Contents', f'{ref} 0 R')
        data = pdf.tobytes(deflate=True)
    with pytest.raises((ResourceLimitError, KeyError)):
        _source_pages(data, od.DocumentLimits())
