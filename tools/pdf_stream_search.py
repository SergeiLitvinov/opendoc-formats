"""Screen pinned PDF originals for compressed lengths and direct ObjStm → XRef edges."""

import argparse
import hashlib
import json
import re
from collections import Counter
from io import BytesIO
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_syntax import Parser, Reference, SyntaxBudget, finish_stream
from tools.pdf_transitive_refs import outgoing
from tools.pdf_xref_roles import walk
from tools.pdf_xref_search import REPORT as INDEX
from tools.pdf_xref_search import archive

REPORT = INDEX.with_name('pdf-stream-search.json')
MARKER = re.compile(rb'/(?:O|#4[fF])(?:b|#62)(?:j|#6[aA])(?:S|#53)(?:t|#74)(?:m|#6[dD])')


def inspect_current(data):
    """Use QPDF's active records, retaining indirect integers through JSON v2."""
    import pikepdf

    hits = []
    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        table = doc.get_xref_table()
        compressed = {k: v for k, v in table.items() if v.type == 2}
        if not compressed:
            return dict(status='no-members')
        targets = {}
        for key, entry in table.items():
            if entry.type != 1 or not 0 < entry.offset < len(data):
                continue
            start = entry.offset
            obj = doc.get_object(*key)
            if not isinstance(obj, pikepdf.Stream):
                continue
            if obj.get('/Type') == pikepdf.Name.XRef:
                targets[key] = start
            length = json.loads(obj.stream_dict.to_json(dereference=True, schema_version=2)).get('/Length')
            ref = re.fullmatch(r'(\d+) (\d+) R', str(length))
            if ref and (ident := (int(ref[1]), int(ref[2]))) in compressed:
                hits.append(dict(kind='length', stream=list(key), offset=start, member=list(ident)))
        if targets:
            for ident in compressed:
                for target in outgoing(doc.get_object(*ident), pikepdf):
                    if target in targets:
                        hits.append(dict(kind='xref', stream=list(target), offset=targets[target], member=list(ident)))
        for hit in hits:
            record = compressed[tuple(hit['member'])]
            hit.update(container=record.obj_stream_number, slot=record.obj_stream_index)
        warnings = doc.get_warnings()
        status = 'warnings' if warnings else 'checked'
        if len(warnings) == 1 and 'xref entry for the xref stream itself is missing' in warnings[0]:
            status = 'missing-self'
        return dict(status=status, members=len(compressed),
                    streams=len(targets), hits=hits)


def verify(data, hits, *, missing_self=False):
    """Distinguish a matching scalar from a proven graph edge and physical owner."""
    import pikepdf

    snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                              pdf_transitive_refs=True, limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
    info = dict(snapshot.details)
    members = {(m['object_stream'], m['index']): m for item in snapshot.items
               if item.kind == 'pdf-compressed-object' for m in [dict(item.details)]}
    edges = [(path, r) for path, group in (('direct', info['compressed_member_reference_declarations']),
                                         ('transitive', info['transitive_references']['edges']))
             for r in group if r['source_context'] == 'current' and r['ownership_proven']]
    results = []
    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        table = doc.get_xref_table()
        for hit in hits:
            target = tuple(hit['stream'])
            member = members[hit['container'], hit['slot']]
            if (member['object'] != hit['member'][0] or member['generation'] != hit['member'][1]
                    or member['container_offset'] != table[hit['container'], 0].offset):
                raise ValueError('container or member disagreement')
            raw = doc.get_object(*target).read_raw_bytes()
            parser = Parser(data, hit['offset'], len(data), SyntaxBudget(3000000, 96))
            if ((parser.take('integer').value, parser.take('integer').value) != target
                    or parser.take('keyword').value != b'obj'):
                raise ValueError('stream identity disagreement')
            dictionary = parser.value()
            if parser.take('keyword').value != b'stream':
                raise ValueError('missing stream')
            if hit['kind'] == 'length':
                if (dictionary['Length'] != Reference(*hit['member'])
                        or member.get('nonnegative_integer') != len(raw)):
                    raise ValueError('length mismatch')
            extent = finish_stream(parser, len(raw))
            if data[extent['encoded_start']:extent['encoded_end']] != raw:
                raise ValueError('stream bytes disagree')
            result = dict(**extent, sha256=hashlib.sha256(raw).hexdigest())
            if info.get('object_stream_revision_stop_reason'):
                result['revision_stop'] = info['object_stream_revision_stop_reason']
            for path, edge in edges:
                if (edge.get('target_stream_extent') != extent or edge['reference']['object'] != target[0]
                        or edge['target_generation'] != target[1]):
                    continue
                if hit['kind'] == 'length':
                    obs = edge.get('target_stream_length_observation', {})
                    if (not obs.get('ownership_proven') or obs['object'] != member['object']
                            or obs.get('container_locator') != member['container_locator']
                            or obs['value'] != len(raw)):
                        continue
                    result['length_revision'] = obs['revision_xref']
                elif edge['source_object'] == member['object'] and 'target_xref_stream_role' in edge:
                    result['role'] = edge['target_xref_stream_role']
                else:
                    continue
                result['stream_revision'] = edge['target_revision_xref']
                result['path'] = path
                if 'length_revision' in result:
                    primary, _, _ = walk(data)
                    if len(primary) == 1 and not (result['stream_revision'] == result['length_revision'] == primary[0]):
                        raise ValueError('owner does not match the sole primary xref')
                break
            results.append(result)
        warnings = doc.get_warnings()
        if warnings and not (missing_self and len(warnings) == 1
                             and 'xref entry for the xref stream itself is missing' in warnings[0]):
            raise ValueError('warnings during stream read')
    return results


def earlier(data, omitted=None):
    """Only whole, unchanged prefixes ending at an earlier primary on the Prev chain."""
    endings = list(re.finditer(rb'startxref\s+(\d{1,18})\s+%%EOF(?:[ \t]*(?:\r\n?|\n)|\Z)', data))
    if len(endings) < 2:
        return
    try:
        primary, _, _ = walk(data)
    except (ValueError, IndexError):
        return
    previous = set(primary[1:])
    marker = MARKER.search(data)
    if marker is None:
        return
    sizes = [m.end() for m in endings[:-1] if int(m[1]) in previous and marker.end() <= m.end()]
    if len(sizes) > 32:
        if omitted is not None:
            omitted.append(len(sizes)-32)
        sizes = [sizes[i*(len(sizes)-1)//31] for i in range(32)]
    for size in sizes:
        yield data[:size]


def assess(data):
    import pikepdf

    try:
        row = inspect_current(data)
    except pikepdf.PasswordError:
        return dict(status='password')
    except (pikepdf.PdfError, RuntimeError, ValueError, TypeError, IndexError, OverflowError):
        return dict(status='unresolved')
    if any(h['kind'] == 'xref' for h in row.get('hits', [])):
        try:
            primary, supplements, _ = walk(data)
        except (ValueError, IndexError):
            return dict(row, status='xref-unresolved')
        for offset in sorted(set(primary) | set(supplements)):
            start = offset
            while start > 0 and offset-start < 18 and data[start-1:start].isdigit():
                start -= 1
            if start != offset and data[offset:offset+1].isdigit():
                number = int(re.match(rb'\d{1,32}', data[start:offset+32])[0])
                row.update(status='split-header', declared=offset, header=start, number=number)
        try:
            snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True,
                                      limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
        except (InvalidDocumentError, UnsupportedDocumentError, ResourceLimitError) as exc:
            if row['status'] != 'split-header':
                row['status'] = 'xref-unresolved'
            return dict(row, native_stop=str(exc)[:150])
        if row['status'] == 'split-header':
            raise ValueError('native parser accepted a split object number')
        addresses = {(s['offset'], s['stream_object'], s['stream_generation']) for item in snapshot.items
                     if item.kind == 'pdf-xref-stream' for s in [dict(item.details)]}
        for hit in row['hits']:
            if hit['kind'] == 'xref' and (hit['offset'], *hit['stream']) not in addresses:
                row['status'] = 'xref-address-mismatch'
    if row.get('hits') and row['status'] in ('checked', 'missing-self'):
        try:
            row['physical'] = verify(data, row['hits'], missing_self=row['status'] == 'missing-self')
        except (InvalidDocumentError, UnsupportedDocumentError, ResourceLimitError) as exc:
            row['native_stop'] = str(exc)[:150]
    return row


def scan(path, source):
    seen, rows = set(), {}
    for name, data in archive(path):
        digest = hashlib.sha256(data).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        if not MARKER.search(data):
            continue
        omitted = []
        prefixes = {hashlib.sha256(p).hexdigest(): dict(size=len(p), **assess(p)) for p in earlier(data, omitted)}
        rows[digest] = dict(path=name, prefixes=prefixes, omitted=sum(omitted), **assess(data))
    if hashlib.sha256(''.join(sorted(seen)).encode()).hexdigest() != source['inventory']:
        raise ValueError(f'collection changed: {path}')
    return rows


def summarize(collections):
    seen, inputs, candidates, sampled = set(), [], [], []
    counts, prefixes = Counter(), {}
    members = streams = 0
    for source, rows in collections:
        inputs.append(dict(repo=source['repo'], inventory=source['inventory'], marked=len(rows)))
        for digest, row in sorted(rows.items()):
            if digest in seen:
                continue
            seen.add(digest)
            if row.get('omitted'):
                sampled.append(dict(repo=source['repo'], path=row['path'], sha256=digest, omitted=row['omitted']))
            for key, prefix in row['prefixes'].items():
                prefixes.setdefault(key, dict(repo=source['repo'], path=row['path'], original=digest,
                                              sha256=key, **prefix))
            counts[row['status']] += 1
            if row['status'] == 'checked':
                members += row['members']
                streams += row['streams']
            if row.get('hits'):
                candidates.append(dict(repo=source['repo'], sha256=digest,
                                       **{k: v for k, v in row.items() if k not in ('prefixes', 'omitted')}))
    distinct = [r for key, r in prefixes.items() if key not in seen]
    return dict(sources=inputs, unique_marked=len(seen), status=dict(sorted(counts.items())),
                sampled=sampled, prefix_status=dict(sorted(Counter(r['status'] for r in distinct).items())),
                prefix_candidates=[r for r in distinct if r.get('hits')],
                checked_members=members, checked_xref_streams=streams, candidates=candidates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    expected = json.loads(REPORT.read_bytes())
    names = {s['repo'] for s in expected['sources']}
    sources = json.loads(INDEX.read_bytes())['sources']
    actual = summarize((s, scan(args.folder/(s['repo'].replace('/', '_')+'.tar.gz'), s))
                       for s in sources if s['repo'] in names)
    if actual != expected:
        raise ValueError('stream search evidence changed')
    print(actual['unique_marked'], 'marked originals,', len(actual['candidates']), 'candidates')


if __name__ == '__main__':
    main()
