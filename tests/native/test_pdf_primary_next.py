import json
from collections import Counter

import pytest

from tools.pdf_primary_lengths import INDEX, manifest
from tools.pdf_primary_more import backward, combine
from tools.pdf_primary_next import PREVIOUS, REPORT, prior_blobs, sources


def test_second_inventory_excludes_previous_individual_files_and_renamed_blobs():
    key = next(iter(json.loads(PREVIOUS.read_bytes())['individual']))
    rows = {key: ('copy.pdf', 'a', {}), 'other': ('renamed.pdf', 'b', {})}
    report = combine({'b'}, [('example', 'commit', rows)], {}, previous={key})
    assert set(report['excluded']) == {key, 'other'}
    assert not report['result']['counts']


def test_truncated_baseline_is_not_accepted(tmp_path):
    commit = sources()[0]['commit']
    (tmp_path/(commit+'.tree')).write_text(json.dumps(dict(sha=commit, truncated=True, tree=[])))
    with pytest.raises(ValueError, match='incomplete'):
        prior_blobs(tmp_path, {commit: 'tree'})


def test_primary_extension_matches_both_prior_inventories():
    report = json.loads(REPORT.read_bytes())
    assert set(report['baseline_methods']) == {s['commit'] for s in sources()}
    result = report['result']
    evidence = result['evidence']
    assert set(evidence).isdisjoint(manifest())
    for path in [PREVIOUS, INDEX.with_name('pdf-primary-lengths.json')]:
        previous = json.loads(path.read_bytes())
        assert set(evidence).isdisjoint(previous['result']['evidence'])
    assert set(report['paths']) == set(evidence)
    assert set(report['independent']) == {k for k, row in evidence.items() if backward(row)}
    assert 'changed' not in report['independent'].values()
    assert Counter(s['kind'] for row in evidence.values() for s in row.get('streams', [])) == result['lengths']
    assert sum(len(backward(row)) for row in evidence.values()) == result['links']['backward']
