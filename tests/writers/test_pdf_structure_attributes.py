"""C-PDF-02: check structure attributes independently in the serialized PDF."""

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import read_document, write_document
from tests.writers.test_pdf_structure import GATE, tagged


def example(path, mode):
    base = path.with_name('before.pdf')
    tagged(base)
    with fitz.open(base) as pdf:
        def new(value):
            ref = pdf.get_new_xref()
            pdf.update_object(ref, value)
            return ref

        def key(ref, field):
            return pdf.xref_get_key(ref, field)[1]

        root = int(key(pdf.pdf_catalog(), 'StructTreeRoot').split()[0])
        parent = int(key(root, 'K').split()[0])
        a, b = map(int, key(parent, 'K')[1:-1].split()[::3])
        list_mode = mode == 'list'
        layout = new('<</O/Layout/TextAlign/Center/Padding [1 2 3 4]/Color [0 .5 1]>>')
        classes = new(f'<</Cell#20style [{layout} 0 R <</O/Layout/LineHeight 14.5>>]/Common <</O/Layout/SpaceBefore 6>>>>')
        pdf.xref_set_key(root, 'ClassMap', f'{classes} 0 R')
        pdf.xref_set_key(parent, 'S', '/L' if list_mode else '/Table')
        if list_mode:
            pdf.xref_set_key(parent, 'A', '<</O/List/ListNumbering/UpperRoman>>')
        else:
            pdf.xref_set_key(parent, 'A', '<</O/Table/Summary (Prices)>>')
        rows = []
        for i, leaf in enumerate((a, b)):
            role = 'LBody' if list_mode else ('TH', 'TD')[i]
            row_type = 'LI' if list_mode else 'TR'
            row = new(f'<</Type/StructElem/S/{row_type}/P {parent} 0 R/K {leaf} 0 R>>')
            rows.append(row)
            pdf.xref_set_key(leaf, 'P', f'{row} 0 R')
            pdf.xref_set_key(leaf, 'S', '/'+role)
            pdf.xref_set_key(leaf, 'R', '2')
            pdf.xref_set_key(leaf, 'C', '[/Common 0 /Cell#20style 1]')
            pdf.xref_set_key(leaf, 'ID', '(heading)' if i == 0 else '(cell)')
            attrs = '<</O/Layout/BBox [20 400 240 460]/TextIndent -4.25>>'
            if not list_mode:
                table = '/Scope /Column' if not i else '/Headers [(heading)]/RowSpan 1/ColSpan 2'
                obj = new(f'<</O/Table{table}>>')
                attrs = f'[{obj} 0 R 1 {attrs} 2]'
            pdf.xref_set_key(leaf, 'A', attrs)
        pdf.xref_set_key(parent, 'K', f'[{rows[0]} 0 R {rows[1]} 0 R]')
        left = new(f'<</Limits [(cell)(cell)]/Names [(cell) {b} 0 R]>>')
        right = new(f'<</Limits [(heading)(heading)]/Names [(heading) {a} 0 R]>>')
        ids = new(f'<</Kids [{left} 0 R {right} 0 R]>>')
        pdf.xref_set_key(root, 'IDTree', f'{ids} 0 R')
        if mode in ('alias', 'bad-alias'):
            pdf.xref_set_key(root, 'RoleMap', '<</ColumnTitle /TH>>')
            pdf.xref_set_key(a, 'S', '/ColumnTitle')
            identifier = 'cell' if mode == 'bad-alias' else 'heading'
            pdf.xref_set_key(classes, 'Assigned', f'<</O/Table/Headers [({identifier})]>>')
            pdf.xref_set_key(b, 'C', '[/Assigned 0 /Cell#20style 1]')
            pdf.xref_set_key(b, 'A', '<</O/Layout/BBox [20 400 240 460]/TextIndent -4.25>>')
        faults = {
            'class': (a, 'C', '/Unknown'),
            'revision': (a, 'R', '0'),
            'order': (b, 'C', '[1 /Common]'),
            'duplicate': (b, 'ID', '(heading)'),
            'wrong': (right, 'Names', f'[(heading) {b} 0 R]'),
            'limits': (left, 'Limits', '[(cell)(z)]'),
            'cycle': (ids, 'Kids', f'[{ids} 0 R]'),
            'headers': (b, 'A', '<</O/Table/Headers [(unknown)]>>'),
            'ordinary': (a, 'S', '/TD'),
            'self': (b, 'A', '<</O/Table/Headers [(cell)]>>'),
            'unrelated': (rows[1], 'S', '/Table'),
            'owner': (b, 'A', '<</O/Custom/Font /X>>'),
            'action': (layout, 'Action', '<</S/JavaScript>>'),
            'span': (b, 'A', '<</O/Table/ColSpan 0>>'),
            'boolean': (b, 'A', '<</O/Table/RowSpan true>>'),
            'bbox': (b, 'A', '<</O/Layout/BBox [55 0 1 4]>>'),
            'channels': (layout, 'Color', '[0 1 2]'),
        }
        if mode in faults:
            pdf.xref_set_key(*faults[mode])
        pdf.save(path, deflate=True)


@pytest.mark.parametrize('mode', ['table', 'list', 'alias'])
def test_attribute_cycles(tmp_path, mode):
    source = path = tmp_path/'tagged.pdf'
    example(path, mode)
    with fitz.open(source) as original:
        for i in range(2):
            model = read_document(path).document
            assert 'pdf_structure_digest' in od.get_integration(model).extra
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(model, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                def key(ref, field):
                    return output.xref_get_key(ref, field)[1]

                root = int(key(output.pdf_catalog(), 'StructTreeRoot').split()[0])
                parent = int(key(root, 'K')[1:].split()[0])
                rows = key(parent, 'K')[1:-1].split()[::3]
                header, cell = (int(key(int(r), 'K')[1:].split()[0]) for r in rows)
                assert key(root, 'IDTree/Names') == f'[(cell){cell} 0 R(heading){header} 0 R]'
                assert key(header, 'ID') == 'heading' and key(cell, 'ID') == 'cell'
                name = 'Assigned' if mode == 'alias' else 'Common'
                assert key(cell, 'C') == f'[/{name} 0/Cell#20style 1]'
                assert key(cell, 'R') == '2'
                classes = key(root, 'ClassMap')
                assert '/Cell#20style[' in classes and '/Padding[1 2 3 4]' in classes and '/LineHeight 14.5' in classes
                assert '/BBox[20 400 240 460]' in key(cell, 'A') and '/TextIndent -4.25' in key(cell, 'A')
                if mode == 'table':
                    assert key(parent, 'A/Summary') == 'Prices'
                    assert '/Scope/Column' in key(header, 'A')
                    assert '/Headers[(heading)]/RowSpan 1/ColSpan 2>>1' in key(cell, 'A')
                elif mode == 'alias':
                    assert key(header, 'S') == '/ColumnTitle'
                    assert key(root, 'RoleMap/ColumnTitle') == '/TH'
                    assert key(root, 'ClassMap/Assigned/Headers') == '[(heading)]'
                else:
                    assert key(parent, 'A/ListNumbering') == '/UpperRoman'
                for a, b in zip(original, output, strict=True):
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('mode', ['class', 'revision', 'order', 'duplicate', 'wrong', 'limits', 'cycle',
                                  'headers', 'ordinary', 'self', 'unrelated', 'bad-alias',
                                  'owner', 'action', 'span', 'boolean', 'bbox', 'channels'])
def test_unsupported_attributes_are_diagnosed(tmp_path, mode):
    source, output = tmp_path/'bad.pdf', tmp_path/'out.pdf'
    example(source, mode)
    model = read_document(source).document
    assert 'pdf_structure_digest' not in od.get_integration(model).extra
    report = write_document(model, output, options=GATE)
    assert not report.success and not output.exists()
    assert any(issue.feature == 'pdf.catalog' for issue in report.issues)


def test_attribute_budget_on_reused_dictionary():
    from opendoc_formats.native.pdf_structure_attributes import AttributeReader
    from opendoc_formats.native.pdf_syntax import Name, Reference

    ref = Reference(10, 0)
    reader = AttributeReader({ref: {'O': Name('Layout'), 'Padding': [1, 2, 3, 4]}}, {}, 13)
    assert reader.read({'A': ref}) is not None
    with pytest.raises(ValueError):
        reader.read({'A': ref})
