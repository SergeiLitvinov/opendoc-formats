"""A first-page table, a forward supplement after H, and a main table."""

import hashlib
import json
import re

import pytest

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.errors import InvalidDocumentError
from tests.native.test_pdf_extends import inspect
from tests.native.test_pdf_hint_records import single
from tests.native.test_pdf_linear_hints import section
from tests.native.test_pdf_revision_layouts import hybrid_append
from tools.pdf_hybrid_acceptance import RESULTS
from tools.pdf_structure_ranges import EVIDENCE


def hybrid_base(*, gap=b'', conflict=False, wrong_pointer=False):
    data = bytearray(b' '*768)
    catalog = len(data)
    data += b'9 0 obj\n<< /Type /Catalog /Pages 1 0 R >>\nendobj\n'
    hint = len(data)
    supplement = (b'12 0 obj\n<< /Type /XRef /Size 4 /Index [3 1] /W [1 1 1] /Length 3 >>\n'
                  b'stream\n\x02\x02\x00\nendstream\nendobj\n')
    raw = single(first=hint+len(supplement)+len(gap))
    data += f'10 0 obj\n<< /S 36 /Length {len(raw)} >>\nstream\n'.encode()+raw+b'\nendstream\nendobj\n'
    length = len(data)-hint
    data += gap
    extra = len(data)
    data += supplement
    page = len(data)
    data += b'11 0 obj\n<< /Type /Page /Parent 1 0 R /MediaBox [0 0 100 100] >>\nendobj\n'
    end = len(data)
    data += b'1 0 obj\n<< /Type /Pages /Count 1 /Kids [11 0 R] >>\nendobj\n'
    container = len(data)
    body = b'3 0 << /Page 11 0 R >>'
    data += (f'2 0 obj\n<< /Type /ObjStm /N 1 /First 4 /Length {len(body)} >>\nstream\n'.encode()
             +body+b'\nendstream\nendobj\n')
    main = len(data)
    data += section(False, 0, [(0, 65535, 'f'), (end, 0, 'n'), (container, 0, 'n'),
                              (0, 0, 'n' if conflict else 'f')], b'/Size 4')
    data += b'startxref\n256\n%%EOF\n'
    front = section(False, 8, [(at, 0, 'n') for at in (15, catalog, hint, page, extra+int(wrong_pointer))],
                    f'/Size 13 /Root 9 0 R /Prev {main} /XRefStm {extra}'.encode())
    front += b'startxref\n0\n%%EOF\n'
    data[256:256+len(front)] = front
    header = (f'%PDF-1.7\n%xxxx\n8 0 obj\n<< /Linearized 1 /L {len(data)} /H [{hint} {length}] '
              f'/O 11 /E {end} /N 1 /T {main+8} >>\nendobj\n').encode()
    data[:len(header)] = header
    return bytes(data)


def test_supplement_after_hint_belongs_to_base():
    base = hybrid_base()
    source = hybrid_append(base, False)
    report = dict(inspect(source).details)
    revision, update = report['object_stream_revision_ranges']
    assert revision['layout'] == 'linearized' and revision['end'] == update['start'] == len(base)
    assert revision['supplement_xref'] == base.index(b'12 0 obj')
    assert report['linearization_hints']['records']['status'] == 'matched'
    link = next(r for r in report['compressed_member_reference_declarations'] if r['source_xref'] == revision['supplement_xref'])
    assert link['ownership_proven'] and link['source_revision_xref'] == link['target_revision_xref'] == 256
    assert update['layout'] == 'hybrid'


def test_explicit_base_keeps_source_identity_and_excludes_tail():
    base = hybrid_base()
    data = base+b'incomplete update'
    with pytest.raises(InvalidDocumentError):
        inspect(data)
    snapshot = inspect(data, pdf_linearized_base=True)
    assert snapshot.source_size == len(data) and snapshot.source_sha256 == hashlib.sha256(data).hexdigest()
    assert dict(snapshot.details)['linearized_base'] == {
        'bytes': len(base), 'sha256': hashlib.sha256(base).hexdigest(), 'uninspected_tail_bytes': 17}
    assert snapshot.items == inspect(base).items
    with pytest.raises(InvalidDocumentError):
        inspect(re.sub(rb'/L \d+', b'/L 9999', data, count=1), pdf_linearized_base=True)
    with pytest.raises(ValueError):
        inspect_binary(data, pdf_linearized_base=True)


@pytest.mark.parametrize('bad', [dict(gap=b' '), dict(conflict=True), dict(wrong_pointer=True)])
def test_unproven_forward_supplement_is_not_a_base(bad):
    with pytest.raises(InvalidDocumentError):
        inspect(hybrid_base(**bad), pdf_linearized_base=True)


def test_original_irs_counts_and_c_ranges():
    rows = json.loads(RESULTS.read_bytes())
    expected = json.loads(EVIDENCE.read_bytes())
    assert len(rows) == 10
    assert sum(r['members'] for r in rows.values()) == 12626
    assert sum(r['references'] for r in rows.values()) == 73552
    updates = [u for row in rows.values() for u in row['updates']]
    assert len(updates) == 13
    assert sum(row['active_records'] for row in rows.values()) == 16683
    assert sum(u['verified_entries'] for u in updates) == 349
    assert sum(u['excluded_entries'] for u in updates) == 10
    assert sum(u['free_entries'] for u in updates) == 3
    for name, row in rows.items():
        ref = expected[name]
        assert row['bytes'] == ref['base'] and row['uninspected_tail_bytes'] > 0
        assert row['first'] < row['supplement'] < row['main'] < row['bytes']
        assert (row['root'], row['container']) == (ref['root'], ref['owner'])
        assert row['C']['start'] == ref['actual'] == ref['declared']+row['C']['delta']
        assert row['C']['end'] == ref['actual']+ref['bytes']


def append_tables(base, *, bad=True, target=0, previous=256, wrong=False, number=21, gap=b''):
    data = bytearray(base)

    def supplement():
        address = len(data)
        raw = b'\x01'+(target if bad else address).to_bytes(4, 'big')+b'\0'
        prev = f'/Prev {inner}' if bad else ''
        data.extend((f'{number} 0 obj\n<< /Type /XRef /Size {1 if bad else 22} /Index [{number} 1] '
                     f'/W [1 4 1] /Length 6 {prev} >>\nstream\n').encode()+raw+b'\nendstream\nendobj\n')
        return address

    if not bad:
        extra = supplement()
    obj = len(data)
    data += b'20 0 obj\n<< /Test true >>\nendobj\n'
    inner = len(data)
    data += section(False, 20, [(obj+int(wrong), 0, 'n')], f'/Size 22 /Prev {previous}'.encode())
    if bad:
        extra = supplement()
        data += gap
    outer = len(data)
    data += section(False, 0, [], f'/Size 22 /Prev {inner} /XRefStm {extra}'.encode())
    data += f'startxref\n{outer}\n%%EOF\n'.encode()
    return bytes(data)


def test_shared_footer_is_one_revision_and_bad_self_record_is_excluded():
    base = hybrid_base()
    data = append_tables(base)
    with pytest.raises(InvalidDocumentError, match='Index range outside Size'):
        inspect(data)
    snapshot = inspect(data, pdf_diagnose_updates=True, pdf_resolve_xrefs=True)
    report = dict(snapshot.details)
    first, update = report['object_stream_revision_ranges']
    assert first['end'] == update['start'] == len(base)
    assert update['inner_xref'] < update['supplement_xref'] < update['primary_xref']
    assert update['end'] == len(data) and update['verified_entries'] == update['excluded_entries'] == 1
    assert report['excluded_xref_objects'] == [21] and not report['xref_record_selection_complete']
    selected = {r['object']: r for r in report['effective_xref_entries']}
    assert 21 not in selected and selected[20]['offset'] == len(base)
    extra = next(i for i in snapshot.items if i.locator == f"pdf:source-xref={update['supplement_xref']}")
    assert dict(extra.details)['excluded_record']['offset_or_next_free'] == 0
    assert dict(inspect(data, pdf_linearized_base=True).details)['linearized_base']['bytes'] == len(base)


def test_conforming_split_update_keeps_self_record():
    data = append_tables(hybrid_base(), bad=False)
    report = dict(inspect(data, pdf_resolve_xrefs=True).details)
    _, update = report['object_stream_revision_ranges']
    assert update['supplement_xref'] < update['inner_xref'] < update['primary_xref']
    assert update['verified_entries'] == 2 and not update['excluded_entries']
    assert report['xref_record_selection_complete']


@pytest.mark.parametrize('bad', [dict(target=1), dict(number=19), dict(wrong=True),
                                 dict(gap=b'19 0 obj\n42\nendobj\n')])
def test_diagnostics_do_not_accept_other_broken_records(bad):
    with pytest.raises(InvalidDocumentError):
        inspect(append_tables(hybrid_base(), **bad), pdf_diagnose_updates=True)


def test_update_diagnostics_require_full_object_inspection():
    with pytest.raises(ValueError):
        inspect_binary(hybrid_base(), pdf_diagnose_updates=True)
    with pytest.raises(ValueError):
        inspect(hybrid_base(), pdf_diagnose_updates=True, pdf_linearized_base=True)
