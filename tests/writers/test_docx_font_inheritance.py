"""C-DOCX-05. A Word slot is inherited only while the requested face is compatible."""

from pathlib import Path

import opendoc_model as od
import pytest

from opendoc_formats.fonts.resolver import FontFace, FontResolver
from opendoc_formats.fonts.resource_fonts import ResourceFontResolver
from opendoc_formats.writers.font_preflight import prepare_fonts


def prepare(tmp_path, runs, *, reverse=False, family='Arial'):
    defaults = od.TextStyle(font_family='Cambria')
    od.set_font_reference(defaults, od.FontReference('base'))
    control = od.TextStyle(font_family=family)
    control.properties['base_style_id'] = 'defaults'
    styles = {'defaults': defaults, 'Control': control}
    faces = {k: FontFace(v, tmp_path/k, glyphs=frozenset({102}))
             for k, v in [('base', 'Cambria'), ('other', 'Courier New')]}
    if reverse:
        faces = dict(reversed(list(faces.items())))
        styles = dict(reversed(list(styles.items())))
    fonts = {k: od.Resource(k, od.ResourceKind.FONT, 'font/ttf', b'fixture') for k in faces}
    paragraph = od.Paragraph([od.TextRun('f', style) for style in runs], style_id='Control')
    doc = od.DocumentModel(styles=styles, resources=fonts, sections=[od.Section(blocks=[paragraph])])
    before = od.document_to_json(doc)
    report = od.ConversionReport(tmp_path/'out.docx')
    system = FontResolver([FontFace('Arial', tmp_path/'arial', glyphs=frozenset({102})),
                           FontFace('Cambria', tmp_path/'bold', weight=700, glyphs=frozenset({102}))])
    registry = ResourceFontResolver(FontResolver(faces.values()), {}, system,
                                    {str(tmp_path/'base'): 'Cambria', str(tmp_path/'other'): 'Courier'}, {},
                                    strict=False, resource_faces=faces, report=report,
                                    resource_names={'base': {'cambria', 'cambria-regular'},
                                                    'other': {'courier', 'courier new'}},
                                    word_slots={face.path for face in faces.values()})
    prepared = prepare_fonts(doc, report, resolver=registry)
    assert before == od.document_to_json(doc)
    return prepared, report


@pytest.mark.parametrize('reverse', [False, True])
def test_word_defaults_do_not_override_paragraph_or_run(tmp_path, reverse):
    inline = od.TextStyle(font_family='Courier New')
    inline.properties['base_style_id'] = 'Control'
    prepared, report = prepare(tmp_path, [od.TextStyle(), od.TextStyle(font_family='Courier New'), inline],
                               reverse=reverse)
    assert od.get_font_reference(prepared.styles['Control']) is None
    runs = prepared.sections[0].blocks[0].content
    assert [r.style.font_family for r in runs] == ['Arial', 'Courier New', 'Courier New']
    assert not any(od.get_font_reference(r.style) for r in runs)
    assert not report.issues


def test_compatible_alias_and_explicit_reference_survive_bold_uses_own_face(tmp_path):
    direct = od.TextStyle(font_family='Courier New')
    od.set_font_reference(direct, od.FontReference('other', 0))
    prepared, report = prepare(tmp_path, [od.TextStyle(), od.TextStyle(font_family='Cambria-Regular'),
                                         od.TextStyle(bold=True), direct], family=None)
    runs = prepared.sections[0].blocks[0].content
    assert [od.get_font_reference(r.style) for r in runs] == [
        od.FontReference('base'), od.FontReference('base'), None, od.FontReference('other', 0)]
    assert Path(runs[2].style.properties['font_resolution']['path']).name == 'bold'
    assert runs[3].style.font_family == 'Courier New'
    assert not report.issues


@pytest.mark.parametrize(('face', 'feature'), [(0, 'font-substitution'), (1, 'font-unavailable')])
def test_explicit_mismatch_or_unsupported_face_has_located_diagnostic(tmp_path, face, feature):
    direct = od.TextStyle(font_family='Courier New')
    od.set_font_reference(direct, od.FontReference('base', face))
    prepared, report = prepare(tmp_path, [direct])
    style = prepared.sections[0].blocks[0].content[0].style
    assert not style.properties['font_resolution']['exact']
    assert od.get_font_reference(style) == od.FontReference('base', face)
    assert any(i.feature == feature and 'content[0]' in i.location for i in report.issues)
