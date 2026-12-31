"""Offline QPDF survey of field arrays in hash-pinned linearized base revisions."""

import argparse
import json
import re
import struct
from io import BytesIO
from pathlib import Path

from tools.pdf_linearized_acceptance import source

REPORT = Path('docs/development/pdf-form-array-survey.json')


def structure(doc, hints, pos, size, length):
    """Require exact xref boundaries for C and consecutive physical objects."""
    if '/C' not in hints:
        return 'absent', ()
    first, start, count, span = struct.unpack_from('>IIII', hints.read_bytes(), hints.C)
    locations = sorted((v.offset, n, generation) for (n, generation), v in doc.get_xref_table().items()
                       if v.type == 1)
    if count and count <= len(locations):
        for mode, begin in [('matched', start+size if start >= pos else start), ('absolute', start)]:
            end = begin+span
            if not begin < end <= length or (begin < pos+size and pos < end):
                continue
            members = [(n, generation) for at, n, generation in locations if begin <= at < end]
            if (any(at == begin for at, _, _ in locations) and any(at == end for at, _, _ in locations)
                    and members == [(first+i, 0) for i in range(count)]):
                return mode, range(first, first+count)
    return 'unconfirmed', ()


def measure(data):
    import pikepdf

    header = data[:4096]
    h = re.search(rb'/H\s*\[\s*(\d+)\s+(\d+)\s*\]', header)
    declared = re.search(rb'/L\s+(\d+)', header)
    if not h or not declared or not re.search(rb'/Linearized\b', header):
        return {'status': 'no-header'}
    pos, size = map(int, h.groups())
    length = int(declared[1])
    if not 0 < pos < pos+size <= length <= len(data):
        raise ValueError('invalid revision extent')
    with pikepdf.open(BytesIO(data[:length]), attempt_recovery=False) as doc:
        xref = doc.get_xref_table()
        number = int(data[pos:pos+24].split()[0])
        if not doc.is_linearized or xref[number, 0].offset != pos:
            return {'status': 'unconfirmed-base'}
        hints = doc.get_object(number, 0)
        form = doc.Root.get('/AcroForm')
        if form is None:
            return {'status': 'no-form'}
        mode, owners = structure(doc, hints, pos, size, length)
        arrays = {'XFA': 0, 'Fields': 0, 'Kids': 0}
        indirect = []

        def inspect(key, value):
            if not isinstance(value, pikepdf.Array):
                raise ValueError(f'expected array for {key}')
            arrays[key] += 1
            if not value.is_indirect:
                return
            entry = xref[value.objgen]
            item = {'key': key, 'ref': list(value.objgen), 'in_C': False}
            if entry.type == 2:
                owner = entry.obj_stream_number
                container = doc.get_object(owner, 0)
                index = entry.obj_stream_index
                if (not isinstance(container, pikepdf.Stream) or container.Type != '/ObjStm'
                        or not 0 <= index < container.N or xref[owner, 0].type != 1):
                    raise ValueError('invalid object stream')
                directory = container.read_bytes()[:container.First].split()
                if len(directory) != 2*container.N or int(directory[2*index]) != value.objgen[0]:
                    raise ValueError('array slot mismatch')
                item.update(owner=owner, slot=index, in_C=bool(owners and owner in owners))
            indirect.append(item)

        if isinstance(form.get('/XFA'), pikepdf.Array):
            inspect('XFA', form.XFA)
        inspect('Fields', form.Fields)
        pending = list(form.Fields)
        seen = set()
        while pending:
            node = pending.pop()
            if not node.is_indirect or node.objgen in seen:
                raise ValueError('unconfirmed field tree')
            seen.add(node.objgen)
            if '/Kids' in node:
                inspect('Kids', node.Kids)
                pending.extend(node.Kids)
        return {'status': 'checked', 'C': mode,
                'V': '/V' in hints, 'arrays': arrays, 'indirect': indirect}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    rows = json.loads(REPORT.read_bytes())
    for row in rows:
        if measure(source(args.folder, row)) != row['result']:
            raise ValueError(f"{row['name']}: array evidence changed")
    print(f'{len(rows)} files verified')


if __name__ == '__main__':
    main()
