"""Replay additional primary xref searches, excluding previously screened PDF bytes."""

import argparse
import hashlib
import json
import re
from io import BytesIO
from pathlib import Path

from tools.pdf_length_search import blob_id
from tools.pdf_primary_lengths import INDEX, archive, classify, inventory, manifest, summarize

REPORT = INDEX.with_name('pdf-primary-more.json')


def backward(row):
    return [s for s in row.get('streams', []) if s['prev'] is not None and s['prev'] < s['offset']]


def independent(data, row):
    """Keep QPDF failures separate from the native owner and dictionary observations."""
    import pikepdf

    historical = False
    try:
        for stream in backward(row):
            at = stream['offset']
            if 'encoded_end' not in stream:
                return 'unconfirmed-extent'
            footer = re.compile(rb'\s*endstream\s+endobj\s+(?:%[^\r\n]*[\r\n]\s*)*startxref\s+(\d+)\s+%%EOF').match(
                data, stream['encoded_end'])
            if not footer or int(footer[1]) != at:
                return 'unconfirmed-footer'
            historical |= bool(data[footer.end():].strip())
            with pikepdf.open(BytesIO(data[:footer.end()]), attempt_recovery=False) as doc:
                obj = doc.get_object(*map(int, data[at:at+32].split()[:2]))
                if obj is None:
                    return 'missing'
                if not isinstance(obj, pikepdf.Stream):
                    return 'not-stream'
                record = json.loads(obj.stream_dict.to_json(schema_version=2, dereference=True))
                length = stream.get('length')
                if stream['kind'] == 'indirect':
                    length = f"{stream['object']} {stream['generation']} R"
                if (record.get('/Length') != length or record.get('/Prev') != stream['prev']
                        or obj.read_raw_bytes() != data[stream['encoded_start']:stream['encoded_end']]):
                    return 'mismatch'
                if doc.get_warnings():
                    return 'warnings'
        return 'checked-prefix' if historical else 'checked'
    except (pikepdf.PdfError, pikepdf.PasswordError, RuntimeError, TypeError, ValueError, OverflowError) as exc:
        return type(exc).__name__


def baseline(folder):
    """Include every PDF blob in earlier trees, even inputs with unrecognized headers."""
    blobs = set()
    for source in json.loads(INDEX.read_bytes())['sources']:
        tree = json.loads((folder/(source['commit']+'.tree')).read_bytes())
        if tree['truncated'] or source['commit'] != tree['sha']:
            raise ValueError('incomplete or changed baseline tree')
        blobs.update(item['sha'] for item in tree['tree'] if item['type'] == 'blob'
                     and item['path'].lower().endswith('.pdf') and item['size'] <= 25_000_000)
    return blobs


def combine(prior, collections, individual, *, previous=()):
    known = set(manifest()).union(previous)
    rows, paths, sources = {}, {}, []
    excluded = set()

    def add(key, entry, repo=None):
        name, blob, row = entry
        if key in known or blob in prior:
            excluded.add(key)
            return
        if key in rows:
            if rows[key] != row:
                raise ValueError('different observations of identical bytes')
            return
        rows[key] = row
        if row['status'] in ('primary', 'unresolved'):
            paths[key] = [repo, name] if repo else name

    for repo, commit, entries in collections:
        before = len(rows)
        for key, entry in entries.items():
            add(key, entry, repo)
        sources.append(dict(repo=repo, commit=commit, inventory=inventory(entries),
                            unique=len(entries), additional=len(rows)-before))
    for key, entry in individual.items():
        add(key, entry)
    return dict(baseline_blobs=inventory(prior), excluded=sorted(excluded), sources=sources,
                individual={key: entry[0] for key, entry in individual.items()}, paths=paths, result=summarize(rows))


def replay(folder, expected, *, prior=None, previous=()):
    checks = {}

    def observe(key, data):
        row = classify(data)
        if key in expected['result']['evidence'] and backward(row):
            checks[key] = independent(data, row)
        return row

    def collections():
        for source in expected['sources']:
            entries = {}
            for name, data in archive(folder/(source['repo'].replace('/', '_')+'.tar.gz')):
                key = hashlib.sha256(data).hexdigest()
                if key not in entries:
                    entries[key] = (name, blob_id(data), observe(key, data))
            yield source['repo'], source['commit'], entries

    individual = {}
    for key, url in expected['individual'].items():
        data = (folder/(key+'.pdf')).read_bytes()
        if hashlib.sha256(data).hexdigest() != key:
            raise ValueError(f'changed file: {key}')
        individual[key] = (url, blob_id(data), observe(key, data))
    result = combine(baseline(folder) if prior is None else prior, collections(), individual, previous=previous)
    result['independent'] = checks
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    report = json.loads(REPORT.read_bytes())
    if replay(args.folder, report) != report:
        raise ValueError('additional primary length evidence changed')
    print(report['result']['counts'], report['result']['lengths'])


if __name__ == '__main__':
    main()
