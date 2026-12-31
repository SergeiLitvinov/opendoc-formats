import hashlib
import json
from collections import Counter

import pytest

from tests.native.test_pdf_inherited_xref_length import base, latest, update
from tools.pdf_hybrid_search import REPORT, originals, read, survey


def test_search_distinguishes_inherited_number_from_direct_length():
    pytest.importorskip('pikepdf')
    source = base()
    data = update(source)
    direct = data.replace(b'/Length 23 0 R', b'/Length 14    ')
    result = survey([('prior', source), ('control', data), ('copy', data), ('direct', direct)],
                    {hashlib.sha256(source).hexdigest()})
    assert result['counts'] == {'baseline': 1, 'hybrid': 2, 'duplicate': 1}
    assert result['lengths'] == {'direct': 1, 'indirect': 1}
    control, plain = result['evidence']
    owner, = control['owners']
    pair, = control['pairs']
    assert owner['ownership_proven'] and owner['table'] == latest(data)
    assert owner['revision_xref'] == owner['selected_xref'] == latest(source) != latest(data)
    assert pair['encoded_end'] - pair['encoded_start'] == pair['length_source']['value'] == 14
    assert plain['independent'] == 'checked' and 'owners' not in plain


def test_search_refuses_changed_bytes(tmp_path):
    key = hashlib.sha256(b'original').hexdigest()
    (tmp_path / (key+'.pdf')).write_bytes(b'changed')
    with pytest.raises(ValueError, match='changed source'):
        list(read(tmp_path, {'test': key}))


def test_search_inventory_is_disjoint_and_offsets_are_explicit():
    report = json.loads(REPORT.read_bytes())
    keys = set(report['sources'].values())
    baseline = set(originals())
    result = report['result']
    assert len(keys) == sum(result['counts'].values()) == 1299
    assert len(keys & baseline) == result['counts']['baseline'] == 7
    rows = result['evidence']
    assert len(rows) == result['counts']['hybrid'] == 122
    assert Counter(row['independent'] for row in rows) == result['checks']
    pairs = []
    for row in rows:
        assert report['sources'][row['source']] == row['sha256'] not in baseline
        assert ('checked-except-offset' == row['independent']) == any(
            'self_offset' in p for p in row['pairs'])
        for pair in row['pairs']:
            assert pair['encoded_end'] - pair['encoded_start'] == pair['length']
            pairs.append((row['sha256'], pair['supplement']))
    assert len(set(pairs)) == len(pairs) == result['lengths']['direct'] == 267
