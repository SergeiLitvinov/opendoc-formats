"""Verify additional PDF archives and individual forms against both earlier inventories."""

import argparse
import hashlib
import json
from pathlib import Path

from tools.pdf_length_search import blob_id
from tools.pdf_primary_lengths import INDEX, archive, inventory
from tools.pdf_primary_more import REPORT as PREVIOUS
from tools.pdf_primary_more import replay

REPORT = INDEX.with_name('pdf-primary-next.json')


def sources():
    return json.loads(INDEX.read_bytes())['sources'] + json.loads(PREVIOUS.read_bytes())['sources']


def prior_blobs(folder, methods):
    blobs = set()
    for source in sources():
        commit = source['commit']
        if methods[commit] == 'tree':
            tree = json.loads((folder/(commit+'.tree')).read_bytes())
            if tree['truncated'] or tree['sha'] != commit:
                raise ValueError('incomplete or changed baseline tree')
            ids = {x['sha'] for x in tree['tree'] if x['type'] == 'blob'
                   and x['path'].lower().endswith('.pdf') and x['size'] <= 25_000_000}
        elif methods[commit] == 'archive':
            keys, ids = set(), set()
            for _, data in archive(folder/(source['repo'].replace('/', '_')+'.tar.gz')):
                keys.add(hashlib.sha256(data).hexdigest())
                ids.add(blob_id(data))
            if inventory(keys) != source['inventory']:
                raise ValueError('changed baseline archive')
        else:
            raise ValueError('unknown inventory method')
        if len(ids) < source['unique']:
            raise ValueError('incomplete baseline')
        blobs.update(ids)
    return blobs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    expected = json.loads(REPORT.read_bytes())
    methods = expected.pop('baseline_methods')
    prior = prior_blobs(args.folder, methods)
    previous = json.loads(PREVIOUS.read_bytes())['individual']
    if replay(args.folder, expected, prior=prior, previous=previous) != expected:
        raise ValueError('additional primary length evidence changed')
    print(expected['result']['counts'], expected['result']['lengths'])


if __name__ == '__main__':
    main()
