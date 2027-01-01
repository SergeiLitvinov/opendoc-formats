"""Explicit coordinate changes in verified fixed PDF pages."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import opendoc_model as od

from opendoc_formats.native.pdf_fixed import MAX_BYTES, _require, _source_pages
from opendoc_formats.native.pdf_syntax import SyntaxBudget
from opendoc_formats.support.artifacts import ArtifactWorkspace
from opendoc_formats.support.cancellation import cancellation_requested, cancellation_scope, checkpoint
from opendoc_formats.writers.pdf_fixed_flow import Layout, Links, plan
from opendoc_formats.writers.pdf_fixed_frames import PageFrames, checked_frames, line_frames, line_interval
from opendoc_formats.writers.pdf_fixed_paints import FONTS, Embedded, show
from opendoc_formats.writers.pdf_neutral import GROUP, _ordered, _paint, rebuild


def _check_geometry(before: Any, after: Any, layout: Layout) -> None:
    changed, owners, backgrounds = layout.bounds, layout.owners, layout.backgrounds
    before_ops = [entry[0] for entry in before.get_bboxlog()]
    old = [entry[1] for entry in before.get_bboxlog()]
    new = [entry[1] for entry in after.get_bboxlog()]
    expected = (set(range(len(old))) - layout.absorbed) | {i for i in changed if i < 0}
    _require(len(new) == len(owners) and set(owners) == expected)

    def overlap(first: Any, second: Any) -> float:
        a, b, c, d = first
        e, f, g, h = second
        return float(max(0, min(c, g)-max(a, e))*max(0, min(d, h)-max(b, f)))

    # Adjacent unmodified runs may have intersecting paint boxes before a rigid translation.
    preserved: set[tuple[int, int]] = set()
    offsets: dict[int, int] = {}
    for index, owner in enumerate(owners):
        position = offsets.get(owner, 0)
        offsets[owner] = position+1
        pair = layout.translated.get((owner, position))
        if pair is None:
            continue
        first, second, dx, dy = pair
        if not overlap(first, second):
            continue
        _require(index+1 < len(owners) and owners[index+1] == owner)
        for rect, actual in zip((first, second), new[index:index+2], strict=True):
            _require(all(abs(a+delta-b) < .001 for a, delta, b in zip(rect, (dx, dy, dx, dy), actual, strict=True)))
        preserved.update(((index, index+1), (index+1, index)))

    for index, owner in enumerate(owners):
        if owner not in changed:
            continue
        checkpoint()
        x, y, right, bottom = new[index]
        if not (0 <= x < right <= after.rect.width and 0 <= y < bottom <= after.rect.height):
            raise ValueError('Font coordinate change exceeds page bounds')
        left, edge = line_interval(changed[owner], y, bottom)
        if not (left <= x and right <= edge):
            raise ValueError('Font coordinate change exceeds text frame')
        for other, source in enumerate(owners):
            if other == index or (index, other) in preserved:
                continue
            # Both ink and glyph boxes must fit inside all verified bands.
            if source in backgrounds[owner]:
                continue
            if 0 <= source < owner and before_ops[source] == 'fill-path':
                x0, t, r, b = old[source]
                if x0 <= old[owner][0] and t <= old[owner][1] and r >= old[owner][2] and b >= old[owner][3]:
                    if x0 <= x and t <= y and right <= r and bottom <= b:
                        continue
            moved = source < 0 or owner in layout.planned or source == owner or (index and owners[index-1] == owner)
            allowed = 0. if moved else overlap(old[owner], old[source])
            if overlap(new[index], new[other]) > allowed:
                raise ValueError('Font coordinate change increases overlap with another paint operation')

    def graphics(page: Any) -> list[Any]:
        return [{k: v for k, v in d.items() if k != 'seqno'} for d in page.get_drawings(extended=True)]

    _require(graphics(before) == graphics(after))
    traces: dict[int, list[Any]] = {}
    for line in after.get_texttrace():
        traces.setdefault(owners[line['seqno']], []).append(line)
    for seq, planned in layout.planned.items():
        lines = traces.get(seq, [])
        for trace, op in zip(lines, planned, strict=True):
            x, y = trace['chars'][0][2]
            expected_x = op[2][0]
            for part in op[4]:
                if isinstance(part, bytes):
                    break
                expected_x -= part*op[1][1]/1000
            _require(abs(x-expected_x) < .001 and abs(after.rect.height-y-op[2][1]) < .001
                     and abs(trace['size']-op[1][1]) < .001)
    for seq in changed:
        for line in traces.get(seq, []):
            left, edge = line_interval(changed[seq], line['bbox'][1], line['bbox'][3])
            _require(line['chars'] and left <= line['bbox'][0] and max(g[3][2] for g in line['chars']) <= edge)
        if seq < 0:
            _require(traces.pop(seq, []))
    for original in before.get_texttrace():
        seq = original['seqno']
        lines = traces.pop(seq, [])
        if seq in layout.absorbed:
            _require(not lines and not layout.planned[seq])
            continue
        _require(lines)
        if seq not in changed:
            _require(len(lines) == 1 and dict(lines[0], seqno=seq) == original)
        else:
            _require(original['chars'][0][2] == lines[0]['chars'][0][2])
            if seq not in layout.planned:
                _require([g[:2] for g in original['chars']] == [g[:2] for line in lines for g in line['chars']])
    _require(not traces)


def _edit(model: od.DocumentModel, resource_id: str, coordinates: Mapping[str, float],
          limits: od.DocumentLimits, frames: PageFrames | None, linked_frames: Links | None) -> od.DocumentModel:
    import pymupdf as fitz

    from opendoc_formats.fonts.cff2_instance import instantiate_cff2
    from opendoc_formats.readers.pdf_model import read_pdf_model
    from opendoc_formats.writers.pdf_fixed_wrap import wrap_page
    from opendoc_formats.writers.pdf_writer import _pdf_metadata

    metadata = _pdf_metadata(model.metadata)
    od.document_to_dict(model, limits=limits)
    original, _, _ = rebuild(model, od.get_integration(model, limits=limits), limits, metadata)
    pages = _source_pages(original, limits, edges=True, single_show=True)
    supplied = checked_frames(pages, frames)
    resource = model.resources.get(resource_id)
    if resource is None or resource.kind != od.ResourceKind.FONT or not resource.data:
        raise ValueError('Expected an embedded PDF font resource')
    program = instantiate_cff2(resource.data, coordinates)
    _require(len(program) <= min(MAX_BYTES, limits.max_embedded_bytes))
    installed: dict[int, Embedded] = {}
    budget = SyntaxBudget(200_000, min(32, limits.max_depth))
    changes: list[Layout] = []
    programs: dict[Embedded, bytes] = {}
    fonts: list[dict[Embedded | str, str]] = []
    open_pdf: Any = fitz.open
    with open_pdf(stream=original, filetype='pdf') as baseline, open_pdf() as target:
        for section, (media, grouped, operations) in zip(model.sections, pages, strict=True):
            checkpoint()
            page = target.new_page(width=media[2], height=media[3])
            aliases: dict[str, str] = {}
            changed: set[int] = set()
            fonts.append({})
            for index, block in enumerate(_ordered(section)):
                item = block.content[0]
                if isinstance(item, od.TextRun):
                    ref = od.get_font_reference(item.style)
                    if ref and ref.resource_id == resource_id:
                        changed.add(index)
                _paint(page, model, block, index, grouped, operations[index], aliases, installed,
                       budget, limits, (resource_id, program))
                if linked_frames is not None and isinstance(item, od.TextRun):
                    face = operations[index][1][0]
                    if isinstance(face, Embedded):
                        binding = od.get_font_reference(item.style)
                        if binding is None:
                            raise ValueError('Missing PDF flow font binding')
                        fonts[-1][face] = aliases[binding.resource_id]
                        data = program if index in changed else face.program
                        _require(programs.setdefault(face, data) == data)
                    else:
                        fonts[-1][face] = FONTS[face]
            bounds, backgrounds = line_frames(baseline[page.number], changed, supplied.get(page.number+1, []), operations)
            _require(changed == bounds.keys())
            changes.append(Layout(bounds, backgrounds, {i: aliases[resource_id] for i in changed}))
            if grouped:
                target.xref_set_key(page.xref, 'Group', GROUP)
        _require(any(layout.bounds for layout in changes))
        chain = (plan(baseline, target, pages, changes, supplied, linked_frames, budget, fonts)
                 if linked_frames is not None else [])
        for n, layout in enumerate(changes):
            checkpoint()
            page = target[n]
            mapping = fonts[n]
            for lines in layout.planned.values():
                for line in lines:
                    checkpoint()
                    face = line[1][0]
                    if face in mapping:
                        continue
                    if isinstance(face, Embedded):
                        alias = f'Flow{len(mapping)}'
                        ref = page.insert_font(fontname=alias, fontbuffer=programs[face])
                        _require(installed.get(ref) == face)
                    else:
                        alias = FONTS[face]
                        page.insert_font(fontname=alias)
                    mapping[face] = alias
            layout.owners = wrap_page(page, pages[n][2], layout.aliases, layout.bounds, layout.planned, mapping)
            for key, lines in layout.planned.items():
                if key >= 0:
                    continue
                page = target[n]
                _require(len(layout.owners)+len(lines) <= 256)
                for line in lines:
                    checkpoint()
                    show(page, line, mapping[line[1][0]])
                    layout.owners.append(key)
        target.set_metadata(metadata)
        data = target.tobytes(garbage=4, deflate=True)
    # Only reopen emitted bytes. The untrusted original was validated by rebuild.
    emitted = _source_pages(data, limits, edges=True, single_show=True)
    for layout, (_, _, paints) in zip(changes, emitted, strict=True):
        if not layout.planned:
            continue
        planned = {owner: iter(lines) for owner, lines in layout.planned.items()}
        for owner, paint in zip(layout.owners, paints, strict=True):
            checkpoint()
            if owner not in planned:
                continue
            expected = next(planned[owner])
            _require(paint[0] == 'text' and paint[1][1] == expected[1][1] and paint[2:] == expected[2:])
            face = expected[1][0]
            actual = paint[1][0]
            if isinstance(face, Embedded):
                _require(isinstance(actual, Embedded) and actual.program == programs[face]
                         and actual.codes == face.codes and actual.mapped == face.mapped
                         and actual.gid_map == face.gid_map and actual.cid_widths == face.cid_widths)
            else:
                _require(actual == face)
    with open_pdf(stream=original, filetype='pdf') as before, open_pdf(stream=data, filetype='pdf') as after:
        for a, b, touched in zip(before, after, changes, strict=True):
            checkpoint()
            _check_geometry(a, b, touched)
        if chain:
            from opendoc_formats.writers.pdf_fixed_flow import verify_chain

            verify_chain(before, after, changes, chain)
    with ArtifactWorkspace(max_bytes=limits.max_bytes) as workspace:
        path = workspace.write_bytes('adjusted.pdf', data)
        result = read_pdf_model(path=path, limits=limits, cancelled=cancellation_requested)
    # Keep new integration evidence and avoid leaking a deleted workspace path.
    payload = od.document_to_dict(result, limits=limits)
    stack: list[Any] = [payload]
    while stack:
        checkpoint()
        value = stack.pop()
        if isinstance(value, dict):
            if value.get('source_path') == str(path):
                value['source_path'] = 'adjusted.pdf'
            stack.extend(value.values())
        elif isinstance(value, list):
            stack.extend(value)
    result = od.document_from_dict(payload, limits=limits)
    result.metadata.update(metadata)
    rebuild(result, od.get_integration(result, limits=limits), limits, metadata)
    return result


def with_pdf_font_coordinates(model: od.DocumentModel, resource_id: str, coordinates: Mapping[str, float], *,
                              frames: PageFrames | None = None, linked_frames: Links | None = None,
                              limits: od.DocumentLimits | None = None,
                              cancelled: Callable[[], bool] | None = None) -> od.DocumentModel:
    """Rebuild a fixed PDF model with one CFF2 resource pinned, wrapping at spaces on overflow.

    linked_frames orders (page, frame) pairs, both numbered from one. For an empty
    destination supply (page, frame, x, baseline) in points from the top left.
    """
    with cancellation_scope(cancelled, 'PDF font coordinates', inherit=True):
        return _edit(model, resource_id, coordinates, limits or od.DocumentLimits(), frames, linked_frames)
