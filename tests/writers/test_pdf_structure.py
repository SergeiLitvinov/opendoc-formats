"""C-PDF-02: rebuild page-local marked ranges and independently walk their owners."""

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import ExportOptions, read_document, write_document

GATE = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)


def tagged(path, fault='', grouped=True):
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=400, height=500)
            page.insert_text((30, 70), f'Label {i}', fontsize=12)
            page.draw_rect((25, 75, 360, 76), color=None, fill=(0, 0, 0))
            if grouped:
                pdf.xref_set_key(page.xref, 'Group', '<</S/Transparency/CS/DeviceRGB/I true/K false>>')
            pdf.xref_set_key(page.xref, 'StructParents', str(5-i))
            for stream, prefix in zip(page.get_contents(), (b'/P <</MCID 1>> BDC', b'/Artifact BMC'), strict=True):
                if fault == 'duplicate':
                    prefix = b'/P <</MCID 1>> BDC'
                pdf.update_stream(stream, prefix+b'\n'+pdf.xref_stream(stream)+b'\nEMC\n')
            if i:
                page.set_cropbox((10, 10, 390, 490))
                page.set_rotation(90)
        root, parent, nums, a, b = [pdf.get_new_xref() for _ in range(5)]
        pdf.xref_set_key(pdf.pdf_catalog(), 'StructTreeRoot', f'{root} 0 R')
        pdf.xref_set_key(pdf.pdf_catalog(), 'MarkInfo', '<</Marked true>>')
        pdf.xref_set_key(pdf.pdf_catalog(), 'Lang', '(en)')
        pdf.update_object(root, f'<</Type/StructTreeRoot/K {parent} 0 R/ParentTree {nums} 0 R/ParentTreeNextKey 9>>')
        first = parent if fault == 'cycle' else a
        pdf.update_object(parent, f'<</Type/StructElem/S/Document/P {root} 0 R/K [{first} 0 R {b} 0 R]>>')
        owner = a if fault == 'reverse' else b
        pdf.update_object(nums, f'<</Nums [4 [null {owner} 0 R] 5 [null {a} 0 R]]>>')
        if fault in ('limits', 'loop') or not grouped:
            left, right = pdf.get_new_xref(), pdf.get_new_xref()
            low = 3 if fault == 'limits' else 4
            pdf.update_object(left, f'<</Limits [{low} 4]/Nums [4 [null {b} 0 R]]>>')
            pdf.update_object(right, f'<</Limits [5 5]/Nums [5 [null {a} 0 R]]>>')
            child = nums if fault == 'loop' else left
            pdf.update_object(nums, f'<</Kids [{child} 0 R {right} 0 R]>>')
        for i, leaf in enumerate((a, b)):
            page_id = pdf.page_xref(0 if fault == 'page' else i)
            extra = '/A <<>>' if fault == 'attributes' else ''
            pdf.update_object(leaf, f'<</Type/StructElem/S/P/P {parent} 0 R/Pg {page_id} 0 R/K 1/T (Line {i}){extra}>>')
        if fault in ('mixed', 'stream'):
            for i in range(2):
                stream = pdf[i].get_contents()[-1]
                pdf.update_stream(stream, pdf.xref_stream(stream).replace(b'/Artifact BMC', b'/Figure <</MCID 0>> BDC'))
            extra = '/Stm 1 0 R' if fault == 'stream' else ''
            ref = pdf.get_new_xref()
            pdf.update_object(ref, f'<</Type/MCR/MCID 0/Pg {pdf.page_xref(1)} 0 R{extra}>>')
            pdf.xref_set_key(parent, 'Pg', f'{pdf.page_xref(0)} 0 R')
            pdf.xref_set_key(parent, 'K', f'[{a} 0 R 0 {b} 0 R {ref} 0 R]')
            pdf.update_object(nums, f'<</Nums [4 [{parent} 0 R {b} 0 R] 5 [{parent} 0 R {a} 0 R]]>>')
        pdf.save(path, deflate=True)


@pytest.mark.parametrize('grouped', [True, False])
def test_tagged_two_cycles(tmp_path, grouped):
    source = path = tmp_path/'source.pdf'
    tagged(path, grouped=grouped)
    with fitz.open(source) as original:
        for cycle in range(2):
            model = read_document(path).document
            binding = od.get_integration(model)
            assert 'pdf_structure_digest' in binding.extra, binding.preservation
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(model, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as pdf:
                def key(xref, name):
                    return pdf.xref_get_key(xref, name)[1]

                root = int(key(pdf.pdf_catalog(), 'StructTreeRoot').split()[0])
                parent = int(key(root, 'K')[1:].split()[0])
                leaves = list(map(int, key(parent, 'K')[1:-1].split()[::3]))
                assert key(root, 'ParentTree/Nums') == f'[4[null {leaves[1]} 0 R]5[null {leaves[0]} 0 R]]'
                assert key(pdf.pdf_catalog(), 'Lang') == 'en'
                for i, (a, b) in enumerate(zip(original, pdf, strict=True)):
                    assert key(leaves[i], 'Pg') == f'{b.xref} 0 R'
                    assert key(leaves[i], 'P') == f'{parent} 0 R'
                    assert key(leaves[i], 'T') == f'Line {i}'
                    assert key(leaves[i], 'K') == '[1]'
                    assert key(b.xref, 'StructParents') == str(5-i)
                    assert b'/P <</MCID 1>> BDC' in b.read_contents() and b'/Artifact BMC' in b.read_contents()
                    assert a.rect == b.rect and a.rotation == b.rotation and a.cropbox == b.cropbox and not b.get_images()
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('fault', ['cycle', 'reverse', 'page', 'attributes', 'duplicate', 'digest', 'limits', 'loop', 'stream'])
def test_unverified_tree(tmp_path, fault):
    source, output = tmp_path/'source.pdf', tmp_path/'out.pdf'
    tagged(source, fault)
    model = read_document(source).document
    binding = od.get_integration(model)
    if fault == 'digest':
        binding.extra['pdf_structure_digest'] = '0'*64
        od.set_integration(model, binding)
    else:
        assert 'pdf_structure_digest' not in binding.extra
    report = write_document(model, output, options=GATE)
    assert not report.success and not output.exists()
    assert any(issue.feature == 'pdf.catalog' for issue in report.issues)


def test_mixed_reading_order(tmp_path):
    import re

    path = tmp_path/'mixed.pdf'
    tagged(path, 'mixed')
    with fitz.open(path) as original:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as pdf:
                root = int(pdf.xref_get_key(pdf.pdf_catalog(), 'StructTreeRoot')[1].split()[0])
                parent = int(pdf.xref_get_key(root, 'K')[1][1:].split()[0])
                kids = pdf.xref_get_key(parent, 'K')[1]
                assert re.fullmatch(r'\[\d+ 0 R 0 \d+ 0 R<</Type/MCR/MCID 0/Pg '+str(pdf.page_xref(1))+r' 0 R>>\]', kids)
                for a, b in zip(original, pdf, strict=True):
                    assert a.get_text('words') == b.get_text('words')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


def role_document(source, fault):
    base = source.with_name('base.pdf')
    tagged(base)
    with fitz.open(base) as pdf:
        root = int(pdf.xref_get_key(pdf.pdf_catalog(), 'StructTreeRoot')[1].split()[0])
        parent = int(pdf.xref_get_key(root, 'K')[1].split()[0])
        leaves = pdf.xref_get_key(parent, 'K')[1][1:-1].split()[::3]
        extra = {'cycle': '/Unused /Other /Other /Unused', 'override': '/P /Span',
                 'unknown': '/Unused /Unknown', 'type': '/Unused 5',
                 'limit': ' '.join(f'/A{i} /A{i+1}' for i in range(64)) + ' /A64 /P'}.get(fault, '')
        roles = f'<</Row#20label /Caption#2Ftitle /Caption#2Ftitle /P {extra}>>'
        if fault == 'indirect':
            obj = pdf.get_new_xref()
            pdf.update_object(obj, roles)
            roles = f'{obj} 0 R'
            info = pdf.get_new_xref()
            pdf.update_object(info, '<</Marked true>>')
            pdf.xref_set_key(pdf.pdf_catalog(), 'MarkInfo', f'{info} 0 R')
        pdf.xref_set_key(root, 'RoleMap', roles)
        for i, leaf in enumerate(leaves):
            pdf.xref_set_key(int(leaf), 'S', '/Row#20label')
            first, last = pdf[i].get_contents()
            start = b'/Sect BMC\n/Span BMC\n' + (b'/Span BMC\n'*40 if fault == 'deep' else b'')
            data = pdf.xref_stream(first).replace(b'/P ', b'/Row#20label ')
            if fault == 'unmapped':
                start = b'/Unknown BMC\n/Span BMC\n'
            pdf.update_stream(first, start + data + b'EMC\n' + (b'EMC\n'*40 if fault == 'deep' else b''))
            if fault != 'open':
                pdf.update_stream(last, pdf.xref_stream(last) + b'EMC\n')
        if fault == 'nested':
            for i, leaf in enumerate(leaves):
                stream = pdf[i].get_contents()[0]
                pdf.update_stream(stream, pdf.xref_stream(stream).replace(b'/Span BMC', b'/Span <</MCID 0>> BDC'))
                pdf.xref_set_key(int(leaf), 'K', '[0 1]')
            a, b = leaves
            table = int(pdf.xref_get_key(root, 'ParentTree')[1].split()[0])
            pdf.update_object(table, f'<</Nums [4 [{b} 0 R {b} 0 R] 5 [{a} 0 R {a} 0 R]]>>')
        if fault == 'placeholder':
            table = int(pdf.xref_get_key(root, 'ParentTree')[1].split()[0])
            pdf.update_object(table, '<</Nums (placeholder)>>')
        pdf.save(source, deflate=True)


@pytest.mark.parametrize('fault', ['direct', 'indirect', 'nested'])
def test_nested_role_aliases(tmp_path, fault):
    source = path = tmp_path/'roles.pdf'
    role_document(source, fault)
    with fitz.open(source) as original:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            model = read_document(path).document
            assert 'pdf_structure_digest' in od.get_integration(model).extra
            assert write_document(model, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                root = int(output.xref_get_key(output.pdf_catalog(), 'StructTreeRoot')[1].split()[0])
                aliases = output.xref_get_key(root, 'RoleMap')[1]
                assert '/Row#20label/Caption#2Ftitle' in aliases and '/Caption#2Ftitle/P' in aliases
                parent = int(output.xref_get_key(root, 'K')[1][1:].split()[0])
                leaves = output.xref_get_key(parent, 'K')[1][1:-1].split()[::3]
                for a, b, leaf in zip(original, output, leaves, strict=True):
                    assert output.xref_get_key(int(leaf), 'S')[1] == '/Row label'
                    tokens = b.read_contents().split()
                    span = b'/Span <</MCID 0>> BDC' if fault == 'nested' else b'/Span BMC'
                    prefix = b'/Sect BMC ' + span + b' /Row#20label <</MCID 1>> BDC'
                    assert tokens[:len(prefix.split())] == prefix.split()
                    if fault == 'nested':
                        assert output.xref_get_key(int(leaf), 'K')[1] == '[0 1]'
                    assert tokens[-2:] == [b'EMC', b'EMC']
                    assert tokens.count(b'EMC') == 4
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('fault', ['cycle', 'unknown', 'override', 'type', 'unmapped', 'open', 'deep', 'limit', 'placeholder'])
def test_refuse_invalid_role_or_range(tmp_path, fault):
    source, output = tmp_path/'roles.pdf', tmp_path/'out.pdf'
    role_document(source, fault)
    model = read_document(source).document
    assert 'pdf_structure_digest' not in od.get_integration(model).extra
    report = write_document(model, output, options=GATE)
    assert not report.success and not output.exists()
    assert any(issue.feature == 'pdf.catalog' for issue in report.issues)


def test_role_depth_includes_previously_resolved_tail():
    from opendoc_formats.native.pdf_structure import _role_map
    from opendoc_formats.native.pdf_syntax import Name

    aliases = {'tail': Name('P'), 'middle': Name('tail'), 'outer': Name('middle')}
    assert _role_map({}, aliases, 3, 3)['outer'] == 'middle'
    with pytest.raises(ValueError):
        _role_map({}, aliases, 2, 3)
    with pytest.raises(ValueError):
        _role_map({}, aliases, 3, 2)


def property_document(path, mode):
    base = path.with_name('before.pdf')
    tagged(base)
    with fitz.open(base) as pdf:
        for i, page in enumerate(pdf):
            stream = page.get_contents()[0]
            text = pdf.xref_stream(stream).split(b'BDC', 1)[1].rsplit(b'EMC', 1)[0]
            lang = ('en', 'fr')[i]
            attrs = f'/Lang ({lang})/Alt (BT ET)/ActualText (Label {i})/E (A\\)B)'
            if mode == 'active':
                attrs += '/OC 1 0 R'
            prop = f'<</MCID 1{attrs}>>'
            if mode != 'inline':
                resources = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
                if i == 1:
                    ref = pdf.get_new_xref()
                    pdf.update_object(ref, prop)
                    prop = f'{ref} 0 R'
                extra = '/Unused <</Lang (xx)>>' if mode == 'unused' else ''
                entries = f'<</Item#20A {prop}{extra}>>'
                if i == 0:
                    ref = pdf.get_new_xref()
                    pdf.update_object(ref, entries)
                    entries = f'{ref} 0 R'
                pdf.xref_set_key(resources, 'Properties', entries)
                prop = '/Missing' if mode == 'missing' else '/Item#20A'
            prefix = f'/P {prop} BDC\n/Span BMC\n'.encode()
            if mode == 'outer':
                text = prefix + text + b'\nEMC\nEMC\n'
            else:
                text = text.replace(b'BT', b'BT\n' + prefix)
                close = b'ET\nEMC\nEMC\n' if mode == 'cross' else b'EMC\nEMC\nET\n'
                text = close.join(text.rsplit(b'ET', 1))
            pdf.update_stream(stream, text)
        pdf.save(path, deflate=True)


@pytest.mark.parametrize('mode', ['outer', 'inner', 'inline'])
def test_page_local_properties_and_text_marks(tmp_path, mode):
    source = path = tmp_path/'source.pdf'
    property_document(path, mode)
    with fitz.open(source) as original:
        for cycle in range(2):
            model = read_document(path).document
            assert 'pdf_structure_digest' in od.get_integration(model).extra
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(model, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                for i, (a, b) in enumerate(zip(original, output, strict=True)):
                    data = b.read_contents()
                    assert (data.index(b'BT') < data.index(b'BDC')) == (mode != 'outer')
                    assert (data.index(b'EMC') < data.index(b'ET')) == (mode != 'outer')
                    assert data.index(b'BDC') < data.index(b'/Span BMC') < data.index(b'TJ') < data.index(b'EMC')
                    if mode != 'inline':
                        assert b'/P /Item#20A BDC' in data
                        values = output.xref_get_key(b.xref, 'Resources/Properties')[1]
                        assert f'/Lang({("en", "fr")[i]})' in values
                        assert f'/ActualText(Label {i})' in values and '/Alt(BT ET)' in values
                    else:
                        assert b'/Alt <4254204554>' in data
                    assert a.get_text('rawdict') == b.get_text('rawdict')
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('mode', ['missing', 'unused', 'cross', 'active'])
def test_property_loss_not_hidden(tmp_path, mode):
    source, output = tmp_path/'source.pdf', tmp_path/'out.pdf'
    property_document(source, mode)
    model = read_document(source).document
    assert 'pdf_structure_digest' not in od.get_integration(model).extra
    report = write_document(model, output, options=GATE)
    assert not report.success and not output.exists()
    assert any(issue.feature == 'pdf.catalog' for issue in report.issues)


@pytest.mark.parametrize(('moves', 'last'), [
    (b'1 0 0 1 45 390 Tm', b'-15 -40 Td'),
    (b'15 -40 Td', b'-15 -40 Td'),
    (b'15 -40 TD', b'-15 -40 Td'),
    (b'40 TL T*', b'T*'),
    (b'15 -40 TD', b'T*'),
    (b'40 TL T*', b'30 TL T*'),
    (b'quote', b''),
    (b'spacing', b''),
    (b'adjacent', b''),
])
@pytest.mark.parametrize('with_tags', [True, False])
def test_one_mark_across_three_text_positions(tmp_path, moves, last, with_tags):
    from tests.writers.test_pdf_neutral import original as untagged

    base = tmp_path/'base.pdf'
    (tagged if with_tags else untagged)(base)
    source = path = tmp_path/'lines.pdf'
    with fitz.open(base) as pdf:
        for page in pdf:
            stream = page.get_contents()[0]
            first = b'(First) Tj'
            if moves == b'quote':
                tail = b"40 TL (Next word) ' EMC (Last word) '"
            elif moves == b'spacing':
                tail = b'''40 TL 1.25 .25 (Next word) " EMC (Last word) ' '''
            else:
                if moves == b'adjacent':
                    first = b'(Fi) Tj [(r) -25 (s)] TJ (t) Tj'
                    tail = b'40 TL T* [(Second)] TJ EMC T* (Third) Tj'
                else:
                    tail = moves + b' [(Second)] TJ EMC ' + last + b' (Third) Tj'
            data = (
                b'q /Sect BMC BT /P <</MCID 1>> BDC /helv 12 Tf '
                b'1 0 0 1 30 430 Tm ' + first + b' /Span BMC ' + tail + b' EMC ET EMC Q\n'
            )
            if not with_tags:
                for marker in (b'/Sect BMC', b'/P <</MCID 1>> BDC', b'/Span BMC', b'EMC'):
                    data = data.replace(marker, b'')
            pdf.update_stream(stream, data)
        pdf.save(source)
    with fitz.open(source) as original:
        for cycle in range(2):
            model = read_document(path).document
            assert ('pdf_structure_digest' in od.get_integration(model).extra) == with_tags
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(model, transport, options=GATE).success
            path = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, path, options=GATE)
            assert report.success, report.issues
            with fitz.open(path) as output:
                for a, b in zip(original, output, strict=True):
                    tokens = b.read_contents().split()
                    if moves == b'spacing':
                        assert b.read_contents().count(b'1.25 Tw 0.25 Tc') == 2
                    expected = [b'BT', b'TJ', b'TJ', b'TJ', b'ET']
                    if with_tags:
                        expected = [b'BMC', b'BT', b'BDC', b'TJ', b'BMC', b'TJ', b'EMC', b'TJ', b'EMC',
                                    b'ET', b'EMC', b'BMC', b'EMC']
                    assert [t for t in tokens if t in (b'BT', b'BDC', b'TJ', b'BMC', b'EMC', b'ET')] == expected
                    assert a.get_text('words') == b.get_text('words')
                    assert a.get_texttrace() == b.get_texttrace()
                    assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples
