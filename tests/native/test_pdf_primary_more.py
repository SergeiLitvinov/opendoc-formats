import hashlib
import json
from collections import Counter

import pytest

from tests.native.test_pdf_primary_xref_length import base, primary
from tools.pdf_length_search import blob_id
from tools.pdf_primary_more import REPORT, backward, classify, combine, independent, manifest


def test_archived_and_individual_bytes_are_excluded_once():
    data = primary(base())
    key = hashlib.sha256(data).hexdigest()
    entry = ('test.pdf', blob_id(data), classify(data))
    sources = [('example/repo', 'commit', {key: entry})]
    original = combine({entry[1]}, sources, {key: entry})
    assert original['excluded'] == [key] and not original['result']['counts']
    report = combine(set(), sources, {key: entry})
    assert report['result']['counts'] == {'primary': 1}
    stream, = backward(report['result']['evidence'][key])
    assert stream['kind'] == 'indirect' and stream['owner_checked']


def test_independent_check_uses_original_revision_bytes():
    pytest.importorskip('pikepdf')
    source = primary(base())
    source = source.replace(b'endobj\nstartxref', b'endobj\n%iText\n% line two\nstartxref')
    data = primary(source, 26).replace(b'/Length 23 0 R', b'/Length 14    ')
    row = classify(data)
    assert len(backward(row)) == 2
    assert independent(data, row) == 'checked-prefix'
    backward(row)[-1]['prev'] += 1
    assert independent(data, row) == 'mismatch'


def test_additional_primary_search_manifest():
    report = json.loads(REPORT.read_bytes())
    result = report['result']
    evidence = result['evidence']
    assert set(evidence).isdisjoint(manifest())
    assert set(evidence).isdisjoint(report['excluded'])
    assert set(evidence) == set(report['paths'])
    assert set(report['independent']) == {k for k, row in evidence.items() if backward(row)}
    assert 'changed' not in report['independent'].values()
    assert sum(len(backward(row)) for row in evidence.values()) == result['links']['backward']
    assert Counter(s['kind'] for row in evidence.values() for s in row.get('streams', [])) == result['lengths']
