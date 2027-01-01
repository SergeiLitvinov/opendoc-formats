"""Reproduce strict fixed-layout checks on unmodified, hash-pinned QPDF and W3C files."""

import hashlib
import json
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import opendoc_model as od
import pymupdf

from opendoc_formats import ExportOptions, ImportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed_icc import profile
from tools.pdf_linearized_acceptance import EVIDENCE


def verify(ok, reason):
    if not ok:
        raise ValueError(reason)


def navigation(pdf):
    """Read the QPDF sample through MuPDF without relying on the Formats projection."""
    def ref(owner, key):
        kind, value = pdf.xref_get_key(owner, key)
        return int(value.split()[0]) if kind == 'xref' else 0

    root = ref(pdf.pdf_catalog(), 'Outlines')
    rows = {}

    def visit(parent, depth):
        owner = ref(parent, 'First')
        previous = 0
        while owner:
            verify(owner not in rows and depth <= 4 and ref(owner, 'Parent') == parent
                   and ref(owner, 'Prev') == previous, 'outline links')
            _, dest = pdf.xref_get_key(owner, 'Dest')
            page, args = dest[1:].split(' 0 R/')
            rows[owner] = (depth, pdf.xref_get_key(owner, 'Title'), pdf.xref_get_key(owner, 'Count'),
                           pages[int(page)], args)
            visit(owner, depth+1)
            previous, owner = owner, ref(owner, 'Next')
        verify(previous == ref(parent, 'Last'), 'last child')

    pages = {pdf.page_xref(i): i for i in range(len(pdf))}
    visit(root, 1)
    return rows


def table_evidence(path):
    """Compare logical ownership and marked content without using the adapter parser."""
    from pypdf import PdfReader
    from pypdf.generic import NullObject

    reader = PdfReader(path)
    page, = reader.pages
    tree = reader.root_object['/StructTreeRoot']
    key, array = tree['/ParentTree']['/Nums']
    verify(page['/StructParents'] == key, 'page owner')
    reverse = array.get_object()
    owners = {}
    seen = set()
    roles = Counter()

    def children(parent):
        kids = parent['/K']
        result = []
        for ref in kids if isinstance(kids, list) else [kids]:
            node = ref.get_object()
            if isinstance(node, int):
                verify(0 <= node < len(reverse) and node not in owners
                       and parent['/Pg'].indirect_reference == page.indirect_reference
                       and reverse[node] == parent.indirect_reference, 'MCID ownership')
                owners[node] = parent['/S']
                result.append(int(node))
                continue
            verify(node.indirect_reference not in seen and node.raw_get('/P') == parent.indirect_reference,
                   'invalid structure parent')
            seen.add(node.indirect_reference)
            roles[node['/S']] += 1
            result.append((node['/S'], node.get('/T'), node['/A'] if '/A' in node else None, children(node)))
        return result

    hierarchy = children(tree)
    verify([roles[k] for k in ('/Table', '/TR', '/TH', '/TD')] == [1, 6, 7, 24], 'table hierarchy')
    verify(len(owners) == 38 and set(owners) == {i for i, v in enumerate(reverse) if not isinstance(v, NullObject)},
           'sparse ParentTree')
    events = []
    marked = []
    for args, op in page.get_contents().operations:
        if op == b'BDC' and '/MCID' in args[1]:
            marked.append(args[1]['/MCID'])
        if op in (b'BDC', b'EMC', b'BT', b'ET', b're', b'W', b'W*', b'n', b'f', b'f*'):
            events.append((op, args))
        if op in (b'Tj', b'TJ'):
            for value in args if op == b'Tj' else args[0]:
                if isinstance(value, (float, int)):
                    if value:
                        events.append(('adjust', float(value)))
                else:
                    events.extend(('char', code) for code in value.original_bytes)
    verify(len(marked) == len(owners) and set(marked) == set(owners), 'marked content ownership')
    verify(sum(op == b'W' for op, _ in events) == 12, 'table clip count')
    return hierarchy, owners, tree['/RoleMap'], events


def check(source, case, directory, *, edit=False, edit_outline=False):
    digest = case['sha256']
    verify(hashlib.sha256(source.read_bytes()).hexdigest() == digest, source)
    options = ImportOptions(pdf_fixed_layout=True)
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    path = source
    table = table_evidence(source) if case['name'] == 'w3c-tables' else None
    if edit:
        path = directory/'edited.pdf'
        path.write_bytes(source.read_bytes())
        with pymupdf.open(path) as pdf:
            ref, = pdf[0].get_contents()
            commands = pdf.xref_stream(ref)
            verify(commands.count(b'72 720 Td') == 1, 'unexpected positioning')
            pdf.update_stream(ref, commands.replace(b'72 720 Td', b'82 720 Td'))
            pdf.saveIncr()
    with pymupdf.open(path) as original:
        verify(not original.is_repaired and len(original) == case['reference']['pages'], source)
        if case['name'] == 'c-linearized':
            expected = list(navigation(original).values())
            toc = original.get_toc()
            point, zoom = od.Point2D(66, -756), 3
            if edit_outline:
                point, zoom = od.Point2D(42, -710), 1.5
                toc[-1] = [1, 'Приложение Ω', 30]
                expected[-1] = (1, ('string', toc[-1][1]), ('null', 'null'), 29, 'XYZ 42 710 1.5]')
        if edit:
            verify(original.version_count == 2 and original[0].get_text('words')[0][0] == 82, 'unconfirmed edit')
        for cycle in range(2):
            imported = read_document(path, options=options)
            verify(imported.success, imported.issues)
            if edit_outline and not cycle:
                outline = od.get_outline(imported.document)
                entry = replace(outline.entries[-1], title=toc[-1][1],
                                target=od.OutlineTarget('page', target_id='pdf-page-30', point=point, zoom=zoom))
                od.set_outline(imported.document, replace(outline, entries=(*outline.entries[:-1], entry)))
            transport = directory/f'cycle-{cycle}.json'
            verify(write_document(imported.document, transport).success, 'JSON export')
            restored = read_document(transport)
            verify(restored.success, restored.issues)
            if case['name'] == 'c-linearized':
                outline = od.get_outline(restored.document)
                verify(outline and len(outline.entries) == 11, 'missing bookmarks')
                for entry, (_, title, page) in zip(outline.entries, toc, strict=True):
                    verify(entry.title == title and entry.target.target_id == f'pdf-page-{page}', 'outline target')
                with pymupdf.open(path) as current:
                    owners = list(navigation(current))
                    verify([e.provenance.object_id for e in outline.entries] == [f'xref-{i}' for i in owners],
                           'outline ownership')
                    if not cycle:
                        verify(set(owners) == set(range(71, 82)), 'original owners')
                target = outline.entries[-1].target
                verify(target.point == point and target.zoom == zoom
                       and all(e.target.point is None for e in outline.entries[:-1]), 'outline coordinates')
            path = transport.with_suffix('.pdf')
            report = write_document(restored.document, path, options=gate)
            if not report.success:
                errors = [issue.message for issue in report.issues if issue.feature == 'pdf-fixed-layout']
                verify(cycle == 0 and not path.exists() and errors
                       and case['name'] not in ('minimal-linearized', 'c-linearized', 'w3c-tables'), report.issues)
                return {'rejected': errors}
            if table is not None:
                verify(report.metrics['tables'] == 1 and table_evidence(path) == table, 'table structure changed')
            with pymupdf.open(path) as output:
                verify(not output.is_repaired and output.version_count == 1, 'output structure')
                if case['name'] == 'c-linearized':
                    verify(expected == list(navigation(output).values())
                           and original.get_page_labels() == output.get_page_labels()
                           and toc == output.get_toc() and original.pagemode == output.pagemode,
                           'navigation changed')
                for a, b in zip(original, output, strict=True):
                    verify(a.get_text('words') == b.get_text('words') and a.get_texttrace() == b.get_texttrace()
                           and a.get_drawings(extended=True) == b.get_drawings(extended=True)
                           and a.rotation == b.rotation and a.cropbox == b.cropbox and a.mediabox == b.mediabox
                           and not b.get_images(), 'page geometry or content')
                    for dpi in (72, 144, 300):
                        verify(a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples, (cycle, dpi))
    return {'cycles': 2, 'pixel_checks': 6*case['reference']['pages']}


def w3c_resources(path, work):
    """Inventory active page resources, then isolate their ICC programs on a controlled page."""
    from pypdf import PdfReader

    reader = PdfReader(path)
    profiles = {}
    fonts = {}
    roles = Counter()
    used = Counter()
    seen = set()

    def walk(value):
        node = value.get_object()
        if isinstance(node, list):
            for child in node:
                walk(child)
        elif isinstance(node, dict) and '/S' in node:
            verify(id(node) not in seen, 'repeated structure node')
            seen.add(id(node))
            roles[str(node['/S'])] += 1
            if '/K' in node:
                walk(node['/K'])

    walk(reader.trailer['/Root']['/StructTreeRoot']['/K'])
    with pymupdf.open(path) as native:
        for page in reader.pages:
            resources = page['/Resources']
            space = None
            for args, op in page.get_contents().operations:
                if op == b'cs':
                    kind, ref = resources['/ColorSpace'][args[0]]
                    verify(kind == '/ICCBased', 'unexpected color space')
                    stream = ref.get_object()
                    space = int(stream['/N'])
                    data = stream.get_data()
                    verify(data == native.xref_stream(ref.idnum), 'profile decoders disagree')
                    checked = profile(data, space)
                    verify(profiles.setdefault(space, checked) == checked, 'profile mismatch')
                elif op == b'scn':
                    verify(space == len(args), 'incorrect ICC component count')
                    used[space] += 1
                elif op == b'Tf':
                    font = resources['/Font'][args[0]]
                    ref = font.indirect_reference.idnum
                    fonts[ref] = (str(font['/Subtype']), bool(native.extract_font(ref)[3]), '/ToUnicode' in font)
    verify(set(profiles) == {1, 3} and set(used) == {1, 3}, 'missing ICC spaces')
    if path.stem == 'w3c-tables':
        verify([roles[k] for k in ('/Table', '/TR', '/TH', '/TD')] == [1, 6, 7, 24]
               and len(fonts) == 3 and all(v == ('/TrueType', True, True) for v in fonts.values())
               and used == {1: 12, 3: 12}, 'table fixture resources')
    else:
        verify(roles['/TOCI'] == 6 and roles['/Link'] == 1 and len(fonts) == 5
               and fonts[25] == ('/TrueType', False, False) and used == {1: 10, 3: 8}, 'bookmark fixture resources')
    print(json.dumps({'name': path.stem, 'scn': used, 'roles': roles, 'fonts': fonts}))
    source = work/'isolated.pdf'
    with pymupdf.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='helv')
        res = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
        for channels, ink in profiles.items():
            ref = pdf.get_new_xref()
            pdf.update_object(ref, f'<</N {channels}>>')
            pdf.update_stream(ref, ink.data)
            pdf.xref_set_key(res, f'ColorSpace/CS{channels}', f'[/ICCBased {ref} 0 R]')
        ref = pdf.get_new_xref()
        pdf.update_object(ref, '<<>>')
        pdf.update_stream(ref, b'BT /helv 12 Tf /CS3 cs 0.212 0.373 0.569 scn 30 430 Td (Control) Tj ET\n'
                          b'/CS1 cs 0.3 sc 25 424 335 1 re f\n')
        pdf.xref_set_key(page.xref, 'Contents', f'{ref} 0 R')
        pdf.save(source)
    case = {'name': 'isolated', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'reference': {'pages': 1}}
    result = check(source, case, work)
    verify(result.get('cycles') == 2, result)
    for cycle in range(2):
        with pymupdf.open(work/f'cycle-{cycle}.pdf') as output:
            restored = {output.xref_stream(n) for n in range(1, output.xref_length()) if output.xref_is_stream(n)}
            verify(all(ink.data in restored for ink in profiles.values()), 'ICC bytes changed')
    print(json.dumps({'isolated_profiles_from': path.stem, **result}))
    w3c_catalog(path, source, work)
    w3c_fonts(path, work, fonts)


def w3c_fonts(path, work, fonts):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    reader = PdfReader(path)
    writer = PdfWriter()
    expected = []
    texts = []
    for ref, (kind, embedded, mapped) in fonts.items():
        if kind != '/TrueType' or not embedded or not mapped:
            continue
        font = reader.get_object(ref)
        codes = [i for i, w in enumerate(font['/Widths'], font['/FirstChar']) if w]
        texts.append(bytes([codes[1], codes[0], *codes[2:]]).decode('cp1252'))
        page = writer.add_blank_page(width=400, height=500)
        page[NameObject('/Resources')] = DictionaryObject({
            NameObject('/Font'): DictionaryObject({NameObject('/Test'): font.indirect_reference.clone(writer)})})
        stream = DecodedStreamObject()
        stream.set_data(f'BT /Test 1 Tf 0.002 Tw 14.04 0 0 14.04 30 430 Tm '
                        f'[<{codes[1]:02x}> 15 <{bytes([codes[0], *codes[2:]]).hex()}>] TJ ET\n'
                        '25 424 335 1 re f\n'.encode())
        page.replace_contents(stream)
        expected.append(font['/FontDescriptor']['/FontFile2'].get_data())
    verify(len(expected) == 3, 'expected three simple TrueType subsets')
    count = sum(map(len, texts))
    verify(count == (78 if path.stem == 'bookmarks' else 79), 'unexpected WinAnsi subset size')
    source = work/'simple.pdf'
    writer.write(source)
    case = {'name': 'simple', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'reference': {'pages': 3}}
    result = check(source, case, work)
    verify(result.get('cycles') == 2, result)
    for pdf in (source, *(work/f'cycle-{cycle}.pdf' for cycle in range(2))):
        with pymupdf.open(pdf) as native:
            for item, text in zip(native, texts, strict=True):
                actual = ''.join(chr(glyph[0]) for span in item.get_texttrace() for glyph in span['chars'])
                verify(actual == text, 'WinAnsi text changed')
        for page, program in zip(PdfReader(pdf).pages, expected, strict=True):
            resource, = page['/Resources']['/Font'].values()
            restored = resource.get_object()
            verify(restored['/Subtype'] == '/TrueType' and restored['/FontDescriptor']['/FontFile2'].get_data() == program,
                   'simple TrueType program changed')
    print(json.dumps({'isolated_fonts_from': path.stem, 'codes': count, **result}))


def w3c_catalog(path, control, work):
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject

    keys = ('/AcroForm', '/Metadata', '/Lang', '/PageLayout', '/ViewerPreferences')

    def snapshot(reader):
        root = reader.root_object
        form = root['/AcroForm']
        resources = form['/DR']
        encoding = resources['/Encoding']['/PDFDocEncoding']
        fonts = resources['/Font']
        verify(fonts['/Helv']['/Encoding'].indirect_reference == encoding.indirect_reference, 'shared encoding')
        return (root['/Metadata'].get_data(), dict(reader.metadata), root['/Lang'], root['/PageLayout'],
                root.get('/ViewerPreferences', {}).get_object() if '/ViewerPreferences' in root else None,
                form['/Fields'], form['/DA'], encoding['/Differences'],
                fonts['/Helv']['/BaseFont'], fonts['/ZaDb']['/BaseFont'])

    reader = PdfReader(path)
    expected = snapshot(reader)
    verify(len(expected[7]) == 140 and not expected[5], 'unexpected empty form')
    writer = PdfWriter()
    writer.add_page(PdfReader(control).pages[0])
    writer.add_metadata(reader.metadata)
    for key in keys:
        if key in reader.root_object:
            writer.root_object[NameObject(key)] = reader.root_object.raw_get(key).clone(writer)
    source = work/'catalog.pdf'
    writer.write(source)
    verify(snapshot(PdfReader(source)) == expected, 'input catalog changed')
    case = {'name': 'catalog', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'reference': {'pages': 1}}
    result = check(source, case, work)
    verify(result.get('cycles') == 2, result)
    for cycle in range(2):
        verify(snapshot(PdfReader(work/f'cycle-{cycle}.pdf')) == expected, 'restored catalog changed')
    print(json.dumps({'isolated_catalog_from': path.stem, 'xmp_bytes': len(expected[0]), **result}))


def main(root):
    cases = {case['name']: case for case in json.loads(EVIDENCE.read_text(encoding='utf-8'))['cases']}
    for name in ('minimal-linearized', 'c-linearized', 'lin-delete-and-reuse', 'bookmarks', 'w3c-tables'):
        with TemporaryDirectory() as work:
            result = check(root/(name+'.pdf'), cases[name], Path(work))
            print(json.dumps({'name': name, **result}))
        if name in ('bookmarks', 'w3c-tables'):
            with TemporaryDirectory() as work:
                w3c_resources(root/(name+'.pdf'), Path(work))
        if name == 'minimal-linearized':
            with TemporaryDirectory() as work:
                result = check(root/(name+'.pdf'), cases[name], Path(work), edit=True)
                print(json.dumps({'name': name, 'edited_copy': True, **result}))
        if name == 'c-linearized':
            with TemporaryDirectory() as work:
                result = check(root/(name+'.pdf'), cases[name], Path(work), edit_outline=True)
                print(json.dumps({'name': name, 'edited_outline': True, **result}))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
