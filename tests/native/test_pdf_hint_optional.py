"""Independent optional hint columns and first use in decoded page coordinates."""

import struct

import pytest

from opendoc_formats.errors import ResourceLimitError
from tests.native.test_pdf_hint_records import records
from tests.native.test_pdf_hint_resources import fixture, stream


def fractions(**opts):
    return records(fixture(**opts))['pages'][1]['resource_usage']['fractions']


def test_first_call_controls_nested_references_and_reuse():
    program = b' '*24+b'/Fm Do /Fm Do'+b' '*3
    rows = fractions(program=program, numerators=(2, 0, 2))
    assert [r['status'] for r in rows] == ['matched', 'different', 'matched']
    assert all(r['operator'] == 'Do' and r['start'] == 24 and r['end'] == 30 for r in rows)
    assert all(r['first_fraction'] == r['last_fraction'] == 2 for r in rows)


def test_glyph_and_nested_form_preserve_invoking_page_position():
    rows = fractions(ids=(1, 2, 3, 4), program=b' '*30+b'/Fm Do', type3=True,
                     nested=b'BT /F 10 Tf (A) Tj ET', numerators=(3, 3, 3, 3))
    assert all(r['start'] == 30 and r['status'] == 'matched' for r in rows)


def test_special_fractions_and_page_precedence_over_appearance():
    annotation = b'<< /AP << /N 13 0 R >> >>'
    rows = fractions(program=b'', annotation=annotation, numerators=(4, 5, 1))
    assert [r['status'] for r in rows] == ['non-content', 'non-content', 'unconfirmed']
    assert rows[0]['declared'] == 'before-trailing-objects'
    assert rows[1]['declared'] == 'after-trailing-objects'
    both = fractions(program=b'/Fm Do', annotation=annotation, numerators=(4, 5, 4))
    assert all(r['source'] == 'content' and r['status'] == 'different' for r in both)


@pytest.mark.parametrize('key', list('OAEILVCR'))
def test_generic_group_and_extended_references(key):
    body = b'4 0 obj\n<< >>\nendobj\n'

    def optional(start):
        raw = struct.pack('>IIII', 4, start, 1, len(body))
        if key in 'VCR':
            raw += struct.pack('>IHB', 2, 3, 0b00110000)
        return [body], {key: raw}

    data = fixture(optional=optional)
    result = records(data)['optional'][key]
    assert result['status'] == 'matched'
    row, = result['rows']
    assert row['shared'] == ([1, 4] if key in 'VCR' else [])
    assert data[row['start']:row['end']] == body


def test_thumbnail_gap_object_count_length_and_shared_range():
    thumb = stream(4, b'xyz', b'/Subtype /Image')
    shared = b'5 0 obj\n[/DeviceRGB]\nendobj\n'

    def optional(start):
        header = struct.pack('>IIIHIHIHIIII', 4, start, 1, 1, len(thumb)-1, 1, 1, 0, 5, start+len(thumb), 1, len(shared))
        return [thumb, shared], {'T': header+b'\x80\x80'}

    table = records(fixture(optional=optional, thumbnail=True))['optional']['T']
    assert table['status'] == 'matched'
    image, group = table['rows']
    assert image['page_index'] == 1 and image['end'] == group['start']
    assert group['thumbnail_shared']
    assert records(fixture(optional=optional))['optional']['T']['status'] == 'mismatch'


def test_embedded_stream_local_and_shared_only_entries():
    body = stream(4, b'payload', b'/Type /EmbeddedFile')

    def optional(start):
        header = struct.pack('>IIIHHHH', 4, start, 2, 8, 1, 8, 1)
        return [body], {'B': header+bytes([4, 16, 0x80, len(body), 0, 0x40, 4])}

    table = records(fixture(optional=optional, embedded=True))['optional']['B']
    assert table['status'] == 'matched'
    local, shared = table['rows']
    assert local['file_object'] == 4 and local['length'] == len(body)
    assert shared['shared'] == [4] and shared['offset'] is None


def test_truncated_table_does_not_consume_next_header():
    body = b'4 0 obj\n<< >>\nendobj\n'

    def optional(start):
        header = struct.pack('>IIII', 4, start, 1, len(body))
        return [body], {'V': header+struct.pack('>IH', 1, 5), 'O': header, 'T': b'\0', 'B': b'\0'}

    result = records(fixture(optional=optional))
    assert result['optional']['O']['status'] == 'matched'
    assert all(result['optional'][k]['status'] == 'invalid' for k in 'VTB')
    assert result['status'] == 'mismatch' and len(result['pages']) == 2


def test_zero_width_optional_quota():
    with pytest.raises(ResourceLimitError, match='max_items'):
        records(fixture(optional=lambda _: ([], {'B': struct.pack('>IIIHHHH', 0, 0, 2**32-1, 0, 0, 0, 0)})))


def test_form_is_not_an_embedded_file():
    header = struct.pack('>IIIHHHH', 0, 0, 1, 8, 0, 0, 1)
    result = records(fixture(optional=lambda _: ([], {'B': header+bytes([13, 128, 1])})))
    assert result['optional']['B']['rows'][0]['errors'] == ['embedded-stream']


def test_extended_reference_out_of_range_and_trailing_bytes():
    body = b'4 0 obj\n<< >>\nendobj\n'

    def optional(start):
        header = struct.pack('>IIII', 4, start, 1, len(body))
        return [body], {'C': header+struct.pack('>IHB', 1, 3, 224), 'I': header+b'x'}

    result = records(fixture(optional=optional))['optional']
    assert result['C']['rows'][0]['errors'] == ['shared-reference']
    assert result['I']['tail_bytes'] == 1 and result['I']['status'] == 'mismatch'


def test_fraction_boundary_inside_command_is_not_an_exact_match():
    rows = fractions(program=b'/Fm Do', numerators=(0, 1, 3))
    assert [r['status'] for r in rows] == ['matched', 'overlap', 'overlap']
