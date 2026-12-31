"""Structural linearization fixtures with independently encoded hint fragments."""

import hashlib
import zlib
from dataclasses import replace
from threading import Event

import pytest

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.errors import OperationCancelledError, ResourceLimitError
from tests.native.test_pdf_extends import inspect
from tests.native.test_pdf_revision_layouts import LINEAR, hybrid_append


def hint_bytes():
    source = LINEAR.read_bytes()
    start = source.index(b'stream\n', source.index(b'/S 38'))+7
    return zlib.decompress(source[start:])


def section(stream, first, records, trailer):
    if not stream:
        raw = b''.join(f'{offset:010} {gen:05} {state} \n'.encode() for offset, gen, state in records)
        return f'xref\n{first} {len(records)}\n'.encode()+raw+b'trailer\n<< '+trailer+b' >>\n'
    raw = b''.join(bytes([int(state == 'n')])+offset.to_bytes(4, 'big')+gen.to_bytes(2, 'big')
                   for offset, gen, state in records)
    return (f'{first+len(records)-1} 0 obj\n<< /Type /XRef /W [1 4 2] /Index [{first} {len(records)}] '
            f'/Length {len(raw)} '.encode()+trailer+b' >>\nstream\n'+raw+b'\nendstream\nendobj\n')


def mixed(front_stream, *, split=17, indirect=False, extra=b'', shared=38, payload=None, after=False, content=False,
          stream_marker=None):
    raw = hint_bytes() if payload is None else payload
    first = 256
    data = bytearray(b' ' * first)
    data += b' ' * 512
    catalog = len(data)
    data += b'9 0 obj\n<< /Type /Catalog /Pages 1 0 R >>\nendobj\n'
    page_body = b'11 0 obj\n<< /Type /Page /Parent 1 0 R /MediaBox [0 0 100 100] >>\nendobj\n'
    if content:
        page_body = page_body.replace(b'/MediaBox [0 0 100 100]', b'/Contents 12 0 R')
        stream = b'12 0 obj\n<< /Length 0 >>\nstream\n\nendstream\nendobj\n'
        page_body += stream
    if after:
        page = len(data)
        data += page_body
        end = len(data)
    hint = len(data)
    part = zlib.compress(raw[:split])
    length = b'12 0 R' if indirect else str(len(part)).encode()
    data += (f'10 0 obj\n<< /Filter /FlateDecode /S {shared} /Length '.encode()+length+b' >>\nstream\n'
             +part+b'\nendstream\nendobj\n')
    scalar = len(data)
    if indirect:
        data += f'12 0 obj\n{len(part)}\nendobj\n'.encode()
    hint_size = len(data)-hint
    if not after:
        page = len(data)
        data += page_body
        end = len(data)
    pages = len(data)
    data += b'1 0 obj\n<< /Type /Pages /Count 1 /Kids [11 0 R] >>\nendobj\n'
    overflow = len(data)
    rest = raw[split:].hex().encode()+b'>'
    data += (f'2 0 obj\n<< /Filter /ASCIIHexDecode /Length {len(rest)} '.encode()+extra+b' >>\nstream\n'
             +rest+b'\nendstream\nendobj\n')
    main = len(data)
    tail = [(0, 65535, 'f'), (pages, 0, 'n'), (overflow, 0, 'n')]
    if not front_stream:
        tail.append((main, 0, 'n'))
    data += section(not front_stream, 0, tail, f'/Size {len(tail)}'.encode())
    data += f'startxref\n{first}\n%%EOF\n'.encode()
    entries = [(offset, 0, 'n') for offset in (15, catalog, hint, page)]
    if indirect:
        entries.append((scalar, 0, 'n'))
    if content:
        assert not indirect
        entries.append((end-len(stream), 0, 'n'))
    if front_stream:
        entries.append((first, 0, 'n'))
    front = section(front_stream, 8, entries, f'/Size {8+len(entries)} /Root 9 0 R /Prev {main}'.encode())
    if front_stream and stream_marker is not None:
        front += f'startxref\r\n{stream_marker}\r\n%%EOF\r\n'.encode()
    if not front_stream:
        front += b'startxref\n0\n%%EOF\n'
    data[first:first+len(front)] = front
    target = main+len(b'xref\n0 3') if front_stream else main
    header = (b'%PDF-1.5\n%\xbf\xf7\xa2\xfe\n8 0 obj\n<< /Linearized 1 '
              +f'/L {len(data)} /H [{hint} {hint_size} {overflow} {main-overflow}] '.encode()
              +f'/O 11 /E {end} /N 1 /T {target} >>\nendobj\n'.encode())
    data[:len(header)] = header
    return bytes(data)


@pytest.mark.parametrize('front_stream', [False, True])
@pytest.mark.parametrize('split', [17, 38, 50])
@pytest.mark.parametrize('indirect', [False, True])
def test_mixed_sections_and_overflow_have_one_coordinate_space(front_stream, split, indirect):
    source = mixed(front_stream, split=split, indirect=indirect)
    report = dict(inspect(source).details)
    assert not report['object_stream_revision_stop_reason']
    base, = report['object_stream_revision_ranges']
    assert base['layout'] == 'linearized' and base['end'] == len(source)
    hint = report['linearization_hints']
    assert hint['first_xref_kind'] == ('stream' if front_stream else 'table')
    assert hint['main_xref_kind'] == ('table' if front_stream else 'stream')
    primary, overflow = hint['parts']
    assert primary['decoded_end'] == overflow['decoded_start'] == split
    assert primary['filter_chain'] == ['FlateDecode'] and overflow['filter_chain'] == ['ASCIIHexDecode']
    assert hint['decoded_sha256'] == hashlib.sha256(hint_bytes()).hexdigest()
    assert hint['page_header']['min_objects'] == 2 and hint['shared_header']['total_entries'] == 2
    for table in hint['tables']:
        assert table['sha256'] == hashlib.sha256(hint_bytes()[table['start']:table['end']]).hexdigest()
    updated = dict(inspect(hybrid_append(source, False)).details)
    assert updated['linearization_hints'] == hint
    assert all(r['target_body_resolved'] for r in updated['compressed_member_reference_declarations'])


@pytest.mark.parametrize('kwargs', [
    {'extra': b'/S 38'}, {'shared': 999}, {'shared': 35}, {'split': 0},
    {'payload': hint_bytes()[:60]}, {'payload': hint_bytes()[:46]+b'\xff'*4+hint_bytes()[50:]},
])
def test_invalid_hints_do_not_prove_ownership(kwargs):
    report = dict(inspect(hybrid_append(mixed(True, **kwargs), False)).details)
    assert report['object_stream_revision_stop_reason'] == 'unconfirmed-hint-stream'
    assert report['linearization_hints']['status'] == 'unconfirmed'
    assert not any(row['ownership_proven'] for row in report['compressed_member_reference_declarations'])


def test_hint_bytes_share_the_revision_budget():
    source = mixed(False, indirect=True)
    snapshot = inspect(source)
    report = dict(snapshot.details)
    total = sum(item.size for item in snapshot.items)+report['xref_decode_work_bytes']+report['object_stream_work_bytes']
    inspect(source, limits=replace(AnatomyLimits(), max_total_bytes=total))
    with pytest.raises(ResourceLimitError):
        inspect(source, limits=replace(AnatomyLimits(), max_total_bytes=total-1))


def test_cancel_before_overflow(monkeypatch):
    from opendoc_formats.native import pdf_revision_inventory

    stop = Event()
    original = pdf_revision_inventory.decode

    def cancel(*args, **kwargs):
        result = original(*args, **kwargs)
        stop.set()
        return result

    monkeypatch.setattr(pdf_revision_inventory, 'decode', cancel)
    with pytest.raises(OperationCancelledError):
        inspect(mixed(True), cancelled=stop.is_set)


@pytest.mark.parametrize('front_stream', [False, True])
def test_primary_hint_after_first_page(front_stream):
    source = mixed(front_stream, after=True, indirect=True)
    report = dict(inspect(source).details)
    assert report['linearization_hints']['parts'][0]['offset'] == report['object_stream_revision_ranges'][0]['first_page_end']
    assert report['linearization_hints']['decoded_sha256'] == hashlib.sha256(hint_bytes()).hexdigest()


@pytest.mark.parametrize('bad', ['overlap', 'short', 'unindexed', 'wrong-object'])
def test_unconfirmed_overflow_location(bad):
    source = mixed(True)
    overflow = source.index(b'2 0 obj\n<< /Filter /ASCIIHexDecode')
    size = source.index(b'xref\n0 3') - overflow
    original = f'{overflow} {size}]'.encode()
    if bad == 'wrong-object':
        data = source.replace(b'2 0 obj\n<< /Filter /ASCIIHexDecode', b'5 0 obj\n<< /Filter /ASCIIHexDecode')
    elif bad == 'unindexed':
        data = source.replace(f'{overflow:010} 00000 n'.encode(), f'{overflow+1:010} 00000 n'.encode())
    else:
        replacement = f'{overflow-1} {size}]' if bad == 'overlap' else f'{overflow} {size-4}]'
        data = source.replace(original, replacement.encode())
    assert len(source) == len(data) and source != data
    report = dict(inspect(hybrid_append(data, False)).details)
    assert not report['object_stream_revision_ranges']
    assert all(not row['ownership_proven'] for row in report['compressed_member_reference_declarations'])
