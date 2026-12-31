"""Compare direct compressed-member references with physical xref sections in additional archives."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from tools.pdf_stream_search import INDEX, MARKER, earlier, inspect_current, verify
from tools.pdf_stream_search import REPORT as ORIGINAL
from tools.pdf_xref_roles import SOURCES
from tools.pdf_xref_search import archive

REPORT = ORIGINAL.with_name('pdf-xref-targets.json')
ERRORS = (InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError)


def native(data):
    """Keep syntax hits even when a missing self-entry hides the target from QPDF."""
    snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                              limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
    sections = {(s['stream_object'], s['stream_generation'], s['offset']) for item in snapshot.items
                if item.kind == 'pdf-xref-stream' for s in [dict(item.details)]}
    identities = {(n, g) for n, g, _ in sections}
    candidates, sources = [], {}
    for item in snapshot.items:
        if item.kind != 'pdf-compressed-object':
            continue
        member = dict(item.details)
        sources[item.locator] = member['object']
        for ref in member.get('indirect_references', []):
            target = ref['object'], ref['generation']
            if target in identities:
                candidates.append([member['object_stream'], member['index'], member['object'], *target])
    edges = dict(snapshot.details).get('compressed_member_reference_declarations', [])
    confirmed = []
    for edge in edges:
        if edge['source_context'] != 'current' or not edge['ownership_proven'] or 'target_xref_stream_role' not in edge:
            continue
        target = edge['reference']['object'], edge['target_generation'], edge['target_object_range']['offset']
        if target not in sections:
            raise ValueError('target not located at an xref section')
        confirmed.append([sources[edge['source_member_locator']], *target])
    return candidates, confirmed


def check(data):
    import pikepdf

    row = {}
    try:
        result = inspect_current(data)
    except pikepdf.PasswordError:
        row['qpdf'] = 'password'
    except (pikepdf.PdfError, RuntimeError, ValueError, TypeError, IndexError, OverflowError):
        row['qpdf'] = 'unresolved'
    else:
        row['qpdf'] = result['status']
        row['members'] = result.get('members', 0)
        row['streams'] = result.get('streams', 0)
        row['hits'] = [h for h in result.get('hits', []) if h['kind'] == 'xref']
    try:
        row['syntax'], row['active'] = native(data)
    except ERRORS as exc:
        row['native'] = type(exc).__name__
    else:
        row['native'] = 'parsed'
    if row.get('hits') and row.get('active') and row['qpdf'] == 'checked':
        physical = verify(data, row['hits'])
        row['verified'] = [dict(hit=h, **p) for h, p in zip(row['hits'], physical, strict=True)
                           if p.get('path') == 'direct' and 'role' in p
                           and [h['member'][0], *h['stream'], h['offset']] in row['active']]
    return row


def scan(path, repo, commit):
    digests, rows = set(), {}
    for name, data in archive(path):
        key = hashlib.sha256(data).hexdigest()
        if key in digests:
            continue
        digests.add(key)
        if MARKER.search(data):
            omitted = []
            prefixes = {hashlib.sha256(p).hexdigest(): dict(size=len(p), **check(p)) for p in earlier(data, omitted)}
            rows[key] = dict(path=name, prefixes=prefixes, omitted=sum(omitted), **check(data))
    inventory = hashlib.sha256(''.join(sorted(digests)).encode()).hexdigest()
    return dict(repo=repo, commit=commit, inventory=inventory, unique=len(digests), marked=len(rows)), rows


def prior_hashes():
    original = json.loads(ORIGINAL.read_bytes())
    return {r['sha256'] for r in (original['candidates'] + original['prefix_candidates']
                                  + json.loads(INDEX.read_bytes())['screened'] + json.loads(SOURCES.read_bytes()))}


def stats(records):
    results = {}
    for engine in ('qpdf', 'native'):
        results[engine] = dict(sorted(Counter(r[engine] for r in records.values()).items()))
    both = [r for r in records.values() if r['native'] == 'parsed' and r['qpdf'] == 'checked']
    return dict(unique=len(records), **results, both=len(both),
                members=sum(r['members'] for r in both), streams=sum(r['streams'] for r in both),
                candidates=[dict(sha256=k, **r) for k, r in sorted(records.items())
                            if r.get('hits') or r.get('syntax') or r.get('active')])


def summarize(collections):
    prior = prior_hashes()
    old = {s['repo'].casefold() for s in json.loads(INDEX.read_bytes())['sources']}
    sources, originals, prefixes, excluded, sampled = [], {}, {}, set(), []
    for source, rows in collections:
        repo = source['repo']
        if repo.casefold() in old:
            raise ValueError(f'repeated collection: {repo}')
        old.add(repo.casefold())
        sources.append(source)
        for key, row in sorted(rows.items()):
            if key in prior:
                excluded.add(key)
                continue
            if key in originals:
                continue
            originals[key] = dict(repo=repo, **{k: v for k, v in row.items() if k != 'prefixes'})
            if row['omitted']:
                sampled.append(dict(sha256=key, omitted=row['omitted']))
            for digest, prefix in row['prefixes'].items():
                if digest in prior:
                    excluded.add(digest)
                    continue
                prefixes.setdefault(digest, dict(repo=repo, path=row['path'], original=key, **prefix))
    for digest in originals:
        prefixes.pop(digest, None)
    return dict(sources=sources, excluded=sorted(excluded), sampled=sampled,
                originals=stats(originals), prefixes=stats(prefixes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    expected = json.loads(REPORT.read_bytes())
    actual = summarize(scan(args.folder/(s['repo'].replace('/', '_')+'.tar.gz'), s['repo'], s['commit'])
                       for s in expected['sources'])
    if expected != actual:
        raise ValueError('xref target evidence changed')
    print(actual['originals']['unique'], 'marked originals,', actual['prefixes']['unique'], 'earlier states')


if __name__ == '__main__':
    main()
