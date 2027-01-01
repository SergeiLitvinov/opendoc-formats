"""Active fixed PDF pages must survive physical revisions without importing history."""

import zlib

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import ImportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed import _source_pages
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from tests.writers.test_pdf_neutral import original
from tests.writers.test_pdf_structure import GATE, tagged


def _hybrid(path, fault=''):
    data = path.read_bytes()
    prev = int(data.rsplit(b'startxref', 1)[1].split()[0])
    with fitz.open(path) as pdf:
        number = pdf.xref_length()
        root = pdf.pdf_catalog()
        page = pdf[0]
        stream = page.get_contents()[0]
        program = pdf.xref_stream(stream).replace(b'30 430', b'40 430')
        assert program != pdf.xref_stream(stream)
    offset = len(data)
    data += f'{stream} 0 obj\n<</Length {len(program)}>>\nstream\n'.encode()+program+b'\nendstream\nendobj\n'
    at = len(data)
    raw = b'\x01'+offset.to_bytes(4, 'big')+bytes(2)
    data += (f'{number} 0 obj\n<</Type/XRef/Size {number+1}/Index [{stream} 1]/W [1 4 2]/Length 7>>\n'
             'stream\n').encode()+raw+b'\nendstream\nendobj\n'
    table = len(data)
    data += b'xref\n'
    if fault == 'conflict':
        data += f'{stream} 1\n0000000000 00000 f \n'.encode()
    data += (f'{number} 1\n{at:010d} 00000 n \ntrailer\n<</Size {number+1}/Root {root} 0 R'
             f'/Prev {prev}/XRefStm {at}>>\nstartxref\n{table}\n%%EOF\n').encode()
    path.write_bytes(data)


def _compressed_update(path, fault=''):
    data = path.read_bytes()
    prev = int(data.rsplit(b'startxref', 1)[1].split()[0])
    with fitz.open(path) as pdf:
        owner = pdf.xref_length()
        root = pdf.pdf_catalog()
        page = pdf[0].xref
        pdf[0].set_rotation(180)
        body = pdf.xref_object(page, compressed=True).encode()
    header = f'{page} 0 '.encode()
    payload = header+body
    at = len(data)
    data += (f'{owner} 0 obj\n<</Type/ObjStm/N 1/First {len(header)}/Length {len(payload)}>>\nstream\n'
             .encode()+payload+b'\nendstream\nendobj\n')
    supplement = len(data)
    entry = bytes([2])+owner.to_bytes(4, 'big')+int(fault == 'index').to_bytes(2, 'big')
    data += (f'{owner+1} 0 obj\n<</Type/XRef/Size {owner+2}/Index [{page} 1]/W [1 4 2]/Length 7>>\n'
             'stream\n').encode()+entry+b'\nendstream\nendobj\n'
    table = len(data)
    data += (f'xref\n{owner} 2\n{at:010d} 00000 n \n{supplement:010d} 00000 n \n'
             f'trailer\n<</Size {owner+2}/Root {root} 0 R/Prev {prev}/XRefStm {supplement}>>\n'
             f'startxref\n{table}\n%%EOF\n').encode()
    path.write_bytes(data)


def _replace_container(path, fault=''):
    data = path.read_bytes()
    prev = int(data.rsplit(b'startxref', 1)[1].split()[0])
    with fitz.open(path) as pdf:
        owner = pdf.xref_length()-2
        root = pdf.pdf_catalog()
        payload = pdf.xref_stream(owner)
        first = int(pdf.xref_get_key(owner, 'First')[1])
        assert b'/Rotate 180' in payload
        payload = payload.replace(b'/Rotate 180', b'/Rotate 270')
        if fault == 'number':
            payload = b'1 0 '+payload[first:]
            first = 4
        elif fault == 'extra':
            payload += b' null'
    offset = len(data)
    if fault == 'ordinary':
        data += f'{owner} 0 obj\n<<>>\nendobj\n'.encode()
    else:
        data += (f'{owner} 0 obj\n<</Type/ObjStm/N 1/First {first}/Length {len(payload)}>>\nstream\n'
                 .encode()+payload+b'\nendstream\nendobj\n')
    table = len(data)
    data += (f'xref\n{owner} 1\n{offset:010d} 00000 n \n'
             f'trailer\n<</Size {owner+2}/Root {root} 0 R/Prev {prev}>>\nstartxref\n{table}\n%%EOF\n').encode()
    path.write_bytes(data)


def _reuse(path, fault=''):
    data = path.read_bytes()
    prev = int(data.rsplit(b'startxref', 1)[1].split()[0])
    with fitz.open(path) as pdf:
        size = pdf.xref_length()
        root = pdf.pdf_catalog()
        page = pdf[0].xref
        ref, line = pdf[0].get_contents()
        program = pdf.xref_stream(ref).replace(b'30 430', b'40 430')
        pdf.xref_set_key(page, 'Contents', f'[{line} 0 R]')
        hidden = pdf.xref_object(page, compressed=True).encode()
        generation = 0 if fault == 'stale' else 1
        pdf.xref_set_key(page, 'Contents', f'[{ref} {generation} R {line} 0 R]')
        visible = pdf.xref_object(page, compressed=True).encode()
    assert page < ref
    for remove in (True, False):
        body = hidden if remove else visible
        start = len(data)
        data += f'{page} 0 obj\n'.encode()+body+b'\nendobj\n'
        if remove:
            gen = 2 if fault == 'free' else 1
            entry = f'0000000000 {gen:05d} f '
        else:
            gen = 0 if fault == 'reuse' else 1
            entry = f'{len(data):010d} {gen:05d} n '
            data += (f'{ref} {gen} obj\n<</Length {len(program)}>>\nstream\n'
                     .encode()+program+b'\nendstream\nendobj\n')
        table = len(data)
        data += (f'xref\n{page} 1\n{start:010d} 00000 n \n{ref} 1\n{entry}\n'
                 f'trailer\n<</Size {size}/Root {root} 0 R/Prev {prev}>>\nstartxref\n{table}\n%%EOF\n').encode()
        prev = table
    path.write_bytes(data)


def _parameters(path, compressed, fault=''):
    """Build a page in ObjStm with three forward references, then replace only First."""
    data = path.read_bytes()
    with fitz.open(path) as pdf:
        owner = pdf.xref_length()
        root = pdf.pdf_catalog()
        page = pdf[0].xref
        pdf[0].set_rotation(180)
        body = pdf.xref_object(page, compressed=True).encode()
    n, first, length, provider, xref = range(owner+1, owner+6)
    if not compressed:
        xref = provider
    header = f'{page} 0 '.encode()
    payload = header+b'  '+body
    prev = int(data.rsplit(b'startxref', 1)[1].split()[0])
    records = {owner: len(data)}
    gen = int(fault == 'generation')
    data += (f'{owner} 0 obj\n<</Type/ObjStm/N {n} 0 R/First {first} {gen} R/Length {length} 0 R>>\nstream\n'
             .encode()+payload+b'\nendstream\nendobj\n')
    values = [1, len(header)+(10 if fault == 'history' else 0), len(payload)]
    entries = [(page, owner, 0)]
    if compressed:
        records[provider] = len(data)
        numbers = b''
        prefix = b''
        for index, value in enumerate(values):
            prefix += f'{n+index} {len(numbers)} '.encode()
            numbers += f'{value} '.encode()
            entries.append((n+index, provider, index))
        size = f'{n} 0 R' if fault == 'cycle' else '3'
        packed = zlib.compress(prefix+numbers+(b' '*32768 if fault == 'oversized' else b''))
        data += (f'{provider} 0 obj\n<</Type/ObjStm/N {size}/First {len(prefix)}/Length {len(packed)}'
                 '/Filter/FlateDecode>>\nstream\n').encode()+packed+b'\nendstream\nendobj\n'
    else:
        for index, value in enumerate(values):
            records[n+index] = len(data)
            data += f'{n+index} 0 obj\n{value}\nendobj\n'.encode()
    records[xref] = len(data)
    ranges = ' '.join(f'{num} 1' for num, _, _ in entries)
    raw = b''.join(b'\x02'+obj.to_bytes(4, 'big')+slot.to_bytes(2, 'big') for _, obj, slot in entries)
    data += (f'{xref} 0 obj\n<</Type/XRef/Size {xref+1}/Index [{ranges}]/W [1 4 2]/Length {len(raw)}>>\n'
             'stream\n').encode()+raw+b'\nendstream\nendobj\n'
    table = len(data)
    data += b'xref\n'+b''.join(f'{num} 1\n{offset:010d} 00000 n \n'.encode() for num, offset in records.items())
    data += (f'trailer\n<</Size {xref+1}/Root {root} 0 R/Prev {prev}/XRefStm {records[xref]}>>\n'
             f'startxref\n{table}\n%%EOF\n').encode()
    offset = len(data)
    replacement = {'length': (length, len(payload)-4), 'count': (n, 2), 'first': (first, len(header)+6),
                   'boolean': (first, 'true')}.get(fault, (first, len(header)+1))
    number, value = replacement
    data += f'{number} 0 obj\n{value}\nendobj\n'.encode()
    last = len(data)
    data += (f'xref\n{number} 1\n{offset:010d} 00000 n \ntrailer\n<</Size {xref+1}/Root {root} 0 R/Prev {table}>>\n'
             f'startxref\n{last}\n%%EOF\n').encode()
    path.write_bytes(data)


@pytest.mark.parametrize('fault', ['history', 'length', 'count', 'first', 'generation', 'cycle', 'boolean'])
def test_objstm_parameters_are_revision_specific(tmp_path, fault):
    path = tmp_path/'invalid.pdf'
    tagged(path)
    _parameters(path, True, fault)
    with pytest.raises(RevisionError, match='ObjStm|provider'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), structure=[], geometry=[])


def test_compressed_provider_respects_individual_decode_limit(tmp_path):
    path = tmp_path/'oversized.pdf'
    tagged(path)
    _parameters(path, True, 'oversized')
    data = path.read_bytes()
    assert len(data) < 32768
    with pytest.raises(RevisionError, match='decoded stream exceeds byte budget'):
        _source_pages(data, od.DocumentLimits(max_embedded_bytes=len(data)), structure=[], geometry=[])
    _source_pages(data, od.DocumentLimits(), structure=[], geometry=[])


@pytest.mark.parametrize('build', [original, tagged])
@pytest.mark.parametrize('mode', ['metadata', 'edit', 'hybrid', 'packed', 'packed-edit', 'hybrid-packed',
                                  'mixed', 'inherited', 'reuse', 'parameters', 'providers'])
def test_active_pages_two_cycles(tmp_path, build, mode):
    source = path = tmp_path/'source.pdf'
    build(path)
    if mode in ('packed', 'packed-edit', 'mixed'):
        with fitz.open(path) as pdf:
            source = path = tmp_path/'packed.pdf'
            pdf.save(path, use_objstms=1, deflate=True)
        assert b'/ObjStm' in path.read_bytes()
    with fitz.open(path) as pdf:
        pdf.set_metadata({'title': 'Second revision'})
        pdf.saveIncr()
    if mode == 'hybrid':
        _hybrid(path)
    elif mode in ('parameters', 'providers'):
        _parameters(path, mode == 'providers')
    elif mode == 'reuse':
        _reuse(path)
    elif mode in ('hybrid-packed', 'mixed', 'inherited'):
        _compressed_update(path)
        if mode == 'inherited':
            _replace_container(path)
    elif mode in ('edit', 'packed-edit'):
        with fitz.open(path) as pdf:
            if mode == 'packed-edit':
                pdf[0].set_rotation(180)
            ref = pdf[0].get_contents()[0]
            pdf.update_stream(ref, pdf.xref_stream(ref).replace(b'30 430', b'40 430'))
            pdf.set_metadata({'title': 'Edited'})
            pdf.saveIncr()
    rotation = 180 if mode in ('hybrid-packed', 'mixed', 'packed-edit', 'parameters', 'providers') else 0
    _cycles(source, build, 40 if mode in ('edit', 'hybrid', 'packed-edit', 'reuse') else 30,
            270 if mode == 'inherited' else rotation)


def test_two_revision_tagged_hybrid_then_native_edit(tmp_path):
    source = tmp_path/'hybrid.pdf'
    tagged(source)
    _compressed_update(source)
    data = source.read_bytes()
    assert data.count(b'startxref') == 2 and b'/Prev' in data and b'/XRefStm' in data and b'/ObjStm' in data
    with fitz.open(source) as pdf:
        assert pdf.version_count == 2 and pdf[0].rotation == 180 and not pdf.is_repaired
    options = ImportOptions(pdf_fixed_layout=True)
    _cycles(source, tagged, 30, 180, options)
    with fitz.open(source) as pdf:
        ref = pdf[0].get_contents()[0]
        stream = pdf.xref_stream(ref)
        assert b'30 430' in stream
        pdf.update_stream(ref, stream.replace(b'30 430', b'40 430'))
        pdf.set_metadata({'title': 'After hybrid'})
        pdf.saveIncr()
    _cycles(source, tagged, 40, 180, options)


def _linearize(tmp_path, build, packed):
    pikepdf = pytest.importorskip('pikepdf')
    source, path = tmp_path/'base.pdf', tmp_path/'linear.pdf'
    build(source)
    modes = pikepdf.ObjectStreamMode
    with pikepdf.open(source) as pdf:
        pdf.save(path, linearize=True, object_stream_mode=modes.generate if packed else modes.disable)
    with pikepdf.open(path, attempt_recovery=False) as pdf:
        assert pdf.is_linearized
    return path


@pytest.mark.parametrize('build', [original, tagged])
@pytest.mark.parametrize('packed', [False, True])
@pytest.mark.parametrize('edit', [False, True])
def test_linearized_two_cycles(tmp_path, build, packed, edit):
    path = _linearize(tmp_path, build, packed)
    if edit:
        with fitz.open(path) as pdf:
            ref = pdf[0].get_contents()[0]
            pdf.update_stream(ref, pdf.xref_stream(ref).replace(b'30 430', b'40 430'))
            pdf.set_metadata({'title': 'Edited'})
            pdf.saveIncr()
    _cycles(path, build, 40 if edit else 30, 0)


@pytest.mark.parametrize('layout', ['hybrid', 'stream-table', 'table-stream'])
def test_linearized_with_incremental_page(tmp_path, layout):
    from tests.native.test_pdf_hybrid_linearized import hybrid_base
    from tests.native.test_pdf_linear_hints import mixed

    path = tmp_path/f'{layout}.pdf'
    path.write_bytes(hybrid_base() if layout == 'hybrid' else mixed(layout == 'stream-table'))
    with fitz.open(path) as pdf:
        assert not pdf.is_repaired
        page = pdf[0]
        page.insert_text((30, 70), 'Check', fontsize=12)
        page.draw_rect((25, 75, 90, 76), color=None, fill=(0, 0, 0))
        pdf.xref_set_key(page.xref, 'Group', '<</S/Transparency/CS/DeviceRGB/I true/K false>>')
        pdf.saveIncr()
    _cycles(path, original, 30, 0)
    if layout == 'stream-table':
        data = path.read_bytes()
        start = data.rfind(b'trailer')
        if start >= 0 and b'/W[1 4 2]' in data[start:]:
            changed = data[:start]+data[start:].replace(b'/W[1 4 2]', b'/W[1 3 3]')
            with pytest.raises(RevisionError, match='unverified xref stream keys'):
                _source_pages(changed, od.DocumentLimits(), structure=[], geometry=[])


@pytest.mark.parametrize(('fault', 'reason'), [
    ('gap', 'unverified linearized'), ('conflict', 'unverified linearized'),
    ('wrong_pointer', 'unverified linearized'), ('short', 'unverified linearized'),
    ('boundary', 'first-page boundary'), ('service', 'unresolved active reference'),
])
def test_bad_linearized_layout(fault, reason):
    from tests.native.test_pdf_hybrid_linearized import hybrid_base

    data = hybrid_base(gap=b' ' if fault == 'gap' else b'', conflict=fault == 'conflict',
                       wrong_pointer=fault == 'wrong_pointer')
    if fault == 'short':
        size = data.split(b'/H [')[1].split(b']')[0].split()[1]
        data = data.replace(size+b']', str(int(size)-3).encode()+b']', 1)
    if fault == 'boundary':
        end = data.split(b'/E ')[1].split()[0]
        data = data.replace(b'/E '+end, b'/E '+str(int(end)-1).encode(), 1)
    if fault == 'service':
        data = data.replace(b'/Pages 1 0 R', b'/Pages 8 0 R')
    with pytest.raises(RevisionError, match=reason):
        _source_pages(data, od.DocumentLimits(), structure=[], geometry=[])


def test_short_linearized_hint_extent(tmp_path):
    data = _linearize(tmp_path, original, False).read_bytes()
    size = data.split(b'/H [')[1].split(b']')[0].split()[1]
    data = data.replace(size+b' ]', str(int(size)-3).encode()+b' ]', 1)
    with pytest.raises(RevisionError, match='incorrect hint length'):
        _source_pages(data, od.DocumentLimits(), structure=[], geometry=[])


def test_fixed_text_is_opt_in_and_checked(tmp_path):
    source = tmp_path/'plain.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), 'Plain text', fontsize=24)
        font = page.get_fonts()[0][0]
        pdf.xref_set_key(font, 'Name', '/helv')
        resources = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
        pdf.xref_set_key(resources, 'ProcSet', '[/PDF /Text]')
        pdf.save(source)
    assert 'pdf-original-source' not in read_document(source).document.resources
    with pytest.raises(ValueError, match='pdf_fixed_layout'):
        ImportOptions(pdf_fixed_layout=1)
    options = ImportOptions(pdf_fixed_layout=True)
    _cycles(source, original, 72, 0, options)
    small = ImportOptions(pdf_fixed_layout=True, document_limits=od.DocumentLimits(max_embedded_bytes=32))
    limited = read_document(source, options=small)
    assert not limited.success and limited.issues[0].code == 'import.document-limit'
    model = read_document(source, options=options).document
    model.sections[0].blocks[0].content[0].text = 'Changed'
    target = tmp_path/'existing.pdf'
    target.write_bytes(b'previous')
    report = write_document(model, target)
    assert not report.success and report.issues[-1].feature == 'pdf-fixed-layout'
    assert target.read_bytes() == b'previous'


def _cycles(path, build, x, rotation, options=None):
    tmp_path = path.parent
    with fitz.open(path) as expected:
        assert not expected.is_repaired
        assert expected[0].get_text('words')[0][0] == x
        assert expected[0].rotation == rotation
        for cycle in range(2):
            model = read_document(path, options=options).document
            if build == tagged:
                assert 'pdf_structure_digest' in od.get_integration(model).extra
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(model, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                assert output.metadata['title'] == expected.metadata['title']
                assert output.version_count == 1
                for a, b in zip(expected, output, strict=True):
                    assert a.get_text('words') == b.get_text('words')
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images() and a.rotation == b.rotation and a.cropbox == b.cropbox
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize(('fault', 'reason'), [('free', 'increment generation'), ('reuse', 'invalid object generation'),
                                               ('stale', 'unresolved active reference')])
def test_wrong_generation(tmp_path, fault, reason):
    path = tmp_path/'bad.pdf'
    original(path)
    _reuse(path, fault)
    with pytest.raises(RevisionError, match=reason):
        _source_pages(path.read_bytes(), od.DocumentLimits())


def test_conflicting_hybrid(tmp_path):
    path = tmp_path/'conflict.pdf'
    original(path)
    _hybrid(path, 'conflict')
    with pytest.raises(RevisionError, match='conflicting hybrid'):
        _source_pages(path.read_bytes(), od.DocumentLimits())


def test_wrong_compressed_index(tmp_path):
    path = tmp_path/'bad.pdf'
    tagged(path)
    _compressed_update(path, 'index')
    with pytest.raises(RevisionError, match='does not match ObjStm'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), structure=[], geometry=[])


def test_packed_limits_include_xref_and_members(tmp_path):
    from opendoc_formats.anatomy import AnatomyLimits
    from opendoc_formats.native.pdf_revisions import inspect_pdf_source

    path = tmp_path/'packed.pdf'
    tagged(path)
    with fitz.open(path) as pdf:
        data = pdf.tobytes(use_objstms=1, deflate=True)
    sections, meta = inspect_pdf_source(data, AnatomyLimits(), False, decode_streams=True, resolve_records=True)
    quota = len(meta['effective_xref_entries'])+sum(1+len(dict(s.details)['entries']) for s in sections)
    with pytest.raises(RevisionError, match='member limit'):
        _source_pages(data, od.DocumentLimits(max_nodes=quota), structure=[], geometry=[])


@pytest.mark.parametrize('payload', [b'1 0 2 1 12', b'1 0 2 3 1 %2'])
def test_provider_slot_cannot_split_a_token_or_comment(payload):
    from opendoc_formats.native.pdf_fixed_revisions import unpack
    from opendoc_formats.native.pdf_syntax import SyntaxBudget

    with pytest.raises(RevisionError, match='trailing syntax'):
        unpack(payload, 3, 2, 8, SyntaxBudget(100, 8))


def test_cancel_inside_container():
    from opendoc_formats.errors import OperationCancelledError
    from opendoc_formats.native.pdf_fixed_revisions import unpack
    from opendoc_formats.native.pdf_syntax import SyntaxBudget
    from opendoc_formats.support.cancellation import cancellation_scope

    calls = 0

    def cancel():
        nonlocal calls
        calls += 1
        return calls >= 11

    with pytest.raises(OperationCancelledError), cancellation_scope(cancel, 'ObjStm', check_on_exit=False):
        unpack(b'1 0 2 4 <<>><<>>', 3, 2, 8, SyntaxBudget(100, 8))
    assert calls == 11


@pytest.mark.parametrize('fault', ['number', 'ordinary', 'extra'])
def test_inherited_slot_needs_current_owner(tmp_path, fault):
    path = tmp_path/'bad.pdf'
    tagged(path)
    _compressed_update(path)
    _replace_container(path, fault)
    with pytest.raises(RevisionError, match='ObjStm'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), structure=[], geometry=[])


@pytest.mark.parametrize(('fault', 'reason'), [
    ('tail', 'mismatched revision startxref'),
    ('hidden', 'gap or overlap'),
    ('cycle', 'cyclic xref links'),
    ('conflict', 'conflicting hybrid'),
])
def test_bad_revision_diagnostic(tmp_path, fault, reason):
    import hashlib
    import re

    path = tmp_path/'input.pdf'
    original(path)
    model = read_document(path).document
    if fault == 'conflict':
        _hybrid(path, fault)
    else:
        with fitz.open(path) as pdf:
            pdf.set_metadata({'title': 'New'})
            pdf.saveIncr()
    data = path.read_bytes()
    if fault == 'tail':
        data = re.sub(rb'startxref\n(\d+)', lambda m: b'startxref\n'+b'0'*len(m[1]), data, count=1)
    if fault == 'hidden':
        # Insert a body without an xref record and fix the two affected offsets.
        index = data.index(b'%%EOF')+5
        hidden = b'\n9 0 obj 0 endobj\n'
        tail = data[index:]
        tail = re.sub(rb'(\d{10}) 00000 n', lambda m: f'{int(m[1])+len(hidden):010d} 00000 n'.encode(), tail)
        tail = re.sub(rb'startxref\s+(\d+)', lambda m: b'startxref\n'+str(int(m[1])+len(hidden)).encode(), tail)
        data = data[:index]+hidden+tail
    if fault == 'cycle':
        latest = data.rsplit(b'startxref', 1)[1].split()[0]
        data = re.sub(rb'/Prev\s+\d+', b'/Prev '+latest, data)
    model.resources['pdf-original-source'].data = data
    integration = od.get_integration(model)
    integration.extra['pdf_snapshot_sha256'] = hashlib.sha256(data).hexdigest()
    od.set_integration(model, integration)
    target = tmp_path/'prior.pdf'
    target.write_bytes(b'prior')
    report = write_document(model, target, options=GATE)
    assert not report.success and target.read_bytes() == b'prior'
    assert any(i.feature == 'pdf-vector-unsupported' and reason in i.message for i in report.issues), report.issues
