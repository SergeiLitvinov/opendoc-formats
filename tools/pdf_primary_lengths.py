"""Trace primary xref lengths independently of hybrid and object stream markers."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.native.pdf_syntax import Parser, Reference, SyntaxBudget, finish_stream
from tools.pdf_hybrid_lengths import EXCLUDED, INDEX, LIMITS, SOURCES, cases
from tools.pdf_hybrid_search import REPORT as HYBRIDS
from tools.pdf_xref_roles import walk
from tools.pdf_xref_search import archive
from tools.pdf_xref_targets import ERRORS

REPORT = INDEX.with_name('pdf-primary-lengths.json')
XREF = re.compile(rb'/(?:X|#58)(?:R|#52)(?:e|#65)(?:f|#66)(?![A-Za-z])')


def manifest():
    rows = json.loads(SOURCES.read_bytes()) + [r for r, *_ in cases()]
    for path, key in [(INDEX, 'screened'), (INDEX.with_name('pdf-length-search.json'), 'documents_checked')]:
        report = json.loads(path.read_bytes())
        commits = {s['repo']: s['commit'] for s in report['sources']}
        for row in report[key]:
            if 'url' not in row:
                repo = row['repo']
                row['url'] = f"https://raw.githubusercontent.com/{repo}/{commits[repo]}/{quote(row['path'])}"
            rows.append(row)
    rows.extend(json.loads(INDEX.with_name('pdf-form-group-survey.json').read_bytes()))
    urls = {r['sha256']: r['url'] for r in rows if r['sha256'] not in EXCLUDED}
    urls.update({k: u for u, k in json.loads(HYBRIDS.read_bytes())['sources'].items()})
    return urls


def verify_owner(data, row, owner, primary, budget):
    """Check the scalar, physical order, excluded number and payload against the witness."""
    source = row['length_source']
    number = row['object']
    index = row['index']
    if (not owner or not owner['ownership_proven'] or owner['revision_xref'] not in primary
            or primary.index(owner['revision_xref']) <= primary.index(row['offset'])
            or owner['selected_xref'] != source['selected_xref']
            or owner['offset'] != source['offset'] or owner['object'] != number
            or owner['generation'] != row['generation']
            or any(start <= number < start+count for start, count in zip(index[::2], index[1::2], strict=True))):
        return False
    parser = Parser(data, owner['offset'], LIMITS.max_part_bytes, budget, stop=source['end'])
    return (parser.take('integer').value == number and parser.take('integer').value == owner['generation']
            and parser.take().value == b'obj'
            and parser.take('integer').value == source['value'] == row['encoded_end']-row['encoded_start']
            and parser.take().value == b'endobj' and parser.pos == source['end'])


def loose_dictionaries(data):
    """Candidates in damaged files only. Never infer a revision from a lexical match."""
    budget = SyntaxBudget(LIMITS.max_pdf_tokens, LIMITS.max_pdf_depth)
    hits = []
    for match in re.finditer(rb'(?<!\d)\d+\s+\d+\s+obj\s*<<', data):
        if budget.tokens >= budget.maximum:
            break
        try:
            parser = Parser(data, match.end()-2, LIMITS.max_part_bytes, budget)
            obj = parser.value()
            if getattr(obj.get('Type'), 'value', None) == 'XRef':
                hits.append([match.start(), type(obj.get('Length')).__name__])
        except ERRORS:
            continue
    return hits


def classify(data):
    header = re.search(rb'%PDF-[12]\.[0-9]', data[:1024])
    if not header:
        return dict(status='no-header')
    if not header[0].startswith(b'%PDF-1.'):
        return dict(status='other-version')
    if not XREF.search(data):
        return dict(status='no-marker')
    try:
        snapshot = inspect_binary(data, pdf_source=True, limits=LIMITS)
    except ERRORS as exc:
        return dict(status='unresolved', reason=str(exc)[:150], candidates=loose_dictionaries(data))
    sections = {s['offset']: s for item in snapshot.items for s in [dict(item.details)]}
    primary, streams = [], []
    at = dict(snapshot.details)['startxref']
    budget = SyntaxBudget(LIMITS.max_pdf_tokens, LIMITS.max_pdf_depth)
    while at is not None:
        if at in primary:
            return dict(status='unresolved', reason='cyclic Prev')
        primary.append(at)
        s = sections[at]
        previous = s['prev']
        if s['kind'] == 'stream':
            row = dict(offset=at, prev=previous)
            streams.append(row)
            try:
                parser = Parser(data, s['dictionary_start'], LIMITS.max_part_bytes, budget, stop=s['dictionary_end'])
                length = parser.value().get('Length')
                if isinstance(length, Reference):
                    row.update(kind='indirect', object=length.object, generation=length.generation)
                elif type(length) is int and length >= 0:
                    row.update(kind='direct', length=length)
                    body = Parser(data, s['dictionary_end'], LIMITS.max_part_bytes, budget)
                    body.take()
                    row.update(finish_stream(body, length))
                else:
                    row.update(kind='invalid')
            except ERRORS as exc:
                row.setdefault('kind', 'unresolved')
                row['error'] = str(exc)[:150]
        at = previous
    if not streams:
        return dict(status='no-primary-stream')
    result = dict(status='primary', streams=streams)
    try:
        result['chain_checked'] = walk(data)[0] == primary
    except (ValueError, IndexError):
        result['chain_checked'] = False
    if any(p['kind'] == 'indirect' for p in streams):
        try:
            full = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True, limits=LIMITS)
        except ERRORS as exc:
            result['stop'] = str(exc)[:150]
        else:
            info = dict(full.details)
            result['stop'] = info.get('object_stream_revision_stop_reason')
            result['owners'] = [r for r in info.get('xref_length_owners', []) if 'primary_xref' in r]
            for item in full.items:
                s = dict(item.details)
                if 'primary_xref' in s.get('length_source', {}):
                    row = next(p for p in streams if p['offset'] == s['offset'])
                    row.update({k: s[k] for k in ('index', 'encoded_start', 'encoded_end', 'length_source')})
                    owner = next((r for r in result['owners'] if r['primary_xref'] == s['offset']), None)
                    row['owner_checked'] = verify_owner(data, row, owner, primary, budget)
    return result


def inventory(rows):
    return hashlib.sha256(''.join(sorted(rows)).encode()).hexdigest()


def summarize(rows):
    counts = Counter(row['status'] for row in rows.values())
    lengths, links = Counter(), Counter()
    evidence = {}
    for key, row in sorted(rows.items()):
        if row['status'] in ('primary', 'unresolved'):
            evidence[key] = row
        for stream in row.get('streams', []):
            lengths[stream['kind']] += 1
            prev = stream['prev']
            links['none' if prev is None else 'backward' if prev < stream['offset'] else 'forward'] += 1
    return dict(inventory=inventory(rows), counts=dict(counts), lengths=dict(lengths),
                links=dict(links), evidence=evidence)


def combine(files, collections):
    rows = dict(files)
    sources = []
    paths = {}
    for source, entries in collections:
        if inventory(entries) != source['inventory']:
            raise ValueError(f"changed archive: {source['repo']}")
        sources.append(dict(repo=source['repo'], commit=source['commit'], unique=len(entries),
                            additional=len(entries.keys()-rows.keys())))
        for key, (name, row) in entries.items():
            if key not in rows and row['status'] in ('primary', 'unresolved'):
                paths[key] = [source['repo'], name]
            if rows.setdefault(key, row) != row:
                raise ValueError(f'inconsistent result: {key}')
    return dict(excluded=sorted(manifest().keys()-files.keys()), sources=sources, paths=paths, result=summarize(rows))


def replay(folder, expected):
    files = {}
    for key in manifest().keys()-set(expected['excluded']):
        data = (folder/(key+'.pdf')).read_bytes()
        if hashlib.sha256(data).hexdigest() != key:
            raise ValueError(f'changed file: {key}')
        files[key] = classify(data)

    def collections():
        pinned = {s['commit']: s for s in json.loads(INDEX.read_bytes())['sources']}
        for source in expected['sources']:
            entries = {}
            for name, data in archive(folder/(source['repo'].replace('/', '_')+'.tar.gz')):
                key = hashlib.sha256(data).hexdigest()
                if key not in entries:
                    entries[key] = (name, classify(data))
            yield pinned[source['commit']], entries

    return combine(files, collections())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    report = json.loads(REPORT.read_bytes())
    if replay(args.folder, report) != report:
        raise ValueError('primary length evidence changed')
    print(report['result']['counts'], report['result']['lengths'])


if __name__ == '__main__':
    main()
