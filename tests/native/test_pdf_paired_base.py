"""Split hybrid tables at the first and subsequent physical footers."""

import pytest

from opendoc_formats.errors import InvalidDocumentError
from tests.native.test_pdf_extends import collection, inspect, xref
from tests.native.test_pdf_linear_hints import section


def paired_base(*, conflict=False, wrong_slot=False, wrong_address=False, gap=b''):
    original, offsets, extra = collection()
    records = {4: (1, offsets[4], 0), 5: (1, offsets[5], 0), 100: (2, 4, int(wrong_slot))}
    source, _ = xref(original[:extra], 80, records)
    data = source.split(b'startxref')[0]
    inner = len(data)
    table = [(0, 65535, 'f')] * 101
    for number in (1, 2, 3):
        table[number] = (offsets[number]+int(wrong_address and number == 1), 0, 'n')
    if conflict:
        table[5] = (offsets[5], 0, 'n')
    data += section(False, 0, table, b'/Size 101') + gap
    primary = len(data)
    data += section(False, 0, [], f'/Size 101 /Root 1 0 R /XRefStm {extra} /Prev {inner}'.encode())
    return data+f'startxref\n{primary}\n%%EOF\n'.encode(), primary


def update(data, previous, number, malformed=False):
    offset = len(data)
    data += f'{number} 0 obj\n42\nendobj\n'.encode()
    inner = len(data)
    size = number+2
    data += section(False, number, [(offset, 0, 'n')], f'/Size {size} /Prev {previous}'.encode())
    extra = len(data)
    data += section(True, number+1, [(0 if malformed else extra, 0, 'n')],
                    f'/Size {1 if malformed else size} /Prev {inner}'.encode())
    primary = len(data)
    data += section(False, 0, [], f'/Size {size} /Prev {inner} /XRefStm {extra}'.encode())
    return data+f'startxref\n{primary}\n%%EOF\n'.encode(), primary


def test_base_and_updates_have_one_view_per_footer():
    base, first = paired_base()
    middle, second = update(base, first, 101)
    data, _ = update(middle, second, 103, malformed=True)
    with pytest.raises(InvalidDocumentError, match='Index range outside Size'):
        inspect(data)
    report = dict(inspect(data, pdf_diagnose_updates=True).details)
    ranges = report['object_stream_revision_ranges']
    assert [r['end'] for r in ranges] == [len(base), len(middle), len(data)]
    assert all(r['inner_xref'] < r['primary_xref'] for r in ranges)
    assert ranges[0]['verified_entries'] == 7
    edges = report['object_stream_extends_revisions']
    assert sorted(e['primary_xref'] for e in edges) == [r['primary_xref'] for r in ranges]
    assert all(e['source_revision_xref'] == e['target_revision_xref'] == first for e in edges)
    assert all(e['object_resolved'] and e['ownership_proven'] for e in edges)


@pytest.mark.parametrize('bad', [dict(conflict=True), dict(wrong_slot=True), dict(wrong_address=True),
                                 dict(gap=b'19 0 obj\n42\nendobj\n')])
def test_base_cannot_borrow_ownership_from_an_invalid_pair(bad):
    base, _ = paired_base(**bad)
    report = dict(inspect(base).details)
    assert report['object_stream_revision_stop_reason']
    assert not report['object_stream_revision_ranges']
    assert not any(e['ownership_proven'] for e in report['object_stream_extends_revisions'])
