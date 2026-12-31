"""Replay pinned originals separately from in-memory conflicting-role controls."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from tools.pdf_reference_updates import REPORT as PREFIXES
from tools.pdf_reference_updates import cases, measure, source

REPORT = PREFIXES.with_name('pdf-xref-roles.json')
SOURCES = PREFIXES.with_name('pdf-xref-role-sources.json')


def walk(data):
    """Independent restricted lexer for the pinned, direct integer dictionaries."""
    starts = [int(x) for x in re.findall(rb'startxref\s+(\d+)\s+%%EOF', data) if int(x)]
    offset = starts[-1]
    primary, parents = [], {}
    while offset is not None:
        if offset in primary:
            raise ValueError('cyclic Prev')
        primary.append(offset)
        if data.startswith(b'xref', offset):
            start = data.index(b'trailer', offset)
            end = data.index(b'>>', start)
        else:
            if not re.compile(rb'\d+\s+\d+\s+obj\b').match(data, offset):
                raise ValueError('missing primary')
            start, end = offset, data.index(b'stream', offset)
        header = data[start:end]
        prev = re.findall(rb'/Prev\s+(\d+)', header)
        extra = re.findall(rb'/XRefStm\s+(\d+)', header)
        if len(prev) > 1 or len(extra) > 1:
            raise ValueError('duplicate key')
        if extra:
            addr = int(extra[0])
            if not re.search(rb'/Type\s*/XRef\b', data[addr:data.index(b'stream', addr)]):
                raise ValueError('not an xref stream')
            parents.setdefault(addr, []).append(offset)
        offset = int(prev[0]) if prev else None
    if sorted(parents) != sorted(set(map(int, re.findall(rb'/XRefStm\s+(\d+)', data)))):
        raise ValueError('unaccounted supplement')
    return primary, parents, [x for x in starts if x not in primary]


def inspect(data, diagnose=False, graph=False):
    snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                              pdf_diagnose_updates=diagnose, pdf_transitive_refs=graph,
                              limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
    sections = {d['offset']: d for item in snapshot.items if item.kind in ('pdf-classic-xref', 'pdf-xref-stream')
                for d in [dict(item.details)]}
    primary, parents, missed = walk(data)
    if (set(sections) != set(primary) | set(parents)
            or [sections[x]['prev'] for x in primary] != primary[1:]+[None]
            or {x: sections[x]['xref_stream'] for x in primary if sections[x]['xref_stream'] is not None}
            != {x: addr for addr, tables in parents.items() for x in tables}):
        raise ValueError('native role mismatch')
    row = dict(primary=primary, supplements={str(k): v for k, v in parents.items()},
               conflicts=[at for at, owners in parents.items() if at in primary or len(owners) > 1],
               unmatched_footers=missed)
    return row, dict(snapshot.details)


def controls(data):
    original, info = inspect(data, graph=True)
    if original['primary'] != [106256, 101743, 93823, 87799, 116, 82567]:
        raise ValueError('unexpected W3C base')

    def historical(report):
        rows = report['compressed_member_reference_declarations']+report['transitive_references']['edges']
        # Which edge first expands a shared node depends on section visitation order.
        return sorted(json.dumps({k: v for k, v in r.items() if k != 'traversal'}, sort_keys=True)
                      for r in rows if r['source_context'] == 'historical')

    expected = historical(info)
    results = []
    for at in original['primary']:
        suffix = (f'xref\n0 1\n0000000000 65535 f \ntrailer\n'
                  f'<< /Size 147 /Root 97 0 R /Prev 106256 /XRefStm {at} >>\n'
                  f'startxref\n{len(data)}\n%%EOF\n').encode()
        row, report = inspect(data+suffix, graph=True)
        role, = report['object_stream_xref_roles']
        current = [r for r in report['compressed_member_reference_declarations'] if r['source_context'] == 'current']
        if (row['conflicts'] != [at] or role['revision_xref'] != (116 if at == 82567 else at)
                or report['object_stream_revision_stop_reason'] != 'ambiguous-hybrid-supplement'
                or not expected or historical(report) != expected or not current
                or any(r['ownership_proven'] or r['target_body_resolved'] for r in current)
                or any(r['source_context'] == 'current' for r in report['transitive_references']['edges'])):
            raise ValueError(f'conflict mismatch at {at}')
        results.append(dict(stream=at, revision=role['revision_xref'], historical=len(expected),
                            unconfirmed=len(current), sha256=hashlib.sha256(data+suffix).hexdigest()))
    return results


def survey(folder):
    results = {}
    prefixes = json.loads(PREFIXES.read_bytes())
    for case, _, _, _, excluded in cases():
        name = case['name']
        data = source(folder, case)
        row, info = inspect(data, diagnose=excluded is not None)
        if row['unmatched_footers'] or row['conflicts'] or info.get('object_stream_revision_stop_reason'):
            raise ValueError(name)
        if prefixes[name][-1]['sha256'] != case['sha256']:
            raise ValueError('prefix hash mismatch')
        results[name] = row
        if name == 'bookmarks':
            derived = controls(data)
    for case in json.loads(SOURCES.read_bytes()):
        data = source(folder, case)
        name = case['name']
        row, info = inspect(data, graph=True)
        results[name] = row
        if name.startswith('pyHanko'):
            if info.get('compressed_member_reference_declarations'):
                raise ValueError('unexpected ObjStm references')
            row['scope'] = 'xref-only'
        elif row['unmatched_footers']:
            row['stop'] = info['object_stream_revision_stop_reason']
            if (row['unmatched_footers'] != [1009] or row['stop'] != 'unconfirmed-footer'
                    or any(r['ownership_proven'] for r in info['compressed_member_reference_declarations'])):
                raise ValueError('unverified footer accepted')
        else:
            row['storage'] = info['object_stream_revision_ranges'][1]['supplement_storage_xref']
            if row['storage'] != 195148:
                raise ValueError('storage mismatch')
            row['prefixes'] = measure(data, 195786, hashlib.sha256(data[:195786]).hexdigest(),
                                      len(row['primary'])-1, None)
    return dict(originals=results, derived_bookmarks=derived)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = survey(args.folder)
    encoded = json.dumps(result, indent=2)+'\n'
    if args.record:
        REPORT.write_bytes(encoded.encode())
    elif json.loads(encoded) != json.loads(REPORT.read_bytes()):
        raise ValueError('role evidence changed')
    print(len(result['originals']), 'originals and', len(result['derived_bookmarks']), 'derived controls')


if __name__ == '__main__':
    main()
