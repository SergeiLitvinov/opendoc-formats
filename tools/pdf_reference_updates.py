"""Replay each original revision and verify inherited indirect edges with QPDF."""

import argparse
import hashlib
import json
import re
from collections import Counter, deque
from io import BytesIO
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from tools.pdf_form_array_survey import REPORT as FORMS
from tools.pdf_hybrid_acceptance import RESULTS as HYBRIDS
from tools.pdf_transitive_refs import EVIDENCE, outgoing, source

REPORT = EVIDENCE.with_name('pdf-reference-updates.json')


def cases():
    for case in json.loads(EVIDENCE.read_bytes())['cases']:
        info = case['native']
        if info['updates']:
            yield case, info['base_bytes'], info['base_sha256'], info['updates'], None
    forms = {r['name']: r for r in json.loads(FORMS.read_bytes())}
    for name, info in json.loads(HYBRIDS.read_bytes()).items():
        yield forms[name], info['bytes'], info['sha256'], len(info['updates']), info['excluded_object']


def boundaries(data, length, updates):
    # The front linearization marker is not a revision. Require one exact
    # footer per pinned revision, then compare against the native Prev walk.
    result = [(m.end(), int(m[1])) for m in re.finditer(rb'startxref\s+(\d+)\s+%%EOF(?:[ \t]*(?:\r\n?|\n)|\Z)', data)
              if m.end() >= length]
    if len(result) != updates+1 or result[0][0] != length or result[-1][0] != len(data):
        raise ValueError('unexpected revision boundaries')
    return result


def oracle(data, excluded):
    import pikepdf

    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        table = doc.get_xref_table()
        if excluded is not None:
            bad = table.pop((excluded, 0))
            if bad.type != 1 or bad.offset != 0:
                raise ValueError('unexpected hybrid self-record')
        pending = [k for k, v in table.items() if v.type == 2]
        positions, adjacency = {}, {}
        while pending:
            ident = pending.pop()
            if ident in positions:
                continue
            entry = table[ident]
            if entry.type == 1:
                positions[ident] = (entry.offset,)
            elif entry.type == 2:
                number = entry.obj_stream_number
                positions[ident] = (table[number, 0].offset, number, entry.obj_stream_index)
            else:
                raise ValueError('inactive target')
            if not 0 < positions[ident][0] < len(data):
                raise ValueError('bad physical address')
            adjacency[ident] = list(outgoing(doc.get_object(*ident), pikepdf))
            pending.extend(adjacency[ident])
        if doc.get_warnings():
            raise ValueError('QPDF reported warnings')
    return positions, adjacency


def verify(rows, members, reference, ranges, historical=False):
    positions, adjacency = reference
    expected = Counter()
    # Historical projections start only at compressed declarations of this
    # revision. The independent current check above covers all inherited roots.
    pending = ([k for k, pos in positions.items() if len(pos) == 3] if not historical else
               [(e['source_object'], 0) for e in rows if 'source_member_locator' in e and 'source_generation' not in e])
    seen = set()
    while pending:
        ident = pending.pop()
        if ident in seen:
            continue
        seen.add(ident)
        for target in adjacency[ident]:
            expected[ident, target] += 1
            pending.append(target)
    actual = Counter()
    hashes = {}
    for row in rows:
        origin = row['source_object'], row.get('source_generation', 0)
        ref = row['reference']
        target = ref['object'], ref['generation']
        if not row['ownership_proven'] or row['primary_xref'] != ranges[-1][1]:
            raise ValueError('unconfirmed edge')
        for side, ident in [('source', origin), ('target', target)]:
            locator = row.get(side+'_member_locator')
            if locator:
                obj, address, digest = members[locator]
                if ident != (obj, 0):
                    raise ValueError('member identity disagreement')
                if side == 'target' and (row['target_member_sha256'] != digest or
                                         address[1:] != (row['target_object_stream'], row['target_index'])):
                    raise ValueError('member selection disagreement')
            else:
                address = (row[side+'_offset'],)
            owner = next(primary for end, primary in ranges if address[0] < end)
            if positions[ident] != address or row[side+'_revision_xref'] != owner:
                raise ValueError('xref address or physical owner disagreement')
        actual[origin, target] += 1
        hashes[target] = row.get('target_member_sha256') or row['target_object_sha256']
    if actual != expected:
        raise ValueError(('reference disagreement', (expected-actual).most_common(2), (actual-expected).most_common(2)))
    return actual, hashes


def changes(previous, current, boundary):
    old, before, old_hash = previous
    new, after, new_hash = current
    replacements = []
    for origin, target in sorted(before.keys() & after.keys()):
        if old[origin] != new[origin] or old[target] == new[target]:
            continue
        if new[target][0] < boundary or old[origin][0] >= boundary or old[target][0] >= boundary:
            raise ValueError('not an appended replacement')
        if before[origin, target] != after[origin, target]:
            raise ValueError('reference multiplicity changed in an inherited body')
        replacements.append((origin, target, old[origin], old[target], new[target],
                             before[origin, target], old_hash[target], new_hash[target]))
    return replacements


def path_to(reference, origin):
    positions, adjacency = reference
    queue = deque(sorted(k for k, pos in positions.items() if len(pos) == 3))
    parents = dict.fromkeys(queue)
    while queue:
        node = queue.popleft()
        if node == origin:
            path = []
            while node is not None:
                path.append(node)
                node = parents[node]
            return path[::-1]
        for target in adjacency[node]:
            if target not in parents:
                parents[target] = node
                queue.append(target)
    raise ValueError('source is unreachable')


def summarize(rows, previous, current):
    changed = [r for r in rows if r[6] != r[7]]
    nested = [r for r in changed if len(r[2]) == 1]
    result = {'moved': sum(r[5] for r in rows), 'changed': sum(r[5] for r in changed),
              'transitive': sum(r[5] for r in nested), 'targets': len({r[1] for r in changed})}
    if rows:
        result['changes_sha256'] = hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    if changed:
        src, dst, at, old, new, _, before, after = (nested or changed)[0]
        result['example'] = dict(source=src, target=dst, position=at, before=old, after=new,
                                 old_path=path_to(previous, src)+[dst], new_path=path_to(current, src)+[dst],
                                 before_sha256=before, after_sha256=after)
    return result


def measure(data, length, sha, updates, excluded):
    if hashlib.sha256(data[:length]).hexdigest() != sha:
        raise ValueError('base hash disagreement')
    ranges = boundaries(data, length, updates)
    results, references = [], {}
    previous = None
    for i, (end, primary) in enumerate(ranges):
        prefix = data[:end]
        bad = excluded if end == len(data) else None
        reference = oracle(prefix, bad)
        references[primary] = reference
        snapshot = inspect_binary(prefix, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                                  pdf_transitive_refs=True, pdf_diagnose_updates=bad is not None,
                                  limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
        info = dict(snapshot.details)
        # Before a deferred hybrid activation the classic base has no
        # compressed declarations. Match its empty graph and exact footer.
        if (not i and not reference[0] and 'object_stream_revision_ranges' not in info
                and not info.get('compressed_object_links') and not info.get('compressed_member_reference_declarations')
                and snapshot.items[0].kind == 'pdf-classic-xref'
                and dict(snapshot.items[0].details)['offset'] == primary):
            results.append(dict(end=end, primary=primary, edges=0, sha256=sha))
            previous = {}, Counter(), {}
            continue
        revisions = info['object_stream_revision_ranges']
        if ([(r['end'], r['primary_xref']) for r in revisions] != ranges[:i+1]
                or info['object_stream_revision_stop_reason'] or info['transitive_references']['unresolved']
                or info.get('excluded_xref_objects', []) != ([] if bad is None else [bad])):
            raise ValueError('revision inventory disagreement')
        members = {}
        for item in snapshot.items:
            if item.kind == 'pdf-compressed-object':
                m = dict(item.details)
                members[item.locator] = m['object'], (m['container_offset'], m['object_stream'], m['index']), item.sha256
        edges = info['compressed_member_reference_declarations']+info['transitive_references']['edges']
        active, hashes = verify([e for e in edges if e['source_context'] == 'current'], members, reference, ranges[:i+1])
        current = reference[0], active, hashes
        result = dict(end=end, primary=primary, edges=active.total(), sha256=hashlib.sha256(prefix).hexdigest())
        if previous is not None:
            boundary, previous_primary = ranges[i-1]
            result.update(summarize(changes(previous, current, boundary), references[previous_primary], reference))
        previous = current
        results.append(result)
        if end == len(data):
            for j, (_, context) in enumerate(ranges):
                rows = [e for e in edges if e['source_context'] == 'historical' and e['primary_xref'] == context]
                verify(rows, members, references[context], ranges[:j+1], historical=True)
                results[j]['historical_edges'] = len(rows)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    results = {}
    for case, *params in cases():
        name = case['name']
        try:
            results[name] = measure(source(args.folder, case), *params)
        except Exception as exc:
            raise ValueError(name) from exc
    encoded = json.dumps(results, indent=2)+'\n'
    if args.record:
        REPORT.write_bytes(encoded.encode())
    elif json.loads(encoded) != json.loads(REPORT.read_bytes()):
        raise ValueError('unexpected revision evidence')
    print(len(results), 'originals,', sum(map(len, results.values())), 'prefixes verified')


if __name__ == '__main__':
    main()
