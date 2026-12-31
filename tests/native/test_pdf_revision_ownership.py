"""Independent sequential ownership checks for PDF object-stream references."""

from threading import Event

import pytest

from opendoc_formats.errors import OperationCancelledError
from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_object_streams import custom_stream_pdf
from tests.native.test_pdf_xref_state import latest


def active(data):
    report = dict(inspect(data).details)
    row, = [r for r in report['compressed_member_reference_declarations'] if r['source_context'] == 'current']
    return report, row


@pytest.mark.parametrize('wrapper', ['stream', 'string', 'comment'])
def test_unindexed_outer_bytes_do_not_create_standalone_objects(wrapper):
    data, _, _ = custom_stream_pdf(members=[b'[1 0 R]'])
    inner = b'1 0 obj null endobj'
    outer = {
        'stream': b'20 0 obj\n<< /Length 19 >>\nstream\n' + inner + b'\nendstream\nendobj\n',
        'string': b'20 0 obj\n(' + inner + b')\nendobj\n',
        'comment': b'% ' + inner + b'\n',
    }[wrapper]
    offset = len(data) + outer.index(inner)
    source, current = xref(data+outer, 30, {1: (1, offset, 0)}, previous=latest(data))
    report, row = active(source)
    assert report['object_stream_revision_ranges'][-1]['primary_xref'] == current
    assert row['target_body_status'] == 'matched-ordinary-body'
    assert row['target_range_status'] == 'disjoint-from-inspected-ranges'
    assert row['target_revision_xref'] is None
    assert row['resolution_status'] == 'unconfirmed-target-revision'
    assert not row['target_body_resolved'] and not row['ownership_proven']


def test_redeclared_offset_keeps_original_physical_owner():
    data, _, locations = custom_stream_pdf(members=[b'[1 0 R]'])
    old = latest(data)
    source, current = xref(data, 10, {1: (1, locations[1], 0)}, previous=old)
    report, row = active(source)
    assert row['target_xref'] == row['primary_xref'] == current
    assert row['source_revision_xref'] == row['target_revision_xref'] == old
    assert row['target_inherited'] and row['target_body_resolved']
    first, second = report['object_stream_revision_ranges']
    assert first['end'] == second['start'] == len(data)
    assert source[second['start']:second['end']] == source[len(data):]


def test_future_target_is_not_visible_through_an_older_record():
    data, _, _ = custom_stream_pdf(members=[b'[1 0 R]'])
    previous = latest(data)
    raw = data.index(b'stream\n', previous) + 7
    offset = len(data)
    data = data[:raw+8] + offset.to_bytes(4, 'big') + data[raw+12:]
    source, _ = xref(data+b'1 0 obj null endobj\n', 10, {}, previous=previous)
    report, row = active(source)
    assert row['target_xref'] == previous
    assert all(r['target_body_status'] == 'matched-ordinary-body' and not r['ownership_proven']
               for r in report['compressed_member_reference_declarations'])


def test_wrong_historical_footer_disables_ownership_without_repair():
    data, _, _ = custom_stream_pdf(members=[b'[1 0 R]'])
    previous = latest(data)
    data = data.replace(b'startxref\n'+str(previous).encode(), b'startxref\n'+str(previous+1).encode())
    source, _ = xref(data, 10, {}, previous=previous)
    report, row = active(source)
    assert report['object_stream_revision_stop_reason'] == 'unconfirmed-footer'
    assert row['resolution_status'] == 'unconfirmed-source-revision'
    assert not row['target_body_resolved']


def test_parameter_spelling_inside_a_comment_does_not_confirm_the_source():
    from tests.native.test_pdf_source_integers import own_pdf

    data, _, _ = own_pdf(indirect=('First',))
    data = data.replace(b'/Title (Own indirect parameters)', b'/Ref 1 0 R'.ljust(len(b'/Title (Own indirect parameters)')))
    source, _ = xref(data+b'% 6 0 obj 4 endobj\n', 10, {6: (1, len(data)+2, 0)}, previous=latest(data))
    _, row = active(source)
    assert row['target_revision_xref'] == latest(data)
    assert row['resolution_status'] == 'unconfirmed-source-revision'
    assert not row['ownership_proven']


def test_cancel_inside_physical_inventory(monkeypatch):
    from opendoc_formats.native.pdf_revision_inventory import RevisionInventory

    source, _, _ = custom_stream_pdf(members=[b'[1 0 R]'])
    stop = Event()
    scan = RevisionInventory._scan

    def cancel(*args):
        stop.set()
        return scan(*args)

    monkeypatch.setattr(RevisionInventory, '_scan', cancel)
    with pytest.raises(OperationCancelledError):
        inspect(source, cancelled=stop.is_set)
    assert stop.is_set()
