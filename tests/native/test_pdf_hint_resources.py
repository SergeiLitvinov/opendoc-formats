"""Two physical pages with a shared Form, a font and indirect font dependencies."""

import struct
import zlib
from dataclasses import replace
from threading import Event

import pytest

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.errors import OperationCancelledError, ResourceLimitError
from opendoc_formats.native import pdf_hint_resources
from tests.native.test_pdf_extends import inspect, xref
from tests.native.test_pdf_hint_records import records
from tests.native.test_pdf_linear_hints import section


def stream(number, raw, attrs=b''):
    raw = zlib.compress(raw)
    return (f'{number} 0 obj\n<< /Length {len(raw)} /Filter /FlateDecode '.encode()+attrs+
            b' >>\nstream\n'+raw+b'\nendstream\nendobj\n')


def fixture(ids=(1, 2, 3), *, program=b'/Fm Do', nested=b'BT /F 10 Tf ET', packed=False, outside=False,
            annotation=b"", type3=False, glyph=b"500 0 d0 /Ink gs", color=False, encoding=None, glyph_name=b"Alpha",
            numerators=None, optional=None, thumbnail=False, embedded=False,
            catalog_fields=b"", trailer_fields=b"", trailing=False, image_fields=b"", first_ref=False, content_delta=0,
            grouped_font=False, form_members=0):
    data = bytearray(b' '*768)
    catalog = len(data)
    data += b'9 0 obj\n<< /Type /Catalog /Pages 3 0 R >>\nendobj\n'
    if catalog_fields:
        data[catalog:] = data[catalog:].replace(b'/Pages', catalog_fields+b' /Pages')
    hint = len(data)
    first = b'11 0 obj\n<< /Type /Page /Parent 3 0 R /Contents 12 0 R >>\nendobj\n'
    second = b'1 0 obj\n<< /Type /Page /Parent 3 0 R /Contents 2 0 R >>\nendobj\n'
    if thumbnail:
        second = second.replace(b'/Contents', b'/Thumb 4 0 R /Contents')
    if annotation:
        second = second.replace(b'/Contents', b'/Annots ['+annotation+b'] /Contents')
    a = stream(12, b'/Fm Do')
    b = stream(2, program)
    form = stream(13, nested, b'/Type /XObject /Subtype /Form /Resources << /Font << /F 14 0 R >> '
                  b'/XObject << /Loop 13 0 R >> >>')
    font = b'14 0 obj\n<< /Type /Font /Subtype /Type1 /FontDescriptor 15 0 R /Private 16 0 R >>\nendobj\n'
    if packed:
        font = stream(14, b'4 0 << /Type /Font /Subtype /Type1 /FontDescriptor 15 0 R /Private 16 0 R >>',
                      b'/Type /ObjStm /N 1 /First 4')
        form = stream(13, nested, b'/Type /XObject /Subtype /Form /Resources << /Font << /F 4 0 R >> >>')
    desc = b'15 0 obj\n<< /Type /FontDescriptor /FontName /Demo >>\nendobj\n'
    unused = b'16 0 obj\n<< /Type /ExtGState /ca 1 >>\nendobj\n'
    if embedded:
        unused = stream(16, b'attachment', b'/Type /EmbeddedFile')
    if type3:
        font = (b'14 0 obj\n<< /Type /Font /Subtype /Type3 /Encoding << /Differences [65 /Alpha /Beta] >> '
                b'/CharProcs << /Alpha 15 0 R /Beta 12 0 R >> /Resources << /ExtGState << /Ink 16 0 R >> >> >>\nendobj\n')
        if encoding:
            font = font.replace(b'<< /Differences [65 /Alpha /Beta] >>', encoding).replace(b'/Alpha ', b'/'+glyph_name+b' ')
        desc = stream(15, glyph)
    if color:
        desc = b'15 0 obj\n[/CalGray << /WhitePoint [1 1 1] >>]\nendobj\n'
    if annotation == b'15 0 R':
        desc = b'15 0 obj\n<< /Subtype /Stamp /AP << /N 13 0 R >> >>\nendobj\n'
    if outside:
        assert not packed
        font = font.replace(b'15 0 R', b'4 0 R')
    tail = b''
    if trailing:
        assert not optional and not packed and not outside
        data[catalog:hint] = data[catalog:hint].replace(b'/Pages 3', b'/Pages 4')
        first = first.replace(b'/Parent 3', b'/Parent 4')
        second = second.replace(b'/Parent 3', b'/Parent 4')
        tail = stream(3, b'xyz', b'/Type /XObject /Subtype /Image '+image_fields)
    parts = [first, a, form, font, desc, unused]
    sizes = [len(first+a), len(form), len(font), len(desc), len(unused)]
    table = struct.pack('>IIHIHIHIHHHHH', 0, hint, 8, 0, 16, 0, 8, 0, 16, 4, 8, 8 if numerators else 0, 4)
    table += struct.pack('>BBHHB', 6, 2+int(trailing), sum(sizes), len(second+b+tail), len(ids)+16*first_ref)
    table += (b'\0' if first_ref else b'')+bytes(ids)
    if numerators:
        assert len(numerators) == len(ids)
        table += bytes(numerators)
    table += struct.pack('>BBHH', len(first), len(second), len(a), len(b)+content_delta)
    raw = table+struct.pack('>IIIIHIH5HBB', 0, 0, 5, 5, 1, 0, 16, *sizes, 0, 128)
    if grouped_font:
        raw = table+struct.pack('>IIIIHIH4HBB', 0, 0, 4, 4, 1, 0, 16,
                                sizes[0], sizes[1], sizes[2]+sizes[3], sizes[4], 0, 0b10100000)
    tree_body = (b'3 0 obj\n<< /Type /Pages /Count 2 /Kids [11 0 R 1 0 R] /Resources << '
                 +(b'/ColorSpace << /Spot 15 0 R >> ' if color else b'')
                 +b'/XObject << /Fm 13 0 R >> /ExtGState << /Unused 16 0 R >> >> >>\nendobj\n')
    keys = ''
    extra_objects = []
    if optional:
        assert not outside and not packed
        start = hint+sum(sizes)+len(second+b)+len(tree_body)
        extra_objects, tables = optional(start)
        for key, payload in tables.items():
            keys += f' /{key} {len(raw)}'
            raw += payload
    data += f'10 0 obj\n<< /Length {len(raw)} /S {len(table)}{keys} >>\nstream\n'.encode()+raw+b'\nendstream\nendobj\n'
    length = len(data)-hint
    offsets = [15, catalog, hint]
    for part in parts:
        offsets.append(len(data))
        data += part
    end = len(data)
    data += second+b
    tree = len(data)
    extra = []
    if trailing:
        data += tail
        tree_body = tree_body.replace(b'3 0 obj', b'4 0 obj')
        extra.append((len(data), 0, 'n'))
    data += tree_body
    for body in extra_objects:
        extra.append((len(data), 0, 'n'))
        data += body
    if outside:
        extra.append((len(data), 0, 'n'))
        data += b'4 0 obj\n<< /Type /FontDescriptor /FontName /Demo >>\nendobj\n'
    main = len(data)
    if form_members:
        assert len(extra) == 3 and not packed
        entries = [(0, 0, 65535), (1, end, 0), (1, end+len(second), 0), (1, tree, 0)]
        entries += [(1, at, 0) for at, _, _ in extra]+[(1, main, 0)]
        entries += [(2, 6, i) for i in range(form_members)]
        binary = b''.join(struct.pack('>BIH', *entry) for entry in entries)
        data += (f'7 0 obj\n<< /Type /XRef /Size {17+form_members} /Index [0 8 17 {form_members}] '
                 f'/W [1 4 2] /Length {len(binary)} >>\nstream\n').encode()+binary+b'\nendstream\nendobj\n'
    elif packed:
        entries = [(0, 0, 65535), (1, end, 0), (1, end+len(second), 0), (1, tree, 0), (2, 14, 0), (1, main, 0)]
        binary = b''.join(struct.pack('>BIH', *entry) for entry in entries)
        data += (b'5 0 obj\n<< /Type /XRef /Size 17 /Index [0 6] /W [1 4 2] /Length 42 >>\nstream\n'
                 +binary+b'\nendstream\nendobj\n')
    else:
        data += section(False, 0, [(0, 65535, 'f'), (end, 0, 'n'), (end+len(second), 0, 'n'), (tree, 0, 'n'), *extra],
                        f'/Size {4+len(extra)}'.encode())
    data += b'startxref\n256\n%%EOF\n'
    front = section(False, 8, [(o, 0, 'n') for o in offsets],
                    f'/Size {17+form_members} /Root 9 0 R /Prev {main}'.encode()+trailer_fields)
    front += b'startxref\n0\n%%EOF\n'
    data[256:256+len(front)] = front
    target = main if packed or form_members else main+len(b'xref\n0 4')
    linear = (f'%PDF-1.7\n%xxxx\n8 0 obj\n<< /Linearized 1 /L {len(data)} /H [{hint} {length}] '
              f'/O 11 /E {end} /N 2 /T {target} >>\nendobj\n').encode()
    data[:len(linear)] = linear
    return bytes(data)


@pytest.mark.parametrize('packed', [False, True])
def test_form_font_and_descriptor(packed):
    data = fixture(packed=packed, program=b'% /Unused gs\n(/Unused gs) Tj /F#6d Do')
    result = records(data)
    assert result['status'] == 'matched'
    for page in result['pages']:
        usage = page['resource_usage']
        assert usage['used_groups'] == [1, 2, 3] and usage['missing_groups'] == []
        assert usage['objects'] == ([4, 13, 15] if packed else [13, 14, 15])
        assert [row['category'] for row in usage['selections']] == ['XObject', 'Font']
    updated, _ = xref(data+b'15 0 obj\nnull\nendobj\n', 30, {15: (1, len(data), 0)}, previous=256)
    assert records(updated) == result


def test_missing_dependency_and_unobserved_declaration():
    result = records(fixture(ids=(1, 2, 4)))
    page = result['pages'][1]
    assert result['status'] == 'mismatch'
    assert page['errors'] == ['missing-resource-group']
    assert page['resource_usage']['missing_groups'] == [3]
    assert page['resource_usage']['unobserved_groups'] == [4]
    usage = records(fixture(ids=(1, 2, 3, 4)))['pages'][1]['resource_usage']
    assert usage['status'] == 'partial'
    assert usage['unobserved_groups'] == [4]


@pytest.mark.parametrize('program,issue', [(b'/Unknown Do', 'missing-resource'),
                                           (b'BI /W 1 ID /Unused gs EI', 'inline-image'),
                                           (b'(broken', 'unreadable-content')])
def test_uncertain_program_does_not_invent_uses(program, issue):
    usage = records(fixture(program=program))['pages'][1]['resource_usage']
    assert usage['status'] == 'partial' and usage['issues'] == [issue]
    assert not usage['used_groups']


def test_recursive_form_is_bounded():
    usage = records(fixture(ids=(1,), nested=b'/Loop Do'))['pages'][1]['resource_usage']
    assert usage['issues'] == ['resource-cycle']
    assert usage['used_groups'] == [1]


def test_ungrouped_dependency_shared_by_two_pages():
    result = records(fixture(ids=(1, 2), outside=True))
    assert result['status'] == 'partial'
    for page in result['pages']:
        assert page['resource_usage']['ungrouped_shared_objects'] == [4]


def test_only_selected_resources_are_followed():
    result = records(fixture(ids=(4,), program=b'/Unused gs'))
    assert result['status'] == 'matched'
    usage = result['pages'][1]['resource_usage']
    assert usage['used_groups'] == [4] and usage['objects'] == [16]


def test_cancel_nested_resource(monkeypatch):
    event = Event()
    original = pdf_hint_resources._Trace.select

    def stop(self, scope, category, name, depth):
        if category == 'Font':
            event.set()
        original(self, scope, category, name, depth)

    monkeypatch.setattr(pdf_hint_resources._Trace, 'select', stop)
    with pytest.raises(OperationCancelledError):
        inspect(fixture(), cancelled=event.is_set)


def test_stream_decoding_uses_shared_budget():
    data = fixture()
    snapshot = inspect(data)
    details = dict(snapshot.details)
    total = sum(item.size for item in snapshot.items)+details['xref_decode_work_bytes']+details['object_stream_work_bytes']
    inspect(data, limits=replace(AnatomyLimits(), max_total_bytes=total))
    with pytest.raises(ResourceLimitError):
        inspect(data, limits=replace(AnatomyLimits(), max_total_bytes=total-1))
