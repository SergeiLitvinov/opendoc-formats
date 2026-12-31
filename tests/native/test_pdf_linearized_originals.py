"""Regression cases for independently observed linearized PDF writer layouts."""

import json
import struct
from io import BytesIO
from pathlib import Path

import pytest

from tests.native.test_pdf_hint_records import records, single
from tests.native.test_pdf_hint_resources import fixture
from tests.native.test_pdf_linear_hints import hybrid_append, inspect, mixed
from tools.pdf_form_group_survey import ARCHIVES, REPORT, WRITERS, measure, writer_header
from tools.pdf_linearized_acceptance import shared_ranges, shared_witness, source


def test_survey_does_not_count_compressed_objects_as_multiple_members():
    rows = json.loads(REPORT.read_bytes())
    assert len({r['sha256'] for r in rows}) == len(rows) == 346
    assert len({r['name'] for r in rows}) == len(rows)
    active = [r['header'] for r in rows if r['header']['status'] == 'nonempty']
    assert len(active) == 218 and all(h['bits'] == 0 and h['links'] > 0 for h in active)


def test_writer_attribution_and_stale_marker():
    rows = json.loads(WRITERS.read_bytes())
    assert len(rows) == len({row['sha256'] for row in rows}) == 41
    assert {row['name'] for row in rows if row['evidence']} == {'chrome', 'pdflib', 'obvious'}
    headers = [row['header'] for row in rows]
    assert sum(h['status'] == 'marker-only' for h in headers) == 5
    assert sum(h['status'] == 'nonempty' for h in headers) == 5
    assert all(h['bits'] == 0 for h in headers if h['status'] != 'marker-only')
    data = b'%PDF-1.7\n1 0 obj\n<< /Type /ObjStm >>\nstream\n/Linearized 1 /H [12 13]'
    assert writer_header(data) == {'status': 'marker-only', 'marker_offset': data.index(b'/Linearized')}


def test_archive_nonzero_width_is_not_a_verified_group():
    archives = json.loads(ARCHIVES.read_bytes())
    assert sum(sum(row['status'].values()) for row in archives.values()) == 424
    assert sum(row['status'].get('nonempty', 0) for row in archives.values()) == 96
    case, = [item for row in archives.values() for item in row['inspect'] if item.get('bits')]
    assert case['bits'] == 8 and case['links'] is None and case['status'] == 'absent'
    assert case['first_page'] == [715, 871, 968] and case['page_end'] == 1068
    raw = bytes.fromhex(case['shared_hex'])
    assert struct.unpack_from('>IIIIHIH', raw) == (0, 0, 2, 2, 8, 97, 0)
    assert raw[24:] == bytes([0, 15, 15, 0])
    assert 715+97 < 871


def grouped_form():
    def optional(start):
        field = b'4 0 obj\n<< /DR << /Font << /F 14 0 R >> >> >>\nendobj\n'
        return [field], {'V': struct.pack('>IIIIIHB', 4, start, 1, len(field), 1, 8, 2)}

    return fixture(ids=(1, 2), grouped_font=True, optional=optional,
                   catalog_fields=b'/AcroForm << /Fields [4 0 R] /DR << /Font << /F 14 0 R >> >> >>')


def test_form_refers_to_two_physical_objects_in_one_group():
    data = grouped_form().replace(b'/Private 16 0 R', b' '*15)
    result = records(data)
    v = result['optional']['V']
    assert v['status'] == v['semantic']['status'] == 'matched'
    assert v['semantic']['shared_groups'] == [2]
    group = result['groups'][2]
    assert group['first_object'] == 14 and group['object_count'] == 2
    assert data[group['start']:group['end']].count(b'endobj') == 2
    offsets = {data.index(f'{n} 0 obj'.encode()): n for n in range(11, 17)}
    offsets[group_end := result['groups'][3]['end']] = 1
    spans = struct.pack('>IIIIHIH4HBB', 0, 0, 4, 4, 1, 0, 16,
                        *(g['length'] for g in result['groups']), 0, 0b10100000)
    assert shared_ranges(spans, min(offsets), 11, 0, 0, offsets, group_end)[2] == (
        14, [data.index(b'14 0 obj'), data.index(b'15 0 obj')])


def test_independent_grouped_font_walk():
    pikepdf = pytest.importorskip('pikepdf')
    original = grouped_form()
    data = original.replace(b'/Private 16 0 R', b' '*15)
    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        witness = shared_witness(doc, data, pikepdf)
        assert witness['members'] == [[data.index(b'14 0 obj'), data.index(b'15 0 obj')]]
    with pikepdf.open(BytesIO(original), attempt_recovery=False) as doc, pytest.raises(ValueError, match='16'):
        shared_witness(doc, original, pikepdf)
    observed = measure(data)
    assert writer_header(data) == observed
    assert observed['status'] == 'nonempty' and observed['bits'] == observed['links'] == 1
    assert observed['multiple'] == [{'group': 2, 'offsets': witness['members'][0]}]
    assert measure(original)['status'] == 'unconfirmed'


def test_reference_shared_counts_after_signature_and_section_reset():
    raw = struct.pack('>IIIIHIH', 3, 300, 1, 3, 2, 10, 4)+b'\xa0\xa0\x40'+bytes(16)+b'\x44'
    offsets = {100: 10, 110: 11, 120: 1, 310: 3, 320: 4, 331: 5, 340: 6}
    assert shared_ranges(raw, 100, 10, 10, 50, offsets, 120) == [
        (10, [100, 110]), (3, [310]), (4, [320, 331])]
    for bad in (raw[:-1], raw+b'\0', raw[:-1]+b'\x10', raw[:26]):
        with pytest.raises(ValueError):
            shared_ranges(bad, 100, 10, 10, 50, offsets, 120)
    with pytest.raises(ValueError, match='nonconsecutive'):
        shared_ranges(raw, 100, 10, 10, 50, {**offsets, 331: 9}, 120)


def test_front_stream_zero_marker_is_part_of_base_only():
    data = mixed(True, stream_marker=0, payload=single(), shared=36)
    assert records(data)['status'] == 'matched'
    assert records(hybrid_append(data, False)) == records(data)
    bad = mixed(True, stream_marker=256, payload=single(), shared=36)
    assert 'linearization_hints' not in dict(inspect(bad).details)


def test_nonzero_first_shared_count_keeps_column_alignment_and_reports_problem():
    result = records(fixture(first_ref=True))
    assert result['status'] == 'mismatch'
    assert 'first-page-shared-references' in result['errors']
    assert result['pages'][0]['shared'] == [{'group': 0, 'numerator': 0}]
    assert result['pages'][1]['resource_usage']['used_groups'] == [1, 2, 3]
    assert [ref['group'] for ref in result['pages'][1]['shared']] == [1, 2, 3]


def test_zero_bit_identifier_overflow_preserves_later_columns():
    # 8821 page header profile, followed by an independently encoded S table.
    page = struct.pack('>IIHIHIHIHHHHH', 1, 817, 0, 72, 0, 0, 0, 0, 0, 6, 0, 4, 8)
    page += b'\x94\x08'+b'\x88'*17+b'\x80'
    result = records(mixed(True, payload=page+single()[36:], shared=len(page)))
    row = result['pages'][0]
    assert result['errors'] == ['first-page-shared-references']
    assert row['errors'] == ['shared-id-capacity']
    assert row['shared_id_excess'] == {'declared': 37, 'bits': 0, 'capacity': 1}
    assert not row['shared'] and not row['resource_usage']['fractions']
    assert row['resource_usage']['loading_order']['status'] == 'unconfirmed'
    assert result['page_tail_bytes'] == 0 and not result['groups'][0]['errors']


@pytest.mark.parametrize('bits,counts,ids,nums,expected', [
    (0, 0x11, b'', b'\x12', [(0, 1)]),
    (0, 0x21, b'', b'\x12\x30', None),
    (1, 0x21, b'\x60', b'\x12\x30', [(0, 1), (1, 2)]),
    (1, 0x31, b'\x50', b'\x12\x34', None),
])
def test_page_id_capacity_and_next_page(bits, counts, ids, nums, expected):
    head = struct.pack('>IIHIHIHIHHHHH', 1, 817, 0, 72, 0, 0, 0, 0, 0, 4, bits, 4, 8)
    page = head+bytes([counts])+ids+nums
    data = mixed(False, payload=page+single()[36:], shared=len(page)).replace(b'/N 1 ', b'/N 2 ')
    first, second = records(data)['pages']
    assert ('shared-id-capacity' in first['errors']) == (expected is None)
    assert [(x['group'], x['numerator']) for x in first['shared']] == (expected or [])
    assert second['shared'] == [{'group': bits, 'numerator': (counts >> 4)+1}]


def test_short_content_hint_cannot_truncate_xref_selected_resource_program():
    result = records(fixture(content_delta=-16))
    page = result['pages'][1]
    assert page['errors'] == ['content-range']
    assert page['resource_usage']['used_groups'] == [1, 2, 3]
    assert page['resource_usage']['decoded_content_bytes'] == len(b'/Fm Do')


def test_pinned_oracles_and_observations():
    evidence = json.loads(Path('docs/development/pdf-linearized-evidence.json').read_text(encoding='utf8'))
    cases = evidence['cases']
    assert len({c['sha256'] for c in cases}) == len(cases) == 25
    assert sum(c['native']['pages'] for c in cases) == 306
    assert sum(c['native'].get('verified_form_groups', 0) for c in cases) == 302
    for case in cases:
        native, reader = case['native'], case['reference']
        base = reader.get('base', reader)
        assert base['linearized'] and native['base_bytes'] == reader['base_bytes']
        assert native['pages'] == reader['pages'] == base['pages']
        assert native['tree'] == 'matched'
        assert native['poppler_optimized'] == reader['linearized'] == (not native['updates'])
        assert (base['first_page_shared'] or base.get('first_page_excess', False)) == (
            'first-page-shared-references' in native['issues'])
        if case.get('shared_form'):
            witness = base['shared_form']
            assert native['optional']['V'] == ['matched', 'matched']
            assert len(set(witness['ids'])) == native['verified_form_groups'] > 0
            assert base.get('first_page_excess', False) == (case['name'] == 'f8821')
            if case['name'] == 'f8821':
                assert witness['page_excess'] == dict(declared=37, bits=0, capacity=1, count_offset=36,
                                                       count_bits=6, encoded='94')
                assert native['first_page_excess'] == dict(declared=37, bits=0, capacity=1)
                assert native['groups'] == 58 and witness['width'] == 6 and len(witness['ids']) == 37
                assert not native['fractions'] and native['page_issues']['shared-id-capacity'] == 1
            assert len(witness['objects']) == len(witness['offsets']) == len(witness['ids'])
        assert (native['status'] != 'mismatch') == base['check']
        if case['name'] in ('f4506t', 'f8275', 'f8995'):
            assert native['optional']['C'] == ['matched', 'matched']
            discrepancy = case['name'] == 'f4506t'
            assert native['optional']['V'] == ['matched', 'mismatch' if discrepancy else 'matched']
            assert native['form']['missing_groups'] == ([37] if discrepancy else [])
            assert native['form']['widgets'] == base['form']['widgets']
            assert native['form']['fields'] == base['form']['fields']


def test_replaced_original_is_rejected_before_inspection(tmp_path):
    (tmp_path/'changed.pdf').write_bytes(b'%PDF')
    with pytest.raises(ValueError, match='SHA-256'):
        source(tmp_path, {'name': 'changed', 'sha256': '0'*64})
