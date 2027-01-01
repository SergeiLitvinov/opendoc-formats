"""Color profiles must survive as native ICCBased resources and verified operators."""

import struct

import opendoc_model as od
import pymupdf as fitz
import pytest
from PIL import ImageCms

from opendoc_formats import ImportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed import _source_pages
from opendoc_formats.native.pdf_fixed_icc import Ink, profile
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from tests.writers.test_pdf_fixed_revisions import _cycles
from tests.writers.test_pdf_neutral import original


def rgb():
    return ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()


def source(path, data, program):
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='helv')
        resources = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
        ref = pdf.get_new_xref()
        pdf.update_object(ref, '<</N 3>>')
        pdf.update_stream(ref, data)
        pdf.xref_set_key(resources, 'ColorSpace', f'<</Source [/ICCBased {ref} 0 R]>>')
        contents = pdf.get_new_xref()
        pdf.update_object(contents, '<<>>')
        pdf.update_stream(contents, program)
        pdf.xref_set_key(page.xref, 'Contents', f'{contents} 0 R')
        pdf.save(path)


PROGRAM = (b'/Source cs 0.212 0.373 0.569 scn BT /helv 12 Tf 30 430 Td (Control) Tj ET\n'
           b'q 0.4 0.5 0.6 sc 25 424 335 1 re f* Q 25 420 335 1 re f\n')


def test_two_cycles_and_saved_fill_state(tmp_path):
    path = tmp_path/'source.pdf'
    data = rgb()
    source(path, data, PROGRAM)
    _cycles(path, original, 30, 0, ImportOptions(pdf_fixed_layout=True))
    for i in range(2):
        result = tmp_path/f'cycle{i}.pdf'
        operations = _source_pages(result.read_bytes(), od.DocumentLimits(), edges=True)[0][2]
        assert operations[0][3] == operations[2][2] == Ink(profile(data, 3), (.212, .373, .569))
        assert operations[1][2] == Ink(profile(data, 3), (.4, .5, .6))
        with fitz.open(result) as pdf:
            assert sum(pdf.xref_stream(n) == data for n in range(1, pdf.xref_length()) if pdf.xref_is_stream(n)) == 1


@pytest.mark.parametrize('fault', ['size', 'magic', 'channels', 'directory', 'overlap', 'short', 'duplicate'])
def test_invalid_profile(fault):
    data = bytearray(rgb())
    if fault == 'size':
        data[3] ^= 1
    elif fault == 'magic':
        data[36] = 0
    elif fault == 'channels':
        data[16:20] = b'GRAY'
    elif fault == 'directory':
        struct.pack_into('>I', data, 128, 999)
    elif fault == 'overlap':
        struct.pack_into('>I', data, 148, int.from_bytes(data[136:140])+4)
    elif fault == 'short':
        struct.pack_into('>I', data, 140, 3)
    else:
        data[144:148] = data[132:136]
    with pytest.raises(RevisionError, match='PDF ICC'):
        profile(bytes(data), 3)


@pytest.mark.parametrize('bad', [b'/Source cs 0 scn', b'/Unknown cs 0 0 0 scn',
                                 b'/Source cs 0 0 2 sc', b'0 0 0 scn', b'/Source cs /Pattern scn'])
def test_invalid_fill_state(tmp_path, bad):
    path = tmp_path/'bad.pdf'
    source(path, rgb(), bad+b' 25 424 335 1 re f')
    with pytest.raises(ValueError, match='PDF'):
        _source_pages(path.read_bytes(), od.DocumentLimits())


def test_modified_fill_fails_atomically(tmp_path):
    path = tmp_path/'source.pdf'
    source(path, rgb(), PROGRAM)
    model = read_document(path, options=ImportOptions(pdf_fixed_layout=True)).document
    vector = next(r for r in model.resources.values() if r.media_type == 'application/pdf+vector')
    vector.properties['fill'] = od.ColorValue.from_srgb_components(1, 0, 0).to_dict()
    output = tmp_path/'output.pdf'
    output.write_bytes(b'previous')
    report = write_document(model, output)
    assert not report.success and output.read_bytes() == b'previous'
