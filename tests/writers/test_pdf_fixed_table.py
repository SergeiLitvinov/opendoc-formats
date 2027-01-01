"""Fixed table projection must preserve clips, table owners and every glyph."""

import opendoc_model as od
import pymupdf
import pytest

from opendoc_formats import ExportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed import _source_pages
from tests.writers.test_pdf_fixed_icc import rgb
from tests.writers.test_pdf_fixed_simple import OPTIONS, build
from tests.writers.test_pdf_structure import GATE


def table_pdf(path, *, fault=''):
    base = path.with_name('simple.pdf')
    build(base)
    with pymupdf.open(base) as pdf:
        pdf.delete_page(1)
        page = pdf[0]
        pdf.xref_set_key(page.xref, 'Group', 'null')
        pdf.update_object(page.xref, pdf.xref_object(page.xref).replace('/Group null', ''))
        pdf.xref_set_key(page.xref, 'StructParents', '0')
        catalog = pdf.pdf_catalog()
        root, reverse, table, *refs = [pdf.get_new_xref() for _ in range(15)]
        rows, cells = refs[:3], refs[3:]
        pdf.xref_set_key(catalog, 'StructTreeRoot', f'{root} 0 R')
        pdf.xref_set_key(catalog, 'MarkInfo', '<</Marked true>>')
        pdf.update_object(root, f'<</Type /StructTreeRoot /ParentTree {reverse} 0 R /K {table} 0 R>>')

        def links(ids):
            return ' '.join(f'{n} 0 R' for n in ids)

        owners = cells[::-1] if fault == 'owners' else cells
        pdf.update_object(reverse, f'<</Nums [0 [{links(owners)}]]>>')
        kind = '/Type /Page' if fault == 'type' else ''
        pdf.update_object(table, f'<<{kind} /S /Table /P {root} 0 R /K [{links(rows)}]>>')
        ink = pdf.get_new_xref()
        pdf.update_object(ink, '<</N 3>>')
        pdf.update_stream(ink, rgb())
        resource = int(pdf.xref_get_key(page.xref, 'Resources')[1].split()[0])
        pdf.xref_set_key(resource, 'ColorSpace', f'<</Color [/ICCBased {ink} 0 R]>>')
        commands = ['/Color cs 0.1 0.2 0.3 scn']
        for i in range(4):
            commands.extend((f'20 {400-i*30} 300 1 re f*', f'{20+100*i} 310 1 90 re f*'))
        for i, row in enumerate(rows):
            pdf.update_object(row, f'<</S /TR /P {table} 0 R /K [{links(cells[3*i:3*i+3])}]>>')
            for j in range(3):
                index = 3*i+j
                role = 'TH' if not i else 'TD'
                pdf.update_object(cells[index], f'<</S /{role} /P {row} 0 R /Pg {page.xref} 0 R /K {index}>>')
                x, y = 30+j*100, 380-i*30
                clip = 'W*' if j else 'W'
                end = 'n'
                if index == 0:
                    end = {'nested': 'n q 0 0 40 40 re W n', 'missing': '', 'paint': 'f'}.get(fault, end)
                close = 'Q ' if index == 0 and fault == 'nested' else ''
                commands.append(f'/{role} <</MCID {index}>> BDC q {x-5} {y-5} 90 24 re {clip} {end} '
                                f'BT /F 1 Tf 12 0 0 12 {x} {y} Tm (fit) Tj ET {close}Q EMC')
        ref = pdf.get_new_xref()
        pdf.update_object(ref, '<<>>')
        pdf.update_stream(ref, '\n'.join(commands).encode())
        pdf.xref_set_key(page.xref, 'Contents', f'{ref} 0 R')
        pdf.save(path, garbage=4, deflate=True)


def read_table(path):
    model = read_document(path, options=OPTIONS).document
    table, = [b for b in model.sections[0].blocks if isinstance(b, od.Table)]
    assert len(table.rows) == 3 and all(len(r.cells) == 3 for r in table.rows)
    return model, table


def test_tagged_table_two_cycles(tmp_path):
    source = tmp_path/'source.pdf'
    table_pdf(source)
    with pymupdf.open(source) as expected:
        for cycle in range(2):
            model, table = read_table(source)
            assert table.rows[0].cells[0].blocks[0].content[0].text == 'fit'
            transport = tmp_path/f'cycle{cycle}.json'
            assert write_document(model, transport, options=GATE).success
            source = transport.with_suffix('.pdf')
            report = write_document(read_document(transport).document, source, options=GATE)
            assert report.success and report.metrics['tables'] == 1, report.issues
            with pymupdf.open(source) as actual:
                a, b = expected[0], actual[0]
                assert b.read_contents().count(b'W* n') == 6
                assert a.get_drawings(extended=True) == b.get_drawings(extended=True)
                assert a.get_texttrace() == b.get_texttrace() and not b.get_images()
                for dpi in (72, 144, 300):
                    assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('fault', ['owners', 'text', 'clip', 'ordering'])
def test_changed_table_refused(tmp_path, fault):
    source = tmp_path/'source.pdf'
    table_pdf(source, fault=fault)
    model, table = read_table(source)
    if fault == 'text':
        table.rows[0].cells[0].blocks[0].content[0].text = 'it'
    if fault == 'ordering':
        table.rows.reverse()
    if fault == 'clip':
        model.sections[0].properties['pdf_graphics']['clips'][0]['commands'][0][1] += 1
    target = tmp_path/'target.pdf'
    target.write_bytes(b'keep')
    report = write_document(model, target, options=GATE)
    assert not report.success and target.read_bytes() == b'keep'


@pytest.mark.parametrize('fault', ['nested', 'missing', 'paint', 'type'])
def test_unverified_scope_or_owner(tmp_path, fault):
    source = tmp_path/'source.pdf'
    table_pdf(source, fault=fault)
    with pytest.raises(ValueError):
        _source_pages(source.read_bytes(), od.DocumentLimits(), structure=[], geometry=[], edges=True)


def test_late_cancellation(tmp_path, monkeypatch):
    from opendoc_formats.writers import pdf_fixed_table

    source, target = tmp_path/'source.pdf', tmp_path/'target.pdf'
    table_pdf(source)
    model, _ = read_table(source)
    target.write_bytes(b'keep')
    verified = False
    verify = pdf_fixed_table.verify_pages

    def checked(*args):
        nonlocal verified
        verify(*args)
        verified = True

    monkeypatch.setattr(pdf_fixed_table, 'verify_pages', checked)
    report = write_document(model, target, options=ExportOptions(cancelled=lambda: verified))
    assert verified and not report.success and target.read_bytes() == b'keep'
