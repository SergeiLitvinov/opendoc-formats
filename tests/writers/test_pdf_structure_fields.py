"""C-PDF-02: inert PrintField and UserProperties data in tagged pages."""

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import read_document, write_document
from tests.writers.test_pdf_structure import GATE, tagged


def fields(path, mode):
    base = path.with_name('before.pdf')
    tagged(base)
    with fitz.open(base) as pdf:
        catalog = pdf.pdf_catalog()
        root = int(pdf.xref_get_key(catalog, 'StructTreeRoot')[1].split()[0])
        parent = int(pdf.xref_get_key(root, 'K')[1].split()[0])
        leaves = list(map(int, pdf.xref_get_key(parent, 'K')[1][1:-1].split()[::3]))
        pdf.xref_set_key(catalog, 'MarkInfo', '<</Marked true/UserProperties true>>')
        item = pdf.get_new_xref()
        pdf.update_object(item, '<</N (Cost)/V 2.75/F (2.75 EUR)/H true>>')
        data = pdf.get_new_xref()
        pdf.update_object(data, f'[{item} 0 R <</N (Count)/V 1>> <</N (Yes)/V true>>'
                                ' <</N (Unit)/V /A#2FB/H false>> <</N (Note)/V <FEFF04100411>>>]')
        attrs = f'<</O/UserProperties/P {data} 0 R>>'
        if mode == 'class':
            pdf.xref_set_key(root, 'ClassMap', f'<</Details {attrs}>>')
            pdf.xref_set_key(parent, 'C', '/Details')
        else:
            pdf.xref_set_key(parent, 'A', attrs)
        for i, leaf in enumerate(leaves):
            pdf.xref_set_key(leaf, 'S', '/Form')
            role = ('pb', 'tv')[i] if mode == 'buttons' else ('cb', 'rb')[i]
            state = '' if mode == 'buttons' else '/checked /'+('neutral', 'off')[i]
            pdf.xref_set_key(leaf, 'A', f'<</O/PrintField/Role /{role}{state}/Desc (Control {i})>>')
        if mode in ('alias', 'wrong-class'):
            pdf.xref_set_key(root, 'RoleMap', '<</Input /Form>>')
            pdf.xref_set_key(root, 'ClassMap', '<</Field <</O/PrintField/Role/cb/checked/on/Desc (Class)>>>>')
            pdf.xref_set_key(leaves[0], 'S', '/Input' if mode == 'alias' else '/P')
            pdf.xref_set_key(leaves[0], 'C', '/Field')
            pdf.xref_set_key(leaves[0], 'A', '<</O/Layout/Width 44>>')
        faults = {
            'wrong-role': (leaves[0], 'S', '/P'),
            'flag': (catalog, 'MarkInfo', '<</Marked true/UserProperties false>>'),
            'numeric': (catalog, 'MarkInfo', '<</Marked true/UserProperties 1>>'),
            'missing': (catalog, 'MarkInfo', '<</Marked true>>'),
            'role': (leaves[0], 'A', '<</O/PrintField/Role/other>>'),
            'state': (leaves[0], 'A', '<</O/PrintField/Role/pb/checked/on>>'),
            'action': (leaves[1], 'A', '<</O/PrintField/Role/tv/AA<<>>>>'),
            'hidden': (item, 'H', '1'),
            'formatted': (item, 'F', '/Name'),
            'nested': (item, 'V', '<</S/JavaScript/JS (ignored)>>'),
            'cycle': (item, 'V', f'{item} 0 R'),
            'key': (item, 'AA', '<<>>'),
        }
        if mode in faults:
            pdf.xref_set_key(*faults[mode])
        pdf.save(path, deflate=True)


@pytest.mark.parametrize('mode', ['direct', 'class', 'buttons', 'alias'])
def test_property_types_in_both_generations(tmp_path, mode):
    source = path = tmp_path/'source.pdf'
    fields(source, mode)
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

                catalog = output.pdf_catalog()
                assert output.xref_get_key(catalog, 'MarkInfo/UserProperties') == ('bool', 'true')
                assert key(catalog, 'AcroForm') == 'null'
                root = int(key(catalog, 'StructTreeRoot').split()[0])
                parent = int(key(root, 'K')[1:].split()[0])
                if mode == 'class':
                    assert key(parent, 'C') == '/Details'
                    data = key(root, 'ClassMap/Details/P')
                else:
                    data = key(parent, 'A/P')
                assert '/N(Cost)/V 2.75/F(2.75 EUR)/H true' in data
                assert '/N(Count)/V 1' in data and '/N(Yes)/V true' in data
                assert '/N(Unit)/V/A#2FB/H false' in data and 'FEFF04100411' in data.upper()
                roles = ('pb', 'tv') if mode == 'buttons' else ('cb', 'rb')
                for j, leaf in enumerate(key(parent, 'K')[1:-1].split()[::3]):
                    if mode == 'alias' and j == 0:
                        assert key(int(leaf), 'C') == '/Field' and key(int(leaf), 'S') == '/Input'
                        assert key(root, 'ClassMap/Field/checked') == '/on'
                        assert key(root, 'ClassMap/Field/Role') == '/cb'
                        continue
                    assert key(int(leaf), 'A/Role') == '/'+roles[j]
                    assert key(int(leaf), 'A/Desc') == f'Control {j}'
                    state = 'null' if mode == 'buttons' else ('/neutral', '/off')[j]
                    assert key(int(leaf), 'A/checked') == state
                for a, b in zip(original, output, strict=True):
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images() and not list(b.widgets())
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('mode', ['flag', 'numeric', 'missing', 'role', 'state', 'action', 'hidden', 'formatted',
                                  'nested', 'cycle', 'key', 'wrong-role', 'wrong-class'])
def test_invalid_property_or_field(tmp_path, mode):
    source, output = tmp_path/'source.pdf', tmp_path/'out.pdf'
    fields(source, mode)
    model = read_document(source).document
    assert 'pdf_structure_digest' not in od.get_integration(model).extra
    report = write_document(model, output, options=GATE)
    assert not report.success and not output.exists()
    assert any(issue.feature == 'pdf.catalog' for issue in report.issues)


def test_numeric_substitution_in_rebuilt_property_is_rejected(tmp_path, monkeypatch):
    from opendoc_formats.writers import pdf_structure

    source, output = tmp_path/'source.pdf', tmp_path/'out.pdf'
    fields(source, 'direct')
    model = read_document(source).document
    attribute = pdf_structure._attribute

    def change_value(value):
        if isinstance(value, dict) and value.get('N') == b'Yes':
            value = {**value, 'V': 1}
        return attribute(value)

    monkeypatch.setattr(pdf_structure, '_attribute', change_value)
    report = write_document(model, output, options=GATE)
    assert not report.success and not output.exists()
    assert any(issue.feature == 'pdf.catalog' for issue in report.issues)


def test_user_property_limits_account_for_shared_entries():
    from opendoc_formats.native.pdf_structure_attributes import AttributeReader
    from opendoc_formats.native.pdf_syntax import Name, Reference

    ref = Reference(10, 0)
    reader = AttributeReader({ref: {'N': b'cost', 'V': b'100'}}, {}, 40)
    reader.bytes_left = 13
    with pytest.raises(ValueError):
        reader.read({'A': {'O': Name('UserProperties'), 'P': [ref, ref]}})
