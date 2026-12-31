"""C-PDF-02: compare both generations to the original, including every glyph and pixel."""

import base64
import json

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import ExportOptions, read_document, write_document

GROUP = '<</Type/Group/S/Transparency/CS/DeviceRGB/I true/K false>>'


def mixed(path, mode):
    with fitz.open() as pdf:
        faces = ('helv', 'hebo', 'heit', 'hebi', 'cour', 'cobo', 'coit', 'cobi', 'tiro', 'tibo', 'tiit', 'tibi')
        for i, face in enumerate(faces):
            page = pdf.new_page(width=400+i, height=500+i)
            if i % 2 == 0:
                pdf.xref_set_key(page.xref, 'Group', GROUP)
            if mode == 'text' and i == 11:
                continue
            if mode != 'text' and i % 3 == 0:
                page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
            page.insert_text((30, 70), f'Label ({i})', fontsize=12, fontname=face)
            if mode != 'text' and i % 3 != 0:
                page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
            if mode == 'clean':
                page.insert_text((30, 110), 'Second line', fontname='cour', fontsize=10)
                page.clean_contents()
            if mode == 'literal':
                resources = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
                pdf.xref_set_key(resources, 'Font/F1', f'{page.get_fonts()[0][0]} 0 R')
                text = (f'BT /F1 +12.00 Tf 30 {430+i} Td (Label \\050{i}\\051) Tj ET').encode()
                rect = f'0 0 0 rg 25 {424+i} 335 1 re f*'.encode()
                commands = [text, rect] if i % 3 else [rect, text]
                at = page.get_contents()[0]
                pdf.update_stream(at, b'q\n'+b' % shared stream\n'.join(commands)+b'\nQ')
                pdf.xref_set_key(page.xref, 'Contents', f'{at} 0 R')
        pdf.save(path, garbage=4, deflate=True)


@pytest.mark.parametrize('mode', ['separate', 'clean', 'literal', 'text'])
def test_mixed_fixed_pages_keep_all_glyphs_and_paint_order(tmp_path, mode):
    source = path = tmp_path/'mixed.pdf'
    mixed(source, mode)
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    with fitz.open(source) as expected:
        for i in range(2):
            model = read_document(path).document
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(model, transport, options=gate).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=gate)
            assert report.success, report.issues
            assert report.metrics['pdf_neutral_page_groups'] == 6
            assert report.metrics['pages'] == 12
            with fitz.open(path) as output:
                for n, (a, b) in enumerate(zip(expected, output, strict=True)):
                    assert (output.xref_get_key(b.xref, 'Group')[0] != 'null') == (n % 2 == 0)
                    assert a.rect == b.rect and not b.get_images()
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    for dpi in (72, 144):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


def original(path, *, group=GROUP, extra=b'', text=True):
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=400, height=500)
            if text:
                page.insert_text((30, 70), f'Control {i}: Instrument label', fontsize=12)
            page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
            if extra:
                at = page.get_contents()[-1]
                pdf.update_stream(at, b'q\n'+extra+b'\n'+pdf.xref_stream(at)+b'\nQ')
            if group:
                pdf.xref_set_key(page.xref, 'Group', group)
        pdf.save(path)


@pytest.mark.parametrize('text', [True, False])
def test_neutral_page_two_public_json_cycles(tmp_path, text):
    path = source = tmp_path/'own.pdf'
    original(source, text=text)
    before = source.read_bytes()
    with fitz.open(source) as expected:
        for cycle in range(2):
            imported = read_document(path)
            assert imported.success
            transport = tmp_path/f'cycle-{cycle}.json'
            gate = ExportOptions(quality_gate=lambda r, _: r.lossless and not r.issues)
            assert write_document(imported.document, transport, options=gate).success
            model = read_document(transport).document
            snapshot = od.document_to_json(model)
            model.metadata['title'] = f'Editable {cycle}'
            path = transport.with_suffix('.pdf')
            report = write_document(model, path, options=gate)
            assert report.success and not report.issues
            assert report.metrics['pdf_neutral_page_groups'] == 2
            assert report.metrics['pdf_vectors'] == {'native': 2, 'commands': 2}
            with fitz.open(path) as output:
                assert output.metadata['title'] == f'Editable {cycle}'
                assert output.page_count == 2
                for i, (a, b) in enumerate(zip(expected, output, strict=True)):
                    assert b.rect == a.rect == fitz.Rect(0, 0, 400, 500)
                    assert b.get_text().strip() == (f'Control {i}: Instrument label' if text else '')
                    assert b.get_text('rawdict') == a.get_text('rawdict')
                    assert b.get_drawings(extended=True) == a.get_drawings(extended=True)
                    assert b.get_drawings()[0]['rect'] == fitz.Rect(25, 75, 360, 76)
                    assert not b.get_images()
                    for dpi in (72, 144):
                        assert b.get_pixmap(dpi=dpi).samples == a.get_pixmap(dpi=dpi).samples
            model.metadata['title'] = imported.document.metadata['title']
            assert od.document_to_json(model) == snapshot
    assert source.read_bytes() == before


@pytest.mark.parametrize('change', ['flags', 'group', 'blend', 'opacity', 'mask', 'clip', 'snapshot',
                                    'position', 'sequence', 'text', 'extra', 'knockout', 'colorspace', 'isolation',
                                    'soft-mask', 'multiply', 'missing', 'disguised'])
def test_untrusted_json_cannot_authorize_group_projection(tmp_path, change):
    source, transport, out = tmp_path/'own.pdf', tmp_path/'own.json', tmp_path/'prior.pdf'
    original(source)
    assert write_document(read_document(source).document, transport).success
    envelope = json.loads(transport.read_bytes())
    model = envelope['document']
    resource = model['resources']['p1_vec1']['properties']
    graphics = model['sections'][0]['properties']['pdf_graphics']
    group = graphics['groups'][0]
    if change in ('flags', 'disguised'):
        for key in ('p1_vec1', 'p2_vec1'):
            model['resources'][key]['properties'].update(neutral_page_group_only=False, graphics_state_unsupported=False)
        if change == 'disguised':
            for section in model['sections']:
                section['properties']['pdf_graphics']['groups'][0]['device_page_group'] = True
    elif change == 'missing':
        model['resources']['pdf-original-source']['data_base64'] = ''
    elif change == 'group':
        group['isolated'] = False
    elif change == 'blend':
        group['blendmode'] = 1
    elif change == 'opacity':
        group['opacity'] = 0.5
    elif change == 'mask':
        resource['mask'] = 'untrusted'
    elif change == 'clip':
        resource['clip_rects'] = [[0, 0, 100, 100]]
    elif change == 'position':
        resource['bbox'][0] += 1
    elif change == 'sequence':
        graphics['paints'].reverse()
    elif change == 'text':
        model['sections'][0]['blocks'][0]['content'][0]['text'] = 'Edited'
    else:
        # All serialized measurements still describe the neutral original.
        bad = tmp_path/'changed.pdf'
        original(bad, group={'snapshot': None, 'knockout': GROUP.replace('K false', 'K true'),
                             'colorspace': GROUP.replace('DeviceRGB', 'DeviceCMYK'),
                             'isolation': GROUP.replace('I true', 'I false')}.get(change, GROUP),
                 extra=b'0 0 100 100 re W n' if change == 'extra' else b'')
        if change in ('soft-mask', 'multiply'):
            with fitz.open(bad) as pdf:
                page = pdf[0]
                resources = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
                state = '/BM /Multiply'
                if change == 'soft-mask':
                    form = pdf.get_new_xref()
                    pdf.update_object(form, f'<</Type/XObject/Subtype/Form/BBox[0 0 400 500]/Group{GROUP}>>')
                    pdf.update_stream(form, b'0.5 g 0 0 400 500 re f')
                    state = f'/SMask <</S/Luminosity/G {form} 0 R>>'
                pdf.xref_set_key(resources, 'ExtGState/State', f'<<{state}>>')
                at = page.get_contents()[-1]
                pdf.update_stream(at, b'/State gs\n'+pdf.xref_stream(at))
                bad = tmp_path/'effect.pdf'
                pdf.save(bad)
        model['resources']['pdf-original-source']['data_base64'] = base64.b64encode(bad.read_bytes()).decode()
    transport.write_text(json.dumps(envelope), encoding='utf-8')
    out.write_bytes(b'prior')
    report = write_document(read_document(transport).document, out)
    assert not report.success and any(i.feature == 'pdf-vector-unsupported' for i in report.issues)
    assert out.read_bytes() == b'prior'


def test_neutral_cancellation_preserves_file(tmp_path):
    source, out = tmp_path/'own.pdf', tmp_path/'prior.pdf'
    original(source)
    out.write_bytes(b'prior')
    report = write_document(read_document(source).document, out, options=ExportOptions(cancelled=lambda: True))
    assert not report.success and out.read_bytes() == b'prior'


def test_neutral_groups_share_vector_budget(tmp_path, monkeypatch):
    from opendoc_formats.writers import pdf_vectors

    source, out = tmp_path/'own.pdf', tmp_path/'prior.pdf'
    original(source)
    model = read_document(source).document
    monkeypatch.setattr(pdf_vectors, 'MAX_VECTOR_COMMANDS', 1)
    out.write_bytes(b'prior')
    assert not write_document(model, out).success and out.read_bytes() == b'prior'


def test_split_string_and_graphics_state_across_streams(tmp_path):
    source = path = tmp_path/'shared.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_text((30, 70), 'Label', fontname='tiro', fontsize=12)
        page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        first, second = page.get_contents()
        pdf.update_stream(first, b'q BT /tiro 12 Tf 30 430 Td [(La) 0 <62656c>] TJ ET\n0 0 0 rg\n')
        pdf.update_stream(second, b'25 424 335 1 re F Q')
        pdf.save(source)
    with fitz.open(source) as expected:
        for i in range(2):
            gate = ExportOptions(quality_gate=lambda r, _: r.lossless and not r.issues)
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=gate)
            assert report.success and report.metrics['pdf_neutral_page_groups'] == 1
            with fitz.open(path) as output:
                assert output[0].get_text().strip() == 'Label'
                assert expected[0].get_text('rawdict') == output[0].get_text('rawdict')
                assert expected[0].get_pixmap().samples == output[0].get_pixmap().samples


def test_ambiguous_stream_boundary_cannot_hide_graphics_operator(tmp_path):
    from opendoc_formats.writers.pdf_neutral import _source_pages

    source = tmp_path/'ambiguous.pdf'
    original(source)
    with fitz.open(source) as pdf:
        first, second = pdf[0].get_contents()
        pdf.update_stream(first, pdf.xref_stream(first) + b'% comment')
        pdf.update_stream(second, b'/Unknown gs\n' + pdf.xref_stream(second))
        with pytest.raises(ValueError):
            _source_pages(pdf.tobytes(), od.DocumentLimits())


@pytest.mark.parametrize('bad', ['kerning', 'clip', 'font', 'matrix', 'state', 'text-only'])
def test_common_stream_does_not_hide_unverified_paints(tmp_path, bad):
    source, transport, out = tmp_path/'own.pdf', tmp_path/'own.json', tmp_path/'prior.pdf'
    mixed(source, 'text' if bad == 'text-only' else 'clean')
    assert write_document(read_document(source).document, transport).success
    envelope = json.loads(transport.read_bytes())
    with fitz.open(source) as pdf:
        page = pdf[0]
        at = page.get_contents()[0]
        data = pdf.xref_stream(at)
        if bad == 'font':
            pdf.xref_set_key(page.get_fonts()[0][0], 'BaseFont', '/Courier')
        elif bad == 'kerning':
            assert b']TJ' in data
            pdf.update_stream(at, data.replace(b']TJ', b' -45]TJ'))
        else:
            prefix = {'clip': b'0 0 32 32 re W n', 'matrix': b'1 0 0 1 4 5 cm',
                      'state': b'/Hidden gs', 'text-only': b'0 0 30 30 re W n'}[bad]
            pdf.update_stream(at, b'q '+prefix+b' '+data+b' Q')
        snapshot = pdf.tobytes()
    envelope['document']['resources']['pdf-original-source']['data_base64'] = base64.b64encode(snapshot).decode()
    transport.write_text(json.dumps(envelope), encoding='utf-8')
    out.write_bytes(b'prior')
    report = write_document(read_document(transport).document, out)
    assert not report.success and any(i.feature == 'pdf-vector-unsupported' for i in report.issues)
    assert out.read_bytes() == b'prior'


def test_optional_group_keys_and_late_cancellation(tmp_path, monkeypatch):
    from opendoc_formats.writers import pdf_neutral

    source, out = tmp_path/'own.pdf', tmp_path/'prior.pdf'
    original(source, group='<</S/Transparency/CS/DeviceRGB/I true>>')
    model = read_document(source).document
    assert write_document(model, out).metrics['pdf_neutral_page_groups'] == 2
    out.write_bytes(b'prior')
    verified = []
    verify = pdf_neutral._verify

    def checked(*args):
        verify(*args)
        verified.append(True)

    monkeypatch.setattr(pdf_neutral, '_verify', checked)
    result = write_document(model, out, options=ExportOptions(cancelled=lambda: len(verified) == 2))
    assert len(verified) == 2 and not result.success and out.read_bytes() == b'prior'


def _unicode_original(path, font, *, restricted=False):
    pytest.importorskip('fontTools')
    from fontTools.ttLib import TTFont

    from tests.writers.test_pdf_unicode import _font

    _font(font)
    with TTFont(font) as program:
        for table in program['cmap'].tables:
            if table.isUnicode():
                table.cmap = {32: 'space', 0x416: 'f', 0x3a9: 'i', 0x4e2d: 't', 0xe9: 'fi', 0x20ac: 'ti'}
        program['OS/2'].fsType = 2 if restricted else 0
        program.save(font)
    with fitz.open() as pdf:
        for index in range(3):
            page = pdf.new_page(width=400, height=500)
            if index != 1:
                pdf.xref_set_key(page.xref, 'Group', GROUP)
            page.insert_font(fontname='U', fontfile=str(font))
            page.insert_text((30, 70), '\u0416\u03a9\u4e2d\u00e9\u20ac', fontname='U', fontsize=13)
            first = page.get_contents()[0]
            pdf.update_stream(first, b'BT /U 13 Tf 30 430 Td [<0002> 45.25 <0003> -45.25 '
                                     b'<0004> -22 <0005> 12.5 <0006>] TJ ET\n')
            if index != 2:
                page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
                page.insert_text((30, 110), 'AVATAR', fontsize=12)
                last = page.get_contents()[-1]
                pdf.update_stream(last, b'BT /helv 12 Tf 30 390 Td [(AV) 70 (A) -30 (TAR)] TJ ET')
                page.clean_contents()
        pdf.save(path, garbage=4, deflate=True)


def test_embedded_unicode_and_kerning_two_cycles(tmp_path):
    source = path = tmp_path/'unicode.pdf'
    font = tmp_path/'own.ttf'
    _unicode_original(source, font)
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    with fitz.open(source) as expected:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            model = read_document(transport).document
            path = transport.with_suffix('.pdf')
            report = write_document(model, path, options=gate)
            assert report.success and report.metrics['pdf_neutral_page_groups'] == 2, report.issues
            with fitz.open(path) as output:
                for a, b in zip(expected, output, strict=True):
                    assert b.get_text().splitlines()[0] == '\u0416\u03a9\u4e2d\u00e9\u20ac'
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    embedded, = [f for f in b.get_fonts() if f[2] == 'Type0']
                    assert output.extract_font(embedded[0])[3] == font.read_bytes()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('bad', ['positions', 'restricted', 'reference', 'digest', 'program', 'mapping', 'width'])
def test_unverified_embedded_font_and_kerning_preserve_destination(tmp_path, bad):
    source, out = tmp_path/'unicode.pdf', tmp_path/'prior.pdf'
    _unicode_original(source, tmp_path/'own.ttf', restricted=bad == 'restricted')
    model = read_document(source).document
    run = model.sections[0].blocks[0].content[0]
    if bad == 'reference':
        od.set_font_reference(run.style, od.FontReference(od.get_font_reference(run.style).resource_id, 1))
    elif bad == 'digest':
        run.properties['pdf_glyph_digest'] = '0'*64
    elif bad == 'program':
        model.resources[od.get_font_reference(run.style).resource_id].data += b'\0'
    elif bad != 'restricted':
        with fitz.open(source) as pdf:
            page = pdf[2]
            xref = page.get_fonts()[0][0]
            if bad == 'positions':
                # Same text, endpoints, total advance and bounding box.
                at = page.get_contents()[0]
                data = pdf.xref_stream(at)
                assert data.count(b'45.25') == 2
                pdf.update_stream(at, data.replace(b'45.25', b'65.25'))
            elif bad == 'mapping':
                key = int(pdf.xref_get_key(xref, 'ToUnicode')[1].split()[0])
                pdf.update_stream(key, pdf.xref_stream(key)+b'\n% edited')
            else:
                child = int(pdf.xref_get_key(xref, 'DescendantFonts')[1].strip('[]').split()[0])
                key = int(pdf.xref_get_key(child, 'W')[1].split()[0])
                pdf.update_object(key, '[0 6 501]')
            model.resources['pdf-original-source'].data = pdf.tobytes()
    out.write_bytes(b'prior')
    report = write_document(model, out)
    assert not report.success and any(i.feature == 'pdf-vector-unsupported' for i in report.issues)
    assert out.read_bytes() == b'prior'


def test_legacy_snapshot_only_recovers_unadjusted_base14(tmp_path):
    source, out = tmp_path/'old.pdf', tmp_path/'out.pdf'
    original(source)
    model = read_document(source).document
    for section in model.sections:
        section.blocks[0].content[0].properties.pop('pdf_glyph_digest')
    assert write_document(model, out).success
    with fitz.open(source) as pdf:
        at = pdf[0].get_contents()[0]
        data = pdf.xref_stream(at)
        pos = data.index(b'[<') + 4
        pdf.update_stream(at, data[:pos] + b'> 35 <' + data[pos:pos+2] + b'> -35 <' + data[pos+2:])
        model.resources['pdf-original-source'].data = pdf.tobytes()
    before = out.read_bytes()
    assert not write_document(model, out).success
    assert out.read_bytes() == before


def test_identity_h_cannot_join_partial_character_codes():
    from opendoc_formats.native.pdf_syntax import SyntaxBudget
    from opendoc_formats.writers.pdf_fixed_paints import Embedded, paints

    fonts = {'U': Embedded(b'', b'')}
    for operand in (b'[<00><02>] TJ', b'[<00> 0 <02>] TJ', b'<00> Tj'):
        with pytest.raises(ValueError):
            paints(b'BT /U 12 Tf 30 100 Td '+operand+b' ET', fonts, SyntaxBudget(128, 8))


@pytest.mark.parametrize(('angle', 'crop', 'vectors'), [(90, False, True), (180, True, True),
                                                       (270, True, False), (0, True, True)])
def test_neutral_crop_rotation_two_cycles(tmp_path, angle, crop, vectors):
    source = path = tmp_path/'source.pdf'
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=400, height=500)
            page.insert_text((30, 60), f'Control {i}: Instrument label', fontsize=12)
            if vectors:
                page.draw_rect((25, 65, 360, 66), color=None, fill=(0, 0, 0))
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            if crop:
                page.set_cropbox(fitz.Rect(10, 15, 390, 480))
            page.set_rotation(angle)
        pdf.save(source)
    strict = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    with fitz.open(source) as expected:
        for cycle in range(2):
            model = read_document(path).document
            transport = tmp_path/f'{cycle}.json'
            assert write_document(model, transport, options=strict).success
            path = transport.with_suffix('.pdf')
            assert write_document(read_document(transport).document, path, options=strict).success
            with fitz.open(path) as output:
                for a, b in zip(expected, output, strict=True):
                    assert (a.rotation, a.cropbox, a.mediabox) == (b.rotation, b.cropbox, b.mediabox)
                    assert a.get_text('words') == b.get_text('words')
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples
