"""Replay additional unmodified IRS forms, including multi-table hybrid updates."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from tools.pdf_extends_originals import REPORT as BASE
from tools.pdf_extends_originals import compare_revisions, observe, screen, state
from tools.pdf_length_updates import FOOTER
from tools.pdf_xref_roles import inspect, walk

REPORT = BASE.with_name('pdf-extends-forms.json')


def paired_tables(data):
    """Independent QPDF-only fallback for two tables per physical revision."""
    chain, supplements, missed = walk(data)
    footers = [(int(m[1]), m.end()) for m in FOOTER.finditer(data)]
    if (missed or len(chain) != 2 * len(footers) or len(footers) < 2 or footers[-1][1] != len(data)
            or [at for at, _ in footers] != chain[-2::-2] or len(supplements) != len(footers)):
        raise ValueError('unexpected footer chain')
    start = 0
    for (primary, end), inner in zip(footers, chain[::-2], strict=True):
        extra, = [at for at, owners in supplements.items() if owners == [primary]]
        if (not start <= inner < primary < end or not start <= extra < primary
                or not data.startswith(b'xref', inner)
                or not re.match(rb'xref\s+0\s+0\s+trailer\s*<<', data[primary:end])):
            raise ValueError('unconfirmed paired tables')
        stop = extra if extra > inner else primary
        trailer = data.index(b'trailer', inner, stop)
        if data[data.index(b'>>', trailer, stop)+2:stop].strip():
            raise ValueError('unexpected bytes after inner trailer')
        start = end
    return dict(chain=chain, ends=[end for _, end in footers],
                result=compare_revisions(data, [end for _, end in footers]))


def compare_owners(data, ranges, edges):
    """Match both selected endpoints and their physical owners at each verified footer."""
    previous = {}
    transitions = 0
    witnesses = []
    for r in ranges:
        primary = r['primary_xref']
        links, warnings = state(data[:r['end']])
        selected = {}
        if warnings:
            raise ValueError('QPDF warnings')
        for edge in edges:
            if edge['primary_xref'] != primary:
                continue
            key = edge['source_object'], edge['source_generation']
            if key in selected or not edge['ownership_proven'] or not edge['object_resolved']:
                raise ValueError('duplicate or unconfirmed link')
            child, parent = links[key]
            if not parent or child['parent'] != f"{edge['target_object']} {edge['target_generation']} R":
                raise ValueError('different parent')
            for side, profile in [('source', child), ('target', parent)]:
                at = profile['offset']
                owner, = [v['primary_xref'] for v in ranges if v['start'] <= at < v['end']]
                if edge[side+'_offset'] != at or edge[side+'_revision_xref'] != owner:
                    raise ValueError('different endpoint or owner')
            selected[key] = {k: edge[k] for k in ('source_object', 'source_generation', 'source_offset',
                                                  'source_revision_xref', 'target_object', 'target_generation',
                                                  'target_offset', 'target_revision_xref')}
        if selected.keys() != links.keys():
            raise ValueError('missing selected link')
        transitions += len(previous.keys() & selected.keys())
        witnesses.append(dict(primary=primary, links=[selected[k] for k in sorted(selected)]))
        previous = selected
    if len(edges) != sum(len(w['links']) for w in witnesses):
        raise ValueError('unassigned link')
    return dict(transitions=transitions, views=witnesses)


def hybrid(data):
    """Require independent footer order, xref roles and native physical ranges to agree."""
    roles, info = inspect(data, diagnose=True)
    ranges = info.get('object_stream_revision_ranges', [])
    if (not ranges or info.get('object_stream_revision_stop_reason')
            or roles['conflicts'] or roles['unmatched_footers']):
        raise ValueError('incomplete revision inventory')
    footers = [(int(m[1]), m.end()) for m in FOOTER.finditer(data) if int(m[1])]
    if footers != [(r['primary_xref'], r['end']) for r in ranges] or ranges[-1]['end'] != len(data):
        raise ValueError('different revision boundaries')
    chain = []
    for r in reversed(ranges):
        chain.append(r['primary_xref'])
        if 'inner_xref' in r:
            if (r['layout'] != 'hybrid' or not r['start'] <= r['inner_xref'] < r['primary_xref']
                    or roles['supplements'].get(str(r['supplement_xref'])) != [r['primary_xref']]):
                raise ValueError('unconfirmed inner table')
            chain.append(r['inner_xref'])
        if 'main_xref' in r:
            chain.append(r['main_xref'])
    if chain != roles['primary'] or not any('inner_xref' in r for r in ranges):
        raise ValueError('unaccounted primary section')
    result = compare_revisions(data, [end for _, end in footers])
    report = dict(ranges=ranges, result=result)
    if 'inner_xref' in ranges[0]:
        independent = paired_tables(data)
        if independent['result'] != result or independent['chain'] != chain:
            raise ValueError('different paired history')
        report['owners'] = compare_owners(data, ranges, info['object_stream_extends_revisions'])
        if report['owners']['transitions'] != result['compared']:
            raise ValueError('different transition count')
    return report


def measure(data):
    markers = screen(data)
    row = dict(screen=markers)
    if markers[0]:
        row['observed'] = observe(data)
        if row['observed']['status'] == 'unconfirmed-chain':
            try:
                row['hybrid'] = hybrid(data)
            except (ValueError, IndexError) as exc:
                row['reason'] = str(exc)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    expected = json.loads(REPORT.read_bytes())
    if expected.keys() & json.loads(BASE.read_bytes())['screened'].keys():
        raise ValueError('duplicate original')
    for key, row in expected.items():
        data = (folder/(key+'.pdf')).read_bytes()
        if hashlib.sha256(data).hexdigest() != key or measure(data) != row['evidence']:
            raise ValueError(f'changed original or evidence: {key}')
    print(len(expected))


if __name__ == '__main__':
    main()
