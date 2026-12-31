"""Iterative traversal of physically confirmed PDF references, scoped by xref view."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

from opendoc_formats.errors import ResourceLimitError

Row = dict[str, Any]
Node = tuple[str, int, int, int]


def walk(roots: list[Row], children: Callable[[Row], Iterator[Row]], work: Callable[[], None],
         reserve: Callable[[], None], depth: int) -> dict[str, Any]:
    # Each source has one adjacency list per projection. Direct edges stay in
    # the original report, even when a member is reached from a different root.
    outgoing: dict[Node, list[Row]] = {}
    for row in roots:
        work()
        key = row['source_context'], row['primary_xref'], row['source_object'], 0
        outgoing.setdefault(key, []).append(row)
    extra: list[Row] = []
    active: set[Node] = set()
    done: set[Node] = set()
    cycles = reused = unresolved = deepest = 0
    for root, rows in outgoing.items():
        work()
        if root in done:
            continue
        reserve()
        active.add(root)
        stack = [(root, iter(rows))]
        while stack:
            work()
            node, edges = stack[-1]
            edge = next(edges, None)
            if edge is None:
                active.remove(node)
                done.add(node)
                stack.pop()
                continue
            if node not in outgoing:
                extra.append(edge)
            ref = edge['reference']
            target = node[0], node[1], ref['object'], ref['generation']
            if not edge['target_body_resolved']:
                edge['traversal'] = 'unresolved'
                unresolved += 1
            elif target in active:
                edge['traversal'] = 'cycle'
                cycles += 1
            elif target in done:
                edge['traversal'] = 'reused'
                reused += 1
            else:
                if len(stack) > depth:
                    raise ResourceLimitError('pdf:transitive references: max_pdf_depth exceeded')
                reserve()
                deepest = max(deepest, len(stack))
                edge['traversal'] = 'expanded'
                active.add(target)
                stack.append((target, iter(outgoing[target]) if target in outgoing else children(edge)))
    return {'edges': extra, 'nodes': len(done), 'cycles': cycles, 'reused': reused,
            'unresolved': unresolved, 'max_depth': deepest, 'direct_edges': len(roots)}
