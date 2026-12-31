"""Verify boundary adjustments independently of visible text metrics."""

import pymupdf as fitz
import pytest

from opendoc_formats import read_document, write_document
from tests.writers.test_pdf_neutral import _unicode_original, original
from tests.writers.test_pdf_structure import GATE, tagged


@pytest.mark.parametrize('mode', ['plain', 'tagged', 'unicode'])
def test_tj_boundaries_survive_two_cycles(tmp_path, mode):
    base = tmp_path/'base.pdf'
    if mode == 'unicode':
        _unicode_original(base, tmp_path/'own.ttf')
    elif mode == 'tagged':
        tagged(base)
    else:
        original(base)
    source = path = tmp_path/'input.pdf'
    with fitz.open(base) as pdf:
        for page in pdf:
            stream = page.get_contents()[0]
            mark = b'/P <</MCID 1>> BDC\n' if mode == 'tagged' else b''
            text = b'<00020003> -25 <00040005>' if mode == 'unicode' else b'(AV) -25 (ATAR)'
            if mark:
                text = b'(AV) -25] TJ [15 (ATAR)'
            font = b'/U' if mode == 'unicode' else b'/helv'
            pdf.update_stream(stream, mark+b'BT '+font+b' 12 Tf 30 430 Td [18.5 -4 '+text+b' 32 -10.5] TJ ET\n'
                              + (b'EMC\n' if mark else b''))
        pdf.save(source)
    with fitz.open(source) as expected:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                for a, b in zip(expected, output, strict=True):
                    parts = b.read_contents().split(b'[', 1)[1].split(b']', 1)[0].split()
                    assert list(map(float, parts[:2])) == [18.5, -4]
                    assert list(map(float, parts[-2:])) == [32, -10.5]
                    assert list(map(float, parts[3:-3])) == ([-25, 15] if mode == 'tagged' else [-25])
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_text('words') == b.get_text('words')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples
