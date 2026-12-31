"""Screen a second corpus without requiring multiple startxref markers or ObjStm members."""

import argparse
import hashlib
import json
import re
from collections import Counter
from io import BytesIO
from pathlib import Path

from tools.pdf_hybrid_lengths import REPORT as BASE
from tools.pdf_hybrid_lengths import classify, originals
from tools.pdf_xref_roles import walk

REPORT = BASE.with_name('pdf-hybrid-search.json')


def independent(data, pairs):
    """Compare the active chain, selected object address, raw dictionary and encoded bytes."""
    import pikepdf

    try:
        primary, supplements, _ = walk(data)
    except (ValueError, IndexError):
        return 'unresolved-chain'
    if {(s, t) for s, tables in supplements.items() for t in tables} != {
            (p['supplement'], p['table']) for p in pairs}:
        return 'chain-mismatch'
    previous = dict(zip(primary[:-1], primary[1:], strict=True))
    for pair in pairs:
        pair['prev'] = previous.get(pair['table'])
    try:
        with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
            table = doc.get_xref_table()
            for pair in pairs:
                address = pair['supplement']
                match = re.match(rb'(\d+)\s+(\d+)\s+obj\b', data[address:address+128])
                if not match:
                    return 'header-mismatch'
                key = (int(match[1]), int(match[2]))
                entry = table.get(key)
                if entry is not None and (entry.type != 1 or entry.offset not in (0, address)):
                    return 'inactive-address'
                obj = doc.get_object(*key)
                if not isinstance(obj, pikepdf.Stream) or obj.get('/Type') != pikepdf.Name.XRef:
                    return 'type-mismatch'
                record = json.loads(obj.stream_dict.to_json(dereference=True, schema_version=2))
                if pair['kind'] == 'indirect':
                    expected = f"{pair['object']} {pair['generation']} R"
                elif pair['kind'] == 'direct':
                    expected = pair['length']
                else:
                    return 'invalid-length'
                if record.get('/Length') != expected:
                    return 'length-mismatch'
                if 'encoded_end' not in pair:
                    return 'unconfirmed-extent'
                if pair['kind'] == 'indirect':
                    ref = (pair['object'], pair['generation'])
                    target = table.get(ref)
                    source = pair['length_source']
                    if target is None or target.type != 1 or target.offset != source['offset']:
                        return 'inactive-number'
                    scalar = doc.get_object(*ref)
                    if type(scalar) is not int or scalar != source['value']:
                        return 'number-mismatch'
                if obj.read_raw_bytes() != data[pair['encoded_start']:pair['encoded_end']]:
                    return 'payload-mismatch'
                if entry is None or entry.offset == 0:
                    widths = record.get('/W')
                    if (record.get('/Index') != [key[0], 1] or key[1] != 0
                            or widths not in ([1, 3, 0], [1, 3, 1], [1, 4, 1])):
                        return 'unconfirmed-self-entry'
                    raw = obj.read_bytes()
                    offset = int.from_bytes(raw[1:1+widths[1]], 'big')
                    if (len(raw) != sum(widths) or raw[0] != 1 or any(raw[1+widths[1]:])
                            or offset not in (0, address) or (entry is not None and offset != entry.offset)):
                        return 'self-entry-mismatch'
                    pair['self_offset'] = offset
                    pair['active_offset'] = None if entry is None else entry.offset
            if doc.get_warnings():
                return 'warnings'
            if any('self_offset' in p for p in pairs):
                return 'checked-except-offset'
            return 'checked'
    except (pikepdf.PdfError, pikepdf.PasswordError, RuntimeError, TypeError, ValueError, OverflowError):
        return 'unresolved'


def survey(inputs, baseline):
    seen = set(baseline)
    counts, lengths, checks = Counter(), Counter(), Counter()
    evidence = []
    for source, data in inputs:
        key = hashlib.sha256(data).hexdigest()
        if key in seen:
            counts['baseline' if key in baseline else 'duplicate'] += 1
            continue
        seen.add(key)
        if b'%PDF-' not in data[:1024]:
            counts['no-header'] += 1
            continue
        result = classify(data)
        counts[result['status']] += 1
        if result['status'] == 'no-marker':
            continue
        if 'pairs' in result:
            result['independent'] = independent(data, result['pairs'])
            checks[result['independent']] += 1
            lengths.update(p['kind'] for p in result['pairs'])
        evidence.append(dict(source=source, sha256=key, **result))
    return dict(counts=dict(counts), lengths=dict(lengths), checks=dict(checks), evidence=evidence)


def read(folder, manifest):
    for source, key in manifest.items():
        path = folder/(key+'.pdf')
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != key:
            raise ValueError(f'changed source: {source}')
        yield source, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    report = json.loads(REPORT.read_bytes())
    actual = survey(read(args.folder, report['sources']), set(originals()))
    if actual != report['result']:
        raise ValueError('hybrid search evidence changed')
    print(actual['counts'], actual['lengths'], actual['checks'])


if __name__ == '__main__':
    main()
