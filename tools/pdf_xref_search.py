"""Screen independent PDF collections, then verify exact Prev ancestry natively."""

import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from tools.pdf_reference_updates import cases, measure
from tools.pdf_xref_roles import SOURCES, walk

REPORT = SOURCES.with_name('pdf-xref-search.json')
KEY = re.compile(rb'/(?:X|#58)(?:R|#52)(?:e|#65)(?:f|#66)(?:S|#53)(?:t|#74)(?:m|#6[dD])')
LIMIT = 25_000_000


def classify(data):
    """Keep ambiguous files visible. A stale footer by itself is not ancestry."""
    row = {}
    try:
        primary, parents, unmatched = walk(data)
    except (ValueError, IndexError):
        row['independent'] = 'unresolved'
    else:
        row['primary'] = primary
        row['supplements'] = {str(k): v for k, v in parents.items()}
        if unmatched:
            row['unmatched'] = unmatched
    limits = AnatomyLimits(max_items=800000, max_pdf_tokens=3000000)
    for decode in (True, False):
        try:
            snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=decode, limits=limits)
            break
        except (InvalidDocumentError, UnsupportedDocumentError, ResourceLimitError) as exc:
            if not decode:
                return dict(row, status='unresolved', native=str(exc)[:150])
            row['dictionary_only'] = str(exc)[:150]
    sections = {d['offset']: d for item in snapshot.items
                if item.kind in ('pdf-classic-xref', 'pdf-xref-stream', 'pdf-xref-stream-dictionary')
                for d in [dict(item.details)]}
    if 'primary' not in row:
        return dict(row, status='unresolved')
    expected = {table: at for at, tables in parents.items() for table in tables}
    if (not parents or set(sections) != set(primary) | set(parents)
            or [sections[x]['prev'] for x in primary] != primary[1:]+[None]
            or any(sections[x]['xref_stream'] != expected.get(x) for x in primary)
            or any(sections[x]['kind'] != 'table' for x in expected)
            or any(sections[x]['kind'] != 'stream' for x in parents)):
        return dict(row, status='disagreement')
    positions = {at: i for i, at in enumerate(primary)}
    hits = [[table, at] for table, at in expected.items() if at in positions and positions[at] > positions[table]]
    if hits:
        return dict(row, status='candidate', pairs=hits)
    if any(len(tables) > 1 for tables in parents.values()):
        return dict(row, status='shared-supplement')
    return dict(row, status='unmatched-footer' if unmatched else 'distinct')


def verify_prefix(data):
    """Compare the exact standalone prefix, never repair or certify the joined footer."""
    end = data.index(b'%%EOF1 0 obj')+5
    prefix = data[:end]
    base = walk(prefix)[0][0]
    if not prefix.startswith(b'xref', base):
        raise ValueError('missing activation table')
    versions = measure(prefix, base, hashlib.sha256(prefix[:base]).hexdigest(), 1, None)
    full = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                          limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
    info = dict(full.details)
    role, = info['object_stream_xref_roles']
    if (role['primary_role'] or role['revision_xref'] is not None
            or info['object_stream_revision_stop_reason'] != 'unconfirmed-footer'
            or any(r['ownership_proven'] for r in info['compressed_member_reference_declarations'])):
        raise ValueError('joined footer incorrectly certified')
    return dict(prefix=versions[-1], full_stop='unconfirmed-footer')


def archive(path):
    """Stream without extracting archive paths. Identify the source by its Git commit."""
    with tarfile.open(path, 'r|gz') as tar:
        for item in tar:
            if not item.isfile() or not item.name.lower().endswith('.pdf') or item.size > LIMIT:
                continue
            data = tar.extractfile(item).read()
            if b'%PDF-' in data[:1024]:
                yield item.name.split('/', 1)[-1], data


def survey(collections):
    prior = {case['sha256'] for case, *_ in cases()} | {case['sha256'] for case in json.loads(SOURCES.read_bytes())}
    seen, sources, records = set(), [], []
    for repo, commit, files in collections:
        sources.append(dict(repo=repo, commit=commit, unique=len(files),
                            inventory=hashlib.sha256(''.join(sorted(files)).encode()).hexdigest()))
        for digest, (name, data) in sorted(files.items()):
            if digest in seen or digest in prior:
                continue
            seen.add(digest)
            if data is not None:
                if hashlib.sha256(data).hexdigest() != digest or not KEY.search(data):
                    raise ValueError('candidate digest or key mismatch')
                row = classify(data)
                if row['status'] == 'shared-supplement' and b'%%EOF1 0 obj' in data:
                    row.update(verify_prefix(data))
                records.append(dict(repo=repo, path=name, sha256=digest, **row))
    return dict(sources=sources, new_unique=len(seen), screened=records)


def replay(folder, sources):
    for source in sorted(sources, key=lambda item: item['repo']):
        repo, commit = source['repo'], source['commit']
        path = folder / (repo.replace('/', '_')+'.tar.gz')
        files = {}
        for name, data in archive(path):
            digest = hashlib.sha256(data).hexdigest()
            files.setdefault(digest, (name, data if KEY.search(data) else None))
        yield repo, commit, files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    report = json.loads(REPORT.read_bytes())
    if survey(replay(args.folder, report['sources'])) != report:
        raise ValueError('source inventory or role evidence changed')
    print(report['new_unique'], 'unique new PDFs,', len(report['screened']), 'hybrid candidates')


if __name__ == '__main__':
    main()
