"""Replay the three pinned rejections without modifying pointers or certifying revisions."""

import argparse
import hashlib
import json
import re
from io import BytesIO
from pathlib import Path

from opendoc_formats.native.pdf_stream_decode import decode
from opendoc_formats.native.pdf_syntax import Name, Parser, SyntaxBudget, finish_stream
from opendoc_formats.native.pdf_xref_streams import decode_xref
from tools.pdf_xref_search import REPORT as SEARCH
from tools.pdf_xref_search import classify

REPORT = SEARCH.with_name('pdf-xref-discrepancies.json')
FOOTER = re.compile(rb'\s+startxref\s+(\d+)\s+%%EOF(?:\r?\n|\Z)')


def tables(data, offset, budget):
    """Two consecutive single-subsection tables, including the empty update."""
    for _ in range(2):
        parser = Parser(data, offset, len(data), budget)
        if parser.take().value != b'xref' or parser.take('integer').value != 0:
            raise ValueError('unexpected table header')
        count = parser.take('integer').value
        if not 0 <= count <= 1000:
            raise ValueError('unexpected row count')
        rows = {}
        for number in range(count):
            address = parser.take('integer').value
            generation = parser.take('integer').value
            state = parser.take().value
            if state == b'n' and generation == 0:
                rows[number] = address
            elif state != b'f':
                raise ValueError('unexpected classic entry')
        if parser.take().value != b'trailer':
            raise ValueError('missing trailer')
        trailer = parser.value()
        footer = FOOTER.match(data, parser.pos)
        if not footer:
            raise ValueError('missing footer')
        yield dict(offset=offset, startxref=int(footer[1]), prev=trailer.get('Prev'),
                   supplement=trailer.get('XRefStm'), count=count), rows
        offset = footer.end()
    if offset != len(data):
        raise ValueError('unexpected terminal data')


def members(data, dictionary, span, budget):
    start, end = span['encoded_start'], span['encoded_end']
    raw, _ = decode(memoryview(data)[start:end], dictionary['Filter'], None, source_start=start,
                    part_limit=100000, byte_limit=200000, budget=budget, location='survey: ')
    first = dictionary['First']
    header = raw[:first].split()
    if not 0 < first < len(raw) or len(header) != 2*dictionary['N'] or not all(v.isdigit() for v in header):
        raise ValueError('invalid member header')
    numbers = list(map(int, header[::2]))
    offsets = [first+int(v) for v in header[1::2]]+[len(raw)]
    if len(set(numbers)) != len(numbers) or offsets[0] != first:
        raise ValueError('invalid member identities')
    for start, stop in zip(offsets, offsets[1:]):
        if not start < stop:
            raise ValueError('invalid member extent')
        parser = Parser(raw, start, stop-start, budget, stop=stop)
        parser.value()
        if raw[parser.pos:stop].strip():
            raise ValueError('unexpected member tail')
    return numbers


def physical(data):
    """Read top-level boundaries in order. Never scan a stream for an object header."""
    budget = SyntaxBudget(100000, 64)
    parser = Parser(data, 0, len(data), budget)
    objects, containers, streams = {}, {}, {}
    while parser.peek().kind == 'integer':
        token = parser.take()
        number = token.value
        if number in objects or parser.take('integer').value != 0 or parser.take().value != b'obj':
            raise ValueError('unexpected object header')
        objects[number] = token.start
        value = parser.value()
        keyword = parser.take().value
        if keyword == b'endobj':
            continue
        if keyword != b'stream' or type(value.get('Length')) is not int or value['Length'] < 0:
            raise ValueError('unsupported object boundary')
        span = finish_stream(parser, value['Length'])
        if value.get('Type') == Name('ObjStm'):
            containers[number] = members(data, value, span, budget)
        if value.get('Type') == Name('XRef'):
            rows, end, _ = decode_xref(data, span['encoded_start'], value, part_limit=100000,
                                       byte_limit=200000, item_limit=1000, budget=budget)
            if end != parser.pos:
                raise ValueError('xref stream extent mismatch')
            streams[number] = rows
    (first, classic), (last, update) = tables(data, parser.peek().start, budget)
    stream, = streams
    if (update or last['count'] or first['prev'] is not None or first['supplement'] is not None
            or first['startxref'] != last['prev'] or classic[stream] != last['supplement']):
        raise ValueError('unexpected declarations')
    direct, packed = {}, {}
    for row in streams[stream]:
        if row['entry_type'] == 1:
            direct[row['object']] = row['offset_or_next_free']
        elif row['entry_type'] == 2:
            packed[row['object']] = (row['object_stream'], row['object_stream_index'])
    # The classic table leaves ObjStm containers free. Only the supplement
    # declares their addresses. Conversely the stream omits its own address.
    if (set(direct)-set(classic) != set(containers) or set(classic)-set(direct) != {stream}
            or any(direct[n] != classic[n] for n in direct.keys() & classic.keys())):
        raise ValueError('classic and stream declarations disagree')
    expected = {n: (container, i) for container, values in containers.items() for i, n in enumerate(values)}
    if not packed or packed != expected or set(packed) & set(objects):
        raise ValueError('member index disagreement')
    deltas = {}
    for number, address in sorted((classic | direct).items()):
        delta = address-objects[number] if number in objects else None
        deltas.setdefault(str(delta) if delta is not None else 'absent', []).append(number)
    return dict(tables=[first, last], stream_object=stream, stream_offset=objects[stream],
                pointer_deltas=[first['startxref']-first['offset'], last['startxref']-last['offset'],
                                last['supplement']-objects[stream]],
                declared_minus_observed=deltas, compressed_slots=len(packed))


def malformed(data):
    # This original's first object has a single '<' and no endobj. These
    # are isolated table fragments, not a validated top-level inventory.
    prefix, marker, _ = data.partition(b'\nxref\n')
    if not marker or not prefix.endswith(b'1 0 obj <\n  /Type /Catalog\n>>'):
        raise ValueError('unexpected malformed prefix')
    (first, base), (last, update) = tables(data, len(prefix)+1, SyntaxBudget(1000, 16))
    if (base != update or last['supplement'] != -1 or last['prev'] is not None
            or any(t['offset'] != t['startxref'] for t in (first, last))):
        raise ValueError('unexpected malformed declarations')
    return dict(tables=[first, last], malformed_object=base[1], isolated_fragments=True)


def survey(folder):
    import pikepdf

    results = {}
    for row in json.loads(SEARCH.read_bytes())['screened']:
        if row['status'] != 'unresolved':
            continue
        name = Path(row['path']).name
        data = (folder/name).read_bytes()
        if hashlib.sha256(data).hexdigest() != row['sha256']:
            raise ValueError(f'{name}: source digest mismatch')
        if classify(data).get('native') != row['native']:
            raise ValueError(f'{name}: strict inspection changed')
        try:
            with pikepdf.open(BytesIO(data), attempt_recovery=False):
                raise ValueError(f'{name}: QPDF unexpectedly accepted the source')
        except pikepdf.PdfError:
            pass
        details = malformed(data) if name == 'bug_1324503.pdf' else physical(data)
        results[name] = dict(sha256=row['sha256'], size=len(data), native=row['native'],
                             qpdf='rejected-without-recovery', ownership_proven=False, **details)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    result = survey(args.folder)
    if args.record:
        REPORT.write_bytes((json.dumps(result, indent=2)+'\n').encode())
    elif result != json.loads(REPORT.read_bytes()):
        raise ValueError('xref discrepancy evidence changed')
    print(len(result), 'originals checked without recovery')


if __name__ == '__main__':
    main()
