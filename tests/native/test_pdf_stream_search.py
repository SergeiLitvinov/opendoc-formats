"""Original-file search controls stay separate from the pinned evidence."""

import json

import pytest

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.errors import InvalidDocumentError
from tests.native.test_pdf_stream_ownership import custom_stream_pdf, latest, xref
from tools.pdf_stream_search import INDEX, MARKER, REPORT, assess, earlier, summarize


def test_pointer_into_second_digit_does_not_alias_another_object():
    base = custom_stream_pdf(members=[b'[6 0 R]'])[0]
    data, offset = xref(base, 35, {}, previous=latest(base))
    inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True)
    broken = data.replace(f'startxref\n{offset}'.encode(), f'startxref\n{offset+1}'.encode())
    with pytest.raises(InvalidDocumentError, match='splits an object number'):
        inspect_binary(broken, pdf_source=True, pdf_decode_xrefs=True)


def test_search_detects_both_kinds_and_preserves_earlier_prefix():
    pytest.importorskip('pikepdf')
    base = custom_stream_pdf(members=[b'<< /Ref 20 0 R /X 6 0 R >>', b'6'])[0]
    extra = b'3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] /Resources <<>> >>\nendobj\n'
    content = b'20 0 obj\n<< /Length 8 0 R >>\nstream\n77 0 R\nendstream\nendobj\n'
    records = {3: (1, len(base), 0), 20: (1, len(base+extra), 0)}
    data, _ = xref(base+extra+content, 10, records, previous=latest(base))
    data = data.replace(b'/Info 100 0 R', b'/Info 7 0 R  ').replace(b'/Size 101', b'/Size 21 ')
    assert list(earlier(data)) == [base]
    row = assess(data)
    assert row['status'] == 'checked'
    by_kind = {h['kind']: (h, p) for h, p in zip(row['hits'], row['physical'], strict=True)}
    length, observed = by_kind['length']
    assert length['member'] == [8, 0] and length['slot'] == 1
    assert observed['encoded_end']-observed['encoded_start'] == 6
    assert observed['length_revision'] == latest(base)
    assert observed['stream_revision'] == latest(data)
    target, observed = by_kind['xref']
    assert target['member'] == [7, 0] and target['stream'] == [6, 0]
    assert observed['role'] == 'primary' and observed['stream_revision'] == latest(base)


def test_search_distinguishes_literal_references_and_deduplicates_originals():
    pytest.importorskip('pikepdf')
    assert MARKER.search(b'/#4fb#6ASt#6d')
    base = custom_stream_pdf(members=[b'<< /Text (6 0 R) >>'])[0]
    row = assess(base)
    assert not row['hits']
    collection = ({'repo': 'test', 'inventory': 'a'}, {'digest': dict(row, prefixes={})})
    assert summarize([collection, collection])['unique_marked'] == 1


def test_prefix_sampling_keeps_both_endpoints_and_excludes_current():
    base = custom_stream_pdf(members=[b'[6 0 R]'])[0]
    data = base
    for number in range(10, 50):
        previous = data
        data, _ = xref(data, number, {}, previous=latest(data))
    omitted = []
    prefixes = list(earlier(data, omitted))
    assert omitted == [8] and len(set(prefixes)) == 32
    assert prefixes[0] == base and prefixes[-1] == previous


def test_stream_search_evidence_matches_pinned_collections():
    report = json.loads(REPORT.read_bytes())
    sources = {s['repo']: s['inventory'] for s in json.loads(INDEX.read_bytes())['sources']}
    assert all(sources[s['repo']] == s['inventory'] for s in report['sources'])
    assert sum(report['status'].values()) == report['unique_marked']
    assert any('length_revision' in result for row in report['candidates'] for result in row.get('physical', []))
    for row in report['candidates']:
        if 'physical' in row:
            assert len(row['hits']) == len(row['physical'])
            assert all(p['encoded_start'] >= h['offset'] and p['encoded_end'] >= p['encoded_start']
                       for h, p in zip(row['hits'], row['physical'], strict=True))
