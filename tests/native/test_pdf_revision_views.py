"""One physical ObjStm can have distinct, independently validated revision views."""

import hashlib
import json
from dataclasses import replace
from threading import Event

import pytest

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.errors import OperationCancelledError, ResourceLimitError
from tests.native.test_pdf_compressed_parameters import append, container
from tests.native.test_pdf_extends import inspect, xref

BODY = b'<< /Title (Historical) /Ref 1 0 R >> '


def revisions(*, redeclare=False, compressed=False, user=True, first=7):
    data = bytearray(b'%PDF-1.7\n')
    records = {0: (0, 0, 65535), 100: (2, 4, 0)}
    append(data, records, 1, b'<< /Type /Catalog /Pages 2 0 R >>')
    append(data, records, 2, b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>')
    append(data, records, 3, b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] >>')
    offset = len(data)
    append(data, records, 4, container([(100, b'  ' + BODY.rstrip())], first='11 0 R', filters='/Filter /FlateDecode'))
    append(data, records, 11, b'6')
    original, previous = xref(data, 80, records)
    data = bytearray(original)
    records = {100: (2, 4, 0)} if user else {}
    if redeclare:
        records[4] = (1, offset, 0)
    if compressed:
        append(data, records, 5, container([(11, str(first).encode())]))
        records[11] = (2, 5, 0)
    else:
        append(data, records, 11, str(first).encode())
    revised, intermediate = xref(data, 81, records, previous=previous)
    records = {}
    data = bytearray(revised)
    append(data, records, 11, b'8')
    final, current = xref(data, 82, records, previous=intermediate)
    return final, offset, (previous, intermediate, current)


@pytest.mark.parametrize('redeclare, compressed, user', [
    (True, False, True), (False, False, True), (False, False, False), (True, True, True), (False, True, True),
])
@pytest.mark.parametrize('capture', [True, False])
def test_three_views_keep_separate_ranges_payloads_and_links(redeclare, compressed, user, capture):
    source, offset, contexts = revisions(redeclare=redeclare, compressed=compressed, user=user)
    snapshot = inspect(source, capture=capture)
    json.dumps(snapshot.to_dict())
    views = {dict(item.details)['parameter_xref_contexts'][0]: item for item in snapshot.items
             if item.kind == 'pdf-object-stream' and dict(item.details)['offset'] == offset}
    assert set(views) == set(contexts)
    assert len({view.sha256 for view in views.values()}) == 1
    assert len({item.locator for item in snapshot.items}) == len(snapshot.items)
    report = dict(snapshot.details)
    assert not report['object_stream_revision_refusals']
    by_locator = {item.locator: item for item in snapshot.items}
    for i, primary in enumerate(contexts):
        view = views[primary]
        info = dict(view.details)
        assert info['first'] == 6 + i
        witness, = info['source_integer_observations']['First']
        assert witness['primary_xref'] == primary
        if compressed and i == 1:
            assert witness['object_stream'] == 5
        member = by_locator[view.locator + '/index=0/object=100']
        expected = b' ' * (2-i) + BODY
        assert member.payload == (expected if capture else None)
        assert member.sha256 == hashlib.sha256(expected).hexdigest()
        assert dict(member.details)['decoded_start'] == 6+i
        if i == 1 and not user:
            continue
        links = report['compressed_object_current_links' if i == 2 else 'compressed_object_links']
        link, = [row for row in links if row['primary_xref'] == primary and row['object'] == 100]
        assert link['member_locator'] == member.locator
        assert link['member_sha256'] == member.sha256
        ref, = [row for row in report['compressed_member_reference_declarations']
                if row['primary_xref'] == primary and row['source_member_locator'] == member.locator]
        assert ref['reference']['object'] == 1


def test_bad_intermediate_view_cannot_replace_valid_neighbors():
    source, _, (previous, intermediate, current) = revisions(first=999)
    report = dict(inspect(source).details)
    refusal, = report['object_stream_revision_refusals']
    assert refusal['primary_xref'] == intermediate
    links = {row['primary_xref']: row for row in report['compressed_object_links'] + report['compressed_object_current_links']}
    assert 'member_locator' not in links[intermediate]
    assert links[previous]['member_locator'] != links[current]['member_locator']


def test_cancellation_between_revision_decodes(monkeypatch):
    from opendoc_formats.native import pdf_object_streams

    source, _, _ = revisions()
    stop = Event()
    decode = pdf_object_streams.decode
    calls = []

    def interrupted(*args, **kwargs):
        calls.append(kwargs['location'])
        if len(calls) == 2:
            stop.set()
        return decode(*args, **kwargs)

    monkeypatch.setattr(pdf_object_streams, 'decode', interrupted)
    with pytest.raises(OperationCancelledError):
        inspect(source, cancelled=stop.is_set)
    assert len(calls) == 2


@pytest.mark.parametrize('field', ['max_total_bytes', 'max_items'])
def test_all_views_share_one_budget(field):
    source, _, _ = revisions()
    snapshot = inspect(source)
    report = dict(snapshot.details)
    xrefs = [item for item in snapshot.items if item.kind == 'pdf-xref-stream']
    if field == 'max_total_bytes':
        total = sum(item.size for item in xrefs) + report['xref_decode_work_bytes'] + report['object_stream_work_bytes']
    else:
        total = sum(1+len(dict(item.details)['entries']) for item in xrefs)
        total += sum(item.kind in {'pdf-object-stream', 'pdf-compressed-object'} for item in snapshot.items)
        total += sum(report[key] for key in ('source_integer_work_items', 'object_stream_link_work_items',
                                             'object_stream_extends_work_items', 'object_stream_member_reference_items'))
    inspect(source, limits=replace(AnatomyLimits(), **{field: total}))
    with pytest.raises(ResourceLimitError):
        inspect(source, limits=replace(AnatomyLimits(), **{field: total-1}))


def test_predictor_revision_changes_title_with_identical_encoded_bytes(tmp_path):
    from opendoc_formats.native.pdf_metadata import read_info

    data = bytearray(b'%PDF-1.7\n')
    records = {0: (0, 0, 65535), 100: (2, 4, 0)}
    append(data, records, 1, b'<< /Type /Catalog /Pages 2 0 R >>')
    append(data, records, 2, b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>')
    append(data, records, 3, b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] >>')
    # Two 1-bit samples per byte. Horizontal differencing flips only bit 6
    # of bytes with bit 7 set, leaving ASCII syntax and all padding untouched.
    filters = '/Filter /FlateDecode /DecodeParms << /Predictor 11 0 R /BitsPerComponent 1 /Columns 2 >>'
    append(data, records, 4, container([(100, b'<< /Title (A\xe1) >>')], filters=filters))
    append(data, records, 11, b'1')
    original, previous = xref(data, 80, records)
    data = bytearray(original)
    records = {}
    append(data, records, 11, b'2')
    revised, _ = xref(data, 81, records, previous=previous)
    snapshot = inspect(revised, capture=True)
    details = dict(snapshot.details)
    assert details['decoded_object_streams'] == 1
    assert details['decoded_object_stream_views'] == 2
    old, = details['compressed_object_links']
    new, = details['compressed_object_current_links']
    assert old['container_sha256'] == new['container_sha256']
    assert old['decoded_range'] == new['decoded_range']
    assert old['member_sha256'] != new['member_sha256']
    path = tmp_path / 'predictor.pdf'
    for source, link, code in [(original, old, 0xe1), (revised, new, 0xa1)]:
        path.write_bytes(source)
        assert read_info(path)['title'] == 'A' + chr(code)
        member = next(item for item in snapshot.items if item.locator == link['member_locator'])
        assert member.payload == b'<< /Title (A' + bytes([code]) + b') >> '
