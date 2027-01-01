"""Checked active catalog, including metadata from incremental updates."""

import opendoc_model as od
import pymupdf
import pytest

from opendoc_formats import ImportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed import _source_pages
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from tests.writers.test_pdf_fixed_revisions import _cycles, original
from tests.writers.test_pdf_structure import GATE

XMP = '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><!--Ω--></rdf:RDF>'
OPTIONS = ImportOptions(pdf_fixed_layout=True)


def fixture(path, packet=XMP, form='<</Fields []>>'):
    original(path)
    with pymupdf.open(path) as pdf:
        pdf.set_metadata({'title': 'Control', 'author': 'Removed'})
        pdf.set_xml_metadata(XMP.replace('Ω', 'Removed'))
        pdf.saveIncr()
    with pymupdf.open(path) as pdf:
        pdf.set_metadata({'title': 'Control', 'author': '', 'creationDate': 'D:20240101'})
        info = int(pdf.xref_get_key(-1, 'Info')[1].split()[0])
        pdf.xref_set_key(info, 'Company', '(Control)')
        pdf.set_xml_metadata(packet)
        root = pdf.pdf_catalog()
        pdf.xref_set_key(root, 'AcroForm', form)
        pdf.xref_set_key(root, 'Lang', '(en-US)')
        pdf.xref_set_key(root, 'PageLayout', '/OneColumn')
        pdf.xref_set_key(root, 'ViewerPreferences', '<</DisplayDocTitle false>>')
        pdf.saveIncr()


def test_catalog(tmp_path):
    path = tmp_path/'source.pdf'
    fixture(path)
    with pymupdf.open(path) as pdf:
        assert pdf.version_count == 3 and not pdf.metadata['author']
    _cycles(path, original, 30, 0, OPTIONS)
    for cycle in range(2):
        with pymupdf.open(tmp_path/f'cycle{cycle}.pdf') as pdf:
            assert not pdf.metadata['author']
            assert pdf.xref_stream(pdf.xref_xml_metadata()) == XMP.encode()
            assert pdf.xref_get_key(-1, 'Info/Company') == ('string', 'Control')
            root = pdf.pdf_catalog()
            assert pdf.xref_get_key(root, 'Lang') == ('string', 'en-US')
            assert pdf.xref_get_key(root, 'AcroForm/Fields') == ('array', '[]')
            assert pdf.xref_get_key(root, 'PageLayout') == ('name', '/OneColumn')
            assert pdf.xref_get_key(root, 'ViewerPreferences/DisplayDocTitle') == ('bool', 'false')


def test_metadata_edit(tmp_path):
    path = tmp_path/'source.pdf'
    fixture(path)
    model = read_document(path, options=OPTIONS).document
    model.metadata['title'] = 'Changed'
    target = tmp_path/'edited.pdf'
    result = write_document(model, target, options=GATE)
    assert not result.success and not target.exists()
    assert any('synchronize edited /Title' in issue.message for issue in result.issues), result.issues


@pytest.mark.parametrize(('packet', 'reason'), [
    ('<!DOCTYPE x>'+XMP, 'DTD'), ('<root/>', 'root'), (XMP*2, 'invalid XMP'),
    ('<?xml version="1.0" encoding="ISO-8859-1"?>'+XMP, 'UTF-8'),
    (XMP.replace('<!--Ω-->', '<a>'*500+'</a>'*500), 'budget'),
    (XMP+' '*1048576, 'limit'),
], ids=['doctype', 'root', 'duplicate', 'encoding', 'depth', 'size'])
def test_bad_metadata(tmp_path, packet, reason):
    path = tmp_path/'bad.pdf'
    fixture(path, packet)
    with pytest.raises(RevisionError, match=reason):
        _source_pages(path.read_bytes(), od.DocumentLimits(), catalog_data=[])


@pytest.mark.parametrize('fields', ['/Fields [<<>>]', '/Fields [] /AA <<>>', '/Fields [] /XFA ()',
                                    '/Fields [] /DA (q Q)'])
def test_form(tmp_path, fields):
    path = tmp_path/'bad.pdf'
    fixture(path, form=f'<<{fields}>>')
    with pytest.raises(RevisionError, match='AcroForm|appearance'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), catalog_data=[])


@pytest.mark.parametrize('differences', ['65 /A /B 98 /b', '255 /A /B', '65 /A 65 /B', '65', '/A'])
def test_shared_form_encoding(tmp_path, differences):
    path = tmp_path/'form.pdf'
    fixture(path)
    with pymupdf.open(path) as pdf:
        ref = pdf.get_new_xref()
        pdf.update_object(ref, f'<</Type /Encoding /Differences [{differences}]>>')
        pdf.xref_set_key(pdf.pdf_catalog(), 'AcroForm',
                         f'<</Fields [] /DA (/Helv 0 Tf 0 g) /DR <</Encoding <</PDFDocEncoding {ref} 0 R>>'
                         f'/Font <</Helv <</Type /Font /Subtype /Type1 /Name /Helv /BaseFont /Helvetica '
                         f'/Encoding {ref} 0 R>> /ZaDb <</Type /Font /Subtype /Type1 /Name /ZaDb '
                         '/BaseFont /ZapfDingbats>>>>>>>>')
        pdf.saveIncr()
    if differences == '65 /A /B 98 /b':
        _cycles(path, original, 30, 0, OPTIONS)
        for cycle in range(2):
            with pymupdf.open(tmp_path/f'cycle{cycle}.pdf') as pdf:
                root = pdf.pdf_catalog()
                encoding = pdf.xref_get_key(root, 'AcroForm/DR/Encoding/PDFDocEncoding')
                assert encoding[0] == 'xref' and encoding == pdf.xref_get_key(root, 'AcroForm/DR/Font/Helv/Encoding')
    else:
        with pytest.raises(RevisionError, match='form glyph|character index'):
            _source_pages(path.read_bytes(), od.DocumentLimits(), catalog_data=[])
