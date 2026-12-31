import hashlib
import json
from collections import Counter

import pytest

from tests.native.test_pdf_inherited_xref_length import base, update
from tests.native.test_pdf_primary_xref_length import primary
from tests.native.test_pdf_xref_state import latest
from tools.pdf_primary_lengths import REPORT, classify, combine, inventory, manifest


def test_search_follows_previous_primaries_without_counting_supplements():
    source = base()
    first = primary(source)
    data = update(first, start=26)
    report = classify(data)
    assert report['chain_checked']
    stream, = [s for s in report['streams'] if s['kind'] == 'indirect']
    assert stream['owner_checked']
    assert stream['offset'] == latest(first)
    assert stream['length_source']['value'] == stream['encoded_end'] - stream['encoded_start']
    assert stream['index'] == [0, 1, 25, 1]
    owner, = report['owners']
    assert owner['ownership_proven'] and owner['revision_xref'] == latest(source)


def test_search_keeps_shadowed_reference_without_proving_ownership():
    report = classify(primary(base(), records={23: (0, 0, 1)}))
    assert report['streams'][0]['kind'] == 'indirect'
    assert 'shadows inherited' in report['stop'] and 'owners' not in report


def test_search_deduplicates_and_checks_archive_inventory():
    data = primary(base())
    key = hashlib.sha256(data).hexdigest()
    row = classify(data)
    source = dict(repo='test', commit='test', inventory=inventory([key]))
    report = combine({key: row}, [(source, {key: ('file.pdf', row)})])
    assert report['sources'][0]['additional'] == 0
    assert report['result']['lengths']['indirect'] == 1
    with pytest.raises(ValueError, match='changed archive'):
        combine({}, [(source, {})])


def test_primary_inventory_totals_and_physical_ranges():
    report = json.loads(REPORT.read_bytes())
    result = report['result']
    assert set(report['excluded']) <= manifest().keys()
    assert sum(result['counts'].values()) == (len(manifest()) - len(report['excluded'])
                                               + sum(s['additional'] for s in report['sources']))
    rows = result['evidence'].values()
    assert len(result['evidence']) == result['counts']['primary'] + result['counts']['unresolved']
    streams = [s for row in rows for s in row.get('streams', [])]
    assert Counter(s['kind'] for s in streams) == result['lengths']
    assert len(streams) == sum(result['links'].values())
    for s in streams:
        if s['kind'] == 'direct' and 'error' not in s:
            assert s['encoded_end'] - s['encoded_start'] == s['length']
