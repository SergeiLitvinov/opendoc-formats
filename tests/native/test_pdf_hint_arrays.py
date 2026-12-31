"""Base-revision indirect arrays and ObjStm membership in a physical hint group."""

import struct

import pytest

from tests.native.test_pdf_extends import xref
from tests.native.test_pdf_hint_records import records
from tests.native.test_pdf_linear_hints import section


def fixture(*, packed=True, direct=False, refs=b'[12 0 R 13 0 R]', kids=b'[11 0 R]', count=b'1', delta=0,
            wrong=False, gap=False, missing=False):
    data = bytearray(b' '*768)
    catalog = len(data)
    data += b'9 0 obj\n<< /Type /Catalog /Pages 1 0 R >>\nendobj\n'
    hint = len(data)
    content = refs if direct else b'4 0 R'
    page = b'11 0 obj\n<< /Type /Page /Parent 1 0 R /Contents '+content+b' >>\nendobj\n'
    stream = b' 0 obj\n<< /Length 1 >>\nstream\n \nendstream\nendobj\n'
    bodies = [page, b'12'+stream, b'13'+stream]
    if gap:
        bodies.insert(2, b'13 0 obj\n<< >>\nendobj\n')
        bodies[-1] = b'14'+stream
    values = [kids, count, refs]
    if packed:
        header = b''
        body = b''
        for n, value in enumerate(values, 2):
            header += f'{n} {len(body)} '.encode()
            body += value+b' '
        bodies.append((f'14 0 obj\n<< /Type /ObjStm /Length {len(header+body)} /N 3 /First {len(header)} >>\n'
                       'stream\n').encode()+header+body+b'\nendstream\nendobj\n')
    size = sum(map(len, bodies))
    raw = (struct.pack('>IIHIHIHIHHHHH', len(bodies), hint, 0, size, 0, len(page), 0,
                       sum(map(len, bodies[1:4 if gap else 3]))+delta, 0, 0, 0, 0, 4)
           +struct.pack('>IIIIHIH', 0, 0, 1, 1, 2, size, 0)+bytes([0, (len(bodies)-1)<<6]))
    data += f'10 0 obj\n<< /Length {len(raw)} /S 36 >>\nstream\n'.encode()+raw+b'\nendstream\nendobj\n'
    length = len(data)-hint
    offsets = [15, catalog, hint]
    for part in bodies:
        offsets.append(len(data))
        data += part
    end = len(data)
    data += b'1 0 obj\n<< /Type /Pages /Count 3 0 R /Kids 2 0 R >>\nendobj\n'
    entries = [(0, 0, 65535), (1, end, 0)]
    for i, value in enumerate(values):
        if missing and i == 2:
            entries.append((0, 0, 0))
        elif packed:
            entries.append((2, 14, 1 if wrong and i == 2 else i))
        else:
            entries.append((1, len(data), 0))
            data += f'{2+i} 0 obj\n'.encode()+value+b'\nendobj\n'
    main = len(data)
    entries.append((1, main, 0))
    table = b''.join(struct.pack('>BIH', *entry) for entry in entries)
    data += (b'5 0 obj\n<< /Type /XRef /Size 15 /Index [0 6] /W [1 4 2] /Length 42 >>\nstream\n'
             +table+b'\nendstream\nendobj\nstartxref\n256\n%%EOF\n')
    front = section(False, 8, [(o, 0, 'n') for o in offsets],
                    f'/Size {8+len(offsets)} /Root 9 0 R /Prev {main}'.encode())+b'startxref\n0\n%%EOF\n'
    data[256:256+len(front)] = front
    linear = (f'%PDF-1.7\n%xxxx\n8 0 obj\n<< /Linearized 1 /L {len(data)} /H [{hint} {length}] '
              f'/O 11 /E {end} /N 1 /T {main} >>\nendobj\n').encode()
    data[:len(linear)] = linear
    return bytes(data)


@pytest.mark.parametrize('packed', [False, True])
@pytest.mark.parametrize('direct', [False, True])
def test_array_and_indirect_tree_in_base_revision(packed, direct):
    data = fixture(packed=packed, direct=direct)
    result = records(data)
    assert result['status'] == result['page_tree'] == 'matched'
    page, = result['pages']
    assert page['content_status'] == 'exact'
    assert [r['object'] for r in page['content_streams']] == [12, 13]
    assert page.get('content_array_object') == (None if direct else 4)
    if packed:
        group, = result['groups']
        container, = group['object_streams']
        assert group['object_count'] == 4
        assert container['start'] == data.index(b'14 0 obj')
        assert [(r['object'], r['index']) for r in container['members']] == [(2, 0), (3, 1), (4, 2)]
        assert all(r['decoded_range']['end'] > r['decoded_range']['start'] for r in container['members'])
    updated, _ = xref(data+b'3 0 obj\n99\nendobj\n', 30, {3: (1, len(data), 0)}, previous=256)
    assert records(updated) == result


@pytest.mark.parametrize('packed', [True, False])
def test_array_bounds_and_indirect_tree_errors(packed):
    assert records(fixture(packed=packed, count=b'2'))['page_tree'] == 'mismatch'
    assert records(fixture(packed=packed, kids=b'[1 0 R]'))['page_tree'] == 'mismatch'
    assert records(fixture(packed=packed, delta=-2))['pages'][0]['content_status'] == 'mismatch'
    assert records(fixture(packed=packed, refs=b'[12 0 R 99 0 R]'))['status'] == 'partial'
    assert records(fixture(packed=packed, refs=b'[13 0 R 12 0 R]'))['pages'][0]['content_status'] == 'covered'
    assert records(fixture(packed=packed, refs=b'[12 0 R 1 0 R]'))['status'] == 'mismatch'


def test_wrong_slot_invalidates_the_physical_group():
    result = records(fixture(wrong=True))
    assert result['status'] == 'mismatch'
    assert 'compressed-member' in result['groups'][0]['errors']
    assert result['groups'][0]['object_streams'][0]['status'] == 'mismatch'


def test_missing_xref_slot_is_unconfirmed_even_if_contents_are_direct():
    result = records(fixture(missing=True, direct=True))
    assert result['status'] == 'partial'
    container, = result['groups'][0]['object_streams']
    assert container['count'] == 3 and len(container['members']) == 2
    assert container['status'] == 'unconfirmed'


def test_interleaved_resource_is_not_part_of_the_streams():
    data = fixture(packed=False, gap=True, refs=b'[12 0 R 14 0 R]')
    result = records(data)
    assert result['status'] == 'partial'
    page, = result['pages']
    assert page['content_status'] == 'covered'
    assert [r['object'] for r in page['content_streams']] == [12, 14]
