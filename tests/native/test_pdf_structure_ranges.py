"""Reconcile offsets without promoting incorrect hint records to matches."""

import json
from collections import Counter

import pytest

from opendoc_formats.native.pdf_hint_records import _structure_offset
from tools.pdf_structure_ranges import EVIDENCE, verify_chain


@pytest.mark.parametrize('delta', [0, -24800, 1, 16])
def test_correlated_ranges_keep_declared_mismatch(delta):
    positions = [100, 120, 140, 160, 180, 200]
    slots = {at: i for i, at in enumerate(positions)}
    selected = {i+1: at for i, at in enumerate(positions)}
    objects = {at: (i, 0, at+19, 0) for i, at in selected.items()}
    tables = {}
    for key, n, count in [('O', 1, 1), ('V', 2, 1), ('C', 3, 2), ('I', 6, 1)]:
        row = dict(first_object=n, object_count=count, offset=selected[n]-delta, length=20*count,
                   end=selected[n]-delta+20*count+50)
        tables[key] = dict(rows=[row], status='mismatch', tail_bytes=0)
    report = dict(optional=tables, pages=[dict(end=80)], groups=[dict(length=20)])
    _structure_offset(report, 0, selected, positions, slots, objects, lambda _: None)
    assert tables['C']['offset_evidence'] == dict(mode='shifted' if delta else 'absolute',
                                                 delta=delta, start=140, end=180)
    assert tables['C']['status'] == 'mismatch' and tables['C']['rows'][0]['offset'] == 140-delta
    del tables['C']['offset_evidence']
    tables['I']['rows'][0]['offset'] += 1
    _structure_offset(report, 0, selected, positions, slots, objects, lambda _: None)
    assert 'offset_evidence' not in tables['C']
    tables['I']['rows'][0]['offset'] -= 1
    selected[4] += 1
    _structure_offset(report, 0, selected, positions, slots, objects, lambda _: None)
    assert 'offset_evidence' not in tables['C']


def test_chain_rejects_bad_end_and_inconsistent_shift():
    rows = {'V': (1, 99, 1, 10), 'C': (2, 109, 1, 10), 'I': (3, 119, 1, 10)}
    offsets = {(1, 0): 100, (2, 0): 110, (3, 0): 120}
    locations = [(v, k) for k, v in offsets.items()]
    assert verify_chain(100, rows, offsets, locations)[1] == 1
    with pytest.raises(ValueError, match='coverage'):
        verify_chain(100, rows, offsets, locations[:-1])
    with pytest.raises(ValueError, match='shifts'):
        verify_chain(100, dict(rows, I=(3, 120, 1, 10)), offsets, locations)


def test_original_structure_spans():
    rows = list(json.loads(EVIDENCE.read_bytes()).values())
    assert len(rows) == 112
    assert sum(r['delta'] == r['hint_bytes'] for r in rows) == 47
    assert sum(r['delta'] == 0 for r in rows) == 42
    unusual = [r for r in rows if r['delta'] not in (0, r['hint_bytes'])]
    assert Counter(r['delta'] for r in unusual if abs(r['delta']) <= 16) == {-4: 1, -1: 4, 1: 3, 16: 4}
    assert sum(r['declared'] >= r['base'] for r in unusual) == 8
    for r in rows:
        assert r['actual'] == r['declared']+r['delta']
        assert r['first'] <= r['owner'] < r['first']+r['count']
        assert r['actual'] == r['pages_end']+r['shared_bytes']+r['outline_bytes']+r['form_bytes']
        assert r['actual']+r['bytes'] <= r['base']
