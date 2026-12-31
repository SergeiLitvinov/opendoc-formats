"""Cross-container PDF parameter witnesses and revision boundaries."""

import hashlib
import json
import zlib
from dataclasses import replace
from threading import Event

import pytest

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.errors import InvalidDocumentError, OperationCancelledError, ResourceLimitError, UnsupportedDocumentError
from tests.native.test_pdf_extends import inspect, xref


def container(entries, *, count=None, first=None, filters=None, length=None):
    raw = bytearray()
    header = bytearray()
    for number, body in entries:
        header += f'{number} {len(raw)} '.encode()
        raw += body + b' '
    payload = header + raw
    if filters:
        payload = zlib.compress(payload)
    return (f'<< /Type /ObjStm /N {count or len(entries)} /First {first or len(header)} '
            f'/Length {length or len(payload)} {filters or ""} >>\nstream\n'.encode() + payload + b'\nendstream')


def append(data, records, number, body):
    records[number] = (1, len(data), 0)
    data += f'{number} 0 obj\n'.encode() + body + b'\nendobj\n'


def document(*, provider_count='21 0 R', length=None, override=None, leaf=6, consumer=4):
    data = bytearray(b'%PDF-1.7\n')
    records = {0: (0, 0, 65535)}
    append(data, records, 1, b'<< /Type /Catalog /Pages 2 0 R >>')
    append(data, records, 2, b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>')
    append(data, records, 3, b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 400] >>')
    append(data, records, consumer, container(
        [(100, b'<< /Title (Compressed parameters) >>')], count='11 0 R', first='12 0 R',
        filters='/Filter 13 0 R /DecodeParms 14 0 R', length=length,
    ))
    entries = [(11, b'1'), (12, b'6'), (13, b'[15 0 R]'), (14, b'[<< /Predictor 16 0 R >>]'),
               (15, b'/FlateDecode'), (16, b'1')]
    append(data, records, 5, container(entries, count=provider_count, filters='/Filter /FlateDecode'))
    append(data, records, leaf, container([(21, b'6')]))
    records.update({number: (2, 5, i) for i, (number, _) in enumerate(entries)})
    records.update({21: (2, leaf, 0), 100: (2, consumer, 0)})
    records.update(override or {})
    return xref(data, 80, records)


def current(snapshot, number):
    return next(row for row in dict(snapshot.details)['compressed_object_current_links'] if row['object'] == number)


@pytest.mark.parametrize('leaf, consumer', [(6, 4), (4, 6)])
@pytest.mark.parametrize('capture', [True, False])
def test_forward_and_reverse_chains_have_exact_member_evidence(leaf, consumer, capture):
    source, primary = document(leaf=leaf, consumer=consumer)
    snapshot = inspect(source, capture=capture)
    json.dumps(snapshot.to_dict())
    assert dict(snapshot.details)['decoded_object_streams'] == 3
    link = current(snapshot, 100)
    assert link['status'] == 'matched-declared-member'
    fields = link['current_parameters']['source_integer_observations']
    assert set(fields) == {'N', 'First', 'Filter', 'Filter[0]', 'DecodeParms', 'DecodeParms[0]/Predictor'}
    for field, records in fields.items():
        witness, = records
        member = next(item for item in snapshot.items if item.locator == witness['member_locator'])
        assert witness['sha256'] == member.sha256
        assert witness['container_xref'] == witness['selected_xref'] == primary
        assert witness['object_stream'] == 5 and witness['source_byte_range'] is None
        assert 'offset' not in witness and 'end' not in witness
        assert witness['decoded_range']['end'] - witness['decoded_range']['start'] == member.size
        assert witness['container_offset'] == dict(member.details)['container_offset']
        if capture:
            assert hashlib.sha256(member.payload).hexdigest() == member.sha256
        else:
            assert member.payload is None
    assert fields['N'][0]['value'] == 1
    assert fields['Filter[0]'][0]['value'] == 'FlateDecode'
    assert current(snapshot, 11)['current_parameters']['source_integer_observations']['N'][0]['object_stream'] == leaf


@pytest.mark.parametrize('options, error, message', [
    ({'provider_count': '11 0 R'}, InvalidDocumentError, 'cyclic'),
    ({'provider_count': '100 0 R'}, InvalidDocumentError, 'cyclic'),
    ({'length': '11 0 R'}, UnsupportedDocumentError, 'compressed indirect Length'),
    ({'override': {11: (2, 5, 1)}}, InvalidDocumentError, 'index/object mismatch'),
    ({'override': {11: (2, 5, 99)}}, InvalidDocumentError, 'index/object mismatch'),
    ({'override': {11: (2, 77, 0)}}, InvalidDocumentError, 'container record'),
    ({'override': {11: (2, 1, 0)}}, InvalidDocumentError, 'index/object mismatch'),
    ({'provider_count': '21 1 R'}, InvalidDocumentError, 'generation'),
])
def test_invalid_cross_container_references_fail_closed(options, error, message):
    with pytest.raises(error, match=message):
        inspect(document(**options)[0])


@pytest.mark.parametrize('value', [6, 7])
def test_transitive_provider_is_rechecked_after_incremental_replacement(value):
    original, previous = document()
    data = bytearray(original)
    records = {21: (2, 7, 0)}
    append(data, records, 7, container([(21, str(value).encode())]))
    source, _ = xref(data, 81, records, previous=previous)
    snapshot = inspect(source)
    link = current(snapshot, 100)
    if value == 6:
        assert link['status'] == 'matched-declared-member'
        assert current(snapshot, 11)['current_parameters']['source_integer_observations']['N'][0]['object_stream'] == 7
    else:
        assert link['status'] == 'container-unsupported-current-parameter'
        assert 'provider' in link['current_parameters']['error']
        assert 'member_locator' not in link
        assert current(snapshot, 11)['status'] == 'container-changed-from-decoded-parameters'
    historical = next(row for row in dict(snapshot.details)['compressed_object_links'] if row['object'] == 100)
    assert historical['status'] == 'matched-declared-member'


@pytest.mark.parametrize('leaf, consumer', [(6, 4), (4, 6)])
def test_container_dependencies_share_depth_limit(leaf, consumer):
    with pytest.raises(ResourceLimitError, match='max_pdf_depth'):
        inspect(document(leaf=leaf, consumer=consumer)[0], limits=replace(AnatomyLimits(), max_pdf_depth=2))


def test_independent_reader_and_native_metadata_match_without_repair(tmp_path):
    from opendoc_formats.native.pdf_metadata import read_info

    source, _ = document()
    path = tmp_path / 'chain.pdf'
    path.write_bytes(source)
    assert read_info(path)['title'] == 'Compressed parameters'
    with pytest.importorskip('pymupdf').open(stream=source, filetype='pdf') as reader:
        assert reader.metadata['title'] == read_info(path)['title']
        assert reader.xref_stream(4) == b'100 0 << /Title (Compressed parameters) >> '
        assert not reader.is_repaired
    assert path.read_bytes() == source


def test_cancellation_between_provider_and_consumer(monkeypatch):
    from opendoc_formats.native import pdf_object_streams

    source, _ = document()
    stop = Event()
    calls = []
    decode = pdf_object_streams.decode

    def cancel_after_decode(*args, **kwargs):
        calls.append(kwargs['location'])
        result = decode(*args, **kwargs)
        stop.set()
        return result

    monkeypatch.setattr(pdf_object_streams, 'decode', cancel_after_decode)
    with pytest.raises(OperationCancelledError):
        inspect(source, cancelled=stop.is_set)
    assert len(calls) == 1


@pytest.mark.parametrize('field', ['max_items', 'max_total_bytes'])
def test_exact_budget_counts_shared_members_once_and_includes_dependency_work(field):
    source, _ = document()
    snapshot = inspect(source)
    details = dict(snapshot.details)
    xref_item, = [item for item in snapshot.items if item.kind == 'pdf-xref-stream']
    if field == 'max_total_bytes':
        total = xref_item.size + details['xref_decode_work_bytes'] + details['object_stream_work_bytes']
    else:
        total = 1 + len(dict(xref_item.details)['entries'])
        total += sum(item.kind in {'pdf-object-stream', 'pdf-compressed-object'} for item in snapshot.items)
        total += details['object_stream_member_reference_items'] + details['source_integer_work_items']
        total += details['object_stream_link_work_items'] + details['object_stream_extends_work_items']
    inspect(source, limits=replace(AnatomyLimits(), **{field: total}))
    with pytest.raises(ResourceLimitError):
        inspect(source, limits=replace(AnatomyLimits(), **{field: total - 1}))


def test_historical_redeclaration_after_compressed_to_plain_parameter_change():
    original, previous = document()
    data = bytearray(original)
    records = {100: (2, 4, 0)}
    append(data, records, 11, b'2')
    source, _ = xref(data, 81, records, previous=previous)
    snapshot = inspect(source)
    rows = [row for row in dict(snapshot.details)['compressed_object_links'] if row['object'] == 100]
    assert {row['status'] for row in rows} == {'matched-declared-member', 'container-changed-from-decoded-parameters'}
    assert current(snapshot, 100)['status'] == 'container-changed-from-decoded-parameters'
