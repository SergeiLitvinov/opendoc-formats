"""Independent hint columns, source boundaries and base-revision page order."""

import struct
from threading import Event

import pytest

from opendoc_formats.errors import OperationCancelledError, ResourceLimitError
from opendoc_formats.native import pdf_hint_records
from tests.native.test_pdf_linear_hints import hint_bytes, mixed
from tests.native.test_pdf_revision_layouts import LINEAR, hybrid_append, inspect


def records(data):
    return dict(inspect(data).details)['linearization_hints']['records']


@pytest.mark.parametrize('bad', [None, 'xref', 'number', 'end', 'prefix', 'count', 'boundary'])
def test_stream_before_first_page_dictionary(bad):
    pair = {'hints': [20, 10], 'main': 150, 'page': 11, 'page_offset': 110,
            'page_end': 149 if bad == 'end' else 150, 'page_index': 0, 'root': None,
            'selected': {10: 101 if bad == 'xref' else 100, 11: 110}}
    objects = {100: (9 if bad == 'number' else 10, 0, 109, 0), 110: (11, 0, 149, 0)}
    page = dict(object_count=2, length=50, shared=[], content_offset=0, content_length=0)
    groups = [dict(object_count=1, length=10), dict(object_count=2 if bad == 'count' else 1, length=40)]
    if bad == 'boundary':
        groups[0]['length'], groups[1]['length'] = 11, 39
    report = dict(pages=[page], groups=groups, optional={}, page_tail_bytes=0, shared_tail_bytes=0)
    pdf_hint_records.verify_records(report, pair, {'first_object_offset': 90}, {'first_page_entries': 2},
                                    objects, {}, set() if bad == 'prefix' else {100}, {}, lambda _: None)
    assert page['first_object'] == 11 and 'first-page' in page['errors']
    if bad:
        assert 'first_group_object' not in report and groups[0]['errors']
    else:
        assert report['first_group_object'] == 10
        assert [row['first_object'] for row in groups] == [10, 11]
        assert not any(row['errors'] for row in groups)


@pytest.mark.parametrize('kind,offset', [('classic', 671), ('objstm', 753)])
def test_qpdf_physical_groups_tree_and_coarse_content(kind, offset):
    data = LINEAR.with_name(f'linearized-{kind}.pdf').read_bytes()
    result = records(data)
    assert result['status'] == 'partial' and result['page_tree'] == 'matched'
    assert records(hybrid_append(data, False)) == result
    assert [g['length'] for g in result['groups']] == [108, 71]
    assert [g['start'] for g in result['groups']] == [offset, offset+108]
    for row in result['pages']+result['groups']:
        assert not row['errors']
        assert data.startswith(f"{row['first_object']} 0 obj".encode(), row['start'])
        assert data[row['start']:row['end']].count(b'endobj') == row['object_count']
    for page in result['pages']:
        assert page['content_status'] == 'whole-page'
        assert data[page['stream_start']:page['stream_end']].endswith(b'endstream\nendobj')


def single(*, first=817, length=72, group=72):
    return (struct.pack('>IIHIHIHIHHHHH', 1, first, 0, length, 0, 0, 0, 0, 0, 0, 0, 0, 4)
            +struct.pack('>IIIIHIH', 0, 0, 1, 1, 0, group, 0)+b'\0')


@pytest.mark.parametrize('after', [True, False])
@pytest.mark.parametrize('front', [True, False])
def test_zero_width_and_primary_at_either_boundary(after, front):
    data = mixed(front, after=after, indirect=True, payload=single(), shared=36)
    result = records(data)
    assert result['status'] == 'matched'
    assert result['groups'][0]['start'] == data.index(b'11 0 obj')
    assert result['pages'][0]['content_status'] == 'absent'


@pytest.mark.parametrize('kwargs', [{'length': 71}, {'first': 818}, {'group': 73}])
def test_wrong_byte_claims_do_not_change_revision_boundaries(kwargs):
    data = mixed(True, payload=single(**kwargs), shared=36)
    report = dict(inspect(data).details)
    assert report['linearization_hints']['records']['status'] == 'mismatch'
    assert report['object_stream_revision_ranges'][0]['end'] == len(data)


@pytest.mark.parametrize('old,new', [(b'1 0 R 3 0 R', b'3 0 R 1 0 R'), (b'/Count 3', b'/Count 2'),
                                     (b'/Kids [ 11', b'/Kids [ 05')])
def test_page_order_count_and_cycle(old, new):
    data = LINEAR.with_name('linearized-classic.pdf').read_bytes()
    assert records(data.replace(old, new))['page_tree'] == 'mismatch'


def test_columns_cross_bytes_signatures_and_special_numerators():
    # Three pages. Two references on page 2 and one on page 3.
    page = struct.pack('>IIHIHIHIHHHHH', 1, 817, 3, 70, 0, 0, 0, 0, 0, 2, 4, 3, 4)
    page += bytes.fromhex('2980 24 0120 9700')
    shared = struct.pack('>IIIIHIH', 4, 1027, 1, 3, 2, 30, 0)
    shared += b'\x40'+bytes(range(16))+b'\x18'
    data = mixed(False, payload=page+shared, split=37, shared=len(page)).replace(b'/N 1 ', b'/N 3 ')
    result = records(data)
    assert [p['object_count'] for p in result['pages']] == [2, 3, 4]
    assert [r for p in result['pages'] for r in p['shared']] == [
        {'group': 0, 'numerator': 4}, {'group': 1, 'numerator': 5}, {'group': 2, 'numerator': 6}]
    assert [g['object_count'] for g in result['groups']] == [1, 2, 3]
    assert [g['signature'] for g in result['groups']] == [None, bytes(range(16)).hex(), None]
    assert result['groups'][1]['first_object'] == 4
    bad = mixed(False, payload=page[:39]+b'\xf1'+page[40:]+shared, shared=len(page)).replace(b'/N 1 ', b'/N 3 ')
    assert 'shared-reference' in records(bad)['pages'][1]['errors']


@pytest.mark.parametrize('payload', [single()[:-1], single()[:-1]+b'\x80', single()[:8]+b'\x00!'+single()[10:],
                                     single()[:8]+b'\x00\x01'+single()[10:]])
def test_invalid_columns_never_read_next_table(payload):
    result = records(mixed(True, payload=payload, shared=36))
    assert result['status'] == 'invalid' and result['error']


def test_zero_width_quota():
    with pytest.raises(ResourceLimitError, match='max_items'):
        records(mixed(True, payload=single()[:48]+b'\xff'*4+single()[52:], shared=36))


def test_cancel_inside_columns(monkeypatch):
    event = Event()
    original = pdf_hint_records.checkpoint

    def stop():
        event.set()
        original()

    monkeypatch.setattr(pdf_hint_records, 'checkpoint', stop)
    with pytest.raises(OperationCancelledError):
        inspect(mixed(True, payload=hint_bytes()), cancelled=event.is_set)


@pytest.mark.parametrize('offset,issue', [(65, None), (64, 'excess'), (62, 'outside'), (66, 'past-page')])
def test_content_object_includes_stream_overhead(offset, issue):
    payload = (struct.pack('>IIHIHIHIHHHHH', 2, 817, 0, 115, 0, offset, 0, 50, 0, 0, 0, 0, 4)
               +struct.pack('>IIIIHIH', 0, 0, 1, 1, 1, 115, 0)+b'\0\x80')
    data = mixed(True, content=True, payload=payload, shared=36)
    result = records(data)
    assert result['pages'][0]['content_status'] == ('mismatch' if issue else 'exact')
    assert result['pages'][0].get('content_range_issue') == issue
    assert result['status'] == ('matched' if offset == 65 else 'mismatch')
    assert result['groups'][0]['object_count'] == 2
