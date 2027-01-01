"""Character spacing is independent of paragraph spacing, including explicit zero."""

import pytest
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

from opendoc_formats import ImportOptions, read_document, write_document
from opendoc_formats.ooxml.run_spacing import KEY


@pytest.mark.parametrize(('tag', 'key', 'values'), [
    ('kern', 'docx_kerning_half_points', [18, 0, 24]),
    ('w', 'docx_character_scale_percent', [97, 100, 103]),
])
def test_split_metrics_two_cycles(tmp_path, tag, key, values):
    source = tmp_path/'input.docx'
    doc = Document()
    style = doc.styles.add_style('Split', WD_STYLE_TYPE.PARAGRAPH)
    paragraph = doc.add_paragraph(style=style)
    owners = [style.element.get_or_add_rPr()]
    for text in ('AV', 'ATAR'):
        owners.append(paragraph.add_run(text)._r.get_or_add_rPr())
    for owner, value in zip(owners, values, strict=True):
        element = OxmlElement('w:'+tag)
        element.set(qn('w:val'), str(value))
        owner.append(element)
    doc.save(source)
    for i in range(2):
        model = read_document(source).document
        assert model.styles['Split'].properties[key] == values[0]
        assert [x.style.properties[key] for x in model.sections[0].blocks[0].content] == values[1:]
        transport = tmp_path/f'cycle{i}.json'
        assert write_document(model, transport).success
        source = transport.with_suffix('.docx')
        assert write_document(read_document(transport).document, source).success
        doc = Document(source)
        assert [r._r.xpath(f'./w:rPr/w:{tag}/@w:val') for r in doc.paragraphs[0].runs] == [
            [str(v)] for v in values[1:]]


def _add(owner, value):
    element = OxmlElement('w:spacing')
    element.set(qn('w:val'), str(value))
    owner.append(element)


def _source(path):
    doc = Document()
    _add(doc.styles.element.xpath('./w:docDefaults/w:rPrDefault/w:rPr')[0], 1)
    style = doc.styles.add_style('Control', WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = 'Arial'
    _add(style.element.get_or_add_rPr(), 3)
    char = doc.styles.add_style('Tight', WD_STYLE_TYPE.CHARACTER)
    _add(char.element.get_or_add_rPr(), -2)
    paragraph = doc.add_paragraph(style='Control')
    paragraph.paragraph_format.left_indent = Pt(12.35)
    paragraph.paragraph_format.space_after = Pt(9.25)
    paragraph.add_run('Inherited ', style='Tight')
    for value in (0, 4, -3):
        run = paragraph.add_run(f'Override {value} ', style='Tight')
        run.font.name = 'Courier New'
        _add(run._r.get_or_add_rPr(), value)
    doc.save(path)


def test_spacing_two_cycles(tmp_path):
    path = tmp_path/'source.docx'
    _source(path)
    for i in range(2):
        model = read_document(path).document
        assert model.styles['__doc_defaults__'].properties[KEY] == 1
        assert model.styles['Control'].properties[KEY] == 3
        assert model.styles['Tight'].properties[KEY] == -2
        transport = tmp_path/f'cycle{i}.json'
        assert write_document(model, transport).success
        model = read_document(transport, options=ImportOptions(max_input_bytes=33554432)).document
        assert [r.style.properties.get(KEY) for r in model.sections[0].blocks[0].content] == [None, 0, 4, -3]
        path = transport.with_suffix('.docx')
        assert write_document(model, path).success
        p = Document(path).paragraphs[0]
        assert p.paragraph_format.left_indent.twips == 247
        assert p.paragraph_format.space_after.twips == 185
        assert [run._r.xpath('./w:rPr/w:spacing/@w:val') for run in p.runs] == [[], ['0'], ['4'], ['-3']]


def test_spacing_edit_and_clear(tmp_path):
    source, target = tmp_path/'input.docx', tmp_path/'out.docx'
    _source(source)
    model = read_document(source).document
    model.styles['__doc_defaults__'].properties[KEY] = None
    model.styles['Control'].properties[KEY] = 0
    model.styles['Tight'].properties[KEY] = -5
    model.sections[0].blocks[0].content[1].style.properties[KEY] = None
    report = write_document(model, target)
    assert report.success, report.issues
    result = read_document(target).document
    assert KEY not in result.styles['__doc_defaults__'].properties
    assert result.styles['Control'].properties[KEY] == 0
    assert result.styles['Tight'].properties[KEY] == -5
    assert KEY not in result.sections[0].blocks[0].content[1].style.properties


@pytest.mark.parametrize('where', ['run', 'style'])
def test_duplicate_spacing_requires_decision(tmp_path, where):
    source, target = tmp_path/'input.docx', tmp_path/'out.docx'
    _source(source)
    doc = Document(source)
    owner = doc.paragraphs[0].runs[1]._r.rPr if where == 'run' else doc.styles['Tight'].element.rPr
    _add(owner, 2)
    doc.save(source)
    model = read_document(source).document
    report = write_document(model, target)
    assert not report.success and any(i.feature == 'docx.run-spacing' for i in report.issues)
    assert not target.exists()
    style = model.sections[0].blocks[0].content[1].style if where == 'run' else model.styles['Tight']
    style.properties[KEY] = -1
    assert write_document(model, target).success
    doc = Document(target)
    owner = doc.paragraphs[0].runs[1]._r.rPr if where == 'run' else doc.styles['Tight'].element.rPr
    assert owner.xpath('./w:spacing/@w:val') == ['-1']


@pytest.mark.parametrize('bad', [False, 1.5, '2', 2**31, -2**31-1])
def test_bad_spacing_is_atomic(tmp_path, bad):
    source, target = tmp_path/'input.docx', tmp_path/'prior.docx'
    _source(source)
    model = read_document(source).document
    model.sections[0].blocks[0].content[0].style.properties[KEY] = bad
    target.write_bytes(b'prior')
    report = write_document(model, target)
    assert not report.success and any(i.feature == 'docx.run-spacing' for i in report.issues)
    assert target.read_bytes() == b'prior'
