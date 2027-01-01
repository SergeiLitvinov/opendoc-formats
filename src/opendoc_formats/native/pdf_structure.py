"""Cross-check structure elements, marked paint ranges and the reverse ParentTree."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any

from opendoc_formats.native.pdf_structure_attributes import AttributeReader, Attributes
from opendoc_formats.native.pdf_syntax import Name, Reference
from opendoc_formats.support.cancellation import checkpoint


@dataclass(frozen=True)
class Span:
    tag: str
    mcid: int
    start: int
    end: int
    inside_text: bool
    name: str | None
    strings: tuple[tuple[str, bytes], ...]
    property_kind: str | None = None

    def canonical(self) -> tuple[Any, ...]:
        original = (self.tag, self.mcid, self.start, self.end)
        if self.property_kind:
            return (*original, self.inside_text, self.name, self.strings, self.property_kind)
        if not (self.inside_text or self.name or self.strings):
            return original
        return (*original, self.inside_text, self.name, self.strings)


def properties(value: Any) -> tuple[int, tuple[tuple[str, bytes], ...]]:
    require(isinstance(value, dict) and value and set(value) <= {'MCID', 'ActualText', 'Alt', 'Lang', 'E'})
    identifier = value.get('MCID', -1)
    if 'MCID' in value:
        require(type(identifier) is int and 0 <= identifier < 2**31)
    attrs = tuple((k, value[k]) for k in ('ActualText', 'Alt', 'Lang', 'E') if k in value)
    require(all(isinstance(data, bytes) and len(data) <= 65536 for _, data in attrs))
    return identifier, attrs


ROLES = frozenset(('Document Part Art Sect Div BlockQuote Caption TOC TOCI Index NonStruct Private '
                   'P H H1 H2 H3 H4 H5 H6 L LI Lbl LBody Table TR TH TD THead TBody TFoot '
                   'Span Quote Note Reference BibEntry Code Link Annot Ruby RB RT RP Warichu WT WP '
                   'Figure Formula Form').split())


@dataclass(frozen=True)
class Element:
    role: str
    page: int | None
    # Child element index, page-local integer MCID, or explicit page-content reference.
    kids: tuple[tuple[str, int, int | None], ...]
    strings: tuple[tuple[str, bytes], ...]
    attributes: Attributes | None


@dataclass(frozen=True)
class Structure:
    roots: tuple[int, ...]
    elements: tuple[Element, ...]
    keys: tuple[int | None, ...]
    spans: tuple[tuple[Span, ...], ...]
    next_key: int | None
    language: bytes | None
    roles: tuple[tuple[str, str], ...]
    classes: dict[str, Any]
    user_properties: bool | None

    def digest(self) -> str:
        payload = asdict(self)
        payload['spans'] = [[span.canonical() for span in page] for page in self.spans]
        if self.user_properties is None:
            del payload['user_properties']
        if not self.classes:
            del payload['classes']
        for element in payload['elements']:
            if element['attributes'] is None:
                del element['attributes']
        if not self.roles:
            del payload['roles']
        data = json.dumps(payload, default=bytes.hex, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(data.encode('ascii')).hexdigest()


def require(condition: object) -> None:
    if not condition:
        raise ValueError('Unverified PDF structure tree')


def _role_map(objects: dict[Reference, Any], value: Any, depth: int, maximum: int) -> dict[str, str]:
    if isinstance(value, Reference):
        value = objects[value]
    require(isinstance(value, dict) and len(value) <= maximum)
    roles: dict[str, str] = {}
    for key, target in value.items():
        checkpoint()
        require(key not in ROLES and key != 'Artifact' and 0 < len(key) <= 127 and chr(0) not in key)
        require(isinstance(target, Name))
        roles[key] = target.value

    # Verify unused aliases too. Memoize distances so shared tails count toward depth.
    distances = dict.fromkeys(ROLES, 0)
    for key in roles:
        trail: dict[str, None] = {}
        while key not in distances:
            checkpoint()
            require(key in roles and key not in trail and len(trail) < depth)
            trail[key] = None
            key = roles[key]
        distance = distances[key]
        require(distance + len(trail) <= depth)
        for alias in reversed(trail):
            distance += 1
            distances[alias] = distance
    return roles


def _verify_ids(objects: dict[Reference, Any], tree: dict[str, Any], ids: dict[bytes, Reference],
                attributes: AttributeReader, depth: int) -> None:
    require(all(key in ids for key in attributes.headers))
    if 'IDTree' not in tree:
        require(not ids)
        return
    require(ids)
    seen: set[Reference] = set()
    order = iter(sorted(ids))

    def visit(branch: Reference, level: int) -> tuple[bytes, bytes]:
        attributes.spend(1)
        require(isinstance(branch, Reference) and level <= min(depth, 48) and branch not in seen)
        seen.add(branch)
        node = objects[branch]
        field = 'Kids' if 'Kids' in node else 'Names'
        require(set(node) == ({field, 'Limits'} if level > 1 else {field}))
        values = attributes.resolve(node[field])
        require(isinstance(values, list) and values)
        attributes.spend(len(values))
        if field == 'Kids':
            bounds = [visit(child, level + 1) for child in values]
            first, last = bounds[0][0], bounds[-1][1]
        else:
            require(len(values) % 2 == 0)
            for i in range(0, len(values), 2):
                checkpoint()
                key = values[i]
                require(isinstance(key, bytes) and key == next(order, None) and ids[key] == values[i+1])
            first, last = values[0], values[-2]
        if level > 1:
            require(attributes.resolve(node['Limits']) == [first, last])
        return first, last

    visit(tree['IDTree'], 1)
    require(next(order, None) is None)


def read_structure(objects: dict[Reference, Any], catalog: dict[str, Any], pages: list[Reference],
                   spans: list[list[Span]], depth: int, maximum: int) -> Structure:
    root = catalog['StructTreeRoot']
    require(isinstance(root, Reference))
    tree = objects[root]
    require(tree['Type'] == Name('StructTreeRoot') and set(tree) <= {
        'Type', 'K', 'ParentTree', 'ParentTreeNextKey', 'RoleMap', 'ClassMap', 'IDTree'})
    roles = _role_map(objects, tree.get('RoleMap', {}), depth, maximum)
    allowed = ROLES.union(roles)
    maximum -= len(roles) + sum(map(len, spans))
    require(maximum > 0)
    attributes = AttributeReader(objects, tree, maximum)
    info = catalog['MarkInfo']
    if isinstance(info, Reference):
        info = objects[info]
    require(isinstance(info, dict) and set(info) <= {'Marked', 'UserProperties'} and info['Marked'] is True)
    require('UserProperties' not in info or type(info['UserProperties']) is bool)
    language = catalog.get('Lang')
    require('Lang' not in catalog or isinstance(language, bytes))
    numbers = {ref: i for i, ref in enumerate(pages)}
    require(len(numbers) == len(pages))
    keys = []
    owners: dict[int, int] = {}
    marked: set[tuple[int, int]] = set()
    for i, page in enumerate(pages):
        checkpoint()
        key = objects[page].get('StructParents')
        if 'StructParents' in objects[page]:
            require(type(key) is int and 0 <= key < 2**31 and key not in owners)
            owners[key] = i
        keys.append(key)
        for span in spans[i]:
            tag, mcid = span.tag, span.mcid
            require(tag in allowed or (tag == 'Artifact' and mcid == -1))
            if mcid >= 0:
                require(key is not None and (i, mcid) not in marked)
                marked.add((i, mcid))
    require(marked)
    refs: dict[Reference, int] = {}
    nodes: dict[int, Element] = {}
    ids: dict[bytes, Reference] = {}
    headings: set[tuple[int, bytes]] = set()
    resolved = {name: name for name in ROLES}

    def standard(name: str) -> str:
        trail = []
        while name not in resolved:
            trail.append(name)
            name = roles[name]
        for alias in trail:
            resolved[alias] = resolved[name]
        return resolved[name]

    links: dict[tuple[int, int], Reference] = {}

    def visit(ref: Reference, parent: Reference, level: int, table: int | None) -> int:
        checkpoint()
        require(isinstance(ref, Reference) and ref not in refs and level <= min(depth, 48) and len(refs) < maximum)
        pos = refs[ref] = len(refs)
        entry = objects[ref]
        require(entry.get('Type', Name('StructElem')) == Name('StructElem')
                and entry['P'] == parent and isinstance(entry['S'], Name))
        require(entry['S'].value in allowed and set(entry) <= {
            'Type', 'S', 'P', 'Pg', 'K', 'Alt', 'Lang', 'T', 'ActualText', 'A', 'C', 'R', 'ID'})
        role = standard(entry['S'].value)
        if role == 'Table':
            table = pos
        description = attributes.read(entry)
        attributes.check_context(description, table, role)
        if 'ID' in entry:
            key_id = entry['ID']
            require(isinstance(key_id, bytes) and 0 < len(key_id) <= 1024 and key_id not in ids)
            ids[key_id] = ref
            if role == 'TH' and table is not None:
                headings.add((table, key_id))
        attrs = tuple((k, entry[k]) for k in ('Alt', 'Lang', 'T', 'ActualText', 'ID') if k in entry)
        require(all(isinstance(value, bytes) for _, value in attrs))
        page = numbers[entry['Pg']] if 'Pg' in entry else None
        kids = entry['K'] if isinstance(entry['K'], list) else [entry['K']]
        require(kids)
        ordered: list[tuple[str, int, int | None]] = []
        for kid in kids:
            checkpoint()
            value = objects[kid] if isinstance(kid, Reference) else kid
            if isinstance(value, dict) and value.get('Type') == Name('MCR'):
                require(set(value) <= {'Type', 'Pg', 'MCID'} and type(value['MCID']) is int)
                origin = numbers[value['Pg']] if 'Pg' in value else page
                kind, identifier = ('MCR' if 'Pg' in value else 'local-MCR'), value['MCID']
            elif type(kid) is int:
                kind, identifier, origin = 'MCID', kid, page
            else:
                ordered.append(('child', visit(kid, ref, level+1, table), None))
                continue
            if origin is None:
                raise ValueError('Missing PDF structure page')
            pair = (origin, identifier)
            require(pair in marked and pair not in links)
            links[pair] = ref
            ordered.append((kind, identifier, origin))
        nodes[pos] = Element(entry['S'].value, page, tuple(ordered), attrs, description)
        return pos

    top = tree['K'] if isinstance(tree['K'], list) else [tree['K']]
    roots = tuple(visit(ref, root, 1, None) for ref in top)
    require(attributes.header_links <= headings)
    require(not attributes.has_properties or info.get('UserProperties') is True)
    require(links.keys() == marked)
    _verify_ids(objects, tree, ids, attributes, depth)
    # Flatten the number tree only after verifying every declared interval.
    branches: set[Reference] = set()
    nums: list[Any] = []

    def collect(branch: Reference, level: int) -> None:
        checkpoint()
        require(isinstance(branch, Reference) and branch not in branches and level <= min(depth, 48))
        require(len(branches) + len(refs) < maximum)
        branches.add(branch)
        node = objects[branch]
        field = 'Kids' if 'Kids' in node else 'Nums'
        require(set(node) == ({field, 'Limits'} if level > 1 else {field}))
        values = node[field]
        require(isinstance(values, list) and values)
        start = len(nums)
        if field == 'Kids':
            for child in values:
                collect(child, level + 1)
        else:
            require(len(values) % 2 == 0 and start + len(values) <= 2 * len(owners))
            nums.extend(values)
        if level > 1:
            bounds = node['Limits']
            require(isinstance(bounds, list) and all(type(n) is int for n in bounds)
                    and bounds == [nums[start], nums[-2]])

    collect(tree['ParentTree'], 1)
    require(len(nums) == 2*len(owners))
    remaining = attributes.remaining - len(branches) - len(refs)
    for i, key in enumerate(sorted(owners)):
        checkpoint()
        require(type(nums[2*i]) is int and nums[2*i] == key)
        array = nums[2*i+1]
        if isinstance(array, Reference):
            array = objects[array]
        require(isinstance(array, list) and 0 < len(array) <= remaining)
        remaining -= len(array)
        for mcid, target in enumerate(array):
            checkpoint()
            require(target == links.pop((owners[key], mcid), None))
        require(array[-1] is not None)
    require(not links)
    next_key = tree.get('ParentTreeNextKey')
    if 'ParentTreeNextKey' in tree:
        require(type(next_key) is int and max(owners) < next_key <= 2**31)
    return Structure(roots, tuple(nodes[i] for i in range(len(nodes))), tuple(keys),
                     tuple(map(tuple, spans)), next_key, language, tuple(sorted(roles.items())), attributes.classes,
                     info.get('UserProperties'))
