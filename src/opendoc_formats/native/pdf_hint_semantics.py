"""Base-revision catalog reachability and dependency order for PDF linearization hints."""

from __future__ import annotations

from collections.abc import Callable, Container
from typing import Any

from opendoc_formats.native.pdf_syntax import _OPAQUE_STRING, Name, Reference
from opendoc_formats.support.cancellation import checkpoint

# Check C before V so a field tree can be verified against tagged widgets.
_PATHS = {'O': 'Outlines', 'A': 'Threads[*]/I', 'E': 'Names/Dests', 'I': 'Info', 'C': 'StructTreeRoot',
          'V': 'AcroForm', 'L': 'PageLabels', 'R': 'Names/Renditions'}


_FONT_KEYS = {
    'FontDescriptor', 'FontFile', 'FontFile2', 'FontFile3', 'Encoding', 'Widths', 'DescendantFonts',
    'CIDToGIDMap', 'W', 'W2', 'ToUnicode', 'CharProcs', 'Resources', 'CIDSystemInfo', 'CIDSet', 'Style',
}


def catalog_groups(report: dict[str, Any], pair: dict[str, Any], values: dict[int, Any],
                   groups: dict[int, int], containers: dict[int, dict[str, Any]], reserve: Callable[[int], None],
                   streams: Container[int]) -> None:
    """Compare physical ranges independently of catalog ownership. Never follow page back-links."""
    optional = report['optional']
    if not optional.keys() & _PATHS.keys():
        return
    owners: dict[int, int] = {}
    for info in containers.values():
        for member in info['members']:
            checkpoint()
            if member['status'] == 'matched-declared-member':
                owners[member['object']] = info['object']

    def deref(value: Any) -> Any:
        if isinstance(value, Reference):
            return values.get(value.object) if not value.generation else None
        return value

    def child(value: Any, field: str) -> Any:
        node = deref(value)
        return node.get(field) if isinstance(node, dict) else None

    catalog = deref(pair['root'])
    if not isinstance(catalog, dict) or catalog.get('Type') != Name('Catalog'):
        catalog = None
    names = child(catalog, 'Names')
    tagged: set[int] = set()
    verified: set[int] = set()
    form = deref(child(catalog, 'AcroForm'))

    def tagged_tree(root: Reference, arrays: set[int], form_range: set[int]) -> set[int]:
        structure = optional.get('C', {}).get('semantic', {})
        if not tagged or structure.get('status') != 'matched':
            return set()
        todo = [root]
        fields: set[int] = set()
        while todo:
            checkpoint()
            reserve(1)
            ref = todo.pop()
            field = deref(ref)
            if (not isinstance(ref, Reference) or not isinstance(field, dict) or ref.object in fields
                    or owners.get(ref.object, ref.object) not in verified):
                return set()
            fields.add(ref.object)
            if ref.object in tagged and 'Kids' not in field:
                continue
            # Do not hide extra dependencies of a non-terminal field behind C.
            reserve(len(field))
            for name, value in field.items():
                checkpoint()
                if name not in ('Kids', 'Parent') and isinstance(value, (Reference, dict, list)):
                    return set()
            raw_kids = field.get('Kids')
            kids = deref(raw_kids)
            if not isinstance(kids, list) or not kids:
                return set()
            if isinstance(raw_kids, Reference):
                owner = owners.get(raw_kids.object, raw_kids.object)
                if owner not in verified and owner not in form_range:
                    return set()
                arrays.add(raw_kids.object)
            reserve(len(kids))
            todo.extend(kids)
        return fields

    for key, path in _PATHS.items():
        table = optional.get(key)
        if not table or table['status'] == 'invalid':
            continue
        row = table['rows'][0]
        if table['status'] == 'mismatch':
            table['semantic'] = {'path': path, 'status': 'unconfirmed', 'issues': ['invalid-range']}
            continue
        start = row['first_object']
        reserve(row['object_count'])
        local = set(range(start, start+row['object_count']))
        roots: list[Any] = []
        packets: set[int] = set()
        linked: set[int] = set()
        structure_arrays: set[int] = set()
        issues: set[str] = set()
        reached: set[int] = set()
        xfa: Any = None
        if key == 'I':
            roots.append(pair.get('info'))
        elif key == 'V':
            field_ref = child(form, 'Fields')
            fields = deref(field_ref)
            if isinstance(fields, list):
                reserve(len(fields))
                remaining = []
                for item in fields:
                    checkpoint()
                    arrays: set[int] = set()
                    tree = tagged_tree(item, arrays, local) if isinstance(item, Reference) else set()
                    if tree:
                        linked.update(tree)
                        for array in arrays:
                            checkpoint()
                            owner = owners.get(array, array)
                            if owner in local:
                                reached.add(owner)
                            else:
                                structure_arrays.add(array)
                    else:
                        if not isinstance(item, Reference) or not isinstance(deref(item), dict):
                            issues.add('invalid-field')
                        remaining.append(item)
                if isinstance(field_ref, Reference):
                    owner = owners.get(field_ref.object, field_ref.object)
                    if owner in local:
                        reached.add(owner)
                    elif owner in verified and linked and not remaining:
                        structure_arrays.add(field_ref.object)
                    else:
                        roots.append(field_ref)
                fields = remaining
            elif isinstance(field_ref, Reference):
                fields = field_ref
            roots.append(fields)
            xfa = child(form, 'XFA')
            entries = deref(xfa)
            if isinstance(entries, list):
                reserve(len(entries))
                if not entries or len(entries) % 2:
                    issues.add('invalid-xfa-array')
                for i in range(1, len(entries), 2):
                    checkpoint()
                    packet = entries[i]
                    if (deref(entries[i-1]) is _OPAQUE_STRING and isinstance(packet, Reference)
                            and not packet.generation and packet.object in streams):
                        packets.add(packet.object)
                    else:
                        issues.add('invalid-xfa-array')
                if (isinstance(xfa, Reference) and owners.get(xfa.object, xfa.object) in verified
                        and 'invalid-xfa-array' not in issues):
                    structure_arrays.add(xfa.object)
                    xfa = entries
            elif isinstance(xfa, Reference):
                if not xfa.generation and xfa.object in streams:
                    packets.add(xfa.object)
                else:
                    issues.add('invalid-xfa-array')
            elif xfa is not None:
                issues.add('invalid-xfa-array')
        elif key == 'A':
            threads = deref(child(catalog, 'Threads'))
            if isinstance(threads, list):
                reserve(len(threads))
                for thread in threads:
                    checkpoint()
                    roots.append(child(thread, 'I'))
        elif key == 'E':
            roots.append(child(names, 'Dests'))
            if child(catalog, 'Dests') is not None:
                roots.append(child(catalog, 'Dests'))
                path = 'Dests' if roots[0] is None else 'Dests + Names/Dests'
        elif key == 'R':
            roots.append(child(names, 'Renditions'))
        else:
            roots.append(child(catalog, path))
        pending = [(root, True) for root in roots if root is not None]
        if key == 'V' and pending:
            pending.extend((form[k], False) for k in ('DR', 'CO') if k in form)
            if xfa is not None:
                pending.append((xfa, False))
        active: set[int] = set()
        leave = object()
        seen: set[int] = set()
        shared: set[int] = set()
        outside: set[int] = set()
        if not pending:
            issues.add('missing-branch')
        while pending:
            checkpoint()
            reserve(1)
            raw, top = pending.pop()
            if isinstance(raw, tuple) and raw[0] is leave:
                active.remove(raw[1])
                continue
            node = deref(raw)
            if isinstance(raw, Reference):
                number = raw.object
                if raw.generation or number not in values:
                    issues.add('unresolved-reference')
                    continue
                if number in active:
                    issues.add('cyclic-branch')
                    continue
                if number in seen:
                    continue
                seen.add(number)
                active.add(number)
                pending.append(((leave, number), False))
                if isinstance(node, dict) and (node.get('Type') in (Name('Page'), Name('Pages'), Name('Catalog'))
                                               or (node.get('Type') == Name('EmbeddedFile') and number not in packets)):
                    if top:
                        issues.add('wrong-target')
                    continue
                owner = owners.get(number, number)
                if owner in local:
                    reached.add(owner)
                elif number in groups and not top:
                    shared.add(groups[number])
                else:
                    outside.add(number)
                    continue
            if top and key == 'V' and not isinstance(node, list):
                issues.add('wrong-target')
                continue
            if top and not (isinstance(node, dict) or (key == 'V' and isinstance(node, list))):
                issues.add('wrong-target')
                continue
            if isinstance(node, list):
                reserve(len(node))
                for value in node:
                    checkpoint()
                    if isinstance(value, (Reference, dict, list)):
                        pending.append((value, False))
            elif isinstance(node, dict):
                reserve(len(node))
                for field, value in node.items():
                    checkpoint()
                    if (key == 'C' and field == 'Obj' and node.get('Type') == Name('OBJR')
                            and isinstance(value, Reference) and child(value, 'Subtype') == Name('Widget')
                            and owners.get(value.object, value.object) in local):
                        tagged.add(value.object)
                        reached.add(owners.get(value.object, value.object))
                        continue
                    if node.get('Type') in (Name('Font'), Name('FontDescriptor')) and field not in _FONT_KEYS:
                        continue
                    if field in ('Parent', 'Prev', 'Pg', 'P', 'EF', 'DestPage', 'StructParent'):
                        continue
                    if isinstance(value, (Reference, dict, list)):
                        pending.append((value, False))
        declared = set(row['shared'])
        missing = shared-declared if key in 'VCR' else set()
        unused = local-reached
        if outside or missing or issues.intersection(('wrong-target', 'invalid-field', 'invalid-xfa-array')):
            status = 'mismatch'
        elif issues or unused or declared-shared:
            status = 'partial'
        else:
            status = 'matched'
        table['semantic'] = {'path': path, 'status': status, 'issues': sorted(issues),
                             'reached_objects': sorted(reached), 'outside_objects': sorted(outside),
                             'unreached_objects': sorted(unused), 'shared_groups': sorted(shared),
                             'missing_groups': sorted(missing), 'unobserved_groups': sorted(declared-shared)}
        if key == 'C':
            table['semantic']['tagged_widgets'] = sorted(tagged)
            if status == 'matched':
                verified = reached
        if key == 'V':
            table['semantic']['structure_fields'] = sorted(linked)
            table['semantic']['structure_arrays'] = sorted(structure_arrays)
            table['semantic']['xfa_packets'] = sorted(packets)
        if status == 'mismatch':
            report['errors'].append('catalog-'+key)
            report['status'] = 'mismatch'
        elif status == 'partial' and report['status'] == 'matched':
            report['status'] = 'partial'


def loading_order(page: dict[str, Any], fractions: list[dict[str, Any]], groups: dict[int, int],
                  selected: dict[int, int], values: dict[int, Any],
                  dependencies: set[tuple[int, int]], reserve: Callable[[int], None]) -> dict[str, Any]:
    """Check declared phases against observed dependencies, without simulating a viewer."""
    before: set[int] = set()
    after: set[int] = set()
    unknown: set[int] = set()
    for fraction in fractions:
        checkpoint()
        if fraction.get('declared') not in ('before-trailing-objects', 'after-trailing-objects'):
            continue
        group = fraction['group']
        if fraction['status'] != 'non-content':
            unknown.add(group)
        elif fraction['declared'] == 'before-trailing-objects':
            before.add(group)
        else:
            after.add(group)
    trailing = page.get('trailing_objects', [])
    if not (before or after or unknown):
        return {'status': 'not-applicable', 'before': [], 'after': [], 'unconfirmed': [],
                'trailing_objects': [], 'contradictory_groups': [], 'conflicts': []}
    early = set(trailing)
    unresolved: set[int] = set()
    # A dependency needed to consume a trailing page object cannot be postponed past that object.
    for number in trailing:
        stack = [values.get(number)]
        while stack:
            checkpoint()
            node = stack.pop()
            if isinstance(node, Reference):
                if not node.generation and node.object in values:
                    dependencies.add((number, node.object))
                else:
                    unresolved.add(node.object)
            elif isinstance(node, dict):
                reserve(len(node))
                stack.extend(v for k, v in node.items() if k not in ('Parent', 'P', 'Pg', 'Metadata', 'Private'))
            elif isinstance(node, list):
                reserve(len(node))
                stack.extend(node)
    conflicts = []
    graph: dict[int, set[int]] = {}
    for source, target in dependencies:
        checkpoint()
        reserve(1)
        graph.setdefault(source, set()).add(target)
        if groups.get(source) in before:
            early.add(source)
    pending = sorted(early)
    while pending:
        checkpoint()
        source = pending.pop()
        for target in sorted(graph.get(source, ())):
            checkpoint()
            group = groups.get(target)
            if group in after:
                reserve(1)
                conflicts.append({'source': source, 'target': target, 'group': group})
            elif target not in early:
                early.add(target)
                pending.append(target)
    overlap = before & after
    if conflicts or overlap:
        status = 'conflict'
    elif unknown or unresolved or not trailing:
        status = 'unconfirmed'
    else:
        status = 'consistent'
    return {'status': status, 'before': sorted(before), 'after': sorted(after), 'unconfirmed': sorted(unknown),
            'unresolved_objects': sorted(unresolved),
            'trailing_objects': [{'object': n, 'offset': selected[n]} for n in trailing],
            'contradictory_groups': sorted(overlap), 'conflicts': sorted(conflicts, key=lambda x: (x['source'], x['target']))}
