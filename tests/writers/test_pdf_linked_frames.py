"""Linked frames must preserve text, adjacent paints and the reference rendering."""

from pathlib import Path

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import ExportOptions, read_document, write_document
from opendoc_formats.fonts import instantiate_cff2
from opendoc_formats.pdf_font_coordinates import with_pdf_font_coordinates
from tests.writers.test_pdf_neutral import GROUP
from tests.writers.test_pdf_neutral_cff import _vertical_program


def _build(path, font, rows, *, appended=()):
    with fitz.open() as pdf:
        for i, lines in enumerate(rows):
            page = pdf.new_page(width=320, height=240+i*50)
            if any(not isinstance(t, tuple) or len(t) == 3 for t in lines):
                page.insert_font(fontname='U', fontbuffer=font)
            if any(isinstance(t, tuple) and t[-1] == 'Other' for t in lines):
                other = Path(__file__).parents[1]/'native/data/own-cff.otf'
                page.insert_font(fontname='Other', fontfile=str(other))
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            page.draw_rect((12, 25, 300, 26), color=None, fill=(0, 0, 0))
            if i in appended:
                page.insert_text((190, 70), 'Independent', fontsize=11)
            for n, text in enumerate(lines):
                text, size, baseline, *face = text if isinstance(text, tuple) else (text, 13, 70+26*n)
                page.insert_text((30+10*i, baseline), text, fontname=face[0] if face else 'U', fontsize=size)
            if i not in appended:
                page.insert_text((190, 70), 'Independent', fontsize=11)
        pdf.save(path)


def _model(tmp_path, rows):
    raw = _vertical_program()
    source = tmp_path/'source.pdf'
    _build(source, raw, rows)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT and r.data == raw]
    return model, key


@pytest.mark.parametrize(('rows', 'expected'), [
    ([['fff fff'], ['ff']], [['fff '], ['fff', 'ff']]),
    ([['fff fff'], ['ff', 'f'], ['fff']], [['fff '], ['fff', 'ff'], ['f', 'fff']]),
    ([['fff fff'], ['fff fff']], [['fff '], ['fff', 'fff ', 'fff']]),
    ([['fff fff'], ['f f']], [['fff '], ['fff', 'f ', 'f']]),
    ([['fff fff'], []], [['fff '], ['fff']]),
    ([['fff fff'], ['fff fff'], []], [['fff '], ['fff'], ['fff ', 'fff']]),
    ([['fff fff'], [('ff', 9, 70)]], [['fff '], ['fff', ('ff', 9, 92)]]),
    ([['fff fff'], [('f', 16, 70)]], [['fff '], ['fff', ('f', 16, 99)]]),
    ([['fff fff'], [('Word', 10, 70, 'cour')]], [['fff '], ['fff', ('Word', 10, 93, 'cour')]]),
    ([['fff fff'], [('Next', 11, 70, 'tiro')], []], [['fff '], ['fff'], [('Next', 11, 70, 'tiro')]]),
    ([['fff fff'], [('ABBA', 11, 70, 'Other')], []], [['fff '], ['fff'], [('ABBA', 11, 70, 'Other')]]),
    ([['ff'], ['f']], [['ff'], ['f']]),
])
def test_linked_frames_two_cycles(tmp_path, rows, expected):
    model, key = _model(tmp_path, rows)
    reference = tmp_path/'reference.pdf'
    blanks = [i for i, lines in enumerate(rows) if not lines]
    _build(reference, instantiate_cff2(_vertical_program(), {'wght': 900}), expected, appended=blanks)
    frames = {i+1: [(25+i*10, 45, 87+i*10, 80+26*(len(lines)-1))] for i, lines in enumerate(expected)}
    if rows[-1] == [('f', 16, 70)]:
        frames[2] = [(35, 45, 97, 115)]
    if rows[-1] == ['f f']:
        frames[2] = [((35, 45, 97, 80), (35, 80, 57, 145))]
    edited = with_pdf_font_coordinates(model, key, {'wght': 900}, frames=frames,
                                       linked_frames=[(i+1, 1, 30+10*i, 70) if i in blanks else (i+1, 1)
                                                      for i in range(len(rows))])
    _compare_cycles(tmp_path, edited, reference)


def _compare_cycles(tmp_path, edited, reference):
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    path = tmp_path/'result.pdf'
    assert write_document(edited, path, options=gate).success
    with fitz.open(reference) as pdf:
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            path = transport.with_suffix('.pdf')
            assert write_document(read_document(transport).document, path, options=gate).success
            with fitz.open(path) as output:
                for a, b in zip(pdf, output, strict=True):
                    assert b.get_texttrace() == a.get_texttrace()
                    assert b.get_text('rawdict') == a.get_text('rawdict')
                    assert b.get_drawings(extended=True) == a.get_drawings(extended=True)
                    assert not b.get_images()
                    for dpi in (72, 144, 300):
                        assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('links', [
    None, [], [(1, 1)], [(1, 1), (2, 1)], [(2, 1), (1, 1)], [(1, 1), (1, 1)],
    [(1, 1), (2, 2)], [(1, 1), (2, 3)], [(True, 1), (2, 1)], [(1, 1), (3, 1)],
])
def test_linked_frame_failure_is_atomic(tmp_path, links):
    model, key = _model(tmp_path, [['fff fff'], ['ff']])
    snapshot = od.document_to_json(model)
    frames = {1: [(25, 45, 87, 80)], 2: [(35, 45, 97, 80), (110, 45, 150, 150), (180, 45, 300, 80)]}
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900}, frames=frames, linked_frames=links)
    assert od.document_to_json(model) == snapshot


def test_linked_columns(tmp_path):
    source = tmp_path/'columns.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page(width=320, height=240)
        page.insert_font(fontname='U', fontbuffer=_vertical_program())
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        page.insert_text((30, 70), 'fff fff', fontname='U', fontsize=13)
        page.insert_text((170, 70), 'ff', fontname='U', fontsize=13)
        pdf.save(source)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    edited = with_pdf_font_coordinates(model, key, {'wght': 900},
                                       frames={1: [(25, 45, 87, 80), (165, 45, 230, 120)]},
                                       linked_frames=[(1, 1), (1, 2)])
    output = tmp_path/'edited.pdf'
    assert write_document(edited, output).success
    with fitz.open(output) as pdf:
        assert [(''.join(chr(c[0]) for c in t['chars']), t['chars'][0][2]) for t in pdf[0].get_texttrace()] == [
            ('fff ', (30, 70)), ('fff', (170, 70)), ('ff', (170, 96)),
        ]


@pytest.mark.parametrize(('anchor', 'box'), [
    ((40, 70), (35, 45, 97, 80)),  # An occupied destination cannot be declared empty.
    ((110, 70), (35, 45, 97, 80)),
    ((40, float('nan')), (35, 45, 97, 80)),
    ((40, True), (35, 45, 97, 80)),
    ((40, 47), (35, 45, 97, 80)),
    ((40, 30), (35, 10, 97, 45)),  # The first line crosses the black rule.
])
def test_bad_empty_frame_is_atomic(tmp_path, anchor, box):
    rows = [['fff fff'], ['ff'] if anchor == (40, 70) else []]
    model, key = _model(tmp_path, rows)
    snapshot = od.document_to_json(model)
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900},
                                  frames={1: [(25, 45, 87, 80)], 2: [box]},
                                  linked_frames=[(1, 1), (2, 1, *anchor)])
    assert od.document_to_json(model) == snapshot


def _inline(path, font, mode, reference=False):
    first, second, x = 'fff ', 'Word', 63.2
    if mode == 'split':
        second = 'A BC'
    if mode in ('word', 'gap'):
        first = 'fff'
        x = {'word': 53.4, 'gap': 80}[mode]
    if mode == 'backtrack':
        first, second, x = 'ff f', 'end', 61.2
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=320, height=240)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            page.draw_rect((12, 25, 300, 26), color=None, fill=(0, 0, 0))
            if not i:
                page.insert_font(fontname='U', fontbuffer=font)
                page.insert_text((30, 70), 'ff ' if reference and mode == 'backtrack' else first,
                                 fontname='U', fontsize=13)
                if mode == 'edges':
                    x = 64.5
                    pdf.update_stream(page.get_contents()[-1],
                                      b'BT /U 13 Tf 30 170 Td [-125 25 <0001000100010004> 15 -5] TJ ET')
                if mode == 'interrupted':
                    page.draw_rect((12, 110, 300, 111), color=None, fill=(0, 0, 0))
                if not reference or mode in ('fit', 'split'):
                    # Each of the three f glyphs grows by 100 units at 13 pt.
                    page.insert_text((x+3*1.3 if reference else x, 70), 'A ' if reference and mode == 'split' else second,
                                     fontname='cour', fontsize=10)
                    if mode == 'edges':
                        pdf.update_stream(page.get_contents()[-1], b'BT /cour 10 Tf 64.5 170 Td [-30 10 (Word) 5] TJ ET')
                page.insert_text((190, 70), 'Independent', fontsize=11)
            else:
                page.insert_text((190, 70), 'Independent', fontsize=11)
                if reference and mode in ('wrap', 'split', 'edges'):
                    page.insert_text((40, 70), 'BC' if mode == 'split' else second, fontname='cour', fontsize=10)
                    if mode == 'edges':
                        pdf.update_stream(page.get_contents()[-1], b'BT /cour 10 Tf 40 170 Td [-30 10 (Word) 5] TJ ET')
                if reference and mode == 'backtrack':
                    page.insert_font(fontname='U', fontbuffer=font)
                    page.insert_text((40, 70), 'f', fontname='U', fontsize=13)
                    page.insert_text((40+9.1, 70), 'end', fontname='cour', fontsize=10)
        pdf.save(path)


@pytest.mark.parametrize('mode', ['fit', 'wrap', 'split', 'backtrack', 'edges'])
def test_inline_fonts_two_cycles(tmp_path, mode):
    source, expected = tmp_path/'source.pdf', tmp_path/'expected.pdf'
    raw = _vertical_program()
    _inline(source, raw, mode)
    _inline(expected, instantiate_cff2(raw, {'wght': 900}), mode, reference=True)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    edge = {'fit': 120, 'backtrack': 81}.get(mode, 89)
    edited = with_pdf_font_coordinates(model, key, {'wght': 900},
                                       frames={1: [(25, 45, edge, 80)], 2: [(35, 45, 130, 120)]},
                                       linked_frames=[(1, 1), (2, 1, 40, 70)])
    _compare_cycles(tmp_path, edited, expected)


@pytest.mark.parametrize(('mode', 'edge', 'reason'), [
    ('word', 79, 'word boundary'),
    ('gap', 120, 'Ambiguous adjacent'),
    ('interrupted', 120, 'Ambiguous adjacent'),
])
def test_inline_ambiguous_or_no_break(tmp_path, mode, edge, reason):
    source = tmp_path/'source.pdf'
    _inline(source, _vertical_program(), mode)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    snapshot = od.document_to_json(model)
    with pytest.raises(ValueError, match=reason):
        with_pdf_font_coordinates(model, key, {'wght': 900},
                                  frames={1: [(25, 45, edge, 80)], 2: [(35, 45, 130, 120)]},
                                  linked_frames=[(1, 1), (2, 1, 40, 70)])
    assert od.document_to_json(model) == snapshot


def test_inline_displaced_into_continuation(tmp_path):
    raw = _vertical_program()
    source, expected = tmp_path/'source.pdf', tmp_path/'expected.pdf'
    for path, font in [(source, raw), (expected, instantiate_cff2(raw, {'wght': 900}))]:
        reference = path == expected
        with fitz.open() as pdf:
            for i in range(2):
                page = pdf.new_page(width=320, height=240)
                pdf.xref_set_key(page.xref, 'Group', GROUP)
                page.draw_rect((12, 25, 300, 26), color=None, fill=(0, 0, 0))
                page.insert_font(fontname='U', fontbuffer=font)
                if i == 0:
                    page.insert_text((30, 70), 'fff ' if reference else 'fff fff', fontname='U', fontsize=13)
                else:
                    if reference:
                        page.insert_text((40, 70), 'fff', fontname='U', fontsize=13)
                    y = 96 if reference else 70
                    page.insert_text((40, y), 'f ', fontname='U', fontsize=13)
                    page.insert_text((59.9 if reference else 58.6, y), 'end', fontname='cour', fontsize=10)
                page.insert_text((190, 70), 'Independent', fontsize=11)
            pdf.save(path)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    edited = with_pdf_font_coordinates(model, key, {'wght': 900},
                                       frames={1: [(25, 45, 87, 80)], 2: [(35, 45, 130, 120)]},
                                       linked_frames=[(1, 1), (2, 1)])
    _compare_cycles(tmp_path, edited, expected)


def _script_pdf(path, raw, shift, *, wrap=False, reference=False, size=8, suffix=False, obstacle=False):
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=320, height=240+50*i)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            page.draw_rect((12, 25, 300, 26), color=None, fill=(0, 0, 0))
            if i and obstacle:
                page.draw_rect((50, 81, 57, 84), color=None, fill=(0, 0, 0))
            moved = reference and wrap
            if i:
                page.insert_text((190, 70), 'Independent', fontsize=11)
            if not i or moved:
                page.insert_font(fontname='U', fontbuffer=raw)
                head = 'ff ' if moved else 'ff f'
                page.insert_text((40, 90) if i else (30, 70), 'f' if i else head, fontname='U', fontsize=13)
                if bool(i) == moved:
                    x = (49.1 if moved else 65.1) if reference else 61.2
                    y = 90 if i else 70
                    page.insert_text((x, y+shift), '2', fontname='cour', fontsize=size)
                    if suffix:
                        page.insert_text((x+4.8, y), 'X', fontname='cour', fontsize=10)
            if not i:
                page.insert_text((190, 70), 'Independent', fontsize=11)
        pdf.save(path)


@pytest.mark.parametrize('shift', [-5, 3])
@pytest.mark.parametrize('wrap', [False, True])
@pytest.mark.parametrize('suffix', [False, True])
def test_inline_script_two_cycles(tmp_path, shift, wrap, suffix):
    source, expected = tmp_path/'source.pdf', tmp_path/'expected.pdf'
    raw = _vertical_program()
    _script_pdf(source, raw, shift, suffix=suffix)
    _script_pdf(expected, instantiate_cff2(raw, {'wght': 900}), shift, wrap=wrap, reference=True, suffix=suffix)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    edge = (74 if suffix else 68) if wrap else 110
    edited = with_pdf_font_coordinates(model, key, {'wght': 900},
                                       frames={1: [(25, 45, edge, 80)], 2: [(35, 55, 130, 120)]},
                                       linked_frames=[(1, 1), (2, 1, 40, 90)])
    _compare_cycles(tmp_path, edited, expected)


@pytest.mark.parametrize(('shift', 'size', 'ceiling', 'obstacle', 'reason'), [
    (-5, 13, 55, False, 'Ambiguous shifted'),
    (-8, 8, 55, False, 'Ambiguous shifted'),
    (-6, 8, 79, False, 'exceeds text frame'),
    (-5, 8, 55, True, 'increases overlap'),
])
def test_inline_script_invalid_is_atomic(tmp_path, shift, size, ceiling, obstacle, reason):
    source = tmp_path/'source.pdf'
    _script_pdf(source, _vertical_program(), shift, size=size, obstacle=obstacle)
    model = read_document(source).document
    snapshot = od.document_to_json(model)
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError, match=reason):
        with_pdf_font_coordinates(model, key, {'wght': 900},
                                  frames={1: [(25, 45, 110 if size == 13 else 68, 80)], 2: [(35, ceiling, 130, 120)]},
                                  linked_frames=[(1, 1), (2, 1, 40, 90)])
    assert od.document_to_json(model) == snapshot


def _paired_pdf(path, font, *, reverse=False, wide_top=False, wrap=False, reference=False, offset=0,
                shifts=(-5, 4), variable=False):
    with fitz.open() as pdf:
        for i in range(2):
            page = pdf.new_page(width=320, height=240+50*i)
            pdf.xref_set_key(page.xref, 'Group', GROUP)
            page.draw_rect((12, 25, 300, 26), color=None, fill=(0, 0, 0))
            moved = reference and wrap
            if i:
                page.insert_text((190, 70), 'Independent', fontsize=11)
            if not i or moved:
                page.insert_font(fontname='U', fontbuffer=font)
                x, y = (40, 90) if i else (30, 70)
                text = 'f' if i else ('ff ' if moved else 'ff f')
                page.insert_text((x, y), text, fontname='U', fontsize=13)
                if bool(i) == moved:
                    start = (49.1 if moved else 65.1) if reference else 61.2
                    top = 'ff' if variable else ('23' if wide_top else '2')
                    bottom = '1' if wide_top else '12'
                    pair = [(start, shifts[0], top, 'U' if variable else 'cour'),
                            (start+offset, shifts[1], bottom, 'cour')]
                    for left, dy, label, face in reversed(pair) if reverse else pair:
                        page.insert_text((left, y+dy), label, fontname=face, fontsize=7)
                    width = max(len(top)*(4.9 if variable and reference else 4.2), offset+len(bottom)*4.2)
                    page.insert_text((start+width+1, y), 'X', fontname='cour', fontsize=10)
            if not i:
                page.insert_text((190, 70), 'Independent', fontsize=11)
        pdf.save(path)


@pytest.mark.parametrize('reverse', [True, False])
@pytest.mark.parametrize('wrap', [True, False])
@pytest.mark.parametrize(('wide_top', 'offset', 'variable'), [
    (True, 0, False), (False, 1, False), (True, 0, True),
])
def test_paired_scripts_two_cycles(tmp_path, reverse, wrap, wide_top, offset, variable):
    source, expected = tmp_path/'source.pdf', tmp_path/'expected.pdf'
    raw = _vertical_program()
    options = dict(reverse=reverse, wide_top=wide_top, wrap=wrap, offset=offset, variable=variable)
    _paired_pdf(source, raw, **options)
    _paired_pdf(expected, instantiate_cff2(raw, {'wght': 900}), reference=True, **options)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    edited = with_pdf_font_coordinates(model, key, {'wght': 900},
                                       frames={1: [(25, 45, 79 if wrap else 110, 82)], 2: [(35, 55, 130, 120)]},
                                       linked_frames=[(1, 1), (2, 1, 40, 90)])
    _compare_cycles(tmp_path, edited, expected)
