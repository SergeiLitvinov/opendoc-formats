"""Search previously unsurveyed repositories for a replacement of a compressed /Length."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from tools.pdf_length_updates import MARKER, archive, digest, inspect_updates, observe, revisions
from tools.pdf_length_updates import REPORT as FIRST

REPORT = FIRST.with_name('pdf-length-search.json')


def baseline():
    prior = {}
    for name in ('xref-search', 'xref-targets', 'length-updates'):
        for source in json.loads(FIRST.with_name('pdf-'+name+'.json').read_bytes())['sources']:
            repo = source['repo']
            if prior.setdefault(repo, source['commit']) != source['commit']:
                raise ValueError('conflicting baseline commits')
    return prior


def previous_files(folder):
    ids = set()
    for repo, commit in baseline().items():
        tree = json.loads((folder/(repo.replace('/', '_')+'.prior')).read_bytes())
        if tree['truncated'] or tree['sha'] != commit:
            raise ValueError('incomplete earlier tree')
        ids.update(x['sha'] for x in tree['tree'] if x['type'] == 'blob' and x['path'].lower().endswith('.pdf'))
    return ids


def selected(repo, path, size):
    if not path.lower().endswith('.pdf') or size > 25_000_000:
        return False
    if repo == 'itext/itext-dotnet':
        return (path.startswith('itext.tests/itext.sign.tests/')
                or bool(re.search('appendmode|incremental|xrefstreamdocumentupdates', path, re.I)))
    if repo == 'OpenPreserve/format-corpus' and size > 500000:
        return bool(re.search('sign|pades|certif|stamp|increment|append', path, re.I))
    if repo.startswith(('Aspose-PDF/', 'SyncfusionExamples/')) and size > 800000:
        return bool(re.search('sign|pades|certif|stamp|increment|append|form', path, re.I))
    return True


def blob_id(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def files(folder, repo):
    stem = repo.replace('/', '_')
    path = folder/(stem+'.tar.gz')
    if path.exists():
        for name, data in archive(path):
            if selected(repo, name, len(data)):
                yield name, data
        return
    tree = json.loads((folder/(stem+'.tree')).read_bytes())
    if tree['truncated']:
        raise ValueError('incomplete source tree')
    for entry in tree['tree']:
        if entry['type'] != 'blob' or not selected(repo, entry['path'], entry['size']):
            continue
        data = (folder/(entry['sha']+'.blob')).read_bytes()
        if entry['sha'] != blob_id(data):
            raise ValueError('Git blob mismatch')
        if b'%PDF-' in data[:1024]:
            yield entry['path'], data


def survey(folder, sources):
    old = {repo.casefold() for repo in baseline()}
    prior = previous_files(folder)
    rows, inputs, excluded = {}, [], set()
    for source in sources:
        repo = source['repo']
        if repo.casefold() in old:
            raise ValueError('repeated repository')
        old.add(repo.casefold())
        inventory, marked = set(), set()
        for name, data in files(folder, repo):
            key = digest(data)
            inventory.add(key)
            if data.count(b'startxref') < 2 or not MARKER.search(data):
                continue
            marked.add(key)
            if key in rows or key in excluded:
                continue
            if blob_id(data) in prior:
                excluded.add(key)
                continue
            row = dict(repo=repo, path=name, sha256=key, **inspect_updates(data))
            if repo == 'open-eid/SiVa' and name.endswith('/test-files/sample.pdf'):
                ends = revisions(data)
                row['ordinary_lengths'] = [
                    dict(end=end, object=number, length=length, **observe(data[:end], (number, 0), (length, 0)))
                    for end, number, length in [(ends[-2], 6248, 9900), (ends[-1], 6248, 9900),
                                                (ends[-1], 11939, 11941), (ends[-1], 11940, 11942)]
                ]
            rows[key] = row
        inputs.append(dict(repo=repo, commit=source['commit'], unique=len(inventory), marked=len(marked),
                           inventory=digest(''.join(sorted(inventory)).encode())))
    return dict(sources=inputs, baseline_blobs=len(prior), excluded=sorted(excluded),
                documents=dict(Counter(r['status'] for r in rows.values())),
                before=dict(Counter(s for r in rows.values() for s in r.get('states', []))),
                pairs=dict(Counter(c['status'] for r in rows.values() for c in r.get('checks', []))),
                documents_checked=[rows[k] for k in sorted(rows)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    expected = json.loads(REPORT.read_bytes())
    if survey(args.folder, expected['sources']) != expected:
        raise ValueError('independent revision evidence changed')
    print(expected['documents'], expected['pairs'])


if __name__ == '__main__':
    main()
