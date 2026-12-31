"""Replacements and re-declarations must remain distinguishable in the corpus search."""

import json

import pytest

from tests.native.test_pdf_compressed_parameters import append, container
from tests.native.test_pdf_extends import xref
from tools.pdf_length_updates import REPORT, inspect_updates, revisions


def original():
    data = bytearray(b'%PDF-1.7\n')
    records = {0: (0, 0, 65535), 7: (2, 4, 0), 8: (2, 4, 1)}
    append(data, records, 1, b'<< /Type /Catalog /Pages 2 0 R >>')
    append(data, records, 2, b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>')
    append(data, records, 3, b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1 1] /Resources <<>> /Contents 5 0 R >>')
    append(data, records, 4, container([(7, b'<< /Ref 5 0 R >>'), (8, b'3')]))
    append(data, records, 5, b'<< /Length 8 0 R >>\nstream\nq Q\nendstream')
    append(data, records, 100, b'<< /Title (Test) >>')
    return xref(data, 10, records)


@pytest.mark.parametrize(('mode', 'expected'), [
    ('new', 'compressed-replacement'), ('same-number', 'compressed-replacement'),
    ('integer', 'uncompressed-replacement'), ('repeat', 'inherited'), ('stream', 'rewritten-stream'),
    ('delimiter', 'changed-extent'),
])
def test_adjacent_states(mode, expected):
    pytest.importorskip('pikepdf')
    base, previous = original()
    data, records = bytearray(base), {}
    if mode == 'new':
        append(data, records, 12, container([(8, b'3')]))
        records[8] = (2, 12, 0)
    elif mode == 'same-number':
        append(data, records, 4, container([(7, b'<< /Ref 5 0 R >>'), (8, b'3')]))
    elif mode == 'repeat':
        records[8] = (2, 4, 1)
    elif mode == 'stream':
        append(data, records, 5, b'<< /Length 8 0 R >>\nstream\nq Q\nendstream')
    else:
        append(data, records, 8, b'4' if mode == 'delimiter' else b'3')
    updated, _ = xref(data, 11, records, previous=previous)
    assert revisions(updated) == [len(base), len(updated)]
    pair, = inspect_updates(updated)['checks']
    assert pair['status'] == expected


def test_missing_intermediate_footer_never_skips_a_revision():
    base, previous = original()
    middle, offset = xref(base, 11, {}, previous=previous)
    data, _ = xref(middle[:-6]+b'      ', 12, {}, previous=offset)
    with pytest.raises(ValueError, match='ambiguous'):
        revisions(data)


def test_pinned_inheritance_evidence():
    report = json.loads(REPORT.read_bytes())
    dss, = [r for r in report['candidates'] if r['path'].endswith('/DSS-2821.pdf')]
    assert len(dss['checks']) == 8
    for pair in dss['checks']:
        assert pair['status'] == 'inherited'
        assert pair['before']['sha256'] == pair['after']['sha256']
        assert pair['before']['provider'] == pair['after']['provider']
