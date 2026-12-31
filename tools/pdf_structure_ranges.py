"""Reproduce the C range survey from the pinned base revisions, without repair."""

import argparse
import json
import re
import struct
from io import BytesIO
from pathlib import Path

from tools.pdf_form_array_survey import REPORT, source

EVIDENCE = Path('docs/development/pdf-structure-ranges.json')


def lengths(raw, offset, count, bits, minimum, limit):
    stop = offset+(bits*count+7)//8
    if not 0 < count <= 800000 or bits > 32 or stop > limit or limit > len(raw):
        raise ValueError('invalid length column')
    if not bits:
        return [minimum]*count
    binary = ''.join(f'{b:08b}' for b in raw[offset:stop])
    return [minimum+int(binary[i:i+bits], 2) for i in range(0, count*bits, bits)]


def verify_chain(cursor, rows, offsets, locations):
    """Anchor on page and S lengths. Do not select an address by proximity."""
    shifts = set()
    result = {}
    for key in ('O', 'V', 'C'):
        if key not in rows:
            continue
        first, address, count, span = rows[key]
        if offsets.get((first, 0)) != cursor or not 0 < count <= len(locations) or not span:
            raise ValueError(f'{key}: inconsistent first object or length')
        members = [obj for at, obj in locations if cursor <= at < cursor+span]
        if (members != [(first+i, 0) for i in range(count)]
                or not any(at == cursor+span for at, _ in locations)):
            raise ValueError(f'{key}: invalid xref coverage')
        shifts.add(cursor-address)
        result[key] = [first, count, address, cursor, span]
        cursor += span
    info, address, _, _ = rows['I']
    shifts.add(offsets[info, 0]-address)
    if len(shifts) != 1:
        raise ValueError('inconsistent optional table shifts')
    return result, shifts.pop()


def measure(data):
    import pikepdf

    header = data[:4096]
    length = int(re.search(rb'/L\s+(\d+)', header)[1])
    end = int(re.search(rb'/E\s+(\d+)', header)[1])
    pos, size = map(int, re.search(rb'/H\s*\[\s*(\d+)\s+(\d+)\s*\]', header).groups())
    with pikepdf.open(BytesIO(data[:length]), attempt_recovery=False) as doc:
        xref = doc.get_xref_table()
        offsets = {obj: entry.offset for obj, entry in xref.items() if entry.type == 1}
        locations = sorted((at, obj) for obj, at in offsets.items())
        number = int(data[pos:pos+24].split()[0])
        if not doc.is_linearized or offsets[number, 0] != pos or not pos+size < end < length <= len(data):
            raise ValueError('invalid base or hint extent')
        hints = doc.get_object(number, 0)
        raw = hints.read_bytes()
        _, start, bits, minimum, width = struct.unpack_from('>IIHIH', raw)
        pages = len(doc.pages)
        spans = lengths(raw, 36+(pages*bits+7)//8, pages, width, minimum, hints.S)
        if start+size+spans[0] != end or start < pos:
            raise ValueError('first page disagrees with E')
        cursor = start+size+sum(spans)
        first, address, split, total, _, least, width = struct.unpack_from('>IIIIHIH', raw, hints.S)
        rows = {k: struct.unpack_from('>IIII', raw, hints['/'+k]) for k in 'OVCI' if '/'+k in hints}
        limit = min(hints['/'+k] for k in rows if hints['/'+k] > hints.S)
        groups = lengths(raw, hints.S+24, total, width, least, limit)
        if not 0 < split <= total or (split < total and offsets[first, 0] != cursor):
            raise ValueError('shared section disagrees with page lengths')
        shared = sum(groups[split:])
        ranges, delta = verify_chain(cursor+shared, rows, offsets, locations)
        if split < total and cursor-address != delta:
            raise ValueError('shared section has another offset convention')
        root = doc.Root.StructTreeRoot.objgen
        entry = xref[root]
        owner = entry.obj_stream_number if entry.type == 2 else root[0]
        first, count, declared, actual, span = ranges['C']
        if not first <= owner < first+count or actual+span > length:
            raise ValueError('structure root outside C')
        if entry.type == 2:
            container = doc.get_object(owner, 0)
            index = entry.obj_stream_index
            directory = container.read_bytes()[:container.First].split()
            if (container.Type != '/ObjStm' or len(directory) != 2*container.N or not 0 <= index < container.N
                    or int(directory[2*index]) != root[0]):
                raise ValueError('structure root slot mismatch')
        return {'base': length, 'encrypted': doc.is_encrypted, 'hint_bytes': size, 'pages_end': cursor,
                'shared_bytes': shared, 'outline_bytes': rows['O'][3] if 'O' in rows else 0,
                'form_bytes': rows['V'][3], 'declared': declared, 'actual': actual, 'delta': delta,
                'bytes': span, 'first': first, 'count': count, 'root': root[0], 'owner': owner}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    results = {}
    for row in json.loads(REPORT.read_bytes()):
        mode = row['result'].get('C')
        if mode not in ('absolute', 'matched', 'unconfirmed'):
            continue
        result = measure(source(args.folder, row))
        observed = ('matched' if result['delta'] == result['hint_bytes'] else
                    'absolute' if not result['delta'] else 'unconfirmed')
        if observed != mode:
            raise ValueError(row['name']+': unexpected C address')
        results[row['name']] = result
    if args.record:
        EVIDENCE.write_bytes((json.dumps(results, indent=2)+'\n').encode())
    elif results != json.loads(EVIDENCE.read_bytes()):
        raise ValueError('C evidence changed')
    print(f'{len(results)} ranges verified')


if __name__ == '__main__':
    main()
