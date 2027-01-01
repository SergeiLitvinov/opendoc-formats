"""Normalize inert page destinations and number ranges independently of object numbers."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.native.pdf_syntax import Name, Reference
from opendoc_formats.support.cancellation import checkpoint


def _check(ok: object) -> None:
    if not ok:
        raise RevisionError('PDF navigation: unsupported or inconsistent page tree, outline or labels')


def page_order(objects: dict[Reference, Any], root: Reference, depth: int) -> dict[Reference, dict[str, Any]]:
    pages: dict[Reference, dict[str, Any]] = {}
    seen: set[Reference] = set()
    inherited = {'Resources', 'MediaBox', 'CropBox', 'Rotate'}

    def walk(ref: Reference, parent: Reference | None, level: int, defaults: dict[str, Any]) -> None:
        checkpoint()
        _check(isinstance(ref, Reference) and ref not in seen and level <= min(64, depth))
        seen.add(ref)
        node = objects[ref]
        _check(isinstance(node, dict) and node.get('Parent') == parent)
        if node.get('Type') == Name('Page'):
            _check(parent and len(pages) < 1024)
            pages[ref] = defaults | node
            return
        _check(node.get('Type') == Name('Pages') and set(node) <= {'Type', 'Kids', 'Count', 'Parent'} | inherited
               and type(node['Count']) is int and 0 < node['Count'] <= 1024)
        defaults = defaults | {k: node[k] for k in inherited if k in node and node[k] is not None}
        kids = node['Kids']
        if isinstance(kids, Reference):
            kids = objects[kids]
        _check(isinstance(kids, list) and 0 < len(kids) <= node['Count'])
        start = len(pages)
        for child in kids:
            walk(child, ref, level+1, defaults)
        _check(len(pages)-start == node['Count'])

    walk(root, None, 0, {})
    return pages


def _label_pairs(objects: dict[Reference, Any], root: Any, depth: int, maximum: int) -> list[Any]:
    """Validate child Limits against actual keys before flattening the number tree."""
    result: list[Any] = []
    seen: set[Reference] = set()

    def visit(node: Any, level: int) -> None:
        checkpoint()
        _check(level <= min(64, depth))
        if isinstance(node, Reference):
            _check(node not in seen and len(seen) < maximum)
            seen.add(node)
            node = objects[node]
        _check(isinstance(node, dict) and set(node) <= {'Kids', 'Nums', 'Limits'}
               and ('Kids' in node) != ('Nums' in node))
        start = len(result)
        values = node.get('Kids', node.get('Nums'))
        if isinstance(values, Reference):
            values = objects[values]
        _check(isinstance(values, list) and values)
        if 'Kids' in node:
            for child in values:
                _check(isinstance(child, Reference))
                visit(child, level+1)
        else:
            _check(len(values)%2 == 0 and start+len(values) <= 2*min(maximum, 1024))
            result.extend(values)
        if level or 'Limits' in node:
            bounds = node.get('Limits')
            _check(isinstance(bounds, list) and all(type(v) is int for v in bounds)
                   and bounds == [result[start], result[-2]])

    visit(root, 0)
    return result


@dataclass(frozen=True)
class Bookmark:
    parent: int
    order: int
    title: bytes
    page: int
    mode: str
    args: tuple[float | None, ...]
    count: int
    action: bool
    owner: int = field(default=0, compare=False)
    name: bytes | None = None
    flags: int = 0
    color: tuple[float, ...] = ()


@dataclass(frozen=True)
class Navigation:
    mode: str | None
    entries: tuple[Bookmark, ...]
    labels: tuple[tuple[int, str | None, bytes | None, int], ...]
    destinations: tuple[tuple[bytes, int, str, tuple[float | None, ...]], ...] = ()
    legacy: bool = False


def navigation(objects: dict[Reference, Any], catalog: dict[str, Any], pages: list[Reference],
               depth: int, maximum: int) -> Navigation:
    indices = {ref: i for i, ref in enumerate(pages)}
    entries: list[Bookmark] = []
    seen: set[Reference] = set()
    sizes = {'XYZ': 3, 'Fit': 0, 'FitB': 0, 'FitH': 1, 'FitV': 1, 'FitBH': 1, 'FitBV': 1, 'FitR': 4}
    mode = catalog.get('PageMode')
    _check(mode in (None, Name('UseOutlines'), Name('UseNone')))

    def resolve(value: Any) -> Any:
        return objects[value] if isinstance(value, Reference) else value

    def destination(dest: Any) -> tuple[int, str, tuple[float | None, ...]]:
        dest = resolve(dest)
        _check(isinstance(dest, list) and len(dest) >= 2 and isinstance(dest[0], Reference)
               and dest[0] in indices and isinstance(dest[1], Name) and sizes.get(dest[1].value) == len(dest)-2)
        kind = dest[1].value
        args = tuple(dest[2:])
        _check(all(v is None or (type(v) in (int, float) and math.isfinite(v) and abs(v) <= 1e6) for v in args))
        if kind == 'FitR':
            _check(None not in args and args[0] < args[2] and args[1] < args[3])
        if kind == 'XYZ':
            _check(args[2] is None or args[2] >= 0)
        return indices[dest[0]], kind, args

    names: dict[bytes, tuple[int, str, tuple[float | None, ...]]] = {}
    keys: list[bytes] = []
    last_name = b''

    def name_tree(node: Any, level: int) -> None:
        nonlocal last_name
        checkpoint()
        _check(level <= min(64, depth))
        if isinstance(node, Reference):
            _check(node not in seen and len(seen) < maximum)
            seen.add(node)
        node = resolve(node)
        _check(isinstance(node, dict) and set(node) <= {'Names', 'Kids', 'Limits'}
               and ('Names' in node) != ('Kids' in node))
        values = resolve(node.get('Kids', node.get('Names')))
        _check(isinstance(values, list) and values)
        before = len(names)
        if 'Kids' in node:
            for child in values:
                _check(isinstance(child, Reference))
                name_tree(child, level+1)
        else:
            _check(len(values)%2 == 0 and before+len(values)//2 <= min(maximum, 10000))
            for i in range(0, len(values), 2):
                checkpoint()
                key, value = values[i], resolve(values[i+1])
                _check(isinstance(key, bytes) and last_name < key and len(key) <= 1024 and b'\x00' not in key)
                if isinstance(value, dict):
                    _check(set(value) == {'D'})
                    value = value['D']
                names[key] = destination(value)
                keys.append(key)
                last_name = key
        if level or 'Limits' in node:
            _check(node.get('Limits') == [keys[before], last_name])

    legacy = catalog.get('Dests') is not None
    if legacy:
        table = resolve(catalog['Dests'])
        _check(catalog.get('Names') is None and isinstance(table, dict) and 0 < len(table) <= min(10000, maximum))
        for alias in sorted(table):
            checkpoint()
            key = alias.encode('latin1')
            _check(0 < len(key) <= 127 and b'\x00' not in key)
            value = resolve(table[alias])
            if isinstance(value, dict):
                _check(set(value) == {'D'})
                value = value['D']
            names[key] = destination(value)
    elif catalog.get('Names') is not None:
        table = resolve(catalog['Names'])
        _check(isinstance(table, dict) and set(table) == {'Dests'})
        name_tree(table['Dests'], 0)

    def children(owner: Reference, parent: int, level: int) -> int:
        node = objects[owner]
        _check(('First' in node) == ('Last' in node)
               and all(isinstance(node[k], Reference) for k in ('First', 'Last', 'Next', 'Prev') if k in node))
        current = node.get('First')
        previous = None
        visible = order = 0
        while current is not None:
            checkpoint()
            _check(level <= min(depth, 64) and len(entries) < min(maximum, 10000)
                   and isinstance(current, Reference) and current not in seen)
            seen.add(current)
            item = objects[current]
            _check(isinstance(item, dict) and item.get('Type', Name('Outline')) == Name('Outline')
                   and set(item) <= {'Type', 'Title', 'Parent', 'Prev', 'Next', 'First', 'Last', 'Count', 'Dest', 'A',
                                     'F', 'C'}
                   and ('Dest' in item) != ('A' in item)
                   and item.get('Parent') == owner and item.get('Prev') == previous
                   and isinstance(item['Title'], bytes) and 0 < len(item['Title']) <= 65536)
            if 'A' in item:
                action = item['A']
                if isinstance(action, Reference):
                    action = objects[action]
                _check(isinstance(action, dict) and set(action) == {'S', 'D'} and action['S'] == Name('GoTo'))
                dest = action['D']
            else:
                dest = item['Dest']
            name: bytes | None
            if legacy and isinstance(dest, Name):
                name = dest.value.encode('latin1')
            else:
                name = dest if not legacy and isinstance(dest, bytes) else None
            _check(name is None or name in names)
            page, kind, args = names[name] if name is not None else destination(dest)
            count = item.get('Count', 0)
            flags = item.get('F', 0)
            color = item.get('C', [])
            _check(type(count) is int and type(flags) is int and 0 <= flags <= 3 and isinstance(color, list)
                   and ('C' not in item or len(color) == 3)
                   and all(type(v) in (int, float) and 0 <= v <= 1 for v in color))
            index = len(entries)
            entries.append(Bookmark(parent, order, item['Title'], page, kind, args, count, 'A' in item,
                                    current.object, name, flags, tuple(color)))
            _check(children(current, index, level+1) == abs(count))
            visible += 1+max(count, 0)
            order += 1
            previous, current = current, item.get('Next')
        _check(previous == node.get('Last'))
        return visible

    if 'Outlines' in catalog:
        root = catalog['Outlines']
        _check(isinstance(root, Reference))
        tree = objects[root]
        _check(isinstance(tree, dict) and set(tree) <= {'Type', 'Count', 'First', 'Last'}
               and tree.get('Type', Name('Outlines')) == Name('Outlines'))
        visible = children(root, -1, 1)
        _check(visible and type(tree.get('Count', visible)) is int and tree.get('Count', visible) == visible)

    labels = []
    if 'PageLabels' in catalog:
        nums = _label_pairs(objects, catalog['PageLabels'], depth, maximum)
        _check(isinstance(nums, list) and 0 < len(nums) <= 2*min(maximum, len(pages))
               and len(nums)%2 == 0 and nums[0] == 0)
        last = -1
        for i in range(0, len(nums), 2):
            checkpoint()
            start, spec = nums[i:i+2]
            if isinstance(spec, Reference):
                spec = objects[spec]
            _check(type(start) is int and last < start < len(pages)
                   and isinstance(spec, dict) and set(spec) <= {'P', 'S', 'St'})
            prefix, style, number = spec.get('P'), spec.get('S'), spec.get('St', 1)
            _check(('P' not in spec or isinstance(prefix, bytes) and len(prefix) <= 4096)
                   and ('S' not in spec or isinstance(style, Name) and style.value in ('D', 'R', 'r', 'A', 'a'))
                   and ('St' not in spec or style is not None)
                   and type(number) is int and 0 < number <= (1000000 if style == Name('D') else 10000))
            labels.append((start, style.value if style else None, prefix, number))
            last = start
    return Navigation(mode.value if mode else None, tuple(entries), tuple(labels),
                      tuple((key, *value) for key, value in names.items()), legacy)
