"""Physical C spans and pinned independent field-array observations."""

import json
import struct
from collections import Counter
from types import SimpleNamespace

import pytest

from tools.pdf_form_array_survey import REPORT, structure


@pytest.mark.parametrize('start,span,expected', [
    (90, 50, 'matched'), (100, 50, 'absolute'), (90, 49, 'unconfirmed'), (91, 50, 'unconfirmed'),
])
def test_c_span_requires_both_boundaries_and_consecutive_objects(start, span, expected):
    entries = {(n, 0): SimpleNamespace(type=1, offset=at) for n, at in [(5, 100), (6, 120), (7, 150)]}
    doc = SimpleNamespace(get_xref_table=lambda: entries)
    hints = type('Hints', (), {'C': 0, '__contains__': lambda self, key: key == '/C',
                               'read_bytes': lambda self: struct.pack('>IIII', 5, start, 2, span)})()
    mode, owners = structure(doc, hints, 20, 10, 200)
    assert mode == expected
    assert list(owners) == ([] if mode == 'unconfirmed' else [5, 6])
    entries[8, 0] = entries.pop((6, 0))
    assert structure(doc, hints, 20, 10, 200) == ('unconfirmed', ())


def test_pinned_array_survey():
    rows = json.loads(REPORT.read_bytes())
    assert len({row['sha256'] for row in rows}) == len(rows) == 198
    forms = [row['result'] for row in rows if row['result']['status'] == 'checked']
    assert Counter(r['C'] for r in forms) == {'matched': 47, 'absolute': 42, 'absent': 48, 'unconfirmed': 23}
    assert sum((Counter(r['arrays']) for r in forms), Counter()) == {'XFA': 86, 'Fields': 160, 'Kids': 4574}
    assert not any(r['indirect'] for r in forms)
