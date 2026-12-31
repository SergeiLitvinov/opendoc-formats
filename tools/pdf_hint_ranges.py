"""Offline per-record check of hash-pinned PDF hint streams against QPDF xrefs."""

import argparse
import hashlib
import json
import re
import struct
from collections import Counter
from io import BytesIO
from pathlib import Path

from tools.pdf_linearized_acceptance import EVIDENCE, source

REPORT = EVIDENCE.with_name('pdf-hint-ranges.json')


def columns(payload, widths):
    """Decode byte-aligned columns as big integers, independently of the SDK."""
    cursor = 0
    for width, count in widths:
        length = (width*count+7)//8
        if not 0 <= width <= 32 or not 0 <= count <= 100000 or cursor+length > len(payload):
            raise ValueError('bad hint column')
        word = int.from_bytes(payload[cursor:cursor+length], 'big')
        mask = (1 << width)-1
        yield [(word >> (8*length-width*(i+1))) & mask for i in range(count)]
        cursor += length
    if cursor != len(payload):
        raise ValueError('unconsumed hint bytes')


def page_rows(raw, count):
    header = struct.unpack_from('>IIHIHIHIHHHHH', raw)
    layout = [(header[i], count) for i in (2, 4, 9)]
    prefix = sum((w*n+7)//8 for w, n in layout)
    objects, lengths, refs = columns(raw[36:36+prefix], layout)
    rest = [(header[i], sum(refs)) for i in (10, 11)]+[(header[i], count) for i in (6, 8)]
    _, _, offsets, sizes = columns(raw[36+prefix:], rest)
    start = header[1]
    for i in range(count):
        length = header[3]+lengths[i]
        yield start, length, header[0]+objects[i], header[5]+offsets[i], header[7]+sizes[i]
        start += length


def optional_rows(key, raw):
    if key == 'B':
        first, address, count, *widths = struct.unpack_from('>IIIHHHH', raw)
        files, amounts, sizes, refs = columns(raw[20:], [(w, count) for w in widths])
        if any(refs):
            raise ValueError('unsupported shared embedded file')
        for file, amount, size in zip(files, amounts, sizes, strict=True):
            yield first, address, amount, size, [], file
            first += amount
            address += size
    elif key in ('C', 'V'):
        first, address, count, length, links, bits = struct.unpack_from('>IIIIIH', raw)
        ids, = columns(raw[22:], [(bits, links)])
        yield first, address, count, length, ids, None
    elif key in ('O', 'E', 'I'):
        yield *struct.unpack('>IIII', raw), [], None
    else:
        raise ValueError('unexpected table '+key)


def stream_range(data, stream, offsets, following):
    obj, gen = stream.objgen
    start = offsets[obj]
    stop = following[start]
    head = re.match(rb'(\d+)\s+(\d+)\s+obj\b', data[start:start+48])
    marker = re.compile(rb'>>\s*stream(?:\r\n|\n|\r)').search(data, start, stop)
    if not head or (int(head[1]), int(head[2])) != (obj, gen) or not marker:
        raise ValueError('invalid Contents object')
    tail = re.compile(rb'\s*endstream\s*endobj\b').match(data, marker.end()+int(stream.Length), stop)
    if not tail or data[tail.end():stop].strip():
        raise ValueError('unconfirmed stream boundary')
    return obj, start, tail.end()


def check(data, case):
    import pikepdf

    from opendoc_formats.anatomy import AnatomyLimits, inspect_binary

    base = data[:case['native']['base_bytes']]
    if hashlib.sha256(base).hexdigest() != case['native']['base_sha256']:
        raise ValueError('base hash mismatch')
    with pikepdf.open(BytesIO(base), attempt_recovery=False) as doc:
        pos, size = map(int, re.search(rb'/H\s*\[\s*(\d+)\s+(\d+)\s*\]', base[:512]).groups())
        offsets = {n: v.offset for (n, gen), v in doc.get_xref_table().items() if v.type == 1 and not gen}
        locations = sorted(set(offsets.values()) | {int(re.search(rb'/Prev\s+(\d+)', base[:4096])[1])})
        following = dict(zip(locations, locations[1:]))
        number = int(base[pos:pos+32].split()[0])
        if offsets[number] != pos or not doc.is_linearized:
            raise ValueError('bad hint address')
        hints = doc.get_object(number, 0)
        raw = hints.read_bytes()
        if hashlib.sha256(raw).hexdigest() != case['native']['decoded_sha256']:
            raise ValueError('decoded hint hash mismatch')
        snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                                  limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
        native = dict(snapshot.details)['linearization_hints']['records']
        pages = []
        for index, (leaf, row, actual) in enumerate(zip(doc.pages, page_rows(raw[:hints.S], len(doc.pages)),
                                                        native['pages'], strict=True)):
            start, length, count, delta, span = row
            start += size if start >= pos else 0
            if (index, leaf.objgen[0], start, length, count, delta, span) != tuple(actual[k] for k in (
                    'page_index', 'first_object', 'start', 'length', 'object_count', 'content_offset', 'content_length')):
                raise ValueError(f'page hint disagreement {index}')
            value = leaf.Contents
            streams = list(value) if isinstance(value, pikepdf.Array) else [value]
            parts = [stream_range(base, s, offsets, following) for s in streams]
            lo, hi = min(p[1] for p in parts), max(p[2] for p in parts)
            if (lo, hi) != (actual['stream_start'], actual['stream_end']):
                raise ValueError('stream extent disagreement')
            if isinstance(value, pikepdf.Array) and parts != [(p['object'], p['start'], p['end'])
                                                              for p in actual['content_streams']]:
                raise ValueError('stream sequence disagreement')
            a, b = start+delta, start+delta+span
            adjacent = all(following[p[1]] == q[1] for p, q in zip(parts, parts[1:]))
            if not a <= lo < hi <= b <= start+length:
                result = 'outside'
            elif (a, b) == (start, start+length):
                result = 'whole-page'
            elif not adjacent:
                result = 'covered'
            elif a == lo and b <= following[parts[-1][1]]:
                result = 'exact'
            else:
                result = 'excess'
            status = 'mismatch' if result in ('outside', 'excess') else result
            issue = result if status == 'mismatch' else None
            if actual['content_status'] != status or actual.get('content_range_issue') != issue:
                raise ValueError('Contents verdict disagreement')
            pages.append([index, a, b, result, [list(part) for part in parts]])
        optional = {}
        tables = sorted((at, key[1:]) for key, at in hints.items() if key in ('/O', '/C', '/I', '/E', '/B', '/V'))
        if set(native['optional']) != {key for _, key in tables}:
            raise ValueError('table inventory disagreement')
        for i, (at, key) in enumerate(tables):
            stop = tables[i+1][0] if i+1 < len(tables) else len(raw)
            rows = optional_rows(key, raw[at:stop])
            table = native['optional'][key]
            optional[key] = []
            for row, actual in zip(rows, table['rows'], strict=True):
                first, address, count, length, links, file = row
                start = offsets[first]
                end = start
                for number in range(first, first+count):
                    if offsets[number] != end or not re.match(rb'%d\s+0\s+obj\b' % number, base[end:end+48]):
                        raise ValueError('nonconsecutive xref members')
                    end = following[end]
                if end-start != length:
                    raise ValueError('optional span length disagreement')
                declared = address+(size if address >= pos else 0)
                if (row != (actual['first_object'], actual['offset'], actual['object_count'], actual['length'],
                            actual['shared'], actual.get('file_object')) or actual['start'] != declared
                        or actual['end'] != declared+length or (table['status'] == 'matched') != (start == declared)):
                    raise ValueError('optional hint disagreement '+key)
                optional[key].append(dict(table_offset=at, first=first, count=count, raw=address,
                                          declared=declared, start=start, end=end, shared=links, file=file))
        return {'hint_size': size, 'contents': pages, 'optional': optional}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    results = {}
    for case in json.loads(EVIDENCE.read_bytes())['cases']:
        try:
            results[case['name']] = check(source(args.folder, case), case)
        except Exception as exc:
            raise ValueError(case['name']) from exc
    if args.record:
        REPORT.write_bytes((json.dumps(results, indent=2)+'\n').encode())
    elif json.loads(REPORT.read_bytes()) != results:
        raise ValueError('unexpected record evidence')
    print(Counter(p[3] for r in results.values() for p in r['contents']))


if __name__ == '__main__':
    main()
