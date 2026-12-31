"""Offline cross-checks of hash-pinned public linearized originals, without rewriting PDFs."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
from collections import Counter
from io import BytesIO
from pathlib import Path

EVIDENCE = Path('docs/development/pdf-linearized-evidence.json')


def shared_ranges(raw, first, base, size, pos, offsets, page_end):
    """Decode S independently and verify every physical member against QPDF."""
    rest, cursor, split, total, bits, minimum, width = struct.unpack_from('>IIIIHIH', raw)
    if not 0 < split <= total <= len(offsets) or max(bits, width) > 32:
        raise ValueError('unsupported group profile')
    stream = BytesIO(raw[24:])

    def column(n):
        length = (total*n+7)//8
        data = stream.read(length)
        if len(data) != length:
            raise ValueError('truncated shared column')
        if not n:
            return [0]*total
        binary = ''.join(f'{b:08b}' for b in data)
        return [int(binary[i:i+n], 2) for i in range(0, total*n, n)]

    lengths = column(width)
    signatures = sum(column(1))*16
    if len(stream.read(signatures)) != signatures:
        raise ValueError('truncated group signature')
    counts = column(bits)
    if stream.read(1):
        raise ValueError('trailing shared data')
    locations = sorted(offsets)
    slots = {address: i for i, address in enumerate(locations)}
    result = []
    number, address = base, first
    for i, delta in enumerate(counts):
        if i == split:
            number, address = rest, cursor+(size if cursor >= pos else 0)
        index = slots.get(address)
        end = address+minimum+lengths[i]
        if (index is None or index+delta+1 >= len(locations) or locations[index+delta+1] != end
                or (i+1 == split and end != page_end)):
            raise ValueError('shared group boundary mismatch')
        members = locations[index:index+delta+1]
        if any(offsets[at] != number+j for j, at in enumerate(members)):
            raise ValueError('nonconsecutive physical members')
        result.append((number, members))
        number += delta+1
        address = end
    return result


def shared_witness(doc, data, pikepdf):
    """Check V membership against shared groups and an independent field walk."""
    pos, size = map(int, re.search(rb'/H\s*\[\s*(\d+)\s+(\d+)', data[:512]).groups())
    hints = doc.get_object(int(data[pos:pos+24].split()[0]), 0)
    raw = hints.read_bytes()
    page = struct.unpack_from('>IIHIHIHIHHHHH', raw)
    pages = len(doc.pages)
    count_offset = 36+sum((pages*page[i]+7)//8 for i in (2, 4))
    count_bits, id_bits = page[9:11]
    count_bytes = (count_bits+7)//8
    encoded = raw[count_offset:count_offset+count_bytes]
    declared = int.from_bytes(encoded, 'big') >> (8*count_bytes-count_bits)
    start, _, count, _, links, width = struct.unpack_from('>IIIIIH', raw, hints.V)
    first = struct.unpack_from('>I', raw, 4)[0]
    xref = doc.get_xref_table()
    offsets = {v.offset: n for (n, gen), v in xref.items() if not gen and v.type == 1}
    first += size if first >= pos else 0
    base = offsets[first]
    stop = min([n for k, n in hints.items() if k in ('/T', '/O', '/A', '/E', '/V', '/C', '/I', '/L', '/R', '/B')
                and n > hints.S], default=len(raw))
    page_end = int(re.search(rb'/E\s+(\d+)', data[:512])[1])
    ranges = shared_ranges(raw[hints.S:stop], first, base, size, pos, offsets, page_end)
    if not links or not width or width > 32 or links > len(ranges):
        raise ValueError('unsupported group profile')
    payload = raw[hints.V+22:hints.V+22+(width*links+7)//8]
    binary = ''.join(f'{b:08b}' for b in payload)
    ids = [int(binary[i:i+width], 2) for i in range(0, links*width, width)]
    owners = set()
    form = doc.Root.AcroForm
    pending = list(form.Fields)+list(form.DR.Font.values())
    seen = set()
    while pending:
        obj = pending.pop()
        if not isinstance(obj, (pikepdf.Dictionary, pikepdf.Array, pikepdf.Stream)):
            continue
        if obj.is_indirect:
            if obj.objgen in seen:
                continue
            seen.add(obj.objgen)
            entry = xref[obj.objgen]
            owner = entry.obj_stream_number if entry.type == 2 else obj.objgen[0]
            if not start <= owner < start+count:
                owners.add(owner)
        if isinstance(obj, pikepdf.Array):
            pending.extend(obj)
        elif isinstance(obj, pikepdf.Dictionary):
            pending.extend(v for k, v in obj.items() if k not in ('/Parent', '/P') and isinstance(
                v, (pikepdf.Dictionary, pikepdf.Array, pikepdf.Stream)))
    if max(ids) >= len(ranges) or len(set(ids)) != links:
        raise ValueError('bad shared identifier')
    targets = [ranges[i][0] for i in ids]
    members = [ranges[i][1] for i in ids]
    expected = {offsets[at] for group in members for at in group}
    if expected != owners:
        raise ValueError((sorted(owners-expected), sorted(expected-owners)))
    result = {'first': base, 'width': width, 'ids': ids, 'objects': targets,
              'offsets': [group[0] for group in members]}
    if declared > (1 << id_bits):
        result['page_excess'] = {'declared': declared, 'bits': id_bits, 'capacity': 1 << id_bits,
                                 'count_offset': count_offset, 'count_bits': count_bits, 'encoded': encoded.hex()}
    if any(len(group) > 1 for group in members):
        result['members'] = members
    return result


def form_witness(doc, pikepdf):
    """Independent object identities in the base revision, without rendering XFA."""
    form = doc.Root.AcroForm
    pending = list(form.Fields)
    fields, widgets = set(), set()
    while pending:
        field = pending.pop()
        if field.objgen in fields:
            continue
        fields.add(field.objgen)
        pending.extend(field.get('/Kids', []))
        if field.get('/Subtype') == '/Widget':
            widgets.add(field.objgen)
    targets = {x.K.Obj.objgen for x in doc.objects if isinstance(x, pikepdf.Dictionary)
               and isinstance(x.get('/K'), pikepdf.Dictionary) and x.K.get('/Type') == '/OBJR'}
    return {'fields': len(fields), 'widgets': len(widgets), 'untagged': len(widgets-targets),
            'field_ids': sorted(n for n, gen in fields if not gen),
            'widget_ids': sorted(n for n, gen in widgets if not gen),
            'packets': [x.objgen[0] for x in form.XFA if x.is_indirect],
            'fonts': {k: v.objgen[0] for k, v in sorted(form.DR.Font.items())}}


def source(folder, case):
    path = folder / (case['name']+'.pdf')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != case['sha256']:
        raise ValueError(f'{path}: source SHA-256 mismatch')
    return data


def reference(data, *, base=True, shared=False):
    import pikepdf

    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        pages = len(doc.pages)
        linearized = doc.is_linearized
        checked = doc.check_linearization() if linearized else None
        warnings = doc.get_warnings()
        witness = form_witness(doc, pikepdf) if linearized and '/AcroForm' in doc.Root and (
            '/XFA' in doc.Root.AcroForm and '/StructTreeRoot' in doc.Root) else None
        groups = shared_witness(doc, data, pikepdf) if shared and linearized else None
    result = {'pages': pages, 'linearized': linearized, 'check': checked, 'warnings': len(warnings),
              'first_page_shared': any('page 0 has shared identifier entries' in w for w in warnings),
              'first_page_count': any('object count mismatch for page 0' in w for w in warnings)}
    if groups:
        result['shared_form'] = groups
        if any('page 0: number of shared objects exceeds number of distinct shared object identifiers' in w
               for w in warnings):
            result['first_page_excess'] = True
    elif witness:
        result['form'] = witness
    if base:
        length = int(re.search(rb'/L\s+(\d+)', data[:512])[1])
        result['base_bytes'] = length
        if length < len(data):
            result['base'] = reference(data[:length], base=False, shared=shared)
    return result


def native(data, oracle, limits):
    from opendoc_formats.anatomy import inspect_binary

    poppler = subprocess.run(['pdfinfo', '-'], input=data, capture_output=True, check=True, timeout=30)
    count = int(re.search(rb'(?m)^Pages:\s+(\d+)', poppler.stdout)[1])
    optimized = re.search(rb'(?m)^Optimized:\s+(yes|no)', poppler.stdout)[1] == b'yes'
    snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True, limits=limits)
    details = dict(snapshot.details)
    h = details['linearization_hints']
    records = h['records']
    pages = records['pages']
    revisions = details['object_stream_revision_ranges']
    base = revisions[0]
    if (details['object_stream_revision_stop_reason'] or records['page_tree'] != 'matched'
            or len(pages) != count or count != oracle['pages'] or base['layout'] != 'linearized'
            or base['end'] != oracle['base_bytes'] or oracle.get('base', oracle)['pages'] != len(pages)
            or not oracle.get('base', oracle)['linearized'] or optimized != oracle['linearized']
            or revisions[-1]['end'] != len(data) or optimized != (base['end'] == len(data))):
        raise ValueError('independent readers or revision boundaries disagree')
    checked = 0
    for section in snapshot.items:
        if section.kind in ('pdf-classic-xref', 'pdf-xref-stream'):
            checked += 1
            bounds = dict(section.details)
            if hashlib.sha256(data[bounds['offset']:bounds['end']]).hexdigest() != section.sha256:
                raise ValueError('xref digest mismatch')
    if checked != details['xref_sections'] or checked < 2:
        raise ValueError('incomplete xref inventory')
    reader = oracle.get('base', oracle)
    if (reader['first_page_shared'] or reader.get('first_page_excess', False)) != (
            'first-page-shared-references' in records['errors']):
        raise ValueError('QPDF and native first-page shared-reference checks disagree')
    usage = [page['resource_usage'] for page in pages]
    extra = {}
    excess = pages[0].get('shared_id_excess')
    if reader.get('first_page_excess', False) != bool(excess):
        raise ValueError('QPDF and native shared identifier capacities disagree')
    if excess:
        independent = reader['shared_form']['page_excess']
        if (excess != {k: independent[k] for k in ('declared', 'bits', 'capacity')}
                or pages[0]['shared'] or pages[0]['resource_usage']['fractions']
                or 'shared-id-capacity' not in pages[0]['errors']):
            raise ValueError('invalid identifier count was expanded or misread')
        extra['first_page_excess'] = excess
    witness = oracle.get('base', oracle).get('form')
    optional = records['optional']
    shared = oracle.get('base', oracle).get('shared_form')
    if shared:
        table = optional['V']
        ids = table['rows'][0]['shared']
        groups = [records['groups'][i] for i in ids]
        members = shared.get('members', [[a] for a in shared['offsets']])
        for group, addresses in zip(groups, members, strict=True):
            for j, at in enumerate(addresses):
                header = rb'%d\s+0\s+obj\b' % (group['first_object']+j)
                if not group['start'] <= at < group['end'] or not re.compile(header).match(data, at):
                    raise ValueError('physical shared member disagrees with QPDF')
        if (table['status'] != 'matched' or table['semantic']['status'] != 'matched'
                or shared['first'] != records['first_group_object'] or ids != shared['ids']
                or sorted(ids) != table['semantic']['shared_groups']
                or [g['first_object'] for g in groups] != shared['objects']
                or [g['start'] for g in groups] != shared['offsets']
                or [g['object_count'] for g in groups] != [len(m) for m in members]
                or any(g['errors'] for g in groups)):
            raise ValueError('shared form groups disagree with independent object traversal')
        extra['verified_form_groups'] = len(ids)
    if witness and all(optional.get(k, {}).get('status') == 'matched' for k in 'VC'):
        form = optional['V']['semantic']
        structure = optional['C']['semantic']
        if (witness['untagged'] or form['structure_fields'] != witness['field_ids']
                or structure['tagged_widgets'] != witness['widget_ids']
                or len(form['structure_fields']) != witness['fields']
                or len(structure['tagged_widgets']) != witness['widgets']
                or not set(witness['packets']).issubset(form['reached_objects'])):
            raise ValueError('form objects disagree with QPDF')
        extra['form'] = {'fields': len(form['structure_fields']), 'widgets': len(structure['tagged_widgets']),
                         'V': form['reached_objects'], 'C': structure['reached_objects'],
                         'missing_groups': form['missing_groups']}
    return {'bytes': len(data), 'poppler_optimized': optimized, 'poppler_diagnostics': len(poppler.stderr.splitlines()),
            'base_sha256': hashlib.sha256(data[:base['end']]).hexdigest(),
            'base_bytes': base['end'], 'updates': len(revisions)-1,
            'xref': [h['first_xref_kind'], h['main_xref_kind']], 'parts': len(h['parts']),
            'decoded_sha256': h['decoded_sha256'], 'pages': len(pages), 'tree': records['page_tree'],
            'status': records['status'], 'issues': records['errors'],
            'page_issues': Counter(e for page in pages for e in page['errors']),
            'groups': len(records['groups']), 'groups_with_errors': sum(bool(g['errors']) for g in records['groups']),
            'optional': {key: [table['status'], table.get('semantic', {}).get('status')]
                         for key, table in records['optional'].items()},
            'content_ranges': Counter(page['content_status'] for page in pages),
            'resources': Counter(row['status'] for row in usage),
            'fractions': Counter(f['status'] for row in usage for f in row['fractions']),
            'loading_order': Counter(row['loading_order']['status'] for row in usage),
            'resource_issues': Counter(e for row in usage for e in row['issues']), **extra}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--reference', action='store_true')
    modes.add_argument('--record', action='store_true')
    args = parser.parse_args()
    evidence = json.loads(EVIDENCE.read_text(encoding='utf8'))
    cases = evidence['cases']
    if args.reference:
        import pikepdf

        result = {'pikepdf': pikepdf.__version__, 'qpdf': pikepdf.__libqpdf_version__,
                  'cases': {c['sha256']: reference(source(args.folder, c), shared=c.get('shared_form', False))
                            for c in cases}}
        print(json.dumps(result, indent=2))
        return
    from opendoc_formats.anatomy import AnatomyLimits

    limits = AnatomyLimits(max_items=800000, max_pdf_tokens=3000000)
    if args.record:
        oracle = json.loads((args.folder/'oracle.json').read_text(encoding='utf-8-sig'))
        evidence['readers'] = {k: oracle[k] for k in ('pikepdf', 'qpdf')}
        evidence['readers']['poppler'] = subprocess.run(
            ['pdfinfo', '-v'], capture_output=True, check=True).stderr.decode().splitlines()[0]
        evidence['limits'] = {'max_items': limits.max_items, 'max_pdf_tokens': limits.max_pdf_tokens}
    for case in cases:
        if args.record:
            case['reference'] = oracle['cases'][case['sha256']]
        measured = native(source(args.folder, case), case['reference'], limits)
        if not args.record and case['native'] != measured:
            raise ValueError(case['name']+': evidence changed')
        case['native'] = measured
        print(case['name'], measured['pages'], measured['status'], flush=True)
    if args.record:
        EVIDENCE.write_bytes((json.dumps(evidence, indent=2)+'\n').encode())


if __name__ == '__main__':
    main()
