"""Physical owners of collection endpoints, without synthesizing type-2 users."""

import json
from threading import Event

import pytest

from opendoc_formats.errors import OperationCancelledError, ResourceLimitError
from opendoc_formats.native.pdf_syntax import Parser, SyntaxBudget
from tests.native.test_pdf_compressed_parameters import append, container
from tests.native.test_pdf_current_extends import revised
from tests.native.test_pdf_extends import collection, inspect, stream, xref


def observations(data):
    snapshot = inspect(data, capture=True)
    json.dumps(snapshot.to_dict())
    return dict(snapshot.details)['object_stream_extends_revisions']


def test_parent_changes_between_two_revisions_without_new_compressed_records():
    data, offsets, first, middle, replacement = revised(redeclare_user=False)
    source, last = xref(data, 121, {5: (1, offsets[5], 0)}, previous=middle)
    rows = {r['scope']: r for r in observations(source)}
    assert set(rows) == {'historical', 'current', 'intermediate'}
    for scope, primary, owner in [('historical', first, first), ('intermediate', middle, middle),
                                  ('current', last, first)]:
        row = rows[scope]
        assert row['primary_xref'] == primary and row['target_revision_xref'] == owner
        assert row['source_revision_xref'] == first
        assert row['target_offset'] == (replacement if scope == 'intermediate' else offsets[5])
        assert row['object_resolved'] and row['ownership_proven'] and not row['members_inherited']
    assert rows['current']['target_xref'] == last and rows['current']['target_inherited']
    assert rows['historical']['target_sha256'] == rows['current']['target_sha256']


@pytest.mark.parametrize('state', ['free', 'ordinary', 'unknown', 'compressed'])
def test_unusable_parent_never_borrows_a_previous_body(state):
    data, _, first, *_ = revised(state=state)
    original, active = observations(data)
    assert original['ownership_proven'] and active['source_revision_xref'] == first
    assert active['target_revision_xref'] is None and not active['object_resolved']
    assert active['resolution_status'] == active['status']


def test_hidden_parent_inside_another_stream_is_not_a_physical_owner():
    original, _, previous = collection()
    hidden = b'5 0 obj\n'+stream(101, 'Hidden')+b'\nendobj'
    outer = f'15 0 obj\n<< /Length {len(hidden)} >>\nstream\n'.encode()+hidden+b'\nendstream\nendobj\n'
    offset = len(original)+outer.index(hidden)
    data, _ = xref(original+outer, 81, {5: (1, offset, 0)}, previous=previous)
    old, active = observations(data)
    assert old['ownership_proven'] and active['status'] == 'matched-declared-extends'
    assert active['source_revision_xref'] == previous and active['target_revision_xref'] is None
    assert active['resolution_status'] == 'unconfirmed-target' and not active['object_resolved']


def test_cycle_keeps_physical_proofs_separate_from_resolution():
    rows = observations(revised(state='cycle')[0])
    assert all(r['ownership_proven'] for r in rows)
    assert [r['resolution_status'] for r in rows] == ['resolved-containers', 'cycle', 'cycle']
    assert not any(r['object_resolved'] for r in rows if r['in_cycle'])


@pytest.mark.parametrize('record, status', [
    ((2, 5, 0), 'selected-member'), ((2, 5, 1), 'different-slot'),
    ((2, 4, 0), 'different-slot'), ((0, 0, 1), 'not-compressed'),
])
def test_parent_member_requires_its_own_type_two_record(record, status):
    source, _, first = collection()
    data, last = xref(source, 120, {101: record}, previous=first)
    report = dict(inspect(data).details)
    rows = [r for r in report['object_stream_extends_members'] if r['object'] == 101]
    original, active = rows
    assert original['status'] == 'no-record' and not original['object_resolved']
    assert active['revision_xref'] == first and active['primary_xref'] == last
    assert active['status'] == status and active['sha256'] == original['sha256']
    assert active['object_resolved'] == (status == 'selected-member')


def test_same_primary_has_one_member_observation_per_slot():
    source, _, first = collection((5, 6, None))
    rows = dict(inspect(source).details)['object_stream_extends_members']
    assert [r['object'] for r in rows] == [100, 101, 102]
    assert all(r['revision_xref'] == first for r in rows)
    assert [r['object_resolved'] for r in rows] == [True, False, False]


def test_hybrid_supplement_needs_a_confirmed_primary_footer():
    source, _, at = collection(hybrid=True)
    assert all(not row['ownership_proven'] for row in observations(source))
    table = source.rindex(b'startxref', 0, at)
    source = source[:table]+source[at:].replace(f'startxref\n{at}'.encode(), f'startxref\n{table}'.encode())
    report = dict(inspect(source).details)
    for row in report['object_stream_extends_revisions']:
        assert row['source_revision_xref'] == row['target_revision_xref'] == table
        assert row['target_xref'] != table
    member, = [r for r in report['object_stream_extends_members'] if r['object_resolved']]
    assert member['revision_xref'] == table and member['reference_xref'] != table


@pytest.mark.parametrize('compressed', [False, True])
@pytest.mark.parametrize('middle_value', [7, 99])
def test_parent_without_type_two_users_has_its_own_parameter_view(compressed, middle_value):
    data = bytearray(b'%PDF-1.7\n')
    records = {0: (0, 0, 65535), 100: (2, 4, 0)}
    append(data, records, 1, b'<< /Type /Catalog >>')
    append(data, records, 4, stream(100, 'Own', 5))
    append(data, records, 5, container([(101, b'  (parent)')], first='11 0 R', filters='/Filter /FlateDecode'))
    append(data, records, 11, b'6')
    initial, first = xref(data, 80, records)
    data, records = bytearray(initial), {}
    if compressed:
        append(data, records, 6, container([(11, str(middle_value).encode())]))
        records[11] = (2, 6, 0)
    else:
        append(data, records, 11, str(middle_value).encode())
    second, middle = xref(data, 81, records, previous=first)
    data, records = bytearray(second), {}
    append(data, records, 11, b'8')
    final, last = xref(data, 82, records, previous=middle)
    rows = {r['primary_xref']: r for r in observations(final)}
    assert set(rows) == {first, middle, last}
    for primary, value in [(first, 6), (middle, middle_value), (last, 8)]:
        row = rows[primary]
        assert row['target_parameters']['collection_parameter_values']['First'] == value
        assert row['source_revision_xref'] == first
        if value == 99:
            assert row['target_status'] == 'changed-from-decoded-parameters'
            assert not row['ownership_proven'] and 'target_locator' not in row
        else:
            assert row['target_revision_xref'] == first and row['object_resolved']
    assert rows[first]['target_locator'] != rows[last]['target_locator']


def test_cancel_collection_confirmation(monkeypatch):
    from opendoc_formats.native import pdf_extends

    original = pdf_extends.confirm_collections
    event = Event()

    def cancel(*args):
        event.set()
        return original(*args)

    monkeypatch.setattr(pdf_extends, 'confirm_collections', cancel)
    with pytest.raises(OperationCancelledError):
        inspect(collection()[0], cancelled=event.is_set)


def test_split_dictionary_delimiter_is_a_quota_failure():
    parser = Parser(b'<< >> ', 0, 4, SyntaxBudget(50, 8), stop=6, window_quota='max_total_bytes')
    with pytest.raises(ResourceLimitError, match='max_total_bytes'):
        parser.value()


def unreferenced():
    data, records = bytearray(b'%PDF-1.7\n'), {}
    append(data, records, 1, b'<< /Type /Catalog >>')
    append(data, records, 4, stream(100, 'child', 5).replace(b'/Extends', b'/Ext#65nds'))
    append(data, records, 5, stream(101, 'parent'))
    return xref(data, 80, records)


def test_unreferenced_collection_is_discovered_without_any_type_two_record():
    source, first = unreferenced()
    report = dict(inspect(source).details)
    assert report['compressed_object_references'] == report['object_stream_current_extends_roots'] == []
    row, = report['object_stream_extends_revisions']
    assert row['object_resolved'] and row['source_revision_xref'] == row['target_revision_xref'] == first
    assert [r['status'] for r in report['object_stream_extends_members']] == ['no-record', 'no-record']


@pytest.mark.parametrize('mask', [(0, 0, 1), (3, 0, 0), (1, 0, 1)])
def test_unreferenced_container_is_not_resurrected_after_masking(mask):
    source, first = unreferenced()
    data, _ = xref(source, 81, {4: mask}, previous=first)
    row, = observations(data)
    assert row['scope'] == 'initial' and row['source_revision_xref'] == first
    assert dict(inspect(data).details)['object_stream_current_extends_links'] == []


def test_parent_replaced_in_middle_after_last_user_removed():
    source, _, first, middle, _ = revised(state='no-users')
    replacement = b'5 0 obj\n'+stream(101, 'replaced')+b'\nendobj\n'
    data, last = xref(source+replacement, 121, {5: (1, len(source), 0)}, previous=middle)
    rows = {r['primary_xref']: r for r in observations(data)}
    assert set(rows) == {first, middle, last}
    assert rows[middle]['source_revision_xref'] == rows[middle]['target_revision_xref'] == first
    assert rows[last]['source_revision_xref'] == first and rows[last]['target_revision_xref'] == last


def test_unindexed_stream_data_and_nested_dictionary_do_not_seed_collections():
    data, records = bytearray(b'%PDF-1.7\n'), {}
    fake = b'4 0 obj\n'+stream(100, 'hidden', 5)+b'\nendobj'
    append(data, records, 1, b'<< /Type /Catalog /Other << /Type /ObjStm /Extends 5 0 R >> >>')
    append(data, records, 2, f'<< /Length {len(fake)} >>\nstream\n'.encode()+fake+b'\nendstream')
    append(data, records, 5, stream(101, 'parent'))
    source, _ = xref(data, 80, records)
    assert not dict(inspect(source).details)['object_stream_current_extends_assessed']
    records[4] = (1, data.index(fake), 0)
    row, = observations(xref(data, 80, records)[0])
    assert not row['ownership_proven'] and row['source_revision_xref'] is None
