"""Reusing an old xref stream cannot transfer ownership to a new table."""

import pytest

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.errors import ResourceLimitError, UnsupportedDocumentError
from tests.native.test_pdf_extends import inspect
from tests.native.test_pdf_hybrid_linearized import hybrid_base
from tests.native.test_pdf_object_streams import custom_stream_pdf
from tests.native.test_pdf_revision_layouts import LINEAR, hybrid
from tests.native.test_pdf_source_integers import own_pdf
from tests.native.test_pdf_xref_state import latest
from tools.pdf_xref_roles import walk


def repeat(data, supplement):
    return data + (f'xref\n0 1\n0000000000 65535 f \ntrailer\n'
                   f'<< /Size 30 /Root 1 0 R /Prev {latest(data)} /XRefStm {supplement} >>\n'
                   f'startxref\n{len(data)}\n%%EOF\n').encode()


def corrupt_footer(data, offset):
    return data.replace(f'startxref\n{offset}'.encode(), f'startxref\n{offset+1}'.encode(), 1)


@pytest.mark.parametrize('kind', ['ordinary', 'front', 'main', 'hybrid', 'indirect'])
def test_earliest_physical_role_survives_reuse(kind):
    if kind == 'ordinary':
        base = custom_stream_pdf(members=[b'[1 0 R 7 0 R]'])[0]
        stream = latest(base)
    elif kind == 'indirect':
        title = b'/Title (Own indirect parameters)'
        base = own_pdf()[0].replace(title, b'/Ref 1 0 R'.ljust(len(title)))
        stream = latest(base)
    elif kind == 'hybrid':
        base = hybrid_base()
        stream = base.index(b'12 0 obj')
    else:
        base = LINEAR.read_bytes()
        stream = 216 if kind == 'front' else 1476
    original = dict(inspect(base).details)['compressed_member_reference_declarations']
    original = [row for row in original if row['source_context'] == 'historical']
    report = dict(inspect(repeat(base, stream), pdf_transitive_refs=True).details)
    role, = report['object_stream_xref_roles']
    assert role['primary_role'] == (kind != 'hybrid')
    assert role['xref'] == stream
    assert role['revision_xref'] == role['candidate_xref'] == latest(base)
    assert len(base) in role['supplement_of']
    rows = report['compressed_member_reference_declarations']
    history = [row for row in rows if row['source_context'] == 'historical']
    current = [row for row in rows if row['source_context'] == 'current']
    assert history and current
    assert [row['reference'] for row in history] == [row['reference'] for row in original]
    assert all(row['ownership_proven'] and row['target_body_resolved'] for row in history)
    assert all(not row['ownership_proven'] and not row['target_body_resolved'] for row in current)
    if kind == 'ordinary':
        edges = report['transitive_references']['edges']
        assert edges and all(edge['primary_xref'] == stream for edge in edges)


def test_missing_footer_cannot_establish_a_role():
    base = custom_stream_pdf(members=[b'[1 0 R]'])[0]
    stream = latest(base)
    report = dict(inspect(corrupt_footer(repeat(base, stream), stream)).details)
    assert report['object_stream_xref_roles'][0]['revision_xref'] is None
    assert not report['compressed_object_role_checks']
    assert not any(row['ownership_proven'] for row in report['compressed_member_reference_declarations'])


def test_ambiguous_indirect_parameters_require_a_footer():
    base = own_pdf()[0]
    stream = latest(base)
    with pytest.raises(UnsupportedDocumentError, match='ambiguous hybrid primary'):
        inspect(corrupt_footer(repeat(base, stream), stream))


def test_role_checks_share_the_transitive_item_budget():
    base = custom_stream_pdf(members=[b'[1 0 R 7 0 R]'])[0]
    source = repeat(base, latest(base))
    baseline = inspect(source, pdf_transitive_refs=True)
    details = dict(baseline.details)
    maximum = sum(1+len(dict(item.details).get('entries', [])) for item in baseline.items)
    maximum += details['source_integer_work_items']+details['object_stream_link_work_items']
    maximum += details['object_stream_extends_work_items']+details['object_stream_member_reference_items']
    result = inspect(source, pdf_transitive_refs=True, limits=AnatomyLimits(max_items=maximum))
    assert result.to_dict() == baseline.to_dict()
    with pytest.raises(ResourceLimitError, match='max_items'):
        inspect(source, pdf_transitive_refs=True, limits=AnatomyLimits(max_items=maximum-1))


def deferred(indexed=True, comment=b'%producer\n'):
    data, stream = hybrid()
    table = latest(data)
    trailer = data[table:].replace(f' /XRefStm {stream}'.encode(), b'')
    if indexed:
        trailer = trailer.replace(b'trailer', f'9 1\n{stream:010} 00000 n \ntrailer'.encode())
    base = data[:table]+trailer
    update = (f'xref\n0 0\ntrailer\n<< /Size 10 /Root 1 0 R /Prev {table} /XRefStm {stream} >>\n'.encode()
              +comment+f'startxref\n{len(base)}\n%%EOF\n'.encode())
    return base+update, table, stream, len(base)


def test_activation_is_distinct_from_physical_storage():
    data, table, stream, activation = deferred()
    primary, parents, missing = walk(data)
    assert primary[:2] == [activation, table] and not missing
    assert parents == {stream: [activation]}
    report = dict(inspect(data, pdf_transitive_refs=True).details)
    revision = report['object_stream_revision_ranges'][-1]
    assert revision['supplement_storage_xref'] == table
    assert revision['primary_xref'] == activation
    rows = report['compressed_member_reference_declarations']
    assert rows and all(r['ownership_proven'] and r['source_revision_xref'] == table
                        and r['primary_xref'] == activation for r in rows)
    again = dict(inspect(repeat(data, stream)).details)
    assert again['object_stream_revision_stop_reason'] == 'ambiguous-hybrid-supplement'
    assert again['object_stream_xref_roles'][0]['revision_xref'] == activation


@pytest.mark.parametrize(('indexed', 'comment', 'stop'), [
    (False, b'', 'ambiguous-hybrid-supplement'),
    (True, b'%%EOF\n', 'unconfirmed-footer'),
    (True, b'%startxref ', 'unconfirmed-footer'),
])
def test_deferred_activation_requires_index_and_footer(indexed, comment, stop):
    data, *_ = deferred(indexed, comment)
    report = dict(inspect(data).details)
    assert report['object_stream_revision_stop_reason'] == stop
    assert not any(r['ownership_proven'] for r in report['compressed_member_reference_declarations'])
