"""Independent nested Pages and direct PDF outline fixtures for fixed-layout export."""

from dataclasses import replace

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import ImportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed import _source_pages
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from tests.writers.test_pdf_fixed_revisions import _cycles
from tests.writers.test_pdf_neutral import original
from tests.writers.test_pdf_structure import GATE
from tools.pdf_fixed_originals import navigation

OPTIONS = ImportOptions(pdf_fixed_layout=True)


def source(path, fault='', *, inherited=False):
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=300, height=400)
            page.insert_text((30, 45), f'Chapter {i}')
        a, b = pdf.page_xref(0), pdf.page_xref(1)
        catalog = pdf.pdf_catalog()
        root = int(pdf.xref_get_key(catalog, 'Pages')[1].split()[0])
        branch, kids, tree, first, second = [pdf.get_new_xref() for _ in range(5)]
        pdf.update_object(kids, f'[{a} 0 R {b} 0 R]')
        pdf.update_object(branch, f'<</Type/Pages/Count 2/Parent {root} 0 R/Kids {kids} 0 R>>')
        pdf.xref_set_key(root, 'Kids', f'[{branch} 0 R]')
        for ref in (a, b):
            pdf.xref_set_key(ref, 'Parent', f'{branch} 0 R')
        pdf.xref_set_key(catalog, 'PageLabels', '<</Nums[0<</P(Part )/S/r>>1<</S/D/St 17>>]>>')
        pdf.xref_set_key(catalog, 'PageMode', '/UseOutlines')
        pdf.xref_set_key(catalog, 'Outlines', f'{tree} 0 R')
        pdf.update_object(tree, f'<</Type/Outlines/Count 1/First {first} 0 R/Last {first} 0 R>>')
        pdf.update_object(first, f'<</Title(Entry)/Parent {tree} 0 R/Count -1/First {second} 0 R/Last {second} 0 R'
                                 f'/Dest[{a} 0 R/FitH null]>>')
        pdf.update_object(second, f'<</Title<FEFF0422043504410442>/Parent {first} 0 R/Dest[{b} 0 R/XYZ 15 75 2]>>')
        if inherited:
            left, right = pdf.get_new_xref(), pdf.get_new_xref()
            pdf.update_object(left, '<</Nums[0<</P(Part )/S/r>>]/Limits[0 0]>>')
            pdf.update_object(right, '<</Nums[1<</S/D/St 17>>]/Limits[1 1]>>')
            pdf.xref_set_key(catalog, 'PageLabels', f'<</Kids[{left} 0 R {right} 0 R]>>')
            pdf.xref_set_key(root, 'MediaBox', '[0 0 300 400]')
            pdf.xref_set_key(root, 'Rotate', '180')
            pdf.xref_set_key(branch, 'Rotate', '90')
            pdf.xref_set_key(branch, 'Resources', pdf.xref_get_key(a, 'Resources')[1])
            for ref in (a, b):
                pdf.update_object(ref, f'<</Type/Page/Parent {branch} 0 R/Contents {pdf.xref_get_key(ref, "Contents")[1]}'
                                  + ('/Rotate 0' if ref == a else '')+'>>')
            if fault == 'limits':
                pdf.xref_set_key(right, 'Limits', '[0 1]')
                fault = ''
            elif fault == 'shared':
                pdf.xref_set_key(catalog, 'PageLabels', f'<</Kids[{left} 0 R {left} 0 R]>>')
                fault = ''
        if fault:
            ref, key, value = {
                'duplicate': (branch, 'Kids', f'[{a} 0 R {a} 0 R]'),
                'cycle': (branch, 'Kids', f'[{root} 0 R]'),
                'count': (branch, 'Count', '3'),
                'parent': (a, 'Parent', f'{root} 0 R'),
                'target': (first, 'Dest', f'[{branch} 0 R/Fit]'),
                'action': (first, 'A', '<</S/Named/N/NextPage>>'),
                'loop': (second, 'Next', f'{first} 0 R'),
                'collapsed': (first, 'Count', '-2'),
                'bounds': (second, 'Dest', f'[{b} 0 R/FitR 10 20 5 30]'),
                'labels': (catalog, 'PageLabels', '<</Nums[0<</S/D>>0<</S/r>>]>>'),
            }[fault]
            pdf.xref_set_key(ref, key, value)
        pdf.save(path)


def named_source(path, fault='', *, legacy=False):
    source(path)
    with fitz.open(path) as pdf:
        first, second = pdf.get_outline_xrefs()
        left, right = pdf.get_new_xref(), pdf.get_new_xref()
        pdf.update_object(left, f'<</Names[(abc)<</D[{pdf.page_xref(1)} 0 R/XYZ 25 80 2]>>]/Limits[(abc)(abc)]>>')
        pdf.update_object(right, f'<</Names[(xyz)[{pdf.page_xref(0)} 0 R/Fit]]/Limits[(xyz)(xyz)]>>')
        pdf.xref_set_key(pdf.pdf_catalog(), 'Names', f'<</Dests<</Kids[{left} 0 R {right} 0 R]>>>>')
        pdf.xref_set_key(first, 'Dest', '(abc)')
        pdf.xref_set_key(second, 'Dest', '(abc)')
        pdf.xref_set_key(second, 'F', '3')
        pdf.xref_set_key(second, 'C', '[0.5 0.25 1]')
        if legacy:
            pdf.xref_set_key(pdf.pdf_catalog(), 'Names', 'null')
            pdf.xref_set_key(pdf.pdf_catalog(), 'Dests', f'<</abc[{pdf.page_xref(1)} 0 R/XYZ 25 80 2]'
                             f'/xyz<</D[{pdf.page_xref(0)} 0 R/Fit]>>>>')
            for owner in (first, second):
                pdf.xref_set_key(owner, 'Dest', '/abc')
        if fault == 'missing':
            pdf.xref_set_key(second, 'Dest', '(missing)')
        elif fault == 'order':
            pdf.xref_set_key(pdf.pdf_catalog(), 'Names', f'<</Dests<</Kids[{right} 0 R {left} 0 R]>>>>')
        elif fault == 'limits':
            pdf.xref_set_key(left, 'Limits', '[(abc)(xyz)]')
        elif fault == 'action':
            pdf.xref_set_key(left, 'Names', '[(abc)<</S/Named/N/NextPage>>]')
        elif fault == 'other':
            pdf.xref_set_key(pdf.pdf_catalog(), 'Names/EmbeddedFiles', '<</Names[]>>')
        pdf.saveIncr()


@pytest.mark.parametrize('fault', ['missing', 'order', 'limits', 'action', 'other'])
def test_invalid_named_destinations(tmp_path, fault):
    path = tmp_path/'bad.pdf'
    named_source(path, fault)
    with pytest.raises(RevisionError, match='PDF navigation'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), navigation_data=[])


@pytest.mark.parametrize('legacy', [True, False])
@pytest.mark.parametrize('edit', [True, False])
def test_shared_named_target(tmp_path, edit, legacy):
    path = tmp_path/'named.pdf'
    named_source(path, legacy=legacy)
    for i in range(2):
        model = read_document(path, options=OPTIONS).document
        outline = od.get_outline(model)
        first, second = outline.entries
        assert first.target == od.OutlineTarget('page', target_id='pdf-page-2', point=od.Point2D(25, -80), zoom=2)
        if edit and not i:
            second = replace(second, target=replace(second.target, target_id='pdf-page-1'))
            od.set_outline(model, replace(outline, entries=(first, second)))
        transport = tmp_path/f'cycle{i}.json'
        assert write_document(model, transport, options=GATE).success
        path = transport.with_suffix('.pdf')
        report = write_document(read_document(transport).document, path, options=GATE)
        assert report.success, report.issues
        with fitz.open(path) as pdf:
            a, b = pdf.get_outline_xrefs()
            expected = ('name', '/abc') if legacy else ('string', 'abc')
            assert pdf.xref_get_key(a, 'Dest') == expected
            assert pdf.xref_get_key(b, 'Dest')[0] == ('array' if edit else expected[0])
            style = pdf.get_toc(simple=False)[1][3]
            assert style['bold'] and style['italic'] and style['color'] == (0.5, 0.25, 1)
            assert pdf.get_toc()[1][2] == (1 if edit else 2)
            assert {key: v['page'] for key, v in pdf.resolve_names().items()} == {'abc': 1, 'xyz': 0}


def test_native_goto_two_cycles(tmp_path):
    path = tmp_path/'goto.pdf'
    with fitz.open() as pdf:
        pdf.new_page().insert_text((30, 70), 'Chapter')
        pdf.set_toc([[1, 'First', 1], [2, 'Second', 1]])
        pdf.save(path)
    _cycles(path, original, 30, 0, OPTIONS)
    with fitz.open(tmp_path/'cycle1.pdf') as result:
        assert result.get_toc() == [[1, 'First', 1], [2, 'Second', 1]]
        for owner in result.get_outline_xrefs():
            assert result.xref_get_key(owner, 'A/S') == ('name', '/GoTo')


@pytest.mark.parametrize('inherited', [False, True])
def test_nested_navigation_two_cycles(tmp_path, inherited):
    path = tmp_path/'base.pdf'
    source(path, inherited=inherited)
    _cycles(path, original, 30, 0, OPTIONS)
    with fitz.open(path) as before:
        for i in range(2):
            with fitz.open(tmp_path/f'cycle{i}.pdf') as after:
                assert before.get_toc() == after.get_toc() == [[1, 'Entry', 1], [2, 'Тест', 2]]
                assert before.get_page_labels() == after.get_page_labels()
                assert after[1].rotation == (90 if inherited else 0)
                assert list(navigation(before).values()) == list(navigation(after).values())


@pytest.mark.parametrize('fault', ['duplicate', 'cycle', 'count', 'parent', 'target', 'action',
                                   'loop', 'collapsed', 'bounds', 'labels', 'limits', 'shared'])
def test_reject_invalid_navigation(tmp_path, fault):
    path = tmp_path/'bad.pdf'
    source(path, fault, inherited=fault in ('limits', 'shared'))
    with pytest.raises(RevisionError, match='PDF navigation'):
        _source_pages(path.read_bytes(), od.DocumentLimits(), navigation_data=[])


@pytest.mark.parametrize('edit', ['title', 'point', 'delete', 'clear', 'move', 'add', 'retarget', 'zoom'])
def test_edit_navigation_two_cycles(tmp_path, edit):
    path = tmp_path/'source.pdf'
    source(path, inherited=True)
    model = read_document(path, options=OPTIONS).document
    first, second = od.get_outline(model).entries
    title = 'Новая глава (2) — Ω'
    entries = (first, second)
    if edit == 'title':
        entries = first, replace(second, title=title)
    elif edit == 'point':
        entries = first, replace(second, target=replace(second.target, point=od.Point2D(44, -22), zoom=1.5))
    elif edit == 'zoom':
        entries = replace(first, target=replace(first.target, zoom=1.25)), second
    elif edit == 'retarget':
        entries = replace(first, target=replace(first.target, target_id='pdf-page-2')), second
    elif edit == 'delete':
        entries = (first,)
    elif edit == 'move':
        entries = replace(first, order=1), replace(second, parent_id=None, order=0)
    elif edit == 'add':
        entries = (first, replace(second, order=1), od.OutlineEntry(
            'new', title, 0, first.id, od.OutlineTarget('page', target_id='pdf-page-1')))
    od.set_outline(model, None if edit == 'clear' else od.Outline(entries=entries))
    expected = {
        'clear': [], 'delete': [[1, 'Entry', 1]], 'move': [[1, 'Тест', 2], [1, 'Entry', 1]],
        'add': [[1, 'Entry', 1], [2, title, 1], [2, 'Тест', 2]],
    }.get(edit, [[1, 'Entry', 2 if edit == 'retarget' else 1], [2, title if edit == 'title' else 'Тест', 2]])
    for i in range(2):
        transport = tmp_path/f'cycle{i}.json'
        assert write_document(model, transport, options=GATE).success
        target = transport.with_suffix('.pdf')
        report = write_document(read_document(transport).document, target, options=GATE)
        assert report.success, report.issues
        with fitz.open(path) as before, fitz.open(target) as pdf:
            assert pdf.get_toc() == expected
            assert before.get_page_labels() == pdf.get_page_labels()
            for a, b in zip(before, pdf, strict=True):
                assert a.get_pixmap().samples == b.get_pixmap().samples and a.get_texttrace() == b.get_texttrace()
            if edit == 'add':
                assert list(navigation(pdf).values())[0][2] == ('int', '-2')
            if edit == 'retarget':
                assert list(navigation(pdf).values())[0][-1] == 'FitH null]'
        model = read_document(target, options=OPTIONS).document
        restored = od.get_outline(model)
        if edit == 'point':
            assert restored.entries[1].target == entries[1].target
        if edit == 'zoom':
            assert restored.entries[0].target == entries[0].target
        if edit == 'clear':
            assert not restored or not restored.entries


@pytest.mark.parametrize('edit', ['external', 'duplicate', 'extension'])
def test_never_replay_stale_navigation(tmp_path, edit):
    path, target = tmp_path/'source.pdf', tmp_path/'out.pdf'
    source(path)
    model = read_document(path, options=OPTIONS).document
    outline = od.get_outline(model)
    first, second = outline.entries
    if edit == 'external':
        second = replace(second, target=od.OutlineTarget('external', uri='https://example.invalid'))
    elif edit == 'duplicate':
        second = replace(second, provenance=first.provenance, extra=first.extra)
    else:
        second = replace(second, extra={'pdf_destination': {'kind': 1, 'page': 0}})
    od.set_outline(model, replace(outline, entries=(first, second)))
    target.write_bytes(b'previous')
    report = write_document(model, target)
    assert not report.success and report.issues[-1].feature == 'pdf-fixed-layout'
    assert target.read_bytes() == b'previous'
