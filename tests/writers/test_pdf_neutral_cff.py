"""Owned CFF programs, with distinct outlines and explicit ligature text."""

import pymupdf as fitz
import pytest

from opendoc_formats import ExportOptions, read_document, write_document
from tests.writers.test_pdf_neutral import GROUP


def _variable():
    from io import BytesIO

    data = _program('variable')
    from fontTools.ttLib import TTFont, newTable
    from fontTools.ttLib.tables import otTables
    from fontTools.varLib import builder

    font = TTFont(BytesIO(data))
    avar = font['avar'] = newTable('avar')
    avar.segments = {'wght': {-1.: -1., 0.: 0., .5: .75, 1.: 1.}}
    hvar = font['HVAR'] = newTable('HVAR')
    table = hvar.table = otTables.HVAR()
    table.Version = 65536
    table.AdvWidthMap = table.LsbMap = table.RsbMap = None
    regions = builder.buildVarRegionList([{'wght': (0, 1, 1)}], ['wght'])
    table.VarStore = builder.buildVarStore(regions, [builder.buildVarData([0], [[0], [100], [0], [0]])])
    out = BytesIO()
    font.save(out)
    return out.getvalue()


_COLLECTIONS = ('Japan1', 'Korea1', 'GB1', 'CNS1')


def _advanced(cross=False):
    from io import BytesIO

    data = _variable()
    from fontTools.ttLib import TTFont
    from fontTools.varLib import builder

    font = TTFont(BytesIO(data))
    avar = font['avar']
    avar.majorVersion = 2
    axes = ['wght']
    if cross:
        from fontTools.ttLib.tables._f_v_a_r import Axis

        width = Axis()
        width.axisTag = 'wdth'
        width.minValue, width.defaultValue, width.maxValue = 50, 100, 150
        width.axisNameID = font['name'].addName('Width')
        font['fvar'].axes.append(width)
        axes.append('wdth')
        avar.segments['wdth'] = {-1.: -1., 0.: 0., 1.: 1.}
        store = font['CFF2'].cff.topDictIndex[0].VarStore.otVarStore
        store.VarRegionList = builder.buildVarRegionList([{'wght': (0, 1, 1)}], axes)
    axis = 'wdth' if cross else 'wght'
    regions = builder.buildVarRegionList([{axis: (0, 1, 1)}], axes)
    avar.table.VarStore = builder.buildVarStore(regions, [builder.buildVarData([0], [[0], [-2048]])])
    avar.table.VarIdxMap = builder.buildDeltaSetIndexMap([1, 0] if cross else [1])
    table = font['HVAR'].table
    regions = builder.buildVarRegionList([{'wght': (0, 1, 1)}], axes)
    table.VarStore = builder.buildVarStore(regions, [builder.buildVarData([0], [[0], [128], [32], [-4]])])
    table.AdvWidthMap = builder.buildVarIdxMap([0, 1, 0, 0], font.getGlyphOrder())
    table.LsbMap = builder.buildVarIdxMap([0, 2, 0, 0], font.getGlyphOrder())
    table.RsbMap = builder.buildVarIdxMap([0, 3, 0, 0], font.getGlyphOrder())
    out = BytesIO()
    font.save(out)
    return out.getvalue()


def _vertical_program():
    from io import BytesIO

    data = _program('vertical')
    from fontTools.ttLib import TTFont, newTable
    from fontTools.ttLib.tables import otTables
    from fontTools.varLib import builder

    font = TTFont(BytesIO(data))
    regions = builder.buildVarRegionList([{'wght': (0, 1, 1)}], ['wght'])
    hvar = font['HVAR'] = newTable('HVAR')
    horizontal = hvar.table = otTables.HVAR()
    horizontal.Version = 65536
    horizontal.AdvWidthMap = horizontal.LsbMap = horizontal.RsbMap = None
    horizontal.VarStore = builder.buildVarStore(regions, [builder.buildVarData([0], [[0], [100], [0], [0], [0]])])
    vvar = font['VVAR'] = newTable('VVAR')
    table = vvar.table = otTables.VVAR()
    table.Version = 65536
    table.VarStore = builder.buildVarStore(regions, [builder.buildVarData([0], [[0], [120], [40], [80]])])
    order = font.getGlyphOrder()
    table.AdvHeightMap = builder.buildVarIdxMap([0, 1, 0, 0, 0], order)
    table.TsbMap = builder.buildVarIdxMap([0, 2, 0, 0, 0], order)
    table.BsbMap = builder.buildVarIdxMap([0, 3, 0, 0, 0], order)
    table.VOrgMap = builder.buildVarIdxMap([0, 2, 0, 0, 0], order)
    out = BytesIO()
    font.save(out)
    return out.getvalue()


def _program(kind, restricted=False):
    pytest.importorskip('fontTools')
    from io import BytesIO

    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.t2CharStringPen import T2CharStringPen

    if kind in ('metrics', 'pinned'):
        from opendoc_formats.fonts import instantiate_cff2

        return _variable() if kind == 'metrics' else instantiate_cff2(_variable(), {'wght': 650})
    two = kind in ('cff2', 'variable', 'vertical')
    builder = FontBuilder(1000, isTTF=False)
    names = ['.notdef', 'f', 'i', 'fi']
    if kind == 'cid' or kind in _COLLECTIONS:
        names = ['.notdef', 'cid00007', 'cid00011', 'cid00020']
    if kind == 'named':
        names[3] = 'i_f'
    if kind == 'unicode':
        names[1:] = ['uni0416', 'uni03A9', 'uni0416_u03A9']
    if kind == 'vertical':
        names.append('space')
        builder.setupVerticalMetrics({n: (1000, 100) for n in names})
        builder.setupVerticalHeader(ascent=800, descent=-200)
        builder.setupVerticalOrigins({n: 800 for n in names})
    builder.setupGlyphOrder(names)
    codes = {102: names[1], 105: names[2]}
    if kind == 'vertical':
        codes[32] = 'space'
    builder.setupCharacterMap(codes)
    builder.setupHorizontalMetrics({n: (600, 50) for n in names})
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupNameTable({'familyName': 'Own CFF', 'styleName': 'Regular', 'fullName': 'Own CFF Regular',
                            'psName': 'OwnCFF-Regular'})
    builder.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200,
                     fsType=2 if restricted else 0)
    strings = {}
    for i, name in enumerate(names):
        pen = T2CharStringPen(None if two else 600, None, CFF2=two)
        if name == 'space':
            strings[name] = pen.getCharString()
            continue
        pen.moveTo((50, 0))
        pen.lineTo((150+100*i, 0))
        pen.lineTo((250, 700))
        pen.closePath()
        strings[name] = pen.getCharString()
    if kind in ('variable', 'vertical'):
        builder.setupFvar([('wght', 100, 400, 900, 'Weight')], [])
        strings['f'].program = [50, 0, 'rmoveto', 200, 100, 1, 'blend', 0, 'rlineto', 0, 700, 'rlineto']
        builder.setupCFF2(strings, regions=[{'wght': (0, 1, 1)}])
    elif two:
        builder.setupCFF2(strings)
    else:
        builder.setupCFF('OwnCFF-Regular', {'FullName': 'Own CFF Regular', 'FamilyName': 'Own CFF'}, strings, {})
    builder.setupPost()
    if kind == 'cid' or kind in _COLLECTIONS:
        from fontTools.cffLib import FDArrayIndex, FDSelect, FontDict

        top = builder.font['CFF '].cff.topDictIndex[0]
        top.ROS = ('Adobe', kind, 1) if kind in _COLLECTIONS else ('Adobe', 'Identity', 0)
        top.CIDCount = 21
        fd = FontDict()
        fd.Private = top.Private
        fd.FontName = 'OwnCFF-Regular'
        top.FDArray = FDArrayIndex()
        top.FDArray.append(fd)
        top.FDSelect = FDSelect()
        top.FDSelect.gidArray = [0]*4
        del top.Private
    elif kind not in ('named', 'unicode'):
        addOpenTypeFeaturesFromString(builder.font, 'feature liga { sub f i by fi; } liga;')
    output = BytesIO()
    builder.font.save(output)
    return builder.font.getTableData('CFF ') if kind in ('raw', 'named', 'cid', 'unicode', *_COLLECTIONS) else output.getvalue()


def _source(path, kind, defect='', *, program=None):
    font = program or _program(kind, restricted=defect == 'restricted')
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=400, height=500)
            ref = page.insert_font(fontname='U', fontbuffer=font)
            page.insert_text((30, 70), 'fifi', fontname='U', fontsize=13)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            if kind == 'cid' or kind in _COLLECTIONS:
                if not i:
                    if kind in _COLLECTIONS:
                        child = int(pdf.xref_get_key(ref, 'DescendantFonts')[1].strip('[] ').split()[0])
                        order = 'Identity' if defect == 'ros' else kind
                        pdf.xref_set_key(child, 'CIDSystemInfo', f'<</Registry(Adobe)/Ordering({order})/Supplement 1>>')
                    cmap = pdf.get_new_xref()
                    pdf.update_object(cmap, '<<>>')
                    pdf.update_stream(cmap, (
                        b'/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n'
                        b'/CIDSystemInfo <</Registry(Adobe)/Ordering(UCS)/Supplement 0>> def\n'
                        b'/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n1 begincodespacerange\n'
                        b'<0000> <FFFF>\nendcodespacerange\n2 beginbfchar\n<0007> <0066>\n<000b> <0069>\n'
                        b'endbfchar\nendcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n'
                    ))
                    pdf.xref_set_key(ref, 'ToUnicode', f'{cmap} 0 R')
                    page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
                pdf.update_stream(page.get_contents()[0], b'BT /U 13 Tf 30 430 Td [<0007000b> 20.5 <0007000b>] TJ ET')
            elif kind == 'unicode':
                if not i:
                    cmap = int(pdf.xref_get_key(ref, 'ToUnicode')[1].split()[0])
                    raw = pdf.xref_stream(cmap).split(b'endcodespacerange')[0]
                    value = b'03A90416' if defect == 'mapping' else b'041603A9'
                    pdf.update_stream(cmap, raw+b'endcodespacerange\n3 beginbfchar\n<0001> <0416>\n<0002> <03A9>\n'
                                      b'<0003> <'+value+b'>\nendbfchar\nendcmap\n'
                                      b'CMapName currentdict /CMap defineresource pop\nend\nend\n')
                    page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
                codes = b'<0001000200010002>' if i else b'<0003> 20.5 <00010002>'
                pdf.update_stream(page.get_contents()[0], b'BT /U 13 Tf 30 430 Td ['+codes+b'] TJ ET')
            elif not i:
                cmap = int(pdf.xref_get_key(ref, 'ToUnicode')[1].split()[0])
                raw = pdf.xref_stream(cmap).split(b'endcodespacerange')[0]
                value = b'00660074' if defect == 'mapping' else (b'00690066' if kind == 'named' else b'00660069')
                pdf.update_stream(cmap, raw+b'endcodespacerange\n3 beginbfchar\n<0001> <0066>\n<0002> <0069>\n'
                                  b'<0003> <'+value+b'>\nendbfchar\nendcmap\n'
                                  b'CMapName currentdict /CMap defineresource pop\nend\nend\n')
                pdf.update_stream(page.get_contents()[0], b'BT /U 13 Tf 30 430 Td [<0003> 20.5 <00010002>] TJ ET')
                page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
        pdf.save(path, garbage=4, deflate=True)
    return font


@pytest.mark.parametrize('kind', [
    'raw', 'cff1', 'cff2', 'variable', 'cid', 'named', 'unicode', 'metrics', 'pinned', *_COLLECTIONS,
])
def test_cff_two_cycles(tmp_path, kind):
    source = path = tmp_path/'own.pdf'
    font = _source(source, kind)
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
                for a, b in zip(expected, output, strict=True):
                    text = 'iffi' if kind == 'named' and not b.number else 'fifi'
                    assert b.get_text().strip() == ('ЖΩЖΩ' if kind == 'unicode' else text)
                    ids = [1, 2, 1, 2] if b.number else [3, -1, 1, 2]
                    chars = b.get_texttrace()[0]['chars']
                    assert [c[1] for c in chars] == ([7, 11, 7, 11] if kind in ('cid', *_COLLECTIONS) else ids)
                    if b.number and kind in ('pinned', 'metrics'):
                        assert chars[1][2][0] == pytest.approx(38.775 if kind == 'pinned' else 37.8)
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    assert output.extract_font(b.get_fonts()[0][0])[3] == font
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize(('kind', 'defect'), [
    ('unicode', 'mapping'), ('Japan1', 'ros'),
    ('named', 'mapping'), ('variable', 'restricted'),
    ('raw', 'mapping'), ('cff1', 'mapping'), ('cff2', 'mapping'), ('cff1', 'restricted'), ('cff2', 'restricted'),
])
def test_cff_rejection(tmp_path, kind, defect):
    source, output = tmp_path/'own.pdf', tmp_path/'prior.pdf'
    _source(source, kind, defect)
    model = read_document(source).document
    output.write_bytes(b'prior')
    report = write_document(model, output)
    assert not report.success and any(issue.feature == 'pdf-vector-unsupported' for issue in report.issues)
    assert output.read_bytes() == b'prior'


def test_axes_and_real_blend():
    from io import BytesIO

    data = _program('variable')
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib import TTFont

    from opendoc_formats.fonts.fixed_cff import glyph_count

    with TTFont(BytesIO(data)) as font:
        assert font['fvar'].axes[0].defaultValue == 400
        for weight, right in ((400, 250), (900, 350)):
            glyphs = font.getGlyphSet(location={'wght': weight})
            pen = BoundsPen(glyphs)
            glyphs['f'].draw(pen)
            assert pen.bounds == (50, 0, right, 700)
        table = font.getTableData('CFF2')
        assert glyph_count(table, two=True, axes=1) == 4
        for axes in (0, 2):
            with pytest.raises(ValueError):
                glyph_count(table, two=True, axes=axes)
        region = table.index(bytes.fromhex('00010001000040004000'))
        for offset, value in ((region+4, b'\x60\x00'), (region+16, b'\x00\x01')):
            with pytest.raises(ValueError):
                glyph_count(table[:offset]+value+table[offset+2:], two=True, axes=1)


def test_physical_cid_and_component_identity():
    from opendoc_formats.fonts.fixed_cff import charset

    raw = _program('cid')
    assert charset(raw) == ({7: 1, 11: 2, 20: 3}, {})
    assert charset(_program('named')) == ({}, {3: 'if'})
    at = raw.index(bytes.fromhex('0007000b0014'))
    with pytest.raises(ValueError):
        charset(raw[:at]+b'\x00\x0b'+raw[at+2:])


def test_pinned_design_coordinates_and_widths():
    from io import BytesIO

    from opendoc_formats.fonts import instantiate_cff2

    data = _variable()
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib import TTFont

    for weight, right, advance in ((100, 250, 600), (400, 250, 600), (650, 325, 675), (900, 350, 700)):
        pinned = instantiate_cff2(data, {'wght': weight})
        with TTFont(BytesIO(pinned)) as font:
            assert not {'fvar', 'HVAR', 'avar'}.intersection(font.keys())
            glyphs = font.getGlyphSet()
            pen = BoundsPen(glyphs)
            glyphs['f'].draw(pen)
            assert pen.bounds == (50, 0, right, 700)
            assert font['hmtx']['f'][0] == advance
        assert fitz.Font(fontbuffer=pinned).glyph_advance(102) == pytest.approx(advance/1000)
    for coords in ({'wdth': 1}, {'wght': 901}, {'wght': float('nan')}, {'wght': False}):
        with pytest.raises(ValueError):
            instantiate_cff2(data, coords)


def test_damaged_axis_maps_and_regions():
    from io import BytesIO

    from opendoc_formats.fonts.cff2_instance import check_avar, check_hvar

    data = _variable()
    from fontTools.ttLib import TTFont

    with TTFont(BytesIO(data)) as font:
        avar = font.getTableData('avar')
        hvar = font.getTableData('HVAR')
    for change in (avar[:-1], avar[:18]+bytes(2)+avar[20:]):
        with pytest.raises(ValueError):
            check_avar(change, 1)
    for change in (hvar[:-1], hvar[:32]+bytes(2)+hvar[34:], hvar[:48]+b'\xff\xff'+hvar[50:]):
        with pytest.raises(ValueError):
            check_hvar(change, 1, 4)


def test_unicode_component_boundaries():
    from opendoc_formats.fonts.fixed_cff import _components

    assert _components(b'uni041603A9') == 'ЖΩ'
    assert _components(b'u1F600_uni0416') == '😀Ж'
    for name in (b'uniD800_f', b'u110000_A', b'uni0000_f', b'uni0416_', b'f.alt_i'):
        assert _components(name) is None


@pytest.mark.parametrize('cross', [False, True])
def test_relayout_avar2_sidebearings_two_cycles(tmp_path, cross):
    from io import BytesIO

    import opendoc_model as od

    from opendoc_formats.pdf_font_coordinates import with_pdf_font_coordinates

    raw = _advanced(cross)
    coords = {'wght': 650, 'wdth': 137.5} if cross else {'wght': 650}
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    source = tmp_path/'source.pdf'
    _source(source, 'variable', program=raw)
    model = read_document(source).document
    snapshot = od.document_to_json(model)
    key, = [key for key, resource in model.resources.items() if resource.kind == od.ResourceKind.FONT]
    edited = with_pdf_font_coordinates(model, key, coords)
    assert od.document_to_json(model) == snapshot
    assert 'opendoc_formats_' not in od.document_to_json(edited)
    assert edited.sections[1].blocks[0].box.width > model.sections[1].blocks[0].box.width
    # Independent reference: pin the contours directly and set analytical metrics.
    with TTFont(BytesIO(raw), recalcTimestamp=False) as font:
        assert font.normalizeLocation(coords)['wght'] == .65625
        if cross:
            assert font.normalizeLocation({'wght': 650})['wght'] == .75
        pinned = instantiateVariableFont(font, coords)
        pinned['hmtx'].metrics['f'] = (684, 71)
        out = BytesIO()
        pinned.save(out)
    reference = tmp_path/'reference.pdf'
    _source(reference, 'variable', program=out.getvalue())
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    path = tmp_path/'edited.pdf'
    assert write_document(edited, path, options=gate).success
    with fitz.open(reference) as expected:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            path = transport.with_suffix('.pdf')
            assert write_document(read_document(transport).document, path, options=gate).success
            with fitz.open(path) as output:
                for a, b in zip(expected, output, strict=True):
                    data = output.extract_font(b.get_fonts()[0][0])[3]
                    assert data == out.getvalue()
                    with TTFont(BytesIO(data)) as check:
                        assert check['hmtx']['f'] == (684, 71)
                        glyphs = check.getGlyphSet()
                        pen = BoundsPen(glyphs)
                        glyphs['f'].draw(pen)
                        assert pen.bounds == (50, 0, 316, 700)
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_texttrace() == b.get_texttrace()
                    if b.number:
                        assert b.get_texttrace()[0]['chars'][1][2][0] == pytest.approx(38.892)
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


def test_invalid_variation_maps():
    from io import BytesIO

    from opendoc_formats.fonts.cff2_instance import check_avar, check_hvar

    data = _advanced()
    from fontTools.ttLib import TTFont

    with TTFont(BytesIO(data)) as font:
        avar = font.getTableData('avar')
        hvar = font.getTableData('HVAR')
    for invalid in (avar[:-1], avar[:26]+bytes(4)+avar[30:], avar[:38]+b'\xff'+avar[39:]):
        with pytest.raises(ValueError):
            check_avar(invalid, 1)
    for offset in (12, 16):
        with pytest.raises(ValueError):
            check_hvar(hvar[:offset]+bytes(4)+hvar[offset+4:], 1, 4)


@pytest.mark.parametrize('which', ['left', 'right', 'conflict'])
def test_sidebearing_profiles(which):
    from io import BytesIO

    from opendoc_formats.fonts import instantiate_cff2

    raw = _advanced()
    from fontTools.ttLib import TTFont

    with TTFont(BytesIO(raw)) as font:
        hvar = font['HVAR'].table
        if which == 'left':
            hvar.RsbMap = None
        elif which == 'right':
            hvar.LsbMap = None
        else:
            hvar.RsbMap = hvar.LsbMap
        out = BytesIO()
        font.save(out)
    if which == 'conflict':
        with pytest.raises(ValueError):
            instantiate_cff2(out.getvalue(), {'wght': 650})
    else:
        with TTFont(BytesIO(instantiate_cff2(out.getvalue(), {'wght': 650}))) as pinned:
            assert pinned['hmtx']['f'] == (684, 71)


@pytest.mark.parametrize('reason', ['collision', 'overflow', 'cancel', 'resource', 'axis', 'changed', 'quota'])
def test_relayout_fails_without_modifying_input(tmp_path, reason):
    import opendoc_model as od

    from opendoc_formats.errors import OperationCancelledError
    from opendoc_formats.pdf_font_coordinates import with_pdf_font_coordinates

    source = tmp_path/'own.pdf'
    _source(source, 'variable', program=_advanced())
    if reason in ('collision', 'overflow'):
        with fitz.open(source) as pdf:
            page = pdf[1]
            if reason == 'collision':
                page.draw_rect((60.5, 64, 61, 69), color=None, fill=(0, 0, 0))
            else:
                ref = page.get_contents()[0]
                pdf.update_stream(ref, b'BT /U 13 Tf 370 430 Td [<0001000200010002>] TJ ET')
            source = tmp_path/'edge.pdf'
            pdf.save(source)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    if reason == 'changed':
        model.sections[0].blocks[0].content[0].text = 'edit'
    before = od.document_to_json(model)
    limits = od.DocumentLimits(max_embedded_bytes=1) if reason == 'quota' else None
    failure = {'cancel': OperationCancelledError, 'quota': od.ArtifactLimitError}.get(reason, ValueError)
    with pytest.raises(failure):
        with_pdf_font_coordinates(model, 'bad' if reason == 'resource' else key,
                                  {'wght': 999 if reason == 'axis' else 650},
                                  limits=limits, cancelled=lambda: reason == 'cancel')
    assert before == od.document_to_json(model)


def _wrapped_source(path, font, *, reference=False, obstacle=False, bottom=False, edges=False):
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=400, height=500)
            ref = page.insert_font(fontname='U', fontbuffer=font)
            if not i:
                cmap = int(pdf.xref_get_key(ref, 'ToUnicode')[1].split()[0])
                raw = pdf.xref_stream(cmap).replace(b'endcmap', b'1 beginbfchar\n<0003> <00660069>\nendbfchar\nendcmap')
                pdf.update_stream(cmap, raw)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            first = b'<0001> 20 <000100010004>' if not i else b'<0003> -10 <000100010004>'
            last = b'<00010001> 15 <0001>'
            if edges:
                first = b'-55.5 15 '+first
                last = b'<00010001> 25.25 -10.25 <0001> 42 -7.5'
            for line, codes in enumerate([first, last] if reference else [first+b' '+last]):
                page.insert_text((343, 70), 'fff', fontname='U', fontsize=13)
                at = page.get_contents()[-1]
                y = (18 if bottom else 430)-26*line
                pdf.update_stream(at, f'BT /U 13 Tf 343 {y} Td ['.encode()+codes+b'] TJ ET')
            page.draw_rect((25, 115, 380, 116), color=None, fill=(0, 0, 0))
            if obstacle:
                page.draw_rect((343, 90, 375, 92), color=None, fill=(0, 0, 0))
            page.insert_text((30, 180), 'Control', fontname='helv', fontsize=10)
        pdf.save(path, garbage=4, deflate=True)


@pytest.mark.parametrize('edges', [False, True])
def test_wrapped_vvar_two_cycles(tmp_path, edges):
    from io import BytesIO

    import opendoc_model as od

    from opendoc_formats.pdf_font_coordinates import with_pdf_font_coordinates

    raw = _vertical_program()
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    source = tmp_path/'source.pdf'
    _wrapped_source(source, raw, edges=edges)
    model = read_document(source).document
    snapshot = od.document_to_json(model)
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    edited = with_pdf_font_coordinates(model, key, {'wght': 900})
    assert od.document_to_json(model) == snapshot
    with TTFont(BytesIO(raw), recalcTimestamp=False) as font:
        del font['VVAR']
        pinned = instantiateVariableFont(font, {'wght': 900})
        pinned['vmtx'].metrics['f'] = (1120, 140)
        pinned['VORG']['f'] = 840
        out = BytesIO()
        pinned.save(out)
    reference = tmp_path/'expected.pdf'
    _wrapped_source(reference, out.getvalue(), reference=True, edges=edges)
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    path = tmp_path/'wrapped.pdf'
    assert write_document(edited, path, options=gate).success
    with fitz.open(reference) as expected, fitz.open(source) as before:
        for cycle in range(2):
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            path = transport.with_suffix('.pdf')
            assert write_document(read_document(transport).document, path, options=gate).success
            with fitz.open(path) as output:
                for a, b in zip(expected, output, strict=True):
                    traces = b.get_texttrace()
                    assert len(traces) == 3 and traces[1]['chars'][0][2] == (343, 96)
                    if edges:
                        first, last = [s.split(b']', 1)[0].split() for s in b.read_contents().split(b'[')[1:3]]
                        assert list(map(float, first[:2])) == [-55.5, 15]
                        assert first[-1].endswith(b'>') and last[0].startswith(b'<')
                        assert list(map(float, last[1:3])) == [25.25, -10.25]
                        assert list(map(float, last[-2:])) == [42, -7.5]
                    assert [c[:2] for t in traces for c in t['chars']] == [
                        c[:2] for t in before[b.number].get_texttrace() for c in t['chars']]
                    program = output.extract_font(next(row[0] for row in b.get_fonts() if row[2] == 'Type0'))[3]
                    assert program == out.getvalue()
                    with TTFont(BytesIO(program)) as pinned:
                        assert pinned['vmtx'].metrics['f'] == (1120, 140)
                        assert pinned['VORG']['f'] == 840 and 'VVAR' not in pinned
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_texttrace() == traces
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('case', ['bottom', 'obstacle'])
def test_wrapped_line_needs_space(tmp_path, case):
    import opendoc_model as od

    from opendoc_formats.pdf_font_coordinates import with_pdf_font_coordinates

    path = tmp_path/'source.pdf'
    _wrapped_source(path, _vertical_program(), bottom=case == 'bottom', obstacle=case == 'obstacle')
    model = read_document(path).document
    snapshot = od.document_to_json(model)
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError, match='continuation|overlap'):
        with_pdf_font_coordinates(model, key, {'wght': 900})
    assert od.document_to_json(model) == snapshot


@pytest.mark.parametrize('which', ['all', 'bottom', 'origin', 'top', 'implicit', 'conflict'])
def test_vertical_metric_maps(which):
    from io import BytesIO

    from opendoc_formats.fonts import instantiate_cff2
    from opendoc_formats.fonts.cff2_instance import check_vvar

    raw = _vertical_program()
    from fontTools.ttLib import TTFont
    from fontTools.varLib import builder

    with TTFont(BytesIO(raw)) as font:
        original = font.getTableData('VVAR')
        for bad in (original[:-1], original[:20]+b'\xff'*4+original[24:], original[:4]+bytes(4)+original[8:]):
            with pytest.raises(ValueError):
                check_vvar(bad, 1, 5)
        table = font['VVAR'].table
        if which == 'conflict':
            table.VOrgMap = table.BsbMap
        elif which == 'implicit':
            table.AdvHeightMap = None
            table.VarStore.VarData = [builder.buildVarData([0], [[0], [120], [0], [0], [0], [40], [80]])]
            table.TsbMap = table.VOrgMap = builder.buildVarIdxMap([0, 5, 0, 0, 0], font.getGlyphOrder())
            table.BsbMap = builder.buildVarIdxMap([0, 6, 0, 0, 0], font.getGlyphOrder())
        elif which != 'all':
            if which != 'bottom':
                table.BsbMap = None
            if which != 'top':
                table.TsbMap = None
            if which != 'origin':
                table.VOrgMap = None
        out = BytesIO()
        font.save(out)
    if which == 'conflict':
        with pytest.raises(ValueError):
            instantiate_cff2(out.getvalue(), {'wght': 650})
        return
    with TTFont(BytesIO(instantiate_cff2(out.getvalue(), {'wght': 650}))) as pinned:
        assert pinned['vmtx'].metrics['f'] == (1060, 120)
        assert pinned['VORG']['f'] == 820
        assert pinned['vmtx'].metrics['i'] == (1000, 100)
        assert pinned['VORG']['i'] == 800


def test_wrap_multiple_lines_and_protected_boundaries():
    from opendoc_formats.writers.pdf_fixed_wrap import _lines

    codes = b''.join(i.to_bytes(2, 'big') for i in range(1, 9))
    trace = {'dir': (1., 0.), 'bidi_lvl': 0,
             'chars': [(ord(c), i+1, (10*i, 0), (10*i, 0, 10*i+10, 10)) for i, c in enumerate('ff ff ff')]}
    paint = ('text', ('Own', 10), (0, 100), (0, 0, 0))
    lines = _lines((*paint, (codes,)), trace, 32)
    assert [line[2] for line in lines] == [(0, 100), (0, 80), (0, 60)]
    assert b''.join(line[4][0] for line in lines) == codes
    with pytest.raises(ValueError):
        _lines((*paint, (codes[:6], -10., codes[6:])), trace, 32)
    trace['chars'][2] = (160, *trace['chars'][2][1:])
    with pytest.raises(ValueError):
        _lines((*paint, (codes,)), trace, 32)
