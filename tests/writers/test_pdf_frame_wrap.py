"""Preserve frame edges and adjacent columns when changing PDF font coordinates."""

import opendoc_model as od
import pymupdf as fitz
import pytest

from opendoc_formats import ExportOptions, read_document, write_document
from opendoc_formats.fonts import instantiate_cff2
from opendoc_formats.pdf_font_coordinates import with_pdf_font_coordinates
from tests.writers.test_pdf_neutral import GROUP
from tests.writers.test_pdf_neutral_cff import _vertical_program

DASHES = {'rect': '[3 2] 0', 'inset': '[3.5 2 1] 1.25', 'outset': '[5] 2',
          'crossing': '[0.75 1] 0.5', 'three': '[2 1 4 3] 5'}

STEPS = {
    'three': ((25, 45, 165, 80), (45, 80, 82, 110), (15, 110, 75, 145)),
    'inset': ((25, 45, 87, 80), (45, 80, 85, 130)),
    'outset': ((25, 45, 87, 80), (10, 80, 120, 130)),
    'crossing': ((25, 45, 87, 90), (45, 90, 110, 130)),
}


def _reference_left(y, controls):
    # Independent inversion of the Bernstein polynomial for the left edge.
    low, high = 0., 1.
    for _ in range(60):
        t = (low+high)/2
        a, b, c, d = controls
        if a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3 < y:
            low = t
        else:
            high = t
    return (low+high)/2


def _reference_shift(kind):
    if kind == 'waist':
        controls, dx = (35, 64, 94, 124), 4
    else:
        controls, dx = (50, 70, 105, 130), 2
    first = _reference_left(72.6+.5, controls)
    second = max(.5, _reference_left(85.6-.5, controls))
    return 3*dx*(second*(1-second)-first*(1-first))


def _source(path, kind, font, *, reference=False):
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='U', fontbuffer=font)
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        mixed = kind.startswith('mixed-')
        poly = kind.startswith('poly-') or mixed
        split = kind.startswith('segments-')
        cap = join = 0
        dash = None
        if poly or split or kind.startswith('round-') or kind.startswith('square-'):
            prefix, name = kind.split('-')
            cap = join = 2 if prefix == 'square' else 1
            dash = DASHES[name]
            kind = 'outline-'+name
        if kind.startswith('dash-'):
            dash = DASHES[kind[5:]]
            kind = 'outline-'+kind[5:]
        if kind.startswith('outline-'):
            kind = kind[8:]
            if kind == 'rect':
                page.draw_rect((25, 45, 87, 130), color=(0, 0, 0), dashes=dash, lineCap=cap, lineJoin=join)
            else:
                bands = STEPS[kind]
                points = [(bands[0][0], bands[0][1])]
                for _, t, r, b in bands:
                    points.extend([(r, t), (r, b)])
                for a, t, _, b in reversed(bands):
                    points.extend([(a, b), (a, t)])
                if poly:
                    middle = 4 if mixed else 5
                    for part in (points[3:middle+1][::-1], points[middle:], points[:4]):
                        page.draw_polyline(part, color=(.2, .4, .6), width=2, closePath=False,
                                           dashes=dash, lineCap=cap, lineJoin=join)
                elif split:
                    points.insert(1, (60, 45))
                    edges = list(zip(points, points[1:]))
                    for a, b in edges[::2]+[(v, u) for u, v in edges[1::2]]:
                        page.draw_line(a, b, color=(.2, .4, .6), width=2, dashes=dash, lineCap=cap, lineJoin=join)
                else:
                    page.draw_polyline(points[:-1], color=(.2, .4, .6), width=2, closePath=True,
                                       dashes=dash, lineCap=cap, lineJoin=join)
        if kind in ('slope', 'curve', 'waist', 'slant', 'bow', 'narrow'):
            shape = page.new_shape()
            top = 34 if kind == 'waist' else 45
            shape.draw_line((25, top), (95, top))
            if kind in ('curve', 'waist', 'bow'):
                shape.draw_bezier((95, top), (82, 60), (82, 95), (95, 130))
                shape.draw_line((95, 130), (25, 130))
                if kind == 'bow':
                    shape.draw_bezier((25, 130), (27, 105), (27, 70), (25, 50))
                if kind == 'waist':
                    shape.draw_line((25, 130), (25, 124))
                    shape.draw_bezier((25, 124), (29, 94), (29, 64), (25, 35))
            elif kind == 'narrow':
                shape.draw_line((95, 45), (73, 130))
                shape.draw_line((73, 130), (33, 130))
            elif kind == 'slant':
                # Left side shifts 10 pt over 80 pt vertically.
                shape.draw_line((95, 45), (73, 130))
                shape.draw_line((73, 130), (35, 130))
                shape.draw_line((35, 130), (35, 125))
            else:
                shape.draw_line((95, 45), (73, 130))
                shape.draw_line((73, 130), (25, 130))
            shape.finish(color=(.2, .4, .6), width=1, closePath=True, dashes='[4 2] 1')
            shape.commit()
        if kind in ('roof', 'floor', 'both', 'tangent', 'double-tangent'):
            shape = page.new_shape()
            # At the first line the roof constrains x to about 88 pt.
            top = 61 if kind in ('roof', 'both') else 40
            bottom = 93 if kind in ('floor', 'both') else 130
            right = 95 if kind in ('roof', 'both') else 88
            shape.draw_line((25, 40), (right, top))
            if kind in ('tangent', 'double-tangent'):
                shape.draw_bezier((right, top), (91, top), (84, 130 if kind == 'double-tangent' else 100),
                                  (right, bottom))
            else:
                shape.draw_line((right, top), (right, bottom))
            shape.draw_line((right, bottom), (25, 130))
            shape.finish(color=(.1, .2, .3), width=1, closePath=True)
            shape.commit()
        if kind in ('parts', 'reverse-arc', 'parts-tilt'):
            style = dict(color=(.2, .4, .6), width=1, dashes='[4 2] 1')
            if kind == 'parts-tilt':
                page.draw_line((95, 61), (25, 40), **style)
                page.draw_polyline([(95, 61), (95, 93), (25, 130), (25, 40)], closePath=False, **style)
            else:
                arc = [(95, 45), (82, 60), (82, 95), (95, 130)]
                if kind == 'reverse-arc':
                    page.draw_bezier(*arc[::-1], **style)
                    page.draw_polyline([(95, 45), (25, 45), (25, 130), (95, 130)], closePath=False, **style)
                else:
                    shape = page.new_shape()
                    shape.draw_line((25, 45), arc[0])
                    shape.draw_bezier(*arc)
                    shape.finish(closePath=False, **style)
                    shape.commit()
                    page.draw_polyline([(25, 45), (25, 130), (95, 130)], closePath=False, **style)
        if kind in ('notch', 'notch-reversed', 'curved-roof', 'curved-floor', 'curved-both'):
            top = 45 if kind == 'curved-floor' else 56
            bottom = 130 if kind == 'curved-roof' else 104
            shape = page.new_shape()
            if kind.startswith('notch'):
                vertices = [(25, 45), (95, top), (87, 67), (95, bottom), (25, 130)]
                shape.draw_polyline(vertices[::-1] if kind.endswith('reversed') else vertices)
            else:
                shape.draw_line((25, 45), (95, top))
                shape.draw_bezier((95, top), (82, top+8), (82, bottom-10), (95, bottom))
                shape.draw_line((95, bottom), (25, 130))
            shape.finish(color=(.1, .2, .3), width=1, closePath=True, dashes='[4 2] 1')
            shape.commit()
        if kind.startswith('fork-'):
            vertices = [(25, 30), (195, 30), (195, 130), (133, 130),
                        (133, 49), (87, 49), (87, 130), (25, 130)]
            if kind == 'fork-up':
                vertices = [(a, 160-b) for a, b in vertices]
            page.draw_polyline(vertices, color=(.2, .4, .6), width=1, closePath=True)
        if kind.startswith('point-'):
            shape = page.new_shape()
            points = [(25, 30), (195, 36), (195, 134), (133, 130), (90, 49)]
            shape.draw_polyline(points)
            if kind == 'point-curve':
                shape.draw_bezier((90, 49), (83, 62), (88, 104), (85, 130))
            else:
                shape.draw_line((90, 49), (85, 130))
            shape.draw_line((85, 130), (25, 134))
            shape.finish(color=(.2, .4, .6), width=1, closePath=True)
            shape.commit()
        if kind.startswith('branch-'):
            shape = page.new_shape()
            shape.draw_line((25, 30), (195, 30))
            shape.draw_line((195, 30), (195, 130))
            shape.draw_line((195, 130), (133, 130))
            shape.draw_line((133, 130), (133, 49))
            shape.draw_line((133, 49), (90, 49))
            if kind == 'branch-slope':
                shape.draw_line((90, 49), (84, 130))
            else:
                shape.draw_bezier((90, 49), (84, 70), (84, 102), (90, 130))
            shape.draw_line((84 if kind == 'branch-slope' else 90, 130), (25, 130))
            shape.finish(color=(.2, .4, .6), width=1, closePath=True)
            shape.commit()
        if kind.startswith('part-limit-'):
            vertices = [(25, 40), (136, 64), (94, 67.5), (136, 71), (136, 130), (25, 130)]
            cut = 2 if kind == 'part-limit-end' else 3
            parts = (vertices[:cut+1], [vertices[0], *vertices[cut:][::-1]])
            limits = (b'3.25', b'13') if kind == 'part-limit-short' else (b'13', b'3.25')
            for points, limit in zip(parts, limits):
                page.draw_polyline(points, color=(.2, .4, .6), width=1, closePath=False)
                ref = page.get_contents()[-1]
                pdf.update_stream(ref, limit+b' M\n'+pdf.xref_stream(ref))
        if kind.startswith('limit-'):
            # The tip ratio is sqrt(145). At limit 13 the tip reaches x=88,
            # while at 3.25 the beveled join leaves room for the entire line.
            page.draw_polyline([(25, 40), (136, 64), (94, 67.5), (136, 71), (136, 130), (25, 130)],
                               color=(.2, .4, .6), width=1, closePath=True)
            ref, = page.get_contents()
            limit = b'13' if kind == 'limit-long' else b'3.25'
            pdf.update_stream(ref, limit+b' M\n'+pdf.xref_stream(ref))
        if kind.startswith('auto-'):
            kind = kind[5:]
            for rect in (STEPS[kind] if kind == 'outset' else reversed(STEPS[kind])):
                page.draw_rect(rect, color=None, fill=(.9, .9, .9))
        if kind == 'background':
            page.draw_rect((25, 45, 87, 130), color=None, fill=(.9, .9, .9))
        if kind in ('divider', 'border'):
            page.draw_rect((87, 45, 88, 130), color=None, fill=(0, 0, 0))
        if kind == 'border':
            for rect in ((24, 45, 25, 130), (25, 45, 87, 46), (25, 130, 87, 131)):
                page.draw_rect(rect, color=None, fill=(0, 0, 0))
        rows = [(30, 70, 150, 70)]
        if kind.startswith('fork-'):
            rows = [(138 if kind == 'fork-right' else 30, 70, 235, 70)]
        if kind.startswith('branch-'):
            rows = [(138 if kind == 'branch-right' else 30, 70, 235, 70)]
        if kind.startswith('point-'):
            rows = [(30, 70, 235, 70)]
        if kind == 'columns':
            rows = [(30, 70, 98, 70), (30, 165, 98, 165)]
        elif kind == 'staggered':
            rows = [(30, 70, 98, 84), (30, 165, 98, 154)]
        elif kind == 'indented':
            rows = [(30, 70, 98, 70), (34, 165, 103, 165)]
        elif kind == 'gap':
            rows = [(30, 70, 98, 79), (30, 130, None, None), (30, 190, 103, 202)]
        for x, y, rx, ry in rows:
            wrapped = reference and kind not in ('limit-short', 'part-limit-short', 'part-limit-end')
            lines = ['fff ', 'fff'] if wrapped else ['fff fff']
            if kind == 'three':
                lines = ['f'*12+' ', 'ff ', 'f'] if reference else ['f'*12+' ff f']
            for n, text in enumerate(lines):
                start = {'inset': 50, 'outset': 15, 'crossing': 50, 'slant': 33.25}.get(kind, x) if n else x
                if n and kind in ('waist', 'bow'):
                    start = x+_reference_shift(kind)
                if n and kind == 'narrow':
                    start = x+26*8/85
                if kind == 'three':
                    start = (30, 50, 20)[n]
                page.insert_text((start, y+26*n), text, fontname='U', fontsize=13)
            if kind == 'three':
                rx = 220
            if rx is not None:
                page.insert_text((rx, ry), 'Right column', fontsize=11)
        pdf.save(path, garbage=4, deflate=True)


@pytest.mark.parametrize('kind', ['columns', 'staggered', 'indented', 'gap', 'divider',
                                  'background', 'border', 'explicit', *STEPS, *('auto-'+key for key in STEPS),
                                  'outline-rect', *('outline-'+key for key in STEPS),
                                  *('dash-'+key for key in DASHES), 'round-rect', 'square-three',
                                  *('segments-'+key for key in STEPS), *('poly-'+key for key in STEPS),
                                  'mixed-inset', 'mixed-three', 'slope', 'curve', 'waist', 'slant', 'bow', 'narrow',
                                  'roof', 'floor', 'both', 'tangent', 'double-tangent',
                                  'parts', 'reverse-arc', 'parts-tilt', 'notch', 'notch-reversed',
                                  'curved-roof', 'curved-floor', 'curved-both', 'limit-long', 'limit-short',
                                  'fork-left', 'fork-right', 'fork-up', 'part-limit-long',
                                  'part-limit-short', 'part-limit-end',
                                  'branch-slope', 'branch-curve', 'branch-right',
                                  'point-slope', 'point-curve'])
def test_frames_two_cycles(tmp_path, kind):
    raw = _vertical_program()
    source, expected = tmp_path/'own.pdf', tmp_path/'expected.pdf'
    _source(source, kind, raw)
    _source(expected, kind, instantiate_cff2(raw, {'wght': 900}), reference=True)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    frames = {1: [(25, 45, 87, 130), (140, 45, 290, 130)]} if kind == 'explicit' else None
    if kind in STEPS:
        frames = {1: [STEPS[kind]]}
    edited = with_pdf_font_coordinates(model, key, {'wght': 900}, frames=frames)
    gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
    path = tmp_path/'result.pdf'
    report = write_document(edited, path, options=gate)
    assert report.success
    if kind.startswith(('poly-', 'mixed-')):
        assert report.metrics['pdf_vectors'] == {'native': 3, 'commands': 4*len(STEPS[kind.split('-')[1]])}
    if kind.startswith('segments-'):
        edges = 4*len(STEPS[kind[9:]])+1
        assert report.metrics['pdf_vectors'] == {'native': edges, 'commands': edges}
    if kind.startswith('outline-'):
        expected_count = 1 if kind == 'outline-rect' else 4*len(STEPS[kind[8:]])
        assert report.metrics['pdf_vectors'] == {'native': 1, 'commands': expected_count}
    with fitz.open(expected) as pdf:
        a = pdf[0]
        for i in range(2):
            transport = tmp_path/f'cycle{i}.json'
            assert write_document(read_document(path).document, transport, options=gate).success
            path = transport.with_suffix('.pdf')
            assert write_document(read_document(transport).document, path, options=gate).success
            with fitz.open(path) as output:
                b = output[0]
                if kind.startswith('limit-'):
                    limit = b'13' if kind == 'limit-long' else b'3.25'
                    assert limit+b' M' in b.read_contents()
                if kind.startswith('part-limit-'):
                    limits = [b'3.25', b'13'] if kind == 'part-limit-short' else [b'13', b'3.25']
                    assert [output.xref_stream(ref).split(b' M')[0].split()[-1]
                            for ref in b.get_contents()[:2]] == limits
                assert b.get_texttrace() == a.get_texttrace()
                assert b.get_text('rawdict') == a.get_text('rawdict')
                assert b.get_drawings(extended=True) == a.get_drawings(extended=True)
                assert not b.get_images()
                for dpi in (72, 144, 300):
                    assert a.get_pixmap(dpi=dpi).samples == b.get_pixmap(dpi=dpi).samples


@pytest.mark.parametrize('frames', [
    {1: [((25, 45, 87, 80), (45, 81, 87, 130))]},
    {1: [((25, 45, 87, 80), (87, 80, 120, 130))]},
    {1: [((25, 45, 87, 80), (45, 80, 70, 130))]},
    {1: [((25, 45, 87, 90), (70, 90, 120, 130))]},
    {1: [((25, 45, 87, 80), (45, 80, 87, 130)), (60, 85, 140, 135)]},
    {1: [tuple((25, i, 87, i+1) for i in range(257))]},
    {1: [(25, 45, 87, 85)]}, {0: [(0, 0, 87, 130)]}, {1: [(25, 45, 55, 130)]},
    {1: [(25, 45, 87, 130), (70, 45, 220, 130)]}, {1: [(25, 45, float('nan'), 130)]},
])
def test_bad_or_full_frame_is_atomic(tmp_path, frames):
    source = tmp_path/'own.pdf'
    _source(source, 'explicit', _vertical_program())
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    before = od.document_to_json(model)
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900}, frames=frames)
    assert od.document_to_json(model) == before


@pytest.mark.parametrize('change', ['separator', 'box', 'origin', 'counts'])
def test_reject_modified_paragraph(tmp_path, change):
    source = tmp_path/'own.pdf'
    _source(source, 'divider', _vertical_program())
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    block = model.sections[0].blocks[0]
    assert block.content[1] == od.TextRun(text='\n')
    if change == 'separator':
        block.content[1] = od.TextRun(text=' ')
    elif change == 'box':
        block.properties['pdf_line_boxes'][0][2] += 1
    elif change == 'origin':
        block.properties['pdf_line_origins'][0][1] += 1
    else:
        block.properties['pdf_line_run_counts'] = [2, 1]
    with pytest.raises(ValueError, match='Unverified neutral'):
        with_pdf_font_coordinates(model, key, {'wght': 900})


@pytest.mark.parametrize('right_rows', [
    [(98, 80)],  # a single label cannot establish a second column
    [(98, 70), (130, 95)],  # two unrelated starts
    [(98, 70), (98, 95), (30, 82)],  # spanning title
    [(98, 70), (98, 290)],  # separate vertical regions
])
def test_no_false_gutter(right_rows):
    from opendoc_formats.writers.pdf_fixed_frames import _columns

    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        for y in (70, 290 if right_rows[-1][1] == 290 else 95):
            page.insert_text((30, y), 'Left', fontsize=13)
        for x, y in right_rows:
            page.insert_text((x, y), 'Spanning title across columns' if x == 30 else 'Right')
        assert _columns(page.get_texttrace()) == {}


@pytest.mark.parametrize('kind', ['fork', 'gap', 'color', 'interrupt', 'foreground', 'obstacle', 'explicit'])
def test_unsafe_background_is_atomic(tmp_path, kind):
    source = tmp_path/'own.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='U', fontbuffer=_vertical_program())
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        upper, lower = STEPS['inset']
        gray = (.9, .9, .9)
        page.draw_rect(upper, color=None, fill=gray)
        if kind == 'fork':
            page.draw_rect((25, 80, 44, 130), color=None, fill=gray)
        if kind == 'gap':
            lower = (45, 81, 85, 130)
        if kind == 'interrupt':
            page.draw_rect((300, 30, 310, 40), color=None, fill=gray)
        if kind == 'foreground':
            page.insert_text((30, 70), 'fff fff', fontname='U', fontsize=13)
        page.draw_rect(lower, color=None, fill=(.8, .8, .8) if kind == 'color' else gray)
        if kind == 'obstacle':
            page.draw_rect((52, 86, 66, 98), color=None, fill=(0, 0, 0))
        if kind != 'foreground':
            page.insert_text((30, 70), 'fff fff', fontname='U', fontsize=13)
        pdf.save(source, garbage=4, deflate=True)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    before = od.document_to_json(model)
    frames = {1: [(25, 45, 87, 83)]} if kind == 'explicit' else None
    reason = 'overlap' if kind == 'obstacle' else 'continuation'
    with pytest.raises(ValueError, match=reason):
        with_pdf_font_coordinates(model, key, {'wght': 900}, frames=frames)
    assert od.document_to_json(model) == before


@pytest.mark.parametrize('points', [
    [(0, 0), (12, 0), (12, 10), (6, 10), (6, 15), (3, 15), (3, 10), (0, 10)],  # valid control
    [(0, 0), (10, 0), (10, 10), (8, 10), (8, 3), (2, 3), (2, 10), (0, 10)],  # fork
    [(0, 0), (10, 0), (10, 10), (5, 10), (5, -2), (0, -2)],  # crossing
    [(0, 0), (10, 0), (8, 10), (0, 10)],  # diagonal
    [(0, 0), (1, 0), (1, 10), (0, 10)],  # no interior
])
def test_outline_topology(points):
    from opendoc_formats.writers.pdf_fixed_frames import outline_bands

    items = [('l', start, end) for start, end in zip(points, points[1:]+points[:1])]
    if points[1][0] == 12:
        bands = outline_bands(items, 1)
        assert bands[0] == (.5, .5, 11.5, 9.5)
        assert bands[-1] == (3.5, 10.5, 5.5, 14.5)
    else:
        with pytest.raises(ValueError):
            outline_bands(items, 1)
    with pytest.raises(ValueError):
        outline_bands(items[:-1], 1)


@pytest.mark.parametrize('change', ['open', 'unknown-state', 'tamper', 'width'])
def test_unverified_stroke_rejected(tmp_path, change):
    source = tmp_path/'outline.pdf'
    _source(source, 'outline-inset', _vertical_program())
    if change in ('open', 'unknown-state'):
        with fitz.open(source) as pdf:
            ref = pdf[0].get_contents()[0]
            data = pdf.xref_stream(ref)
            assert b'h\n' in data
            pdf.update_stream(ref, data.replace(b'h\n', {'open': b'',
                                                          'unknown-state': b'h /Missing gs\n'}[change]))
            source = tmp_path/'modified.pdf'
            pdf.save(source)
    model = read_document(source).document
    if change in ('tamper', 'width'):
        resource, = [r for r in model.resources.values() if r.media_type == 'application/pdf+vector']
        if change == 'tamper':
            resource.properties['items'][0][2][0] -= 2
        else:
            resource.properties['width'] = 1
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900})


@pytest.mark.parametrize('bad', [
    b'[0 0] 0', b'[-1 2] 0', b'[2 1] -1', b'[] 2', b'[2 (1)] 0', b'[2] (1)',
    b'[.001] 0', b'[2 1] 15000', b'['+b'1 '*257+b'] 0',
])
def test_bad_dash_program(bad):
    from opendoc_formats.native.pdf_syntax import SyntaxBudget
    from opendoc_formats.writers.pdf_fixed_paints import paints

    with pytest.raises(ValueError):
        paints(bad+b' d 25 45 87 130 re S', {}, SyntaxBudget(1024, 8))


def test_dash_state_stack():
    from opendoc_formats.native.pdf_syntax import SyntaxBudget
    from opendoc_formats.writers.pdf_fixed_paints import paints

    rect = b' 25 45 87 130 re S '
    data = b'[3 2] 1 d q [5] 2 d'+rect+b'q [] 0 d'+rect+b'Q'+rect+b'Q'+rect
    strokes = paints(data, {}, SyntaxBudget(1024, 8))
    assert [op[5] for op in strokes] == [((5,), 2), ((), 0), ((5,), 2), ((3, 2), 1)]


@pytest.mark.parametrize('pattern', ['[3 2] 1', '[2 3] 0', '[] 0', '[3 2] 0 d', '[3 2] 0.00001'])
def test_reject_modified_dash(tmp_path, pattern):
    source = tmp_path/'source.pdf'
    _source(source, 'dash-rect', _vertical_program())
    model = read_document(source).document
    vector, = [r for r in model.resources.values() if r.media_type == 'application/pdf+vector']
    vector.properties['dashes'] = pattern
    model = od.document_from_json(od.document_to_json(model))
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900})
    output = tmp_path/'modified.pdf'
    assert not write_document(model, output).success
    assert not output.exists()


@pytest.mark.parametrize('kind', ['fork', 'gap', 'duplicate', 'touch', 'color', 'interrupt'])
def test_unrelated_segments_do_not_make_a_frame(kind):
    from opendoc_formats.writers.pdf_fixed_frames import _outlines

    with fitz.open() as pdf:
        page = pdf.new_page()
        page.draw_line((25, 45), (87, 45))
        page.draw_line((87, 45), (87, 130))
        if kind == 'interrupt':
            page.insert_text((200, 200), 'control')
        page.draw_line((87, 130), (25, 130))
        page.draw_line((25, 130), (25, 46 if kind == 'gap' else 45),
                       color=(1, 0, 0) if kind == 'color' else (0, 0, 0))
        if kind == 'fork':
            page.draw_line((25, 45), (10, 30))
        if kind == 'duplicate':
            page.draw_line((25, 45), (87, 45))
        if kind == 'touch':
            page.draw_line((87, 75), (120, 75))
        assert not _outlines(page.get_drawings())


def test_cap_join_state_scope():
    from opendoc_formats.native.pdf_syntax import SyntaxBudget
    from opendoc_formats.writers.pdf_fixed_paints import paints

    segment = b' 25 45 m 87 45 l S '
    data = b'1 J 2 j q 2 J 0 j'+segment+b'Q'+segment
    assert [op[6:8] for op in paints(data, {}, SyntaxBudget(128, 8))] == [(2, 0), (1, 2)]
    for op in (b'-1 J', b'3 j', b'.5 J', b'1 2 j'):
        with pytest.raises(ValueError):
            paints(op+segment, {}, SyntaxBudget(128, 8))


@pytest.mark.parametrize('key', ['line_cap', 'line_join'])
def test_modified_stroke_style_rejected(tmp_path, key):
    source = tmp_path/'source.pdf'
    _source(source, 'segments-inset', _vertical_program())
    model = read_document(source).document
    vector = next(r for r in model.resources.values() if r.media_type == 'application/pdf+vector')
    vector.properties[key] = 2
    output = tmp_path/'modified.pdf'
    assert not write_document(model, output).success
    assert not output.exists()


@pytest.mark.parametrize('change', ['gap', 'branch', 'color', 'interrupted', 'vertex'])
def test_unverified_polyline_rejected(tmp_path, change):
    source = tmp_path/'parts.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='U', fontbuffer=_vertical_program())
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        page.draw_polyline([(25, 45), (87, 45), (87, 130)], closePath=False)
        if change == 'interrupted':
            page.insert_text((200, 200), 'control')
        page.draw_polyline([(25, 46 if change == 'gap' else 45), (25, 130), (87, 130)],
                           color=(1, 0, 0) if change == 'color' else (0, 0, 0), closePath=False)
        if change == 'branch':
            page.draw_line((87, 45), (130, 45))
        page.insert_text((30, 70), 'fff fff', fontname='U', fontsize=13)
        pdf.save(source, garbage=4, deflate=True)
    model = read_document(source).document
    if change == 'vertex':
        vector = next(r for r in model.resources.values() if r.media_type == 'application/pdf+vector')
        # Alter only the endpoint which is redundant in a continuous chain.
        vector.properties['items'][0][2][0] -= 1
    before = od.document_to_json(model)
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900})
    assert od.document_to_json(model) == before
    output = tmp_path/'rejected.pdf'
    assert not write_document(model, output).success
    assert not output.exists()


@pytest.mark.parametrize('point', [1, 2, 3, 4])
def test_altered_bezier_is_rejected(tmp_path, point):
    source = tmp_path/'curve.pdf'
    _source(source, 'curve', _vertical_program())
    model = read_document(source).document
    vector, = [r for r in model.resources.values() if r.media_type == 'application/pdf+vector']
    curve, = [part for part in vector.properties['items'] if part[0] == 'c']
    curve[point][0] -= 1
    model = od.document_from_json(od.document_to_json(model))
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900})
    output = tmp_path/'modified.pdf'
    assert not write_document(model, output).success
    assert not output.exists()


@pytest.mark.parametrize('controls', [
    ((0, 30), (0, 60)),  # crosses the left side in the interior
    ((35, 75), (35, 25)),  # unsupported reversal of the control polygon
    ((35, -1), (35, 60)),  # control point outside the vertical range
    ((400, 30), (400, 60)),  # subdivision budget
])
def test_unverified_curve_rejected(controls):
    from opendoc_formats.writers.pdf_fixed_frames import frame_outline

    items = [('l', (15, 0), (50, 0)), ('c', (50, 0), *controls, (50, 90)),
             ('l', (50, 90), (15, 90)), ('l', (15, 90), (15, 0))]
    with pytest.raises(ValueError):
        frame_outline(items, 1)


def test_interior_curve_extremum():
    from opendoc_formats.writers.pdf_fixed_frames import Contour, frame_outline

    items = [('l', (15, 0), (50, 0)), ('c', (50, 0), (30, 30), (30, 60), (50, 90)),
             ('l', (50, 90), (15, 90)), ('l', (15, 90), (15, 0))]
    contour = frame_outline(items, 1)
    assert isinstance(contour, Contour)
    assert contour.interval(40, 50) == pytest.approx((15.5, 34.5), abs=1e-8)
    reverse = [(part[0], *reversed(part[1:])) for part in reversed(items)]
    opposite = frame_outline(reverse, 1)
    assert isinstance(opposite, Contour)
    assert opposite.interval(40, 50) == contour.interval(40, 50)


def test_tilted_cap_limits_full_height():
    from math import hypot

    from opendoc_formats.writers.pdf_fixed_frames import Polygon, frame_outline

    points = [(25, 40), (95, 61), (95, 93), (25, 130)]
    for vertices in (points, points[::-1]):
        items = [('l', a, b) for a, b in zip(vertices, vertices[1:]+vertices[:1])]
        poly = frame_outline(items, 1)
        assert isinstance(poly, Polygon)
        assert poly.interval(70, 70) == (25.5, 94.5)
        assert poly.interval(59, 73) == pytest.approx((25.5, 25+(19*70-hypot(70, 21)/2)/21))
        assert poly.interval(86, 99) == pytest.approx((25.5, 25+(31*70-hypot(70, 37)/2)/37))


@pytest.mark.parametrize('points', [
    [(25, 40), (95, 61), (25, 130), (95, 93)],
    [(25, 40), (95, 61), (25, 55), (95, 93), (25, 130)],
    [(25, 40), (95, 61), (95, 61), (25, 130)],
])
def test_ambiguous_tilt_rejected(points):
    from opendoc_formats.writers.pdf_fixed_frames import frame_outline

    items = [('l', a, b) for a, b in zip(points, points[1:]+points[:1])]
    with pytest.raises(ValueError):
        frame_outline(items, 1)


def test_open_curve_is_not_a_frame(tmp_path):
    source = tmp_path/'incomplete.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='U', fontbuffer=_vertical_program())
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        page.draw_bezier((95, 45), (82, 60), (82, 95), (95, 130))
        page.draw_polyline([(95, 45), (25, 45), (25, 130), (94, 130)], closePath=False)
        page.insert_text((30, 70), 'fff fff', fontname='U', fontsize=13)
        pdf.save(source)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    with pytest.raises(ValueError):
        with_pdf_font_coordinates(model, key, {'wght': 900})
    assert not write_document(model, tmp_path/'bad.pdf').success


def test_inward_miter_limit_and_reversed_notch():
    from math import sqrt

    from opendoc_formats.writers.pdf_fixed_frames import Contour, frame_outline

    points = [(25, 40), (95, 61), (45, 70), (95, 79), (25, 130)]
    for vertices in (points, points[::-1]):
        items = [('l', a, b) for a, b in zip(vertices, vertices[1:]+vertices[:1])]
        contour = frame_outline(items, 2)
        assert isinstance(contour, Contour)
        assert contour.interval(65, 75) == pytest.approx((26, 45-sqrt(50**2+9**2)/9))
        rounded = frame_outline(items, 2, miter=False)
        assert isinstance(rounded, Contour)
        assert rounded.interval(65, 75) == pytest.approx((26, 44))


@pytest.mark.parametrize('controls', [((0, 62), (0, 86)), ((110, 97), (90, 68))])
def test_bad_combined_contour(controls):
    from opendoc_formats.writers.pdf_fixed_frames import frame_outline

    items = [('l', (30, 45), (95, 56)), ('c', (95, 56), *controls, (95, 104)),
             ('l', (95, 104), (30, 130)), ('l', (30, 130), (30, 45))]
    with pytest.raises(ValueError):
        frame_outline(items, 1)


def test_combined_contour_rejects_overflow(tmp_path):
    source = tmp_path/'notch.pdf'
    with fitz.open() as pdf:
        page = pdf.new_page(width=400, height=500)
        page.insert_font(fontname='U', fontbuffer=_vertical_program())
        pdf.xref_set_key(page.xref, 'Group', GROUP)
        page.draw_polyline([(25, 45), (88, 52), (88, 77), (53, 96), (95, 116), (25, 130)], closePath=True)
        page.insert_text((30, 70), 'fff fff', fontname='U', fontsize=13)
        pdf.save(source)
    model = read_document(source).document
    key, = [k for k, r in model.resources.items() if r.kind == od.ResourceKind.FONT]
    before = od.document_to_json(model)
    with pytest.raises(ValueError, match='word boundary'):
        with_pdf_font_coordinates(model, key, {'wght': 900})
    assert od.document_to_json(model) == before


def test_miter_limit_scope():
    from opendoc_formats.native.pdf_syntax import SyntaxBudget
    from opendoc_formats.writers.pdf_fixed_paints import paints

    rect = b' 25 45 87 130 re S '
    data = rect+b'3.25 M q 13 M'+rect+b'Q'+rect
    assert [op[8] for op in paints(data, {}, SyntaxBudget(128, 8))] == [10, 13, 3.25]
    for limit in (b'0', b'-1', b'.9', b'1 2', b'14401', b'(13)'):
        with pytest.raises(ValueError):
            paints(limit+b' M'+rect, {}, SyntaxBudget(128, 8))


def test_branch_selection_across_split():
    from opendoc_formats.writers.pdf_fixed_frames import Branches, frame_outline, line_interval

    vertices = [(25, 30), (195, 30), (195, 130), (133, 130),
                (133, 80), (87, 80), (87, 130), (25, 130)]
    for points in (vertices, vertices[::-1]):
        outline = frame_outline([('l', a, b) for a, b in zip(points, points[1:]+points[:1])], 2)
        assert isinstance(outline, Branches)
        left = outline.select(30, 70)
        right = outline.select(138, 70)
        assert line_interval(left, 60, 72) == (26, 194)
        assert line_interval(left, 78, 82) == (26, 86)
        assert line_interval(right, 78, 82) == (134, 194)
        with pytest.raises(ValueError):
            line_interval(outline.select(110, 70), 85, 99)
        assert not outline.select(110, 90)


def _curved_fork(controls):
    return [('l', (25, 30), (195, 30)), ('l', (195, 30), (195, 130)),
            ('l', (195, 130), (133, 130)), ('l', (133, 130), (133, 49)),
            ('l', (133, 49), (90, 49)), ('c', (90, 49), *controls, (90, 130)),
            ('l', (90, 130), (25, 130)), ('l', (25, 130), (25, 30))]


@pytest.mark.parametrize('reverse', [False, True])
def test_branch_curve_extremum(reverse):
    from opendoc_formats.writers.pdf_fixed_frames import Contour, CurvedBranches, frame_outline

    items = _curved_fork([(84, 76), (84, 103)])
    if reverse:
        items = [(part[0], *reversed(part[1:])) for part in reversed(items)]
    outline = frame_outline(items, 1)
    assert isinstance(outline, CurvedBranches)
    left = outline.select(30, 70)
    right = outline.select(138, 70)
    assert isinstance(left, Contour) and isinstance(right, Contour)
    assert left.interval(80, 95) == pytest.approx((25.5, 85), abs=1e-8)
    assert right.interval(80, 95) == (133.5, 194.5)
    assert left.interval(40, 45) == (25.5, 194.5)
    assert left.interval(47, 51)[1] < 90
    assert not outline.select(100, 70)
    with pytest.raises(ValueError):
        outline.select(87, 52)


@pytest.mark.parametrize('controls', [
    [(160, 76), (160, 103)], [(0, 76), (0, 103)], [(84, 105), (84, 80)],
])
def test_crossing_branch_curve_rejected(controls):
    from opendoc_formats.writers.pdf_fixed_frames import frame_outline

    with pytest.raises(ValueError):
        frame_outline(_curved_fork(controls), 1)


def test_branch_miter_at_split():
    from opendoc_formats.writers.pdf_fixed_frames import Contour, CurvedBranches, frame_outline

    outline = frame_outline(_curved_fork([(100, 59), (100, 110)]), 2)
    assert isinstance(outline, CurvedBranches)
    left = outline.select(30, 70)
    assert isinstance(left, Contour)
    assert left.interval(47, 51)[1] == pytest.approx(90-1-2**.5)


@pytest.mark.parametrize('reverse', [False, True])
def test_point_branch_sections(reverse):
    from opendoc_formats.writers.pdf_fixed_frames import Contour, CurvedBranches, frame_outline

    points = [(25, 40), (95, 61), (45, 55), (95, 93), (25, 130)]
    if reverse:
        points.reverse()
    outline = frame_outline([('l', a, b) for a, b in zip(points, points[1:]+points[:1])], 1, miter=False)
    assert isinstance(outline, CurvedBranches)
    branch = outline.select(30, 58)
    assert isinstance(branch, Contour)
    # At height 58, the gap lies between x=45+150/38 and x=70.
    assert not outline.select(60, 58)
    assert branch.interval(57.5, 58.5) == pytest.approx((25.5, 44.5+100/38))


@pytest.mark.parametrize('up', [False, True])
def test_point_miter_overhang(up):
    from dataclasses import replace

    from opendoc_formats.writers.pdf_fixed_frames import Contour, CurvedBranches, frame_outline

    points = [(10, 10), (110, 14), (110, 130), (80, 125), (60, 45), (40, 125), (10, 130)]
    if up:
        points = [(x, 150-y) for x, y in points]
    outline = frame_outline([('l', a, b) for a, b in zip(points, points[1:]+points[:1])], 2)
    assert isinstance(outline, CurvedBranches)
    t, b = (108, 109) if up else (41, 42)
    for x, expected in ((20, (11, 59)), (90, (61, 109))):
        branch = outline.select(x, 70)
        assert isinstance(branch, Contour)
        assert branch.interval(t, b) == expected
        assert replace(outline, limit=3).select(x, 70).interval(t, b) == (11, 109)


@pytest.mark.parametrize('tip', [(25, 49), (20, 49), (195, 50)])
def test_point_branch_must_not_touch_unrelated_side(tip):
    from opendoc_formats.writers.pdf_fixed_frames import frame_outline

    points = [(25, 30), (195, 36), (195, 134), (133, 130), tip, (85, 130), (25, 134)]
    with pytest.raises(ValueError):
        frame_outline([('l', a, b) for a, b in zip(points, points[1:]+points[:1])], 1)
