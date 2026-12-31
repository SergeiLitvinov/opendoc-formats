"""Rebuild fixed RGB pages only when their original paint programs can be proved."""

from __future__ import annotations

import hashlib
from dataclasses import replace
from decimal import Decimal
from typing import Any

import opendoc_model as od

from opendoc_formats.native.pdf_fixed import MAX_BYTES as MAX_BYTES
from opendoc_formats.native.pdf_fixed import _require, _source_pages
from opendoc_formats.native.pdf_syntax import SyntaxBudget
from opendoc_formats.pdf_graphics import finite_number, paint_clips
from opendoc_formats.pdf_page_geometry import read_page_geometry
from opendoc_formats.support.cancellation import checkpoint
from opendoc_formats.writers import pdf_fixed_cmap
from opendoc_formats.writers.pdf_fixed_paints import FONTS, Embedded, show, stroke_dashes

GROUP = '<</Type/Group/S/Transparency/CS/DeviceRGB/I true/K false>>'


def _line_views(block: od.Paragraph) -> list[od.Paragraph]:
    """Project measured lines without changing the imported paragraph or separators."""
    if len(block.content) == 1:
        return [block]
    boxes = block.properties['pdf_line_boxes']
    origins = block.properties['pdf_line_origins']
    counts = block.properties['pdf_line_run_counts']
    n = len(boxes)
    _require(1 <= n <= 256 and len(origins) == len(counts) == n
             and all(type(c) is int and c > 0 for c in counts)
             and sum(counts) <= 256 and len(block.content) == sum(counts)+n-1
             and not block.style_id and block.alignment is None and block.visual_surrogate is None)
    lines = []
    pos = 0
    for i, count in enumerate(counts):
        checkpoint()
        if i:
            _require(block.content[pos] == od.TextRun(text='\n'))
            pos += 1
        parts = []
        for item in block.content[pos:pos+count]:
            if not isinstance(item, od.TextRun):
                raise ValueError('Expected fixed text')
            bounds = item.properties['pdf_bbox']
            origin = item.properties['pdf_origin']
            x, y, r, b = map(finite_number, bounds)
            parts.append((x, y, r, b))
            lines.append(od.Paragraph(content=[item], box=od.Box(x, y, r-x, b-y),
                                      properties=od.ParagraphProperties({'pdf_line_boxes': [bounds],
                                                                        'pdf_line_origins': [origin]})))
        _require(origins[i] == lines[-count].properties['pdf_line_origins'][0]
                 and boxes[i] == [min(p[0] for p in parts), min(p[1] for p in parts),
                                  max(p[2] for p in parts), max(p[3] for p in parts)])
        pos += count
    left, top = min(b[0] for b in boxes), min(b[1] for b in boxes)
    _require(block.box == od.Box(left, top, max(b[2] for b in boxes)-left, max(b[3] for b in boxes)-top))
    return lines


def _ordered(section: od.Section) -> list[od.Paragraph]:
    # Import stores text in reading order and appends the graphics separately.
    blocks: list[od.Paragraph] = []
    for block in (*section.headers, *section.blocks, *section.footers):
        checkpoint()
        if not isinstance(block, od.Paragraph):
            raise ValueError('Expected fixed paragraph')
        for line in _line_views(block):
            _require(isinstance(line.content[0], (od.TextRun, od.Image))
                     and type(line.content[0].properties.get('pdf_paint_seq')) is int and len(blocks) < 256)
            blocks.append(line)
    return sorted(blocks, key=lambda block: block.content[0].properties['pdf_paint_seq'])


def _paint(page: Any, model: od.DocumentModel, block: od.Paragraph, index: int, grouped: bool,
           operation: tuple[Any, ...], aliases: dict[str, str], installed: dict[int, Embedded],
           budget: SyntaxBudget, limits: od.DocumentLimits, replacement: tuple[str, bytes] | None = None,
           *, cropped: bool = False) -> bool:
    from opendoc_formats.writers.pdf_vectors import _validate

    _require(isinstance(block, od.Paragraph) and len(block.content) == 1 and not block.style_id
             and block.alignment is None and block.visual_surrogate is None)
    item = block.content[0]
    _require(isinstance(item, (od.TextRun, od.Image))
             and type(item.properties.get('pdf_paint_seq')) is int and item.properties['pdf_paint_seq'] == index
             and item.visual_surrogate is None)
    if isinstance(item, od.TextRun):
        if item.style.font_size is None:
            raise ValueError('Missing text size')
        size = finite_number(item.style.font_size.pt)
        family = item.style.font_family
        _require(operation[0] == 'text' and family)
        face, source_size = operation[1]
        _require(source_size == size)
        x, y = map(finite_number, item.properties['pdf_origin'])
        _require(0 < size <= 1000 and 0 <= x < page.rect.width and 0 <= y <= page.rect.height
                 and all(c.isprintable() or c == '\u00a0' for c in item.text) and 0 < len(item.text) <= 4096
                 and item.link is None and item.properties.get('pdf_graphics_state_unknown') is cropped
                 and item.properties.get('pdf_paint_opacity') == 1 and item.properties.get('pdf_paint_type') == 0)
        reference = od.get_font_reference(item.style)
        if isinstance(face, Embedded):
            from opendoc_formats.native.sfnt import read_face_metrics

            if not reference or reference != od.FontReference(reference.resource_id):
                raise ValueError('Missing or ambiguous embedded font binding')
            _require('pdf_glyph_digest' in item.properties)
            if face.mapped is not None:
                _require(all(int.from_bytes(part[i:i+2], 'big') in face.mapped
                             for part in operation[4] if isinstance(part, bytes) for i in range(0, len(part), 2)))
            resource = model.resources[reference.resource_id]
            _require(resource.kind == od.ResourceKind.FONT and resource.data == face.program)
            if resource.id not in aliases:
                from opendoc_formats.fonts.fixed_cff import check_opentype, glyph_count

                _require(len(face.program) <= limits.max_embedded_bytes)
                if face.program.startswith(b'OTTO'):
                    _require(resource.media_type == 'font/otf')
                    check_opentype(face.program)
                elif face.program.startswith(b'\x01\x00'):
                    _require(resource.media_type in ('application/font-cff', 'application/octet-stream'))
                    glyph_count(face.program)
                else:
                    _require(not read_face_metrics(face.program).fs_type & 0x0202)
                aliases[resource.id] = f'Fixed{len(aliases)}'
            alias = aliases[resource.id]
            program = replacement[1] if replacement and replacement[0] == resource.id else face.program
            ref = page.insert_font(fontname=alias, fontbuffer=program)
            if ref not in installed:
                pdf_fixed_cmap.install(page.parent, ref, program, face.unicode_map, face.encoding, budget)
                installed[ref] = face
            _require(installed[ref] == face)
        else:
            _require(reference is None and family == face and item.text.isascii() and item.text.isprintable()
                     and b''.join(c for c in operation[4] if isinstance(c, bytes)) == item.text.encode('ascii'))
            alias = FONTS[face]
            if 'pdf_glyph_digest' not in item.properties:
                # Earlier snapshots prove only unadjusted Base14 text by regeneration.
                page.insert_text((x, y), item.text, fontsize=size, fontname=alias)
                return True
            page.insert_font(fontname=alias)
        show(page, operation, alias)
        return True
    if not isinstance(item, od.Image):
        raise ValueError('Expected fixed rectangle')
    _require(item.box is not None and not item.box.rotation and item.crop is None
             and set(item.properties) == {'pdf_paint_seq'})
    resource = model.resources[item.resource_id]
    props = resource.properties
    stroke = operation[0] in ('stroke', 'polyline')
    open_path = operation[0] == 'polyline' or (stroke and len(operation[2]) == 2)
    _require(resource.kind == od.ResourceKind.VECTOR_IMAGE and resource.media_type == 'application/pdf+vector'
             and not resource.data and not resource.source
             and props.get('neutral_page_group_only') is grouped and props.get('graphics_state_unsupported') is grouped
             and set(props) <= {'items', 'bbox', 'fill', 'stroke', 'fill_opacity', 'stroke_opacity', 'width',
                                'even_odd', 'close_path', 'dashes', 'line_cap', 'line_join', 'clip_rects',
                                'graphics_state_unsupported', 'neutral_page_group_only', 'pdf_docx_graphics_measured'}
             and props['clip_rects'] == ([list(page.rect)] if cropped else []) and props['fill_opacity'] == 1
             and props['stroke_opacity'] == 1)
    pattern = stroke_dashes(props['dashes'], operation[5]) if stroke else None
    _validate(item, resource, verified_group=True)
    color = od.ColorValue.from_dict(props['stroke' if stroke else 'fill'])
    x0, y0, x1, y1 = map(finite_number, props['bbox'])
    _require(color.space.value == 'srgb' and color.alpha == 1 and item.box == od.Box(x0, y0, x1-x0, y1-y0)
             and 0 <= x0 <= x1 <= page.rect.width and 0 <= y0 <= y1 <= page.rect.height
             and (open_path or (x0 < x1 and y0 < y1)))
    shape = page.new_shape()
    if stroke:
        _require(props['fill'] is None and props['width'] == operation[4]
                 and type(props['line_cap']) is int and type(props['line_join']) is int
                 and (props['line_cap'], props['line_join']) == operation[6:8]
                 and not props['even_odd'] and not props['close_path'])
        if not open_path:
            from opendoc_formats.writers.pdf_fixed_frames import frame_outline

            frame_outline(props['items'], props['width'])
        if operation[1]:
            _require(props['items'] == [['re', props['bbox'], 1]])
            shape.draw_rect((x0, y0, x1, y1))
        else:
            items = props['items']
            points = [point for part in items for point in part[1:-1]]
            if open_path:
                _require(len(items)+1 == len(operation[2]) and all(part[0] in ('l', 'c') for part in items)
                         and all(a[-1] == b[1] for a, b in zip(items, items[1:])))
                points.append(items[-1][-1])
            _require([min(p[0] for p in points), min(p[1] for p in points),
                      max(p[0] for p in points), max(p[1] for p in points)] == props['bbox'])
            if len(operation) > 9:
                _require(open_path or items[-1][0] == 'l')
                for part in (items if open_path else items[:-1]):
                    if part[0] == 'c':
                        shape.draw_bezier(*part[1:])
                    else:
                        shape.draw_line(*part[1:])
            else:
                _require(all(part[0] == 'l' for part in items))
                shape.draw_polyline(points)
        shape.finish(color=color.components, width=props['width'], closePath=not open_path, dashes=pattern,
                     lineCap=operation[6], lineJoin=operation[7])
    else:
        _require(props['stroke'] is None and props['width'] == 0 and props['items'] == [['re', props['bbox'], 1]])
        shape.draw_rect((x0, y0, x1, y1))
        shape.finish(color=None, fill=color.components, even_odd=props['even_odd'])
    shape.commit()
    if stroke and operation[8] != 10:
        # PyMuPDF exposes no miter limit in get_drawings. Use only a checked
        # scalar from the source program and isolate it from later operations.
        ref = page.get_contents()[-1]
        stream = page.parent.xref_stream(ref)
        limit = format(Decimal(str(operation[8])).normalize(), 'f').encode('ascii')
        page.parent.update_stream(ref, b'q\n'+limit+b' M\n'+stream+b'\nQ\n')
    return False


def _paint_indices(blocks: list[od.Paragraph], operations: list[tuple[Any, ...]]) -> list[int]:
    # MuPDF can coalesce several positioned lines into one native paint.
    result: list[int] = []
    previous = -1
    for block, op in zip(blocks, operations, strict=True):
        seq = block.content[0].properties['pdf_paint_seq']
        if seq == previous:
            _require(previous >= 0 and op[0] == 'text' and len(op) == 7 and op[6])
        else:
            _require(seq == previous + 1)
        result.append(seq)
        previous = seq
    return result


def _verify(page: Any, section: od.Section, source_page: Any, limits: od.DocumentLimits,
            operations: list[tuple[Any, ...]]) -> None:
    from opendoc_formats.readers.pdf_graphics_state import native_paint_states

    _require(read_page_geometry(page, source_page.id) == source_page)
    # Verify text and paints in the unrotated coordinate space of the imported model.
    if page.rotation:
        page.set_rotation(0)
    blocks = _ordered(section)
    indices = _paint_indices(blocks, operations)
    paints = [op for i, op in enumerate(operations) if not i or indices[i] != indices[i-1]]
    if any(op[0] == 'polyline' for op in paints):
        from opendoc_formats.writers.pdf_fixed_frames import _outlines

        # An open chain alone is not evidence of an enclosed text frame.
        verified = {seq for _, ids in _outlines(page.get_drawings(), paints) for seq in ids}
        _require(all(op[0] != 'polyline' or i in verified for i, op in enumerate(paints)))
    evidence = native_paint_states(page, limits=limits)
    grouped = page.parent.xref_get_key(page.xref, 'Group')[0] != 'null'
    expected_clips = []
    if page.cropbox != page.mediabox:
        width, height = page.rect.width, page.rect.height
        expected_clips.append({'commands': [['M', 0., height], ['L', width, height], ['L', width, 0.],
                                            ['L', 0., 0.], ['Z']], 'even_odd': True})
    _require(evidence == section.properties['pdf_graphics'] and not evidence.get('unknown')
             and not evidence.get('unsupported_compositing') and evidence['clips'] == expected_clips
             and len(evidence['groups']) == int(grouped) and len(evidence['paints']) == len(paints))
    if grouped:
        group = evidence['groups'][0]
        _require(group['isolated'] is True and group['knockout'] is False and group['blendmode'] == 0
                 and group['opacity'] == 1 and group['colorspace'] == 'DeviceRGB' and group['bbox'] == list(page.rect))
    from opendoc_formats.pdf_graphics import glyph_digest
    from opendoc_formats.readers.pdf_paint import _text_spans
    from opendoc_formats.readers.pdf_styles import native_text_style

    traces = iter(_text_spans(page, limits, None))
    import pymupdf as fitz

    from opendoc_formats.readers.pdf_geometry import measured_spans, script_spans

    raw = page.get_text('dict')
    expected_spans = script_spans(raw)
    if expected_spans is not None:
        native = page.get_text('dict', flags=fitz.TEXTFLAGS_DICT | fitz.TEXT_INHIBIT_SPACES)
        if measured_spans(native) == expected_spans:
            raw = native
    spans = iter(measured_spans(raw))
    remainder = None
    for index, block in enumerate(blocks):
        checkpoint()
        item = block.content[0]
        paint, clips = paint_clips(section.properties['pdf_graphics'], indices[index],
                                   {'fill-text'} if isinstance(item, od.TextRun) else
                                   {'stroke-path' if operations[index][0] in ('stroke', 'polyline') else 'fill-path'})
        _require(clips == expected_clips and paint['groups'] == ([0] if grouped else [])
                 and paint['alpha'] == 1 and paint['unknown'] is False)
        if isinstance(item, od.TextRun):
            span = next(spans, None)
            if span is None or item.style.font_size is None:
                raise ValueError('Missing reopened text span or size')
            _require(span['text'] == item.text and span['font'] == item.style.font_family
                     and span['size'] == item.style.font_size.pt
                     and list(span['origin']) == item.properties['pdf_origin']
                     and list(span['bbox']) == item.properties['pdf_bbox']
                     and block.properties['pdf_line_boxes'] == [list(span['bbox'])]
                     and block.properties['pdf_line_origins'] == [list(span['origin'])])
            style = native_text_style(span['font'], span['size'], span['flags'], span['color'])
            if reference := od.get_font_reference(item.style):
                od.set_font_reference(style, reference)
            trace = remainder or next(traces, None)
            remainder = None
            if trace and len(trace.glyphs) > len(item.text):
                _require(index+1 < len(indices) and indices[index+1] == indices[index])
                remainder = replace(trace, glyphs=trace.glyphs[len(item.text):])
                trace = replace(trace, glyphs=trace.glyphs[:len(item.text)])
            face = operations[index][1][0]
            if isinstance(face, Embedded):
                codes = (int.from_bytes(part[i:i+2], 'big') for part in operations[index][4]
                         if isinstance(part, bytes) for i in range(0, len(part), 2))
                _require(trace and [face.codes.get(key, key) for key in codes]
                         == [g.glyph_id for g in trace.glyphs if g.glyph_id > 0])
            _require(style == item.style and trace and trace.seqno == indices[index] and trace.text == item.text
                     and all(g.glyph_id > 0 or (reference and g.glyph_id == -1 and i > 0
                             and g.origin == trace.glyphs[i-1].origin) for i, g in enumerate(trace.glyphs))
                     and ('pdf_glyph_digest' not in item.properties
                          or glyph_digest(trace.glyphs) == item.properties['pdf_glyph_digest']))
            x0, y0, x1, y1 = span['bbox']
            _require(block.box == od.Box(x0, y0, x1-x0, y1-y0))
    _require(remainder is None and next(spans, None) is None and next(traces, None) is None)


def rebuild(model: od.DocumentModel, integration: Any, limits: od.DocumentLimits,
            metadata: dict[str, Any]) -> tuple[bytes, int, int]:
    """Emit new operators, compare decoded streams, then independently check the reopened result."""
    import pymupdf as fitz

    from opendoc_formats.writers.pdf_vectors import MAX_VECTOR_COMMANDS

    outline = od.get_outline(model, limits=limits)
    _require(model.source_format == 'pdf' and integration and not model.styles and not model.footnotes
             and not integration.annotations and not integration.forms and not integration.scenes
             and not integration.extra.get('pdf_outline') and not (outline and outline.entries))
    source = model.resources['pdf-original-source']
    _require(source.kind == od.ResourceKind.ATTACHMENT and source.media_type == 'application/pdf' and source.data)
    from opendoc_formats.readers.pdf_font_bindings import font_program_candidates

    font_program_candidates(model.resources, limits, None)
    geometry: list[tuple[int, list[float]]] = []
    from opendoc_formats.native.pdf_structure import Structure
    from opendoc_formats.writers.pdf_structure import install, join_text

    tags: list[Structure] = []
    # A trailing TJ adjustment can be invisible in the measured glyph positions.
    # Older snapshots lack the additional consistency check. Keep their narrower profile.
    fingerprint = integration.extra.get('pdf_snapshot_sha256')
    edges = fingerprint is not None
    if edges:
        _require(fingerprint == hashlib.sha256(source.data or b'').hexdigest())
    pages = _source_pages(source.data or b'', limits, geometry=geometry, structure=tags, edges=edges)
    _require(integration.extra.get('pdf_structure_digest') == (tags[0].digest() if tags else None))
    groups = sum(grouped for _, grouped, _ in pages)
    _require(groups or tags)
    _require(len(pages) == len(model.sections) == len(integration.pages))
    texts = 0
    vectors = 0
    installed: dict[int, Embedded] = {}
    budget = SyntaxBudget(200_000, min(32, limits.max_depth))
    open_pdf: Any = fitz.open
    with open_pdf() as target:
        for section, original, binding, (rotation, crop) in zip(model.sections, pages, integration.pages, geometry, strict=True):
            checkpoint()
            media, grouped, operations = original
            width, height = finite_number(section.page.width.pt), finite_number(section.page.height.pt)
            _require(width == crop[2]-crop[0] and height == crop[3]-crop[1]
                     and not any((section.first_page_headers,
                                  section.first_page_footers, section.even_page_headers, section.even_page_footers))
                     and section.properties['pdf']['page_id'] == binding.id
                     and section.properties['pdf']['source_rotation'] == rotation
                     and section.properties['pdf']['crop_origin'] == [crop[0], -crop[3]]
                     and section.properties['pdf']['coordinate_space'] == 'pymupdf-unrotated')
            page = target.new_page(width=media[2], height=media[3])
            if crop != media:
                page.set_cropbox((crop[0], media[3]-crop[3], crop[2], media[3]-crop[1]))
            ordered = _ordered(section)
            _require(len(ordered) == len(operations) <= 256)
            indices = _paint_indices(ordered, operations)
            aliases: dict[str, str] = {}
            for index, block in enumerate(ordered):
                checkpoint()
                if _paint(page, model, block, indices[index], grouped, operations[index], aliases, installed, budget, limits,
                          cropped=crop != media):
                    texts += 1
                else:
                    if not isinstance(block.content[0], od.Image):
                        raise ValueError('Missing fixed vector')
                    vectors += len(model.resources[block.content[0].resource_id].properties['items'])
                    _require(vectors <= MAX_VECTOR_COMMANDS)
            if not tags and edges:
                join_text(page, operations)
            if grouped:
                target.xref_set_key(page.xref, 'Group', GROUP)
            if rotation:
                page.set_rotation(rotation)
            if tags:
                _require(len(page.get_contents()) == len(operations))
        if tags:
            install(target, tags[0])
        target.set_metadata(metadata)
        result = target.tobytes(garbage=4, deflate=True)
    emitted: list[tuple[int, list[float]]] = []
    restored: list[Structure] = []
    _require(_source_pages(result, limits, geometry=emitted, structure=restored, edges=edges) == pages
             and emitted == geometry and restored == tags)
    if restored:
        # Python considers True == 1. Compare typed JSON as well for user properties.
        _require(restored[0].digest() == integration.extra.get('pdf_structure_digest'))
    with open_pdf(stream=result, filetype='pdf') as check:
        for page, section, binding in zip(check, model.sections, integration.pages, strict=True):
            checkpoint()
            _verify(page, section, binding, limits, pages[page.number][2])
    return result, texts, groups
