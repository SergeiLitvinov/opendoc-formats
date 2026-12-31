"""A supplement can use a prior integer only when no newer record masks it."""

import json
from io import BytesIO
from threading import Event

import pytest

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.errors import InvalidDocumentError, OperationCancelledError, ResourceLimitError, UnsupportedDocumentError
from tests.binary_fixtures import own_pdf
from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_revision_layouts import LINEAR
from tests.native.test_pdf_xref_state import latest
from tests.native.test_pdf_xref_work_budget import inspect as limited
from tests.native.test_pdf_xref_work_budget import syntax_threshold
from tools.pdf_hybrid_lengths import REPORT, classify, originals


def base(kind='classic'):
    data = LINEAR.read_bytes()
    scalar = len(data)
    data += b'23 0 obj\n14\nendobj\n'
    if kind == 'stream':
        source = xref(data, 24, {23: (1, scalar, 0)}, previous=latest(data))[0]
        return source.replace(b'/Size 101 /Root 1 0 R /Info 100 0 R', b'/Size 25 /Root 12 0 R /Info 8 0 R  ')
    primary = len(data)
    return data + (f'xref\n23 1\n{scalar:010} 00000 n \ntrailer\n<< /Size 24 /Root 12 0 R /Prev {latest(data)} >>\n'
                   f'startxref\n{primary}\n%%EOF\n').encode()


def update(data, *, start=20, mask='', shadow=False):
    previous, container = latest(data), len(data)
    member, stream = start+1, start+2
    size = max(25 if b"24 0 obj" in data else 24, stream+1)
    body = f'{member} 0 << /X {stream} 0 R >>'.encode()
    data += (f'{start} 0 obj\n<< /Type /ObjStm /N 1 /First 5 /Length {len(body)} >>\nstream\n'.encode()
             + body + b'\nendstream\nendobj\n')
    supplement = len(data)
    raw = b'\x02'+start.to_bytes(4, 'big')+b'\0\0'+b'\x01'+supplement.to_bytes(4, 'big')+b'\0\0'
    data += (f'{stream} 0 obj\n<< /Type /XRef /Size {size} /Index [{22 if shadow else member} 2] '
             '/W [1 4 2] /Length 23 0 R >>\nstream\n').encode()+raw+b'\nendstream\nendobj\n'
    primary = len(data)
    return data + (f'xref\n{start} 1\n{container:010} 00000 n \n{mask}trailer\n'
                   f'<< /Size {size} /Root 12 0 R /Prev {previous} /XRefStm {supplement} >>\n'
                   f'startxref\n{primary}\n%%EOF\n').encode()


@pytest.mark.parametrize('kind', ['classic', 'stream'])
def test_inherited_integer_survives_two_hybrid_updates(kind):
    source = base(kind)
    first = update(source)
    data = update(first, start=26)
    snapshot = inspect(data, pdf_resolve_xrefs=True, capture=True)
    report = dict(snapshot.details)
    assert not report['object_stream_revision_stop_reason']
    sections = [dict(i.details) for i in snapshot.items[:5]]
    assert [s['offset'] for s in sections] == [
        latest(data), data.index(b'28 0 obj'), latest(first), data.index(b'22 0 obj'), latest(source)]
    for i in (1, 3):
        length = sections[i]['length_source']
        assert length['table'] == sections[i-1]['offset']
        assert length['selected_xref'] == latest(source)
        assert length['offset'] == len(LINEAR.read_bytes()) and length['value'] == 14
        assert snapshot.items[i].payload == data[sections[i]['offset']:sections[i]['end']]
    rows = [r for r in report['compressed_member_reference_declarations'] if r['reference']['object'] in (22, 28)]
    assert len(rows) == 4
    for row in rows:
        assert row['target_body_resolved'] and row['target_xref_stream_role'] == 'hybrid-supplement'
        assert row['target_stream_length_observation']['revision_xref'] == latest(source)


@pytest.mark.parametrize('mask', ['00000 f', '00001 n'])
def test_current_table_blocks_fallback(mask):
    with pytest.raises(UnsupportedDocumentError, match='in-use entry'):
        inspect(update(base(), mask=f'23 1\n0000000000 {mask} \n'))


def test_supplement_cannot_bootstrap_its_own_length():
    with pytest.raises(InvalidDocumentError, match='shadows inherited'):
        inspect_binary(update(base(), shadow=True), pdf_source=True, pdf_decode_xrefs=True)


def test_hidden_integer_cannot_prove_revision_ownership():
    source = LINEAR.read_bytes()
    fake = b'23 0 obj\n14\nendobj'
    source += f'19 0 obj\n<< /Length {len(fake)} >>\nstream\n'.encode()+fake+b'\nendstream\nendobj\n'
    source, _ = xref(source, 24, {23: (1, source.index(fake), 0)}, previous=latest(source))
    result = dict(inspect(update(source)).details)
    assert result['object_stream_revision_stop_reason'] == 'unconfirmed-length-owner'
    owner, = result['xref_length_owners']
    assert not owner['ownership_proven'] and owner['revision_xref'] is None
    targets = [r for r in result['compressed_member_reference_declarations'] if r['reference']['object'] == 22]
    assert targets and all(not row['ownership_proven'] for row in targets)


def test_redeclared_integer_without_member_references_keeps_its_physical_owner():
    source = own_pdf()[0]
    scalar = len(source)
    source += b'23 0 obj\n14\nendobj\n'
    physical = len(source)
    for _ in range(2):
        source += (f'xref\n23 1\n{scalar:010} 00000 n \ntrailer\n'
                   f'<< /Size 24 /Root 1 0 R /Prev {latest(source)} >>\n'
                   f'startxref\n{len(source)}\n%%EOF\n').encode()
    data = update(source).replace(b'/Root 12 0 R', b'/Root 1 0 R ').replace(b'/X 22 0 R', b'/X (none)')
    result = classify(data)
    pair, = result['pairs']
    assert pair['kind'] == 'indirect' and pair['object'] == 23
    owner, = result['owners']
    assert owner['ownership_proven'] and owner['offset'] == scalar
    assert owner['revision_xref'] == physical < owner['selected_xref'] == latest(source) < owner['table'] == latest(data)
    assert not dict(inspect(data).details)['compressed_member_reference_declarations']


def test_survey_ignores_literal_marker_and_distinguishes_direct_value():
    assert classify(own_pdf()[0].replace(b'startxref', b'% /XRefStm 123\nstartxref'))['status'] == 'no-pair'
    data = update(base()).replace(b'/Length 23 0 R', b'/Length 14    ')
    pair, = classify(data)['pairs']
    assert pair['kind'] == 'direct' and pair['length'] == 14


def test_original_survey_distinguishes_physical_streams_and_declarations():
    report = json.loads(REPORT.read_bytes())
    assert sum(report['counts'].values()) == len(originals())
    pairs = [(r['sha256'], p) for r in report['evidence'] for p in r.get('pairs', [])]
    assert len(pairs) == sum(report['lengths'].values())
    assert len({(key, p['supplement']) for key, p in pairs}) < len(pairs)
    for _, pair in pairs:
        if pair['kind'] == 'direct':
            assert pair['encoded_end']-pair['encoded_start'] == pair['length']


def test_scalar_header_must_start_on_the_first_digit():
    data = base()
    offset = len(LINEAR.read_bytes())
    data = data.replace(b'23 0 obj\n14', b'123 0 obj\n14')
    data = data.replace(f'{offset:010} 00000 n'.encode(), f'{offset+1:010} 00000 n'.encode())
    data = data.replace(f'startxref\n{latest(data)}'.encode(), f'startxref\n{latest(data)+1}'.encode())
    with pytest.raises(InvalidDocumentError, match='Length header mismatch'):
        inspect(update(data))


def test_cancel_during_deferred_lookup(monkeypatch):
    from opendoc_formats.native import pdf_xref_streams

    data = update(base())
    stop = Event()
    original = pdf_xref_streams.hybrid_length

    def cancel(*args, **kwargs):
        if latest(base()) in kwargs['seen']:
            stop.set()
        return original(*args, **kwargs)

    monkeypatch.setattr(pdf_xref_streams, 'hybrid_length', cancel)
    with pytest.raises(OperationCancelledError):
        inspect(data, cancelled=stop.is_set)
    assert stop.is_set()


def test_previous_supplement_can_supply_the_integer():
    source = LINEAR.read_bytes()
    scalar = len(source)
    source += b'23 0 obj\n14\nendobj\n'
    supplement = len(source)
    source += (b'24 0 obj\n<< /Type /XRef /Size 25 /Index [23 1] /W [1 4 2] /Length 7 >>\nstream\n'
               + b'\x01'+scalar.to_bytes(4, 'big')+b'\0\0\nendstream\nendobj\n')
    primary = len(source)
    source += (f'xref\n24 1\n{supplement:010} 00000 n \ntrailer\n'
               f'<< /Size 25 /Root 12 0 R /XRefStm {supplement} /Prev {latest(LINEAR.read_bytes())} >>\n'
               f'startxref\n{primary}\n%%EOF\n').encode()
    result = inspect(update(source))
    assert dict(result.items[1].details)['length_source']['selected_xref'] == supplement
    rows = dict(result.details)['compressed_member_reference_declarations']
    targets = [r for r in rows if r['reference']['object'] == 22]
    assert len(targets) == 2
    for row in targets:
        assert row['target_stream_length_observation']['revision_xref'] == primary
        assert row['target_body_resolved']


def test_intervening_free_record_blocks_an_older_number():
    source = base()
    updated, _ = xref(source, 25, {23: (0, 0, 1)}, previous=latest(source))
    with pytest.raises(UnsupportedDocumentError, match='in-use entry'):
        inspect(update(updated))


def test_shared_syntax_budget_and_dictionary_only_mode():
    data = update(base())
    threshold = syntax_threshold(data)
    limited(data, threshold, resolve=False)
    with pytest.raises(ResourceLimitError, match='max_pdf_tokens'):
        limited(data, threshold-1, resolve=False)
    section = dict(inspect_binary(data, pdf_source=True).items[1].details)
    assert not section['stream_entries_decoded'] and 'length_source' not in section
    with pytest.raises(UnsupportedDocumentError, match='direct nonnegative Length'):
        inspect(data.replace(b'%PDF-1.5', b'%PDF-2.0', 1))


@pytest.mark.parametrize('kind', ['classic', 'stream'])
def test_qpdf_confirms_prior_value_and_direct_control_bytes(kind):
    pikepdf = pytest.importorskip('pikepdf')
    source = base(kind)
    data = update(source)
    section = dict(inspect(data).items[1].details)
    with pikepdf.open(BytesIO(source), attempt_recovery=False) as doc:
        assert doc.get_object(23, 0) == section['length_source']['value']
        assert not doc.get_warnings()
    direct = data.replace(b'/Length 23 0 R', b'/Length 14    ')
    with pikepdf.open(BytesIO(direct), attempt_recovery=False) as doc:
        assert doc.get_object(22, 0).read_raw_bytes() == data[section['encoded_start']:section['encoded_end']]
        assert not doc.get_warnings()
