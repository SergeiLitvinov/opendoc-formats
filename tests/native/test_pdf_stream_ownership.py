"""Physical witnesses for stream lengths and xref objects referenced by ObjStm members."""

import hashlib
from threading import Event

import pytest

from opendoc_formats.errors import OperationCancelledError
from tests.native.test_pdf_compressed_parameters import append, container
from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_object_streams import custom_stream_pdf
from tests.native.test_pdf_revision_layouts import LINEAR, hybrid_append
from tests.native.test_pdf_xref_state import latest


def report(data, graph=False):
    return dict(inspect(data, pdf_transitive_refs=graph, capture=False).details)


def test_xref_self_entry_requires_verified_footer_and_expands_only_dictionary():
    data = custom_stream_pdf(members=[b'[6 0 R 6 1 R]'])[0]
    primary = latest(data)
    result = report(data, True)
    for row in result['compressed_member_reference_declarations']:
        if row['reference']['generation']:
            assert row['status'] == 'generation-mismatch' and not row['ownership_proven']
            continue
        assert row['target_xref_stream_role'] == 'primary'
        assert row['target_revision_xref'] == primary and row['ownership_proven']
        body = data[primary:data.index(b'\nstartxref', primary)]
        assert row['target_object_sha256'] == hashlib.sha256(body).hexdigest()
    edges = [r for r in result['transitive_references']['edges'] if r['source_object'] == 6]
    assert [(r['reference']['object'], r['traversal']) for r in edges] == [(1, 'expanded'), (7, 'cycle')]*2
    broken = data.replace(f'startxref\n{primary}'.encode(), f'startxref\n{primary+1}'.encode())
    updated, _ = xref(broken, 10, {}, previous=primary)
    failed = report(updated, True)
    assert failed['object_stream_revision_stop_reason'] == 'unconfirmed-footer'
    assert not failed['transitive_references']['edges']
    assert not any(r['target_body_resolved'] for r in failed['compressed_member_reference_declarations'])


def test_linearized_sections_share_physical_revision_and_hybrid_length_has_own_witness():
    base = LINEAR.read_bytes()
    data = hybrid_append(base, True).replace(b'/Other 1 0 R', b'/Other 6 0 R')
    rows = report(data)['compressed_member_reference_declarations']
    selected = [r for r in rows if r['source_context'] == 'current' and r['source_xref'] == data.index(b'22 0 obj')]
    assert [r['target_xref_stream_role'] for r in selected] == ['linearized-first', 'linearized-main']
    assert all(r['target_revision_xref'] == latest(base) and r['target_inherited'] for r in selected)
    data = data.replace(b'/First 11 0 R', b'/First 22 0 R')
    result = report(data, True)
    targets = [r for r in result['compressed_member_reference_declarations'] if r['reference']['object'] == 22]
    assert len(targets) == 2
    for row in targets:
        assert row['target_xref_stream_role'] == 'hybrid-supplement'
        length = row['target_stream_length_observation']
        assert length['revision_xref'] == latest(data) and length['ownership_proven']
        assert length['offset'] == data.index(b'23 0 obj') and length['value'] == 14
        assert row['target_body_resolved']


def indirect(*, forward=True, hidden=False, nested=False):
    data = bytearray(b'%PDF-1.7\n')
    entries = {7: (2, 4, 0), 8: (2, 5, 0), 9: (2, 6, 0)}
    append(data, entries, 4, container([(7, b'[2 0 R]' if nested else b'[1 0 R]')]))
    append(data, entries, 2, b'[1 0 R]')
    body = b'<< /Length 8 0 R >>\nstream\n77 0 R\nendstream'
    if forward:
        append(data, entries, 1, body)
    provider = container([(8, b'6')], count='9 0 R', filters='/Filter /FlateDecode')
    if hidden:
        fake = b'5 0 obj\n'+provider+b'\nendobj'
        append(data, entries, 55, f'<< /Length {len(fake)} >>\nstream\n'.encode()+fake+b'\nendstream')
        entries[5] = (1, data.index(fake), 0)
    else:
        append(data, entries, 5, provider)
    append(data, entries, 6, container([(9, b'1')]))
    if not forward:
        append(data, entries, 1, body)
    return xref(data, 10, entries)


@pytest.mark.parametrize('forward', [True, False])
@pytest.mark.parametrize('nested', [True, False])
def test_compressed_length_checks_the_provider_chain(forward, nested):
    data, primary = indirect(forward=forward, nested=nested)
    result = report(data, True)
    graph = result['transitive_references']
    assert not graph['unresolved']
    rows = graph['edges'] if nested else result['compressed_member_reference_declarations']
    stream, = [r for r in rows if r['reference']['object'] == 1 and r['source_context'] == 'current']
    length = stream['target_stream_length_observation']
    assert length['ownership_proven'] and length['revision_xref'] == primary
    assert length['value'] == 6 and 'offset' not in length
    assert all(r['reference']['object'] != 77 for r in graph['edges'])
    assert not report(data)['object_stream_revision_stop_reason']


def test_hidden_length_provider_cannot_prove_boundaries():
    data, _ = indirect(hidden=True)
    result = report(data, True)
    assert result['object_stream_revision_stop_reason'] == 'unconfirmed-length-owner'
    assert not result['object_stream_revision_ranges']
    assert not any(r['ownership_proven'] for r in result['compressed_member_reference_declarations'])


@pytest.mark.parametrize('value', [6, 7])
def test_changed_length_may_not_consume_the_stream_delimiter(value):
    data, primary = indirect()
    updated, latest_xref = xref(data+f'8 0 obj\n{value}\nendobj\n'.encode(), 11, {8: (1, len(data), 0)}, previous=primary)
    old, new = report(updated)['compressed_member_reference_declarations']
    assert old['target_stream_length_observation']['revision_xref'] == primary
    assert old['target_body_resolved']
    assert new['target_body_status'] == 'matched-stream-body'
    assert new['target_body_resolved'] == (value == 6)
    if value == 6:
        assert new['target_revision_xref'] == primary
        assert new['target_stream_length_observation']['revision_xref'] == latest_xref


def test_cancel_before_confirming_forward_length(monkeypatch):
    from opendoc_formats.native import pdf_revision_inventory

    data, _ = indirect()
    original = pdf_revision_inventory.finish_stream
    stop = Event()

    def cancel(parser, length):
        if length == 6:
            stop.set()
        return original(parser, length)

    monkeypatch.setattr(pdf_revision_inventory, 'finish_stream', cancel)
    with pytest.raises(OperationCancelledError):
        inspect(data, cancelled=stop.is_set)
    assert stop.is_set()


def test_xref_section_cannot_override_a_free_self_entry():
    data = bytearray(custom_stream_pdf(members=[b'[6 0 R]'])[0])
    start = data.index(b'stream\n', latest(data))+7
    data[start+5*7:start+6*7] = bytes(7)
    rows = report(bytes(data))['compressed_member_reference_declarations']
    assert rows and all(row['status'] == 'free-target' for row in rows)
    assert all(not row['ownership_proven'] and 'target_xref_stream_role' not in row for row in rows)


def test_replacement_compressed_length_has_its_own_revision():
    data, primary = indirect()
    output = bytearray(data)
    entries = {8: (2, 12, 0)}
    append(output, entries, 12, container([(8, b'6')]))
    updated, last = xref(output, 13, entries, previous=primary)
    old, current = report(updated)['compressed_member_reference_declarations']
    assert old['target_revision_xref'] == current['target_revision_xref'] == primary
    assert old['target_stream_length_observation']['revision_xref'] == primary
    assert current['target_stream_length_observation']['revision_xref'] == last
    assert current['target_inherited'] and current['ownership_proven']
