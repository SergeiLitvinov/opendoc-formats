"""Revision-scoped traversal from compressed objects, including malformed edges."""

import hashlib
import json
from threading import Event

import pytest

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from opendoc_formats.errors import OperationCancelledError, ResourceLimitError
from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_object_streams import custom_stream_pdf
from tests.native.test_pdf_xref_state import latest
from tools.pdf_transitive_refs import REPORT


def graph(data, **options):
    return dict(inspect(data, pdf_transitive_refs=True, **options).details)['transitive_references']


def update(data, bodies):
    previous = latest(data)
    entries = {}
    for number, body in bodies.items():
        entries[number] = (1, len(data), 0)
        data += f'{number} 0 obj\n'.encode()+body+b'\nendobj\n'
    return xref(data, 99, entries, previous=previous)[0]


def test_opt_in_and_empty():
    data = custom_stream_pdf(members=[b'null'])[0]
    assert 'transitive_references' not in dict(inspect(data).details)
    assert graph(data)['nodes'] == 0
    with pytest.raises(ValueError, match='pdf_object_streams'):
        inspect_binary(data, pdf_transitive_refs=True)
    with pytest.raises(TypeError):
        inspect(data, pdf_transitive_refs=1)


def test_back_edges_and_diamond_reuse():
    data = custom_stream_pdf(members=[b'[1 0 R 1 0 R 7 0 R]'])[0]
    report = inspect(data, pdf_transitive_refs=True)
    details = json.loads(json.dumps(report.to_dict()))['details']
    result = details['transitive_references']
    assert [e['traversal'] for e in details['compressed_member_reference_declarations']] == [
        'expanded', 'reused', 'cycle']*2
    assert (result['cycles'], result['reused'], result['nodes'], result['max_depth']) == (4, 2, 8, 3)
    assert [e['source_object'] for e in result['edges']] == [1, 2, 3]*2
    for edge in result['edges']:
        ref = edge['reference']
        value = data[ref['offset']:ref['offset']+ref['length']]
        assert value == f"{ref['object']} 0 R".encode()
        assert ref['sha256'] == hashlib.sha256(value).hexdigest()
    with pytest.raises(ResourceLimitError, match='max_pdf_depth'):
        graph(data, limits=AnatomyLimits(max_pdf_depth=2))
    assert graph(data, limits=AnatomyLimits(max_pdf_depth=3)) == result


def test_nested_current_generation_missing_and_stream_payload():
    data = custom_stream_pdf(members=[b'[1 0 R]'])[0]
    payload = b'77 0 R'
    current = update(data, {1: b'[20 0 R 20 1 R 81 0 R (88 0 R) % 66 0 R\n 21 0 R]',
                            20: b'<< /Length 6 /R 21 0 R >>\nstream\n'+payload+b'\nendstream',
                            21: b'[7 0 R]'})
    result = graph(current)
    rows = [e for e in result['edges'] if e['source_context'] == 'current']
    assert [e['reference']['object'] for e in rows] == [20, 21, 7, 20, 81, 21]
    assert [e['traversal'] for e in rows] == ['expanded', 'expanded', 'cycle', 'unresolved', 'unresolved', 'reused']
    assert rows[3]['status'] == 'generation-mismatch' and rows[4]['status'] == 'missing-target'
    assert rows[2]['target_inherited'] and rows[2]['target_revision_xref'] == latest(data)
    assert all(r['primary_xref'] == latest(current) for r in rows)
    assert [e['source_object'] for e in result['edges'] if e['source_context'] == 'historical'] == [1, 2, 3]


def test_nested_stream_uses_forward_length_and_ignores_raw_payload():
    data = custom_stream_pdf(members=[b'[1 0 R]'])[0]
    current = update(data, {1: b'[20 0 R]', 20: b'<< /Length 21 0 R >>\nstream\n77 0 R\nendstream', 21: b'6'})
    result = graph(current)
    stream, scalar = [e for e in result['edges'] if e['source_context'] == 'current']
    assert stream['target_stream_length_observation']['offset'] == scalar['target_offset']
    assert stream['target_body_status'] == 'matched-stream-body'
    assert scalar['reference']['object'] == 21 and not result['unresolved']


def test_inherited_member_uses_selected_revision_and_decoded_range():
    data, decoded, _ = custom_stream_pdf(members=[b'[8 0 R]', b'[7 0 R]'])
    current, primary = xref(data, 10, {7: (2, 4, 0)}, previous=latest(data))
    result = graph(current)
    row, = result['edges']
    assert row['source_context'] == 'historical' and row['primary_xref'] == primary
    assert row['source_revision_xref'] == latest(data) and row['source_object'] == 8
    ref = row['reference']
    assert decoded[ref['decoded_start']:ref['decoded_end']] == b'7 0 R'
    assert row['traversal'] == 'cycle' and result['cycles'] == 3


def test_unowned_spelling_does_not_expand():
    data = custom_stream_pdf(members=[b'[1 0 R]'])[0]
    body = b'20 0 obj (30 0 obj [88 0 R] endobj) endobj\n'
    extra = b'1 0 obj [30 0 R] endobj\n'
    current, _ = xref(data+extra+body, 99, {1: (1, len(data), 0),
                         30: (1, len(data)+len(extra)+body.index(b'30 0 obj'), 0)}, previous=latest(data))
    edge, = [r for r in graph(current)['edges'] if r['source_context'] == 'current']
    assert edge['target_body_status'] == 'matched-ordinary-body'
    assert edge['resolution_status'] == 'unconfirmed-target-revision' and edge['traversal'] == 'unresolved'


def test_cancellation_inside_graph(monkeypatch):
    from opendoc_formats.native import pdf_reference_graph

    data = custom_stream_pdf(members=[b'[1 0 R]'])[0]
    event = Event()
    original = pdf_reference_graph.walk

    def stop(roots, children, *args):
        def cancel(parent):
            event.set()
            yield from children(parent)
        return original(roots, cancel, *args)

    monkeypatch.setattr(pdf_reference_graph, 'walk', stop)
    with pytest.raises(OperationCancelledError):
        graph(data, cancelled=event.is_set)
    assert event.is_set()


def test_independent_base_graph_totals():
    cases = json.loads(REPORT.read_bytes())
    assert len(cases) == 4 and sum(c['edges_per_projection'] for c in cases.values()) == 4510
    assert sum(c['additional_edges'] for c in cases.values()) == 224
    for c in cases.values():
        assert c['direct_edges']+c['additional_edges'] == 2*c['edges_per_projection']
        assert c['cycles'] and c['reused'] and not c['unresolved']
