"""Primary PDF 1.x xref streams may borrow only unshadowed earlier integers."""

import zlib
from io import BytesIO
from threading import Event

import pytest

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.errors import InvalidDocumentError, OperationCancelledError, ResourceLimitError, UnsupportedDocumentError
from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_inherited_xref_length import base, update
from tests.native.test_pdf_revision_layouts import LINEAR
from tests.native.test_pdf_xref_state import latest
from tests.native.test_pdf_xref_work_budget import inspect as limited
from tests.native.test_pdf_xref_work_budget import syntax_threshold


def primary(source, number=25, records=None):
    if records is None:
        records = {0: (0, 0, 65535)}
    data, at = xref(source, number, records, previous=latest(source))
    tail = data[at:].replace(b'/Size 101 /Root 1 0 R /Info 100 0 R',
                             f'/Size {number+1} /Root 12 0 R /Info 8 0 R'.encode())
    return data[:at]+tail.replace(b'/Length 14 ', b'/Length 23 0 R ')


@pytest.mark.parametrize('kind', ['classic', 'stream', 'hybrid'])
def test_oldest_first_lookup_preserves_public_order_and_physical_owner(kind):
    origin = base('stream' if kind == 'stream' else 'classic')
    source = update(origin) if kind == 'hybrid' else origin
    first = primary(source)
    data = primary(first, 26)
    result = inspect(data, pdf_resolve_xrefs=True, capture=True)
    info = dict(result.details)
    assert not info['object_stream_revision_stop_reason']
    for i, at in enumerate([latest(data), latest(first)]):
        section = dict(result.items[i].details)
        assert section['offset'] == at
        assert result.items[i].payload == data[at:section['end']]
        witness = section['length_source']
        assert witness['primary_xref'] == at and 'table' not in witness
        assert witness['value'] == section['encoded_end']-section['encoded_start'] == 14
        owner = info['xref_length_owners'][i]
        assert owner['ownership_proven'] and owner['primary_xref'] == at
        assert owner['revision_xref'] == owner['selected_xref'] == latest(origin)
    selected, = [e for e in info['effective_xref_entries'] if e['object'] == 23]
    assert selected['xref_offset'] == latest(origin)


@pytest.mark.parametrize('record', [(0, 0, 1), (1, 0, 1), (1, 0, 0), (2, 20, 0), (3, 0, 0)])
def test_current_stream_must_not_declare_length_number(record):
    data = primary(base(), records={23: record})
    with pytest.raises(InvalidDocumentError, match='primary stream shadows inherited'):
        limited(data)


def test_default_and_multi_record_index_reject_shadowing_before_decoding():
    data = primary(base())
    for replacement in [b'', b'/Index [0 1 22 4] ']:
        with pytest.raises(InvalidDocumentError, match='shadows inherited'):
            limited(data.replace(b'/Index [0 1 25 1] ', replacement))


@pytest.mark.parametrize('record', [(0, 0, 1), (1, 0, 1), (2, 20, 0), (4, 0, 0)])
def test_intervening_record_prevents_resurrection(record):
    source = base()
    masked, _ = xref(source, 24, {23: record}, previous=latest(source))
    with pytest.raises(UnsupportedDocumentError, match='matching in-use'):
        limited(primary(masked))


def test_repeated_address_in_previous_revision_is_not_a_new_physical_owner():
    source = base()
    scalar = source.index(b'23 0 obj')
    repeated, at = xref(source, 24, {23: (1, scalar, 0)}, previous=latest(source))
    owner, = dict(inspect(primary(repeated)).details)['xref_length_owners']
    assert owner['revision_xref'] == latest(source) < owner['selected_xref'] == at
    with pytest.raises(InvalidDocumentError, match='shadows inherited'):
        limited(primary(source, records={23: (1, scalar, 0)}))


@pytest.mark.parametrize('duplicate', [False, True])
def test_prior_hybrid_supplement_must_be_unambiguous(duplicate):
    source = LINEAR.read_bytes()
    scalar = len(source)
    source += b'23 0 obj\n14\nendobj\n'
    supplement = len(source)
    source += (b'24 0 obj\n<< /Type /XRef /Size 25 /Index [23 1] /W [1 4 2] /Length 7 >>\nstream\n'
               + b'\x01'+scalar.to_bytes(4, 'big')+b'\0\0\nendstream\nendobj\n')
    table = len(source)
    extra = f'23 1\n{scalar:010} 00000 n \n' if duplicate else ''
    source += (f'xref\n{extra}24 1\n{supplement:010} 00000 n \ntrailer\n'
               f'<< /Size 25 /Root 12 0 R /XRefStm {supplement} /Prev {latest(LINEAR.read_bytes())} >>\n'
               f'startxref\n{table}\n%%EOF\n').encode()
    if duplicate:
        with pytest.raises(UnsupportedDocumentError, match='ambiguous inherited'):
            limited(primary(source))
    else:
        owner, = dict(inspect(primary(source)).details)['xref_length_owners']
        assert owner['revision_xref'] == table and owner['selected_xref'] == supplement


def test_hidden_scalar_does_not_authorize_primary_revision():
    source = LINEAR.read_bytes()
    fake = b'23 0 obj\n14\nendobj'
    source += f'19 0 obj\n<< /Length {len(fake)} >>\nstream\n'.encode()+fake+b'\nendstream\nendobj\n'
    source, _ = xref(source, 24, {23: (1, source.index(fake), 0)}, previous=latest(source))
    info = dict(inspect(primary(source)).details)
    assert info['object_stream_revision_stop_reason'] == 'unconfirmed-length-owner'
    owner, = info['xref_length_owners']
    assert not owner['ownership_proven'] and owner['revision_xref'] is None


def test_dictionary_mode_limits_and_invalid_dependencies():
    source = base()
    data = primary(source)
    section = dict(inspect_binary(data, pdf_source=True).items[0].details)
    assert not section['stream_entries_decoded'] and 'length_source' not in section
    threshold = syntax_threshold(data)
    with pytest.raises(ResourceLimitError, match='max_pdf_tokens'):
        limited(data, threshold-1, resolve=False)
    with pytest.raises(UnsupportedDocumentError, match='direct nonnegative Length'):
        limited(data.replace(b'%PDF-1.5', b'%PDF-2.0', 1))
    with pytest.raises(InvalidDocumentError, match='dependency'):
        limited(data.replace(b'/Length 23 0 R', b'/Length 25 0 R'))
    with pytest.raises(InvalidDocumentError, match='dependency'):
        limited(data.replace(b'/Length 23 0 R', b'/Length 26 0 R'))
    with pytest.raises(InvalidDocumentError, match='dependency'):
        limited(data.replace(f'/Prev {latest(source)}'.encode(), f'/Prev {latest(data)}'.encode()))
    with pytest.raises(InvalidDocumentError, match='Length'):
        limited(data.replace(b'23 0 obj\n14', b'23 0 obj\n11'))


def test_flate_uses_inherited_encoded_size_and_historical_owner():
    source = base()
    data = primary(source)
    header, body = data[len(source):].split(b'\nstream\n')
    encoded = zlib.compress(body[:14])
    revised = source.replace(b'23 0 obj\n14', f'23 0 obj\n{len(encoded)}'.encode())
    assert len(revised) == len(source)
    stream = header.replace(b'/Length', b'/Filter /FlateDecode /Length') + b'\nstream\n' + encoded + body[14:]
    first = revised+stream
    next_revision, _ = xref(first, 26, {23: (0, 0, 1)}, previous=latest(first))
    result = inspect(next_revision)
    section = dict(result.items[1].details)
    assert section['decoded_bytes'] == 14
    assert section['length_source']['value'] == len(encoded)
    owner, = dict(result.details)['xref_length_owners']
    assert owner['revision_xref'] == latest(source) and owner['primary_xref'] == latest(first)


def test_cancel_during_primary_retry(monkeypatch):
    from opendoc_formats.native import pdf_xref_streams

    source = base()
    stop = Event()
    original = pdf_xref_streams.hybrid_length

    def cancel(*args, **kwargs):
        if latest(source) in kwargs['seen']:
            stop.set()
        return original(*args, **kwargs)

    monkeypatch.setattr(pdf_xref_streams, 'hybrid_length', cancel)
    with pytest.raises(OperationCancelledError):
        inspect(primary(source), cancelled=stop.is_set)


def test_qpdf_checks_number_and_same_offset_direct_control():
    pikepdf = pytest.importorskip('pikepdf')
    source = base()
    data = primary(source)
    section = dict(inspect(data).items[0].details)
    with pikepdf.open(BytesIO(source), attempt_recovery=False) as doc:
        assert doc.get_object(23, 0) == section['length_source']['value']
        assert not doc.get_warnings()
    direct = data.replace(b'/Length 23 0 R', b'/Length 14    ')
    with pikepdf.open(BytesIO(direct), attempt_recovery=False) as doc:
        assert doc.get_object(25, 0).read_raw_bytes() == data[section['encoded_start']:section['encoded_end']]
        assert not doc.get_warnings()
