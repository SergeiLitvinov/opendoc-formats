"""Semantic witnesses for optional tables and non-content load phases."""

import struct
from io import BytesIO

import pytest

from opendoc_formats.native.pdf_hint_semantics import catalog_groups
from opendoc_formats.native.pdf_syntax import _OPAQUE_STRING, Name, Reference
from tests.native.test_pdf_extends import xref
from tests.native.test_pdf_hint_records import records
from tests.native.test_pdf_hint_resources import fixture, stream
from tools.pdf_form_array_survey import measure


def indirect_form(*, packets=b'[(template) 4 0 R]', fields=b'[20 0 R]', kids=b'[21 0 R]', slot=0):
    def optional(start):
        body = index = b''
        for n, value in enumerate((packets, fields, kids, b'<< /Kids 19 0 R >>',
                                   b'<< /Subtype /Widget /Parent 20 0 R >>'), 17):
            index += f'{n} {len(body)} '.encode()
            body += value+b' '
        packet = stream(4, b'<template/>', b'/Type /EmbeddedFile')
        tree = b'5 0 obj\n<< /Type /StructTreeRoot /K << /Type /OBJR /Obj 21 0 R >> >>\nendobj\n'
        container = stream(6, index+body, f'/Type /ObjStm /N 5 /First {len(index)}'.encode())
        v = struct.pack('>IIIIIH', 4, start, 1, len(packet), 0, 0)
        c = struct.pack('>IIIIIH', 5, start+len(packet), 2, len(tree+container), 0, 0)
        return [packet, tree, container], {'V': v, 'C': c}

    data = fixture(optional=optional, form_members=5,
                   catalog_fields=b'/StructTreeRoot 5 0 R /AcroForm << /Fields 18 0 R /XFA 17 0 R >>')
    if slot:
        data = data.replace(struct.pack('>BIH', 2, 6, 0), struct.pack('>BIH', 2, 6, slot))
    return data


def test_indirect_form_arrays_in_structure_container():
    data = indirect_form()
    result = records(data)
    v = result['optional']['V']['semantic']
    assert v['status'] == 'matched'
    assert v['structure_fields'] == [20, 21]
    assert v['structure_arrays'] == [17, 18, 19]
    assert v['reached_objects'] == v['xfa_packets'] == [4]
    assert result['optional']['C']['semantic']['reached_objects'] == [5, 6]
    update, _ = xref(data+b'17 0 obj\nnull\nendobj\n', 30, {17: (1, len(data), 0)}, previous=256)
    assert records(update)['optional']['V']['semantic'] == v


def test_independent_form_array_slots():
    pikepdf = pytest.importorskip('pikepdf')
    survey = measure(indirect_form())
    assert survey['C'] == 'matched'
    assert survey['indirect'] == [
        {'key': key, 'ref': [17+i, 0], 'in_C': True, 'owner': 6, 'slot': i}
        for i, key in enumerate(('XFA', 'Fields', 'Kids'))]
    with pikepdf.open(BytesIO(indirect_form()), attempt_recovery=False) as doc:
        form = doc.Root.AcroForm
        arrays = (form.XFA, form.Fields, form.Fields[0].Kids)
        assert [a.objgen for a in arrays] == [(17, 0), (18, 0), (19, 0)]
        assert form.XFA[1].objgen == (4, 0)
        assert form.Fields[0].Kids[0].objgen == doc.Root.StructTreeRoot.K.Obj.objgen == (21, 0)
        entries = doc.get_xref_table()
        for i in range(5):
            entry = entries[17+i, 0]
            assert (entry.type, entry.obj_stream_number, entry.obj_stream_index) == (2, 6, i)


@pytest.mark.parametrize('local_arrays', [(17,), (18,), (19,), (17, 18, 19)])
def test_split_array_ownership(local_arrays):
    def ref(n):
        return Reference(n, 0)

    def table(start):
        return {'status': 'matched', 'rows': [{'first_object': start, 'object_count': 2, 'shared': []}]}

    values = {1: {'Type': Name('Catalog'), 'StructTreeRoot': ref(5),
                  'AcroForm': {'Fields': ref(18), 'XFA': ref(17)}},
              4: {'Type': Name('EmbeddedFile')}, 5: {'K': {'Type': Name('OBJR'), 'Obj': ref(21)}},
              17: [_OPAQUE_STRING, ref(4)], 18: [ref(20)], 19: [ref(21)],
              20: {'Kids': ref(19)}, 21: {'Subtype': Name('Widget')}}
    containers = {n: {'object': n, 'members': []} for n in (3, 6)}
    for n in range(17, 22):
        containers[3 if n in local_arrays else 6]['members'].append({'object': n, 'status': 'matched-declared-member'})
    report = {'optional': {'V': table(3), 'C': table(5)}, 'errors': [], 'status': 'matched'}
    catalog_groups(report, {'root': ref(1)}, values, {}, containers, lambda _: None, {4})
    v = report['optional']['V']['semantic']
    assert v['status'] == 'matched' and v['reached_objects'] == [3, 4]
    assert v['structure_arrays'] == sorted({17, 18, 19}-set(local_arrays))


@pytest.mark.parametrize('bad', [
    dict(packets=b'[(template)]'), dict(packets=b'[(template) 4 1 R]'), dict(packets=b'[null 4 0 R]'),
    dict(packets=b'[(template) 21 0 R]'), dict(packets=b'[(template) 17 0 R]'), dict(fields=b'[20 1 R]'),
    dict(kids=b'[20 0 R]'), dict(kids=b'[21 1 R]'), dict(slot=1),
])
def test_unconfirmed_form_array_never_matches(bad):
    result = records(indirect_form(**bad))
    assert result['optional']['V']['semantic']['status'] != 'matched'


def branch(key, catalog, body=b'<< >>', *, info=b'', shared=(), other=b'', nested=False):
    def optional(start):
        obj = b'4 0 obj\n'+body+b'\nendobj\n'
        objects = [obj]
        if other:
            objects.append(b'5 0 obj\n'+other+b'\nendobj\n')
        header = struct.pack('>IIII', 4, start, 1+int(nested), sum(map(len, objects)) if nested else len(obj))
        if key in 'VCR':
            header += struct.pack('>IH', len(shared), 8)+bytes(shared)
        return objects, {key: header}
    return fixture(catalog_fields=catalog, trailer_fields=info, optional=optional)


@pytest.mark.parametrize('key,path', [
    ('O', b'/Outlines 4 0 R'), ('L', b'/PageLabels 4 0 R'), ('C', b'/StructTreeRoot 4 0 R'),
    ('A', b'/Threads [<< /I 4 0 R >>]'), ('V', b'/AcroForm << /Fields [4 0 R] >>'),
    ('E', b'/Names << /Dests 4 0 R >>'), ('E', b'/Dests 4 0 R'),
    ('R', b'/Names << /Renditions 4 0 R >>'), ('I', b''),
])
def test_branch_matches_base_revision(key, path):
    data = branch(key, path, info=b' /Info 4 0 R' if key == 'I' else b'')
    original = records(data)['optional'][key]['semantic']
    assert original['status'] == 'matched' and original['reached_objects'] == [4]
    update, _ = xref(data+b'4 0 obj\nnull\nendobj\n', 30, {4: (1, len(data), 0)}, previous=256)
    assert records(update)['optional'][key]['semantic'] == original


def test_wrong_branch_preserves_physical_evidence():
    result = records(branch('O', b'/Outlines 5 0 R', other=b'<< >>'))
    table = result['optional']['O']
    assert table['status'] == 'matched' and table['semantic']['status'] == 'mismatch'
    assert table['semantic']['outside_objects'] == [5]
    assert result['status'] == 'mismatch'


def test_outline_cycle_and_page_destination_stop_at_page():
    data = branch('O', b'/Outlines 4 0 R', b'<< /First 5 0 R >>',
                  other=b'<< /Next 4 0 R /Parent 4 0 R /Dest [1 0 R /Fit] >>', nested=True)
    evidence = records(data)['optional']['O']['semantic']
    assert evidence['issues'] == ['cyclic-branch'] and evidence['status'] == 'partial'
    assert evidence['reached_objects'] == [4, 5] and not evidence['outside_objects']


def test_extended_shared_dependency_and_missing_declaration():
    args = ('V', b'/AcroForm << /Fields [4 0 R] >>', b'<< /DR << /Font << /F 14 0 R >> >> >>')
    evidence = records(branch(*args, shared=(2, 3)))['optional']['V']['semantic']
    assert evidence['shared_groups'] == [2, 3] and evidence['status'] == 'matched'
    bad = records(branch(*args, shared=(2,)))['optional']['V']['semantic']
    assert bad['missing_groups'] == [3] and bad['status'] == 'mismatch'


def load(numerators, trailing=True):
    data = fixture(program=b'', annotation=b'<< /AP << /N 13 0 R >> >>', numerators=numerators, trailing=trailing)
    return records(data)['pages'][1]['resource_usage']['loading_order']


def test_before_and_after_trailing_image():
    order = load((5, 4, 4))
    assert order['status'] == 'consistent'
    assert order['before'] == [2, 3] and order['after'] == [1]
    assert order['trailing_objects'][0]['object'] == 3
    assert load((5, 4, 4), False)['status'] == 'unconfirmed'


def test_dependency_cannot_be_deferred_past_consumer():
    order = load((4, 4, 7))
    assert order['status'] == 'conflict'
    assert {'source': 14, 'target': 15, 'group': 3} in order['conflicts']


def test_trailing_image_dependency_cannot_load_after_it():
    data = fixture(program=b'', annotation=b'<< /AP << /N 13 0 R >> >>', numerators=(5, 5, 5),
                   trailing=True, image_fields=b'/SMask 13 0 R')
    order = records(data)['pages'][1]['resource_usage']['loading_order']
    assert order['status'] == 'conflict'
    assert {'source': 3, 'target': 13, 'group': 1} in order['conflicts']


def test_missing_branch_is_not_a_semantic_match():
    table = records(branch('L', b''))['optional']['L']
    assert table['status'] == 'matched'
    assert table['semantic']['status'] == 'partial'
    assert table['semantic']['issues'] == ['missing-branch']


@pytest.mark.parametrize('broken', ['none', 'missing-font', 'untagged', 'cycle', 'other-container'])
def test_form_packets_and_structural_widget_boundary(broken):
    def ref(n):
        return Reference(n, 0)

    def table(start, count, shared):
        return {'status': 'matched', 'rows': [{'first_object': start, 'object_count': count, 'shared': shared}]}

    form = {'Fields': [ref(8)], 'XFA': [_OPAQUE_STRING, ref(2)], 'DR': {'Font': {'A': ref(3), 'B': ref(6)}}}
    values = {1: {'Type': Name('Catalog'), 'StructTreeRoot': ref(4), 'AcroForm': form},
              2: {'Type': Name('EmbeddedFile')}, 3: {'Type': Name('Font')},
              4: {'K': {'Type': Name('OBJR'), 'Obj': ref(9)}} if broken != 'untagged' else {},
              6: {'Type': Name('Font')}, 7: {}, 8: {'Kids': [ref(9 if broken != 'cycle' else 8)]},
              9: {'Subtype': Name('Widget'), 'AP': {'N': ref(7)}}}
    members = [{'object': i, 'status': 'matched-declared-member'} for i in (8, 9)]
    optional = {'V': table(2, 2, [] if broken == 'missing-font' else [1]), 'C': table(4, 2, [])}
    report = {'optional': optional, 'errors': [], 'status': 'matched'}
    catalog_groups(report, {'root': ref(1)}, values, {6: 1, 7: 2},
                   {5: {'members': members, 'object': 10 if broken == 'other-container' else 5}}, lambda _: None, {2})
    v, c = (optional[k]['semantic'] for k in 'VC')
    assert v['reached_objects'] == [2, 3]
    assert v['missing_groups'] == ([1] if broken == 'missing-font' else [])
    assert (v['status'] == 'matched') == (broken == 'none')
    if broken in ('none', 'missing-font'):
        assert c['status'] == 'matched' and c['tagged_widgets'] == [9]
        assert c['shared_groups'] == [] and v['structure_fields'] == [8, 9]
