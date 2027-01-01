"""Rebuild only checked, inert PDF navigation with fresh object references."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import Any

import opendoc_model as od

from opendoc_formats.native.pdf_fixed_navigation import Bookmark, Navigation
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.support.cancellation import checkpoint


def _check(ok: object) -> None:
    if not ok:
        raise RevisionError('PDF navigation: outline differs from verified source')


def _title(raw: bytes) -> str:
    if raw.startswith(b'\xfe\xff'):
        return raw[2:].decode('utf-16-be')
    # Accept only the shared Latin-1 subset of PDFDocEncoding.
    _check(all(32 <= b <= 126 or 161 <= b <= 255 and b != 173 for b in raw))
    return raw.decode('latin1')


def _destination(item: Bookmark | None, target: od.OutlineTarget) -> tuple[str, tuple[float | None, ...]]:
    point, zoom = target.point, target.zoom
    x: float | None
    y: float | None
    if item and item.mode != 'XYZ' and point is None and zoom is None:
        return item.mode, item.args
    if point:
        x, y = point.x, -point.y
    elif item and item.mode == 'XYZ' and None in item.args[:2]:
        x, y = item.args[:2]
    else:
        x = y = None
    if zoom is None and item and item.mode == 'XYZ' and item.args[2] == 0:
        zoom = 0
    _check(all(v is None or abs(v) <= 1e6 for v in (x, y, zoom)))
    return 'XYZ', (x, y, zoom)


def project(nav: Navigation, outline: od.Outline | None, integration: Any, limits: od.DocumentLimits) -> Navigation:
    """Use typed edits, retaining source-only Fit variants and collapse state by verified owner."""
    entries = outline.entries if outline else ()
    raw = integration.extra.get('pdf_outline', [])
    _check(isinstance(raw, list) and len(nav.entries) == len(raw) and not (outline and outline.extra)
           and len(entries) <= min(10000, limits.max_nodes)
           and (not raw or integration.extra.get('pdf_outline_imported') is True))
    sources: dict[str, tuple[Bookmark, Any]] = {}
    for item, row in zip(nav.entries, raw, strict=True):
        checkpoint()
        _check(isinstance(row, list) and len(row) == 4 and isinstance(row[3], dict)
               and row[3].get('kind') == 1 and row[3].get('page') == item.page
               and row[3].get('xref') == item.owner and row[1:3] == [_title(item.title), item.page+1])
        sources[f'xref-{item.owner}'] = item, row[3]
    pages = {page.id: i for i, page in enumerate(integration.pages)}
    _check(len(pages) == len(integration.pages))
    children: dict[str | None, list[od.OutlineEntry]] = {}
    for entry in entries:
        children.setdefault(entry.parent_id, []).append(entry)
    result: list[Bookmark] = []
    used: set[str] = set()
    remaining = limits.max_bytes

    def visit(parent: str | None, index: int, depth: int) -> int:
        nonlocal remaining
        visible = 0
        siblings = sorted(children.get(parent, []), key=lambda e: e.order)
        for order, entry in enumerate(siblings):
            checkpoint()
            _check(depth <= min(limits.max_depth, 64) and entry.label is None)
            owner = entry.provenance.object_id if entry.provenance else None
            item = None
            if owner and owner in sources:
                item, destination = sources[owner]
                _check(owner not in used and entry.extra == {'pdf_destination': destination})
                used.add(owner)
            else:
                _check(not entry.extra)
            target = entry.target
            if not target or target.kind != 'page' or target.target_id not in pages or target.extra:
                raise RevisionError('PDF navigation: expected a local page target')
            mode, args = _destination(item, target)
            _check(0 < len(entry.title) <= 65536 and '\x00' not in entry.title)
            title = (item.title if item and entry.title == _title(item.title)
                     else b'\xfe\xff'+entry.title.encode('utf-16-be'))
            remaining -= len(title)
            _check(len(title) <= 65536 and remaining >= 0)
            pos = len(result)
            name = None
            if item and (item.page, item.mode, item.args) == (pages[target.target_id], mode, args):
                name = item.name
            result.append(Bookmark(index, order, title, pages[target.target_id], mode, args, 0,
                                   item.action if item else False, name=name,
                                   flags=item.flags if item else 0, color=item.color if item else ()))
            count = visit(entry.id, pos, depth+1)
            if item and item.count < 0:
                count = -count
            result[pos] = replace(result[pos], count=count)
            visible += 1+max(0, count)
        return visible

    visit(None, -1, 1)
    _check(len(result) == len(entries))
    return replace(nav, entries=tuple(result))


def install(pdf: Any, nav: Navigation) -> None:
    catalog = pdf.pdf_catalog()
    if nav.mode:
        pdf.xref_set_key(catalog, 'PageMode', '/'+nav.mode)
    if nav.labels:
        nums = []
        for start, style, prefix, number in nav.labels:
            checkpoint()
            fields = f'/S /{style} /St {number}' if style else ''
            if prefix is not None:
                fields += f' /P <{prefix.hex()}>'
            nums.append(f'{start} <<{fields}>>')
        pdf.xref_set_key(catalog, 'PageLabels', '<</Nums ['+' '.join(nums)+']>>')
    def array(page: int, mode: str, args: tuple[float | None, ...]) -> str:
        values = ' '.join('null' if v is None else format(Decimal(str(v)), 'f') for v in args)
        return f'[{pdf.page_xref(page)} 0 R /{mode} {values}]'

    def key_token(key: bytes) -> str:
        if nav.legacy:
            return '/'+''.join(chr(v) if 33 <= v <= 126 and v not in b'#()<>[]{}/%' else f'#{v:02X}' for v in key)
        return f'<{key.hex()}>'

    if nav.destinations:
        names = []
        for key, page, mode, coords in nav.destinations:
            checkpoint()
            names.append(f'{key_token(key)} {array(page, mode, coords)}')
        if nav.legacy:
            pdf.xref_set_key(catalog, 'Dests', '<<'+' '.join(names)+'>>')
        else:
            pdf.xref_set_key(catalog, 'Names', '<</Dests <</Names ['+' '.join(names)+']>>>>')
    if not nav.entries:
        return
    children: dict[int, list[int]] = {}
    refs = {-1: pdf.get_new_xref()}
    for i, entry in enumerate(nav.entries):
        checkpoint()
        refs[i] = pdf.get_new_xref()
        children.setdefault(entry.parent, []).append(i)

    def ref(index: int) -> str:
        return f'{refs[index]} 0 R'

    def bounds(index: int) -> str:
        group = children.get(index)
        return f'/First {ref(group[0])} /Last {ref(group[-1])}' if group else ''

    visible = sum(1+max(0, nav.entries[i].count) for i in children[-1])
    pdf.update_object(refs[-1], f'<</Type /Outlines /Count {visible} {bounds(-1)}>>')
    for i, entry in enumerate(nav.entries):
        checkpoint()
        group = children[entry.parent]
        links = [bounds(i), f'/Parent {ref(entry.parent)}']
        if entry.order:
            links.append('/Prev '+ref(group[entry.order-1]))
        if entry.order+1 < len(group):
            links.append('/Next '+ref(group[entry.order+1]))
        if entry.count:
            links.append(f'/Count {entry.count}')
        if entry.flags:
            links.append(f'/F {entry.flags}')
        if entry.color:
            links.append('/C ['+' '.join(format(Decimal(str(v)), 'f') for v in entry.color)+']')
        dest = key_token(entry.name) if entry.name else array(entry.page, entry.mode, entry.args)
        target = f'/A <</S /GoTo /D {dest}>>' if entry.action else f'/Dest {dest}'
        pdf.update_object(refs[i], f'<</Title <{entry.title.hex()}> {target} {" ".join(links)}>>')
    pdf.xref_set_key(catalog, 'Outlines', ref(-1))
