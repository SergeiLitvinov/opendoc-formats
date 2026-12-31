"""Inventory linearized base revisions in unmodified public PDF corpora (offline)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.errors import FormatError
from opendoc_formats.native.pdf_syntax import Parser, SyntaxBudget

_MAX = 64*1024*1024
_PREFIX = re.compile(rb'/Linearized\b', re.I)
_FOOTER = re.compile(rb'startxref\s+([0-9]{1,20})\s+%%EOF[\x00\s]*\Z')
_OBJECT = re.compile(rb'\d+\s+\d+\s+obj\s*<<')
_TABLE = re.compile(rb'xref\s+\d+\s+\d+\s')
_XREF = re.compile(rb'/Type\s*/XRef\b')


def physical_kind(data, offset, limit):
    """Cross-check the bytes at a specified address without repairing offsets."""
    if not 0 <= offset < limit:
        return None
    if _TABLE.match(data, offset, limit):
        return 'table'
    if _OBJECT.match(data, offset, limit):
        header, sep, _ = data[offset:min(limit, offset+65536)].partition(b'stream')
        if sep and b'endobj' not in header and _XREF.search(header):
            return 'stream'
    return None


def hint_span(data, offset, size, limit):
    if offset < 0 or size <= 0 or offset+size > limit:
        return False
    part = data[offset:offset+size].rstrip(b'\0\t\n\f\r ')
    start = re.search(rb'>>\s*stream(?:\r\n?|\n)', part)
    if not start or not _OBJECT.match(part):
        return False
    header = part[:start.start()]
    ref = re.search(rb'/Length\s+(\d+)\s+(\d+)\s+R\b', header)
    if ref:
        trailer = re.search(rb'endstream\s*endobj\s+(\d+)\s+(\d+)\s+obj\s+(\d{1,20})\s+endobj\Z', part)
        if not trailer or trailer.groups()[:2] != ref.groups():
            return False
        length = int(trailer[3])
    else:
        direct = re.search(rb'/Length\s+(\d{1,20})\b', header)
        trailer = re.search(rb'endstream\s*endobj\Z', part)
        if not direct or not trailer:
            return False
        length = int(direct[1])
    end = start.end()+length
    return end <= trailer.start() and part[end:trailer.start()] in (b'', b'\n', b'\r', b'\r\n')


def classify(data):
    """Use the declared base EOF so appended xrefs cannot masquerade as a mixed pair."""
    result = {'status': 'unconfirmed'}
    try:
        parser = Parser(data, 0, 4096, SyntaxBudget(2048, 32))
        parser.take('integer')
        if parser.take('integer').value != 0 or parser.take('keyword').value != b'obj':
            return result
        header = parser.value()
        if (not isinstance(header, dict) or type(header.get('Linearized')) not in (int, float)
                or header['Linearized'] != 1 or parser.take('keyword').value != b'endobj'):
            return result
        hints = header.get('H')
        if isinstance(hints, list) and all(type(n) is int for n in hints):
            result['H'] = hints
        length = header.get('L')
        if type(length) is not int or not parser.pos < length <= len(data):
            return result
        result['base_bytes'] = length
        footer = _FOOTER.search(data, max(0, length-1024), length)
        if not footer:
            return result
        front = int(footer[1])
        if not parser.pos <= front < length:
            return result
        result['first'] = front
        result['first_kind'] = physical_kind(data, front, length)
        snap = inspect_binary(data[:length], pdf_source=True)
        sections = {dict(item.details)['offset']: dict(item.details) for item in snap.items
                    if item.kind in ('pdf-classic-xref', 'pdf-xref-stream-dictionary', 'pdf-xref-stream')}
        first = sections.get(front)
        if not first or first['prev'] is None or first['prev'] <= front:
            return result
        main = sections.get(first['prev'])
        if not main or main['prev'] is not None:
            return result
        pair = first['kind']+'-'+main['kind']
        result.update(main=main['offset'], pair=pair, mixed_candidate=first['kind'] != main['kind'])
        if (result['first_kind'] != first['kind']
                or physical_kind(data, main['offset'], length) != main['kind']):
            return result
        if not isinstance(hints, list) or len(hints) not in (2, 4) or 'H' not in result:
            return result
        result['spans'] = [hint_span(data, hints[i], hints[i+1], length) for i in range(0, len(hints), 2)]
        supplements = [s['xref_stream'] for s in (first, main) if s['xref_stream'] is not None]
        if supplements:
            result['supplements'] = supplements
            if all(physical_kind(data, off, length) == 'stream' and off in sections
                   and sections[off]['kind'] == 'stream' for off in supplements):
                result['status'] = 'hybrid'
            return result
        result['status'] = 'candidate' if result['mixed_candidate'] or len(hints) == 4 else 'ordinary'
        if result['status'] == 'candidate':
            details = dict(inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True).details)
            info = details.get('linearization_hints', {})
            result['native'] = info.get('status', details.get('object_stream_revision_stop_reason'))
            if info.get('status') == 'decoded-ranges':
                result['decoded_parts'] = len(info['parts'])
                result['records'] = info['records']['status']
    except FormatError as exc:
        result['error'] = type(exc).__name__
    return result


def inventory(path):
    rows = []
    skipped = count = 0
    with zipfile.ZipFile(path) as archive:
        for entry in archive.infolist():
            if not entry.filename.lower().endswith('.pdf'):
                continue
            count += 1
            with archive.open(entry) as stream:
                prefix = stream.read(4096)
                if not _PREFIX.search(prefix):
                    continue
                if entry.file_size > _MAX:
                    skipped += 1
                    continue
                data = prefix+stream.read(_MAX-len(prefix))
            rows.append({'path': entry.filename.partition('/')[2] or entry.filename,
                         'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), **classify(data)})
        return {'commit': archive.comment.decode('ascii'), 'pdf': count, 'oversize': skipped,
                'status': dict(Counter(r['status'] for r in rows)), 'rows': rows}


def summarize(evidence):
    sources = {}
    hashes = set()
    for name, result in evidence.items():
        rows = result['rows']
        hashes.update(r['sha256'] for r in rows)
        source = {k: v for k, v in result.items() if k != 'rows'}
        source['pairs'] = dict(Counter(r['pair'] for r in rows if 'pair' in r))
        source['four_H'] = sum(len(r.get('H', [])) == 4 for r in rows)
        source['verified_spans'] = sum(sum(r.get('spans', [])) for r in rows)
        source['manifest_sha256'] = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
        source['examples'] = [r for r in rows if r['status'] != 'ordinary' or not all(r['spans'])]
        sources[name] = source
    return {'unique_marked': len(hashes), 'sources': sources}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archives', type=Path, nargs='+')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--summary', action='store_true')
    args = parser.parse_args()
    evidence = {}
    for path in args.archives:
        result = inventory(path)
        print(path.name, result['pdf'], result['status'], flush=True)
        evidence[path.name] = result
    args.output.write_bytes((json.dumps(summarize(evidence) if args.summary else evidence, indent=2)+'\n').encode())


if __name__ == '__main__':
    main()
