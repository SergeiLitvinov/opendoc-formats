"""Replay pinned hybrid PDFs and distinguish declared, selected and physical length owners."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from opendoc_formats.native.pdf_syntax import Parser, Reference, SyntaxBudget, finish_stream
from tools.pdf_xref_search import KEY, SOURCES, cases
from tools.pdf_xref_search import REPORT as INDEX
from tools.pdf_xref_targets import ERRORS

REPORT = INDEX.with_name('pdf-hybrid-lengths.json')
LIMITS = AnatomyLimits(max_items=800000, max_pdf_tokens=3000000)
# The two VA endpoints returned different content from the pinned forms.
EXCLUDED = ('9547b6afa16817c2ffc3567e9371c67087ba1c09e7bcb00f9b0df33e2d120972',
            '9024cc610986b0770148eaaa0ba56ae90c952e48f75ecdc7b76a816068f92a84')


def originals():
    rows = json.loads(INDEX.read_bytes())['screened'] + json.loads(SOURCES.read_bytes())
    rows.extend(row for row, *_ in cases())
    rows.extend(json.loads(INDEX.with_name('pdf-length-search.json').read_bytes())['documents_checked'])
    rows.extend(json.loads(INDEX.with_name('pdf-form-group-survey.json').read_bytes()))
    return sorted({row['sha256'] for row in rows}.difference(EXCLUDED))


def classify(data):
    if not KEY.search(data):
        return dict(status='no-marker')
    try:
        snapshot = inspect_binary(data, pdf_source=True, limits=LIMITS)
    except ERRORS as exc:
        return dict(status='unresolved', reason=str(exc)[:150])
    if not dict(snapshot.details)['header'].startswith('%PDF-1.'):
        return dict(status='other-version')
    sections = {s['offset']: s for item in snapshot.items for s in [dict(item.details)]}
    pairs = []
    budget = SyntaxBudget(LIMITS.max_pdf_tokens, LIMITS.max_pdf_depth)
    for table in sections.values():
        offset = table['xref_stream']
        if table['kind'] != 'table' or offset is None:
            continue
        section = sections[offset]
        parser = Parser(data, section['dictionary_start'], LIMITS.max_part_bytes, budget,
                        stop=section['dictionary_end'])
        length = parser.value().get('Length')
        row = dict(table=table['offset'], supplement=offset)
        if type(length) is int and length >= 0:
            row.update(kind='direct', length=length)
            body = Parser(data, section['dictionary_end'], LIMITS.max_part_bytes, budget)
            try:
                if body.take().value != b'stream':
                    raise ValueError('missing stream keyword')
                extent = finish_stream(body, length)
            except ERRORS as exc:
                row['extent_error'] = str(exc)[:150]
            else:
                row.update(extent)
        elif isinstance(length, Reference):
            row.update(kind='indirect', object=length.object, generation=length.generation)
        else:
            row.update(kind='invalid')
        pairs.append(row)
    if not pairs:
        return dict(status='no-pair')
    result = dict(status='hybrid', pairs=pairs)
    if any(p['kind'] == 'indirect' for p in pairs):
        try:
            full = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True, limits=LIMITS)
        except ERRORS as exc:
            result['stop'] = str(exc)[:150]
        else:
            info = dict(full.details)
            result['owners'] = info.get('xref_length_owners', [])
            result['stop'] = info.get('object_stream_revision_stop_reason')
            streams = {s['offset']: s for item in full.items if item.kind == 'pdf-xref-stream'
                       for s in [dict(item.details)]}
            for pair in pairs:
                stream = streams.get(pair['supplement'], {})
                if pair['kind'] == 'indirect' and 'length_source' in stream:
                    pair.update({k: stream[k] for k in ('encoded_start', 'encoded_end', 'length_source')})
    return result


def survey(folder, keys):
    counts, lengths, evidence = Counter(), Counter(), []
    for key in keys:
        data = (folder/(key+'.pdf')).read_bytes()
        if hashlib.sha256(data).hexdigest() != key:
            raise ValueError(f'original changed: {key}')
        result = classify(data)
        counts[result['status']] += 1
        lengths.update(p['kind'] for p in result.get('pairs', []))
        if result['status'] != 'no-marker':
            evidence.append(dict(sha256=key, **result))
    return dict(excluded=list(EXCLUDED), inventory=hashlib.sha256(''.join(keys).encode()).hexdigest(),
                counts=dict(counts), lengths=dict(lengths), evidence=evidence)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    expected = json.loads(REPORT.read_bytes())
    if survey(args.folder, originals()) != expected:
        raise ValueError('hybrid length evidence changed')
    print(expected['counts'], expected['lengths'])


if __name__ == '__main__':
    main()
