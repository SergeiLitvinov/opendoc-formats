"""Audit selected ObjStm parent links on pinned PDFs and separate in-memory controls."""

import argparse
import hashlib
import json
import re
import zlib
from collections import Counter
from io import BytesIO
from pathlib import Path
from urllib.parse import quote

from opendoc_formats.anatomy import inspect_binary
from tools.pdf_length_updates import revisions
from tools.pdf_primary_lengths import INDEX, LIMITS, manifest

REPORT = INDEX.with_name('pdf-extends-originals.json')
EXTENDS = re.compile(rb'/(?:E|#45)(?:x|#78)(?:t|#74)(?:e|#65)(?:n|#6[eE])(?:d|#64)(?:s|#73)(?=[\x00\t\n\f\r ()<>\[\]{}/%]|$)')
OBJSTM = re.compile(rb'/(?:O|#4[fF])(?:b|#62)(?:j|#6[aA])(?:S|#53)(?:t|#74)(?:m|#6[dD])')


def screen(data):
    return [sum(1 for _ in EXTENDS.finditer(data)), bool(OBJSTM.search(data)), data.count(b'%%EOF')]


def inputs():
    original = manifest()
    for name in ('primary-lengths', 'primary-more', 'primary-next'):
        report = json.loads(INDEX.with_name('pdf-'+name+'.json').read_bytes())
        commits = {s['repo']: s['commit'] for s in report['sources']}
        for key, row in report['result']['evidence'].items():
            path = report['paths'].get(key, original.get(key))
            if isinstance(path, list):
                repo, filename = path
                path = f'https://raw.githubusercontent.com/{repo}/{commits[repo]}/{quote(filename)}'
            yield key, path, row


PARAMS = ('/N', '/First', '/Length', '/Filter', '/DecodeParms')
REF = re.compile(r'(\d+) (\d+) R')


def references(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from references(v)
    elif isinstance(value, list):
        for v in value:
            yield from references(v)
    elif isinstance(value, str) and (match := REF.fullmatch(value)):
        yield tuple(map(int, match.groups()))


def state(data):
    import pikepdf

    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        table = doc.get_xref_table()

        def address(key):
            entry = table.get(key)
            if entry is None:
                return None
            if entry.type == 1:
                return entry.offset
            if entry.type == 2:
                parent = table.get((entry.obj_stream_number, 0))
                return [entry.obj_stream_number, entry.obj_stream_index, parent.offset if parent and parent.type == 1 else None]
            return None

        def profile(key):
            obj = doc.get_object(*key)
            if not isinstance(obj, pikepdf.Stream) or obj.get('/Type') != pikepdf.Name.ObjStm:
                return None
            dictionary = json.loads(obj.stream_dict.to_json(schema_version=2, dereference=True))
            params = {name: [[*ref, address(ref)] for ref in references(dictionary[name])]
                      for name in PARAMS if name in dictionary}
            return dict(offset=address(key), parent=dictionary.get('/Extends'),
                        params={k: v for k, v in params.items() if v})

        profiles = {}
        offsets = sorted((entry.offset, key) for key, entry in table.items()
                         if entry.type == 1 and 0 < entry.offset < len(data))
        for i, (start, key) in enumerate(offsets):
            stop = offsets[i+1][0] if i+1 < len(offsets) else len(data)
            if EXTENDS.search(data, start, stop):
                item = profile(key)
                if item and item['parent'] is not None:
                    profiles[key] = item
        links = {}
        for key, item in profiles.items():
            ref = list(references(item['parent']))
            if len(ref) != 1:
                raise ValueError('invalid parent')
            target = profiles.get(ref[0]) or profile(ref[0])
            links[key] = (item, target)
        return links, bool(doc.get_warnings())


def observe(data):
    try:
        ends = revisions(data)
    except (ValueError, IndexError):
        return dict(status='unconfirmed-chain')
    return compare_revisions(data, ends)


def compare_revisions(data, ends):
    """Compare selected links only at complete, verified revision boundaries."""
    import pikepdf

    previous = None
    changes = []
    counts = []
    added = removed = missing = 0
    warnings = False
    indirect = 0
    compared = 0
    for end in ends:
        try:
            links, warned = state(data[:end])
        except (ValueError, RuntimeError, TypeError, AttributeError, pikepdf.PdfError, pikepdf.PasswordError) as exc:
            return dict(status='unconfirmed-state', reason=type(exc).__name__)
        warnings |= warned
        counts.append(len(links))
        if previous is not None:
            added += len(links.keys()-previous.keys())
            removed += len(previous.keys()-links.keys())
        for key, (child, parent) in links.items():
            missing += parent is None
            indirect += bool(child['params'] or parent and parent['params'])
            if previous is None or key not in previous:
                continue
            compared += 1
            old, before = previous[key]
            if (old['parent'] != child['parent'] or old['params'] != child['params'] or before != parent):
                changes.append(dict(end=end, key=list(key), old=old, before=before, child=child, parent=parent))
        previous = links
    return dict(status='warnings' if warnings else 'checked', counts=counts, compared=compared,
                added=added, removed=removed, missing=missing, indirect=indirect, changes=changes)


def inspect(data):
    return dict(inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True,
                               pdf_object_streams=True, limits=LIMITS).details)


def append(data, changes, previous, size, root):
    records = []
    for number, body in sorted(changes.items()):
        records.append(f'{number} 1\n{len(data):010} 00000 n \n')
        data += f'{number} 0 obj\n'.encode()+body+b'\nendobj\n'
    table = len(data)
    tail = (f'xref\n{"".join(records)}trailer\n<< /Size {size} /Root {root[0]} {root[1]} R '
            f'/Prev {previous} >>\nstartxref\n{table}\n%%EOF\n')
    return data+tail.encode(), table


def control(data):
    """Keep the original intact. Add a replacement parent, then only its First scalar."""
    import pikepdf

    info = inspect(data)
    edge = next(r for r in info['object_stream_extends_revisions'] if r['scope'] == 'current'
                and r['object_resolved'] and r['target_revision_xref'] is not None)
    child, parent = edge['source_object'], edge['target_object']
    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        obj = doc.get_object(parent, 0)
        first, count = int(obj.First), int(obj.N)
        raw = obj.read_bytes()
        directory = list(map(int, raw[:first].split()))
        if len(directory) != 2*count:
            raise ValueError('invalid member directory')
        # Padding on both sides of every member permits both First values.
        header, bodies = bytearray(), bytearray()
        for i in range(count):
            start = first+directory[2*i+1]
            stop = first+directory[2*i+3] if i+1 < count else len(raw)
            header += f'{directory[2*i]} {len(bodies)} '.encode()
            bodies += b' '+raw[start:stop]+b' '
        first = len(header)
        payload = zlib.compress(header+bodies)
        number = max(int(doc.trailer.Size), max(k[0] for k in doc.get_xref_table())+1)
        root = doc.Root.objgen
    body = (f'<< /Type /ObjStm /N {count} /First {number} 0 R /Length {len(payload)} '
            '/Filter /FlateDecode >>\nstream\n').encode()+payload+b'\nendstream'
    second, middle = append(data, {parent: body, number: str(first).encode()}, info['startxref'], number+1, root)
    final, last = append(second, {number: str(first+1).encode()}, middle, number+1, root)
    details = inspect(final)
    selected = {r['primary_xref']: r for r in details['object_stream_extends_revisions']
                if r['source_object'] == child and r['primary_xref'] in (middle, last)}
    result = []
    for source, primary, value in [(second, middle, first), (final, last, first+1)]:
        row = selected[primary]
        if (not row['object_resolved'] or row['target_revision_xref'] != middle
                or row['source_revision_xref'] != edge['source_revision_xref']
                or row['target_parameters']['collection_parameter_values']['First'] != value):
            raise ValueError('incorrect collection ownership or parameter view')
        with pikepdf.open(BytesIO(source), attempt_recovery=False) as doc:
            table = doc.get_xref_table()
            scalar = row['target_parameters']['source_integer_observations']['First'][0]
            if (table[parent, 0].offset != row['target_offset'] or table[child, 0].offset != row['source_offset']
                    or table[number, 0].offset != scalar['offset'] or doc.get_object(number, 0) != value
                    or doc.get_object(child, 0).Extends.objgen != (parent, 0)
                    or doc.get_object(parent, 0).read_raw_bytes() != payload):
                raise ValueError('QPDF disagrees with control')
            result.append(dict(primary=primary, scalar_offset=scalar['offset'], first=value,
                               parent_revision=row['target_revision_xref'], parent_offset=row['target_offset'],
                               locator=row['target_locator'], warnings=len(doc.get_warnings())))
    if result[0]['locator'] == result[1]['locator'] or not final.startswith(data):
        raise ValueError('revision views not separated')
    # The independent survey must also detect both edits without using native locators.
    observed = observe(final)
    changes = [r for r in observed.get('changes', []) if r['key'] == [child, 0]]
    if len(changes) < 2:
        raise ValueError('missing transitions')
    replacement, parameter = changes[-2:]
    if (replacement['end'] != len(second) or parameter['end'] != len(final)
            or replacement['before']['offset'] != edge['target_offset']
            or replacement['parent']['offset'] != parameter['parent']['offset']
            or parameter['parent']['offset'] != result[0]['parent_offset']
            or any(change['parent']['params']['/First'] != [[number, 0, view['scalar_offset']]]
                   for change, view in zip((replacement, parameter), result, strict=True))):
        raise ValueError('different transition evidence')
    return dict(child=child, parent=parent, original_offset=edge['target_offset'], parameter=number, views=result)


def native(data):
    """Match both physical endpoints against QPDF in each original revision."""
    import pikepdf

    info = inspect(data)
    ranges = info.get('object_stream_revision_ranges', [])
    if info.get('object_stream_revision_stop_reason') or not ranges:
        raise ValueError('incomplete revision inventory')
    if [r['end'] for r in ranges] != revisions(data):
        raise ValueError('different revision boundaries')
    edges = info['object_stream_extends_revisions']
    measured = []
    for revision in ranges:
        primary = revision['primary_xref']
        selected, warnings = state(data[:revision['end']])
        unique = set()
        unreferenced = {}
        with pikepdf.open(BytesIO(data[:revision['end']]), attempt_recovery=False) as doc:
            users = Counter(e.obj_stream_number for e in doc.get_xref_table().values() if e.type == 2)
        for edge in edges:
            if edge.get('primary_xref') != primary:
                continue
            if not edge['object_resolved'] or not edge['ownership_proven']:
                raise ValueError('unconfirmed edge')
            key = edge['source_object'], edge['source_generation']
            child, parent = selected[key]
            if (child['offset'] != edge['source_offset'] or parent['offset'] != edge['target_offset']
                    or child['parent'] != f"{edge['target_object']} {edge['target_generation']} R"):
                raise ValueError('different selected address')
            for side in ('source', 'target'):
                offset = edge[side+'_offset']
                owners = [r['primary_xref'] for r in ranges if r['start'] <= offset < r['end']]
                if owners != [edge[side+'_revision_xref']]:
                    raise ValueError('different physical revision')
            if not users[key[0]]:
                unreferenced[key] = {field: edge[field] for field in (
                    'source_object', 'source_offset', 'source_revision_xref',
                    'target_object', 'target_offset', 'target_revision_xref')}
            unique.add(key)
        missing = [dict(object=key[0], parent=selected[key][0]['parent'], users=users[key[0]])
                   for key in sorted(selected.keys()-unique)]
        measured.append(dict(primary=primary, selected=len(selected), confirmed=len(unique),
                             without_users=[unreferenced[k] for k in sorted(unreferenced)],
                             missing=missing, warnings=warnings))
    return measured


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    expected = json.loads(REPORT.read_bytes())
    for key, _, _ in inputs():
        data = (folder/(key+'.pdf')).read_bytes()
        if hashlib.sha256(data).hexdigest() != key or screen(data) != expected['screened'][key]:
            raise ValueError(f'changed source: {key}')
        if key in expected['observed'] and observe(data) != expected['observed'][key]:
            raise ValueError(f'changed collection: {key}')
        if key in expected['native'] and native(data) != expected['native'][key]:
            raise ValueError(f'changed ownership: {key}')
        if key in expected['controls'] and control(data) != expected['controls'][key]:
            raise ValueError(f'changed control: {key}')
    print(len(expected['screened']), len(expected['observed']))


if __name__ == '__main__':
    main()
