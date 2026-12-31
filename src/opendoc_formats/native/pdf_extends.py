"""Revision-specific ObjStm collections and physical ownership without member inheritance."""

from __future__ import annotations

import re
from collections import deque
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError
from opendoc_formats.native.pdf_syntax import Name, Parser, Reference, SyntaxBudget
from opendoc_formats.native.pdf_xref_state import resolve_xrefs
from opendoc_formats.support.cancellation import checkpoint

if TYPE_CHECKING:
    from opendoc_formats.anatomy import BinaryItem
    from opendoc_formats.native.pdf_source_integers import SourceIntegers

Key = tuple[int, int, int]
Node = tuple[Key, int]

_EXTENDS = re.compile(rb'/(?:E|#45)(?:x|#78)(?:t|#74)(?:e|#65)(?:n|#6[eE])(?:d|#64)(?:s|#73)')


def additional_collections(data: bytes, sections: list[dict[str, Any]], known: set[Key],
                           budget: SyntaxBudget, window: int) -> set[Key]:
    """Find ObjStm declarations with no type-2 users in any revision."""
    # A marker merely narrows the dictionary probes. Only indexed headers can
    # become candidates, and the sequential inventory still has to prove them.
    found: set[Key] = set()
    if not _EXTENDS.search(data):
        return found
    indexed: dict[int, set[int]] = {}
    for section in sections:
        for entry in section['entries']:
            checkpoint()
            if entry.get('entry_type', 1) != 1 or not entry['in_use'] or entry['generation'] != 0:
                continue
            at = entry['offset_or_next_free']
            if 0 < at < len(data):
                indexed.setdefault(at, set()).add(entry['object'])
    stop = len(data)
    for at in sorted(indexed, reverse=True):
        checkpoint()
        limit, stop = min(stop, at+window), at
        if not _EXTENDS.search(data, at, limit):
            continue
        parser = Parser(data, at, window, budget, stop=limit)
        try:
            first = parser.take('integer')
            key = first.value, 0, at
            if (first.start != at or first.value not in indexed[at] or key in known
                    or parser.take('integer').value != 0 or parser.take().value != b'obj'
                    or parser.peek().kind != '<<'):
                continue
            value = parser.value()
            if (value.get('Type') == Name('ObjStm') and isinstance(value.get('Extends'), Reference)
                    and parser.take().value == b'stream'):
                found.add(key)
        except InvalidDocumentError:
            # An unrelated malformed object containing marker bytes is not a declaration.
            continue
    return found


def confirm_collections(links: list[tuple[str, dict[str, Any]]],
                        indexes: dict[int, dict[int, dict[str, Any]]], containers: dict[str, BinaryItem],
                        integers: SourceIntegers, assessments: dict[tuple[str, int], dict[str, Any]],
                        owner: Callable[[str, int, int], int | None], work: Callable[[], None],
                        reserve: Callable[[], None]) -> list[dict[str, Any]]:
    """Prove individual endpoints, independently of graph validity and type-2 membership."""
    rows = []
    for scope, edge in links:
        work()
        reserve()
        row = dict(edge, scope=scope, source_revision_xref=None, target_revision_xref=None,
                   resolution_status=edge['status'])
        rows.append(row)
        if 'primary_xref' not in edge:
            continue
        primary = integers.primary_for(edge['primary_xref'])
        row['primary_xref'] = primary
        for side in ('source', 'target'):
            work()
            if side+'_offset' not in edge or (side == 'target' and edge['status'] != 'matched-declared-extends'):
                continue
            number, generation, offset = edge[side+'_object'], edge[side+'_generation'], edge[side+'_offset']
            entry = indexes[primary].get(number)
            if (not entry or entry['state'] != 'uncompressed' or entry['generation'] != generation
                    or entry['offset'] != offset or (side == 'target' and entry['xref_offset'] != edge['target_xref'])):
                row[side+'_status'] = 'shadowed-record'
                continue
            row[side+'_xref'] = entry['xref_offset']
            locator = integers.view((number, generation, offset), primary)
            item = containers.get(locator)
            if item is None or item.kind != 'pdf-object-stream':
                row[side+'_status'] = 'unconfirmed-container'
                continue
            assessment = assessments.get((locator, primary))
            if assessment:
                row[side+'_parameters'] = assessment
                if assessment['status'] != 'matched-decoded-parameters':
                    row[side+'_status'] = assessment['status']
                    continue
            revision = owner(locator, entry['xref_offset'], primary)
            row[side+'_revision_xref'] = revision
            row[side+'_status'] = 'confirmed' if revision is not None else 'unconfirmed-revision'
            if revision is not None:
                row[side+'_locator'] = locator
                row[side+'_sha256'] = item.sha256
                row[side+'_inherited'] = revision != primary
        if row['source_revision_xref'] is None:
            row['resolution_status'] = 'unconfirmed-source'
        elif edge['status'] == 'matched-declared-extends':
            if row['target_revision_xref'] is None:
                row['resolution_status'] = 'unconfirmed-target'
            else:
                row.update(ownership_proven=True, object_resolved=not edge['in_cycle'],
                           resolution_status='cycle' if edge['in_cycle'] else 'resolved-containers')
    return rows


def collection_members(rows: list[dict[str, Any]], indexes: dict[int, dict[int, dict[str, Any]]],
                       slots: dict[tuple[str, int], BinaryItem], revisions: dict[int, Any], aliases: dict[int, int],
                       work: Callable[[], None], reserve: Callable[[], None]) -> list[dict[str, Any]]:
    """A member belongs physically to its stream. Only its own type-2 entry can select it."""
    seen = set()
    members = []
    for row in rows:
        work()
        for side in ('source', 'target'):
            locator = row.get(side+'_locator')
            if locator is None:
                continue
            primary = row['primary_xref']
            if (locator, primary) in seen:
                continue
            seen.add((locator, primary))
            number = row[side+'_object']
            slot = 0
            while (locator, slot) in slots:
                work()
                reserve()
                item = slots[locator, slot]
                details = dict(item.details)
                entry = indexes[primary].get(details['object'])
                member = {'primary_xref': primary, 'revision_xref': row[side+'_revision_xref'],
                          'container_locator': locator, 'object_stream': number, 'index': slot,
                          'object': details['object'], 'member_locator': item.locator, 'sha256': item.sha256,
                          'decoded_start': details['decoded_start'], 'decoded_end': details['decoded_end'],
                          'ownership_proven': True, 'object_resolved': False, 'status': 'no-record'}
                if entry:
                    declared = entry['xref_offset']
                    revision = aliases.get(declared, declared)
                    member.update(reference_xref=declared, reference_state=entry['state'])
                    if revision not in revisions or revision > primary:
                        member['status'] = 'unconfirmed-reference-revision'
                    elif entry['state'] != 'compressed':
                        member['status'] = 'not-compressed'
                    elif entry['object_stream'] != number or entry['index'] != slot:
                        member['status'] = 'different-slot'
                    else:
                        member.update(status='selected-member', object_resolved=True)
                members.append(member)
                slot += 1
    return members


def discover_current_extends(data: bytes, sections: list[dict[str, Any]], candidates: dict[Key, set[int]],
                             budget: SyntaxBudget, maximum: int, window: int, *,
                             declarations: set[Key],
                             primary: int | None = None) -> dict[str, Any]:
    """Project current compressed-reference roots separately from historical declarations."""
    current = sections[0]['offset'] if primary is None else primary
    records = resolve_xrefs(sections, current, maximum, budget=budget)['effective_xref_entries']
    used = len(records)
    index = {record['object']: record for record in records}
    roots = []
    selected: dict[Key, set[int]] = {}
    for record in records:
        checkpoint()
        budget.tokens += 1
        if budget.tokens > budget.maximum:
            raise ResourceLimitError('pdf:current-Extends: max_pdf_tokens exceeded')
        if record['state'] == 'uncompressed':
            identity = record['object'], record['generation'], record['offset']
            # A selected ObjStm can outlive every type-2 entry using it.
            if identity in declarations:
                selected.setdefault(identity, set()).add(current)
        if record['state'] != 'compressed':
            continue
        if used >= maximum:
            raise ResourceLimitError('pdf:current-Extends: max_items exceeded by roots')
        used += 1
        row: dict[str, Any] = {'object': record['object'], 'object_stream': record['object_stream'],
                              'index': record['index'], 'context_xref': current, 'reference_xref': record['xref_offset'],
                              'reference_record_range': record['record_range'],
                              'ownership_proven': False, 'object_resolved': False}
        roots.append(row)
        container = index.get(record['object_stream'])
        if container is not None:
            row.update(container_xref=container['xref_offset'], container_record_range=container['record_range'],
                       container_state=container['state'], container_generation=container['generation'])
        if container is None or container['state'] in ('free', 'unknown-null'):
            row['status'] = 'missing-container'
            continue
        if container['state'] != 'uncompressed':
            row['status'] = 'container-not-uncompressed'
            continue
        if container['generation'] != 0:
            row['status'] = 'nonzero-container-generation'
            continue
        key = record['object_stream'], 0, container['offset']
        row.update(status='selected-container', container_offset=container['offset'], container_xref=container['xref_offset'])
        selected.setdefault(key, set()).add(current)
    profiles: dict[Key, bool] = {}
    result = discover_extends(data, sections, selected, budget, maximum-used, window, profiles=profiles)
    for row in roots:
        checkpoint()
        if row['status'] == 'selected-container' and not profiles[(row['object_stream'], 0, row['container_offset'])]:
            row['status'] = 'container-not-object-stream'
    for key, contexts in selected.items():
        checkpoint()
        candidates.setdefault(key, set()).update(contexts)
    valid = result['object_stream_extends_dag_valid']
    if valid is not False and any(row['status'] != 'selected-container' for row in roots):
        valid = None
    return {'object_stream_current_extends_assessed': True, 'object_stream_current_extends_xref': current,
            'object_stream_current_extends_roots': roots,
            'object_stream_current_extends_links': result['object_stream_extends_links'],
            'object_stream_current_extends_dag_valid': valid,
            'object_stream_current_extends_work_items': used+result['object_stream_extends_work_items']}


def discover_extends(data: bytes, sections: list[dict[str, Any]], candidates: dict[Key, set[int]],
                     budget: SyntaxBudget, maximum: int, window: int, *,
                     profiles: dict[Key, bool] | None = None) -> dict[str, Any]:
    """Expand physical candidates before decoding, so all declared scalar contexts are validated together."""
    used = 0

    def work(*, item: bool = False) -> None:
        nonlocal used
        checkpoint()
        budget.tokens += 1
        if budget.tokens > budget.maximum:
            raise ResourceLimitError('pdf:Extends: max_pdf_tokens exceeded')
        if item:
            if used >= maximum:
                raise ResourceLimitError('pdf:Extends: max_items exceeded')
            used += 1

    parents: dict[int, set[int]] = {}
    by_offset = {}
    for section in sections:
        work()
        by_offset[section['offset']] = section
        if section['xref_stream'] is not None:
            parents.setdefault(section['xref_stream'], set()).add(section['offset'])
    primaries = set()
    offset = sections[0]['offset'] if sections else None
    while offset is not None and offset not in primaries:
        work()
        primaries.add(offset)
        offset = by_offset[offset]['prev']
    pending = deque((key, context) for key in sorted(candidates) for context in sorted(candidates[key]))
    visited: set[Node] = set()
    dictionaries: dict[Key, tuple[bool, Reference | None]] = {}
    indexes: dict[int, dict[int, dict[str, Any]]] = {}
    rows = []
    edges: dict[Node, Node] = {}
    row_by_node = {}
    while pending:
        node = pending.popleft()
        if node in visited:
            continue
        work(item=True)
        visited.add(node)
        key, context = node
        number, generation, offset = key
        location = f'pdf:source-objstm={offset}: '
        if key not in dictionaries:
            if not 0 <= offset < len(data):
                raise InvalidDocumentError(location+'container offset outside source')
            parser = Parser(data, offset, window, budget)
            token = parser.take('integer')
            if (token.start != offset or token.value != number or parser.take('integer').value != generation
                    or parser.take().value != b'obj'):
                raise InvalidDocumentError(location+'xref container header mismatch')
            value = parser.value()
            object_stream = isinstance(value, dict) and value.get('Type') == Name('ObjStm')
            reference = value.get('Extends') if object_stream else None
            if reference is not None and not isinstance(reference, Reference):
                raise InvalidDocumentError(location+'Extends must be an indirect reference')
            dictionaries[key] = object_stream, reference
            if profiles is not None:
                profiles[key] = object_stream
        _, reference = dictionaries[key]
        if reference is None:
            continue
        work(item=True)
        row: dict[str, Any] = {'source_object': number, 'source_generation': generation, 'source_offset': offset,
                              'context_xref': context, 'target_object': reference.object,
                              'target_generation': reference.generation, 'ownership_proven': False,
                              'object_resolved': False, 'members_inherited': False, 'in_cycle': False}
        rows.append(row)
        row_by_node[node] = row
        owners = parents.get(context, set())
        if len(owners) > 1 or owners and context in primaries:
            row['status'] = 'ambiguous-primary-context'
            continue
        primary = next(iter(owners)) if owners else context
        row['primary_xref'] = primary
        if primary not in indexes:
            records = resolve_xrefs(sections, primary, maximum-used, budget=budget)['effective_xref_entries']
            used += len(records)
            indexes[primary] = {record['object']: record for record in records}
        entry = indexes[primary].get(reference.object)
        if entry is None or entry['state'] in ('free', 'unknown-null'):
            row['status'] = 'missing-target'
            continue
        row['target_xref'], row['target_record_range'] = entry['xref_offset'], entry['record_range']
        if entry['generation'] != reference.generation:
            row['status'] = 'generation-mismatch'
            continue
        if entry['state'] != 'uncompressed':
            row['status'] = 'target-not-uncompressed'
            continue
        if reference.generation != 0:
            row['status'] = 'nonzero-target-generation'
            continue
        target_key = reference.object, reference.generation, entry['offset']
        row['target_offset'] = entry['offset']
        row['status'] = 'pending-target-profile'
        edges[node] = target_key, context
        candidates.setdefault(target_key, set()).add(context)
        pending.append((target_key, context))
    for node, target in edges.items():
        work()
        row_by_node[node]['status'] = ('matched-declared-extends' if dictionaries[target[0]][0]
                                       else 'target-not-object-stream')
    # Each declaration has at most one outgoing edge. Iterative paths give linear cycle detection.
    finished: set[Node] = set()
    cyclic: set[Node] = set()
    for seed in edges:
        work()
        path: dict[Node, int] = {}
        node = seed
        while node in edges and node not in finished and node not in path:
            work()
            path[node] = len(path)
            node = edges[node]
        if node in path:
            cyclic.update(list(path)[path[node]:])
        finished.update(path)
    for node in cyclic:
        row_by_node[node]['in_cycle'] = True
    complete = all(row['status'] == 'matched-declared-extends' for row in rows)
    return {'object_stream_extends_declared_links_assessed': True, 'object_stream_extends_links': rows,
            'object_stream_extends_work_items': used,
            'object_stream_extends_dag_valid': False if cyclic else True if complete else None}
