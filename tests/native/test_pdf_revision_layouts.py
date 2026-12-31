"""Hybrid supplements and linearized xref pairs have a single physical owner."""

from pathlib import Path

import pytest

from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_xref_state import hybrid_pdf, latest

LINEAR = Path(__file__).parents[1] / 'corpus/native/linearized-objstm.pdf'


def hybrid():
    data, supplement, _ = hybrid_pdf()
    title = b'/Title (Own hybrid metadata)'
    return data.replace(title, b'/Ref 1 0 R /Self 8 0 R'.ljust(len(title))), supplement


def test_hybrid_declarations_share_physical_table_and_use_previous_revision():
    data, supplement = hybrid()
    report = dict(inspect(data).details)
    old, new = report['object_stream_revision_ranges']
    assert new['supplement_xref'] == supplement
    assert old['end'] == new['start'] and new['end'] == len(data)
    assert new['layout'] == 'hybrid'
    rows = report['compressed_member_reference_declarations']
    assert len(rows) == 4
    for row in rows:
        assert row['source_xref'] == supplement
        assert row['source_revision_xref'] == row['primary_xref'] == latest(data)
        assert row['target_body_resolved']
        if row['reference']['object'] == 8:
            assert row['target_xref'] == supplement and row['target_revision_xref'] == latest(data)
        else:
            assert row['target_inherited'] and row['target_revision_xref'] == old['primary_xref']


def test_hybrid_supplement_hidden_in_an_unindexed_stream_is_not_a_revision():
    data, supplement = hybrid()
    table = latest(data)
    inner = data[supplement:table]
    prefix = f'20 0 obj\n<< /Length {len(inner)} >>\nstream\n'.encode()
    source = data[:supplement]+prefix+inner+b'endstream\nendobj\n'
    trailer = data[table:].replace(f'/XRefStm {supplement}'.encode(), f'/XRefStm {supplement+len(prefix)}'.encode())
    source += trailer.replace(f'startxref\n{table}'.encode(), f'startxref\n{len(source)}'.encode())
    report = dict(inspect(source).details)
    assert report['object_stream_revision_stop_reason'] == 'unconfirmed-hybrid-supplement'
    assert len(report['object_stream_revision_ranges']) == 1
    assert all(not row['ownership_proven'] for row in report['compressed_member_reference_declarations'])


@pytest.mark.parametrize('appended', [False, True])
def test_linearized_main_and_first_page_are_one_revision(appended):
    source = LINEAR.read_bytes()
    first = latest(source)
    if appended:
        source, _ = xref(source, 20, {}, previous=first)
    report = dict(inspect(source).details)
    ranges = report['object_stream_revision_ranges']
    assert len(ranges) == 1+int(appended)
    assert ranges[0] == {'primary_xref': 216, 'start': 0, 'end': 1792, 'layout': 'linearized',
                         'main_xref': 1476, 'first_page_end': 932}
    assert report['object_stream_revision_stop_reason'] is None
    rows = report['compressed_member_reference_declarations']
    assert len(rows) == 8
    for row in rows:
        assert row['source_xref'] == 1476
        assert row['primary_xref'] == (first if row['source_context'] == 'historical' else latest(source))
        assert row['source_revision_xref'] == row['target_revision_xref'] == first
        assert row['target_body_resolved'] and row['ownership_proven']
        assert row['target_inherited'] == (appended and row['source_context'] == 'current')
        if row['reference']['object'] == 14:
            assert row['target_xref'] == first


@pytest.mark.parametrize('before, after', [
    (b'/L 1792', b'/L 1791'), (b'/O 14', b'/O 13'), (b'/T 1475', b'/T 1470'),
    (b'/E 932', b'/E 929'), (b'/H [ 635', b'/H [ 636'), (b'/Linearized 1', b'/Linearized 0'),
    (b'/N 3', b'/N 0'),
])
def test_forward_prev_alone_cannot_establish_ownership(before, after):
    data = LINEAR.read_bytes()
    assert before in data
    report = dict(inspect(data.replace(before, after, 1)).details)
    assert not report['object_stream_revision_ranges']
    assert report['object_stream_revision_stop_reason']
    assert report['compressed_member_reference_declarations']
    assert all(not row['ownership_proven'] for row in report['compressed_member_reference_declarations'])


def hybrid_append(source, indirect):
    first = latest(source)
    container = len(source)
    body = b'21 0 << /First 11 0 R /Other 1 0 R >>'
    source += (f'20 0 obj\n<< /Type /ObjStm /N 1 /First 5 /Length {len(body)} >>\nstream\n'.encode()
               + body + b'\nendstream\nendobj\n')
    supplement = len(source)
    raw = b'\x02\0\0\0\x14\0\0' + b'\x01' + supplement.to_bytes(4, 'big') + b'\0\0'
    length = '23 0 R' if indirect else '14'
    source += (f'22 0 obj\n<< /Type /XRef /Size 24 /W [1 4 2] /Index [21 2] /Length {length} >>\nstream\n'.encode()
               + raw + b'\nendstream\nendobj\n')
    scalar = len(source)
    source += b'23 0 obj\n14\nendobj\n'
    primary = len(source)
    source += (f'xref\n20 1\n{container:010} 00000 n \n23 1\n{scalar:010} 00000 n \n'
               f'trailer\n<< /Size 24 /Root 9 0 R /Prev {first} /XRefStm {supplement} >>\n'
               f'startxref\n{primary}\n%%EOF\n').encode()
    return source


@pytest.mark.parametrize('indirect', [False, True])
def test_hybrid_append_over_linearized_classic_base(indirect):
    base_data = LINEAR.with_name('linearized-classic.pdf').read_bytes()
    source = hybrid_append(base_data, indirect)
    first, primary = latest(base_data), latest(source)
    supplement = source.index(b'22 0 obj')
    report = dict(inspect(source).details)
    assert not report['object_stream_revision_stop_reason']
    base, update = report['object_stream_revision_ranges']
    assert base['layout'] == 'linearized' and base['main_xref'] == 1341
    assert update['layout'] == 'hybrid' and update['supplement_xref'] == supplement
    rows = report['compressed_member_reference_declarations']
    assert len(rows) == 4
    assert {row['target_xref'] for row in rows} == {first, 1341}
    for row in rows:
        assert row['source_revision_xref'] == primary
        assert row['target_revision_xref'] == first
        assert row['target_inherited'] and row['target_body_resolved']


def test_supplement_cannot_be_reused_as_a_new_physical_revision():
    data, supplement = hybrid()
    primary = len(data)
    updated = data + (f'xref\n0 1\n0000000000 65535 f \ntrailer\n'
                      f'<< /Size 10 /Root 1 0 R /Prev {latest(data)} /XRefStm {supplement} >>\n'
                      f'startxref\n{primary}\n%%EOF\n').encode()
    report = dict(inspect(updated).details)
    assert report['object_stream_revision_stop_reason'] == 'ambiguous-hybrid-supplement'
    rows = report['compressed_member_reference_declarations']
    assert len(rows) == 4
    assert {row['source_context'] for row in rows} == {'historical', 'current'}
    for row in rows:
        assert row['ownership_proven'] == (row['primary_xref'] == latest(data))


def test_wrong_first_page_xref_entry_is_not_proof_of_linearization():
    base = LINEAR.with_name('linearized-classic.pdf').read_bytes()
    source = hybrid_append(base.replace(b'0000000671', b'0000000672'), False)
    report = dict(inspect(source).details)
    assert report['object_stream_revision_stop_reason'] == 'unconfirmed-linearized-boundaries'
    assert not report['object_stream_revision_ranges']
    assert all(not row['ownership_proven'] for row in report['compressed_member_reference_declarations'])
