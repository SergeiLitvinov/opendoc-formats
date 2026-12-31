"""Per-record evidence from independent base-revision xrefs."""

import json
import struct
from collections import Counter

import pytest

from tools.pdf_hint_ranges import EVIDENCE, REPORT, optional_rows, page_rows


def test_rounded_columns_and_zero_width_ids():
    header = struct.pack('>IIHIHIHIHHHHH', 2, 200, 1, 80, 2, 0, 3, 12, 4, 2, 0, 4, 8)
    payload = header+bytes.fromhex('80 60 90 12 30 28 43')
    assert list(page_rows(payload, 2)) == [(200, 81, 3, 1, 16), (281, 82, 2, 2, 15)]
    for invalid in (payload[:-1], payload+b'\0'):
        with pytest.raises(ValueError):
            list(page_rows(invalid, 2))


def test_optional_columns_have_separate_boundaries():
    raw = struct.pack('>IIIIIH', 3, 800, 4, 250, 3, 3)+bytes.fromhex('29 80')
    assert list(optional_rows('V', raw)) == [(3, 800, 4, 250, [1, 2, 3], None)]
    with pytest.raises(ValueError):
        list(optional_rows('C', raw[:-1]))
    raw = struct.pack('>IIIHHHH', 7, 300, 2, 4, 2, 6, 0)+bytes.fromhex('79 90 51 e0')
    assert list(optional_rows('B', raw)) == [(7, 300, 2, 20, [], 7), (9, 320, 1, 30, [], 9)]


def test_independent_originals_and_constant_shifts():
    evidence = json.loads(REPORT.read_bytes())
    cases = json.loads(EVIDENCE.read_bytes())['cases']
    assert len(evidence) == len(cases) == 25
    totals = Counter()
    shifts = {}
    streams = objects = tables = 0
    for case in cases:
        name = case['name']
        report = evidence[name]
        native = case['native']
        observed = Counter()
        for page, (index, start, end, reason, parts) in enumerate(report['contents']):
            assert index == page and start <= end
            lo, hi = min(p[1] for p in parts), max(p[2] for p in parts)
            assert (reason == 'outside') == (lo < start or hi > end)
            assert all(n > 0 and a < b <= native['base_bytes'] for n, a, b in parts)
            streams += len(parts)
            totals[reason] += 1
            observed['mismatch' if reason in ('outside', 'excess') else reason] += 1
        assert observed == native['content_ranges']
        assert report['optional'].keys() == native['optional'].keys()
        for key, rows in report['optional'].items():
            for row in rows:
                tables += 1
                objects += row['count']
                assert row['start'] < row['end'] <= native['base_bytes']
                assert (row['declared'] == row['start']) == (native['optional'][key][0] == 'matched')
                if row['declared'] != row['start']:
                    shifts.setdefault(name, []).append(row['start']-row['raw'])
    assert totals == dict(outside=227, excess=11, covered=7, **{'whole-page': 61})
    assert (streams, tables, objects) == (453, 77, 646)
    assert shifts == {'bookmarks': [-51043]*3, 'w3c-tables': [0]*3, 'fw9': [1]*3}
