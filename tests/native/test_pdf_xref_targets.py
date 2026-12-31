"""Separate physical section identity from a usable xref record."""

import json

import pytest

from tests.native.test_pdf_object_streams import custom_stream_pdf
from tests.native.test_pdf_xref_state import latest
from tools.pdf_xref_targets import REPORT, check, native, summarize


def test_missing_self_keeps_syntax_but_not_ownership():
    data = custom_stream_pdf(members=[b'<< /Ref 6 0 R /Text (6 0 R) /Other 6 1 R >>'])[0]
    offset = latest(data)
    syntax = [[4, 0, 7, 6, 0]]
    assert native(data) == (syntax, [[7, 6, 0, offset]])
    start = data.index(b'stream\n', offset)+7+5*7
    assert native(data[:start]+bytes(7)+data[start+7:]) == (syntax, [])


def test_qpdf_and_formats_agree_on_exact_stream_extent():
    pytest.importorskip('pikepdf')
    data = custom_stream_pdf(members=[b'<< /Ref 6 0 R >>'])[0]
    from tests.native.test_pdf_extends import xref

    page = b'3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 1 1] /Resources <<>> >>\nendobj\n'
    offset = latest(data)
    data, _ = xref(data+page, 10, {3: (1, len(data), 0)}, previous=offset)
    data = data.replace(b'/Info 100 0 R', b'/Info 7 0 R  ').replace(b'/Size 101', b'/Size 11 ')
    result = check(data)
    assert result['active'] == [[7, 6, 0, offset]]
    verified, = result['verified']
    assert verified['hit']['offset'] == verified['stream_revision'] == offset
    assert verified['encoded_start'] == data.index(b'stream\n', offset)+7


def test_search_excludes_baseline_collections_and_repeated_states():
    row = dict(path='file', qpdf='no-members', native='parsed', prefixes={}, omitted=0)
    with pytest.raises(ValueError, match='repeated collection'):
        summarize([({'repo': 'QPDF/QPDF'}, {})])
    prefix = dict(qpdf='no-members', native='parsed')
    states = {'a': row, 'b': dict(row, prefixes={'a': prefix, 'c': prefix})}
    report = summarize([({'repo': 'one/a'}, states), ({'repo': 'two/b'}, states)])
    assert report['originals']['unique'] == 2 and report['prefixes']['unique'] == 1


def test_pinned_extra_collections():
    report = json.loads(REPORT.read_bytes())
    assert report['sources'] and all(len(s['inventory']) == 64 and len(s['commit']) == 40 for s in report['sources'])
    for group in ('originals', 'prefixes'):
        rows = report[group]
        assert sum(rows['native'].values()) == sum(rows['qpdf'].values()) == rows['unique']
        assert rows['both'] <= min(rows['native']['parsed'], rows['qpdf']['checked'])
