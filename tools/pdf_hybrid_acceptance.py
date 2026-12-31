"""Verify hybrid linearized originals against the independent QPDF C survey."""

import argparse
import hashlib
import json
import re
from io import BytesIO
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from opendoc_formats.errors import InvalidDocumentError
from tools.pdf_form_array_survey import REPORT, source
from tools.pdf_structure_ranges import EVIDENCE

RESULTS = Path('docs/development/pdf-hybrid-irs.json')


def measure_updates(data, options, revision, reference):
    snapshot = inspect_binary(data, pdf_diagnose_updates=True, pdf_resolve_xrefs=True, **options)
    report = dict(snapshot.details)
    base, *updates = report['object_stream_revision_ranges']
    if base != revision or report['object_stream_revision_stop_reason'] or not updates:
        raise ValueError('incomplete revision chain')
    cursor = base['end']
    for update in updates:
        if (update['start'] != cursor or not cursor < update['inner_xref'] < update['primary_xref'] < update['end']
                or not cursor <= update['supplement_xref'] < update['primary_xref']
                or update['excluded_entries'] != int(update is updates[-1])):
            raise ValueError('inconsistent update boundary')
        cursor = update['end']
    excluded, = report['excluded_xref_objects']
    entries = report['effective_xref_entries']
    if (cursor != len(data) or report['xref_record_selection_complete']
            or any(e['object'] == excluded for e in entries)):
        raise ValueError('invalid terminal selection')
    active = {(e['object'], e['generation']): (1, e['offset']) if e['state'] == 'uncompressed'
              else (2, e['object_stream'], e['index']) for e in entries if e['state'] != 'free'}
    if reference:
        import pikepdf

        with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
            xref = doc.get_xref_table()
            invalid = xref.pop((excluded, 0))
            oracle = {k: (1, v.offset) if v.type == 1 else (2, v.obj_stream_number, v.obj_stream_index)
                      for k, v in xref.items() if v.type in (1, 2)}
            if invalid.type != 1 or invalid.offset != 0 or oracle != active:
                raise ValueError('full-file xref disagreement')
    return {'updates': updates, 'excluded_object': excluded, 'active_records': len(active)}


def measure(data, expected, *, reference=False):
    options = dict(pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                   limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
    try:
        inspect_binary(data, **options)
    except InvalidDocumentError as exc:
        if 'xref Index range outside Size' not in str(exc):
            raise
    else:
        raise ValueError('unexpected full-file result')
    snapshot = inspect_binary(data, pdf_linearized_base=True, **options)
    details = dict(snapshot.details)
    base = details['linearized_base']
    length = expected['base']
    if (base['bytes'] != length or base['sha256'] != hashlib.sha256(data[:length]).hexdigest()
            or base['uninspected_tail_bytes'] != len(data)-length):
        raise ValueError('wrong base extent')
    revision, = details['object_stream_revision_ranges']
    first, main, supplement = (revision[k] for k in ('primary_xref', 'main_xref', 'supplement_xref'))
    pos, size = map(int, re.search(rb'/H\s*\[\s*(\d+)\s+(\d+)\s*\]', data[:1024]).groups())
    if supplement != pos+size or not first < pos < supplement < revision['first_page_end'] <= main:
        raise ValueError('supplement placement mismatch')
    entries = dict(next(item for item in snapshot.items if item.locator == f'pdf:source-xref={supplement}').details)
    links = details['compressed_object_links']
    refs = details['compressed_member_reference_declarations']
    if (not links or len(links) != len(entries['entries']) or not refs
            or any(link['status'] != 'matched-declared-member' or link['primary_xref'] != first
                   or link['xref_offset'] != supplement or link['container_xref'] != main for link in links)
            or any(not ref['ownership_proven'] or ref['source_revision_xref'] != first
                   or ref['target_revision_xref'] != first for ref in refs)):
        raise ValueError('incomplete ownership proof')
    root, = [link for link in links if link['object'] == expected['root']]
    if reference:
        import pikepdf

        with pikepdf.open(BytesIO(data[:length]), attempt_recovery=False) as doc:
            xref = doc.get_xref_table()
            slots = {(number, generation): (entry.obj_stream_number, entry.obj_stream_index)
                     for (number, generation), entry in xref.items() if entry.type == 2}
            actual = {(link['object'], link['generation']): (link['object_stream'], link['index']) for link in links}
            if (len(actual) != len(links) or slots != actual or doc.Root.StructTreeRoot.objgen != (root['object'], 0)
                    or any(xref[link['object_stream'], 0].offset != link['container_offset'] for link in links)):
                raise ValueError('QPDF and native compressed object inventories differ')
    table = details['linearization_hints']['records']['optional']['C']
    evidence = table['offset_evidence']
    if (root['object_stream'] != expected['owner'] or table['status'] != 'mismatch'
            or table['rows'][0]['offset'] != expected['declared']
            or evidence != dict(mode='shifted', start=expected['actual'], delta=expected['delta'],
                                end=expected['actual']+expected['bytes'])):
        raise ValueError('C range or root differs from QPDF')
    return {**base, **measure_updates(data, options, revision, reference),
            'first': first, 'supplement': supplement, 'main': main,
            'members': len(links), 'references': len(refs), 'root': root['object'],
            'container': root['object_stream'], 'slot': root['index'], 'C': evidence}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    parser.add_argument('--reference', action='store_true', help='Compare all compressed slots with pikepdf')
    args = parser.parse_args()
    expected = json.loads(EVIDENCE.read_bytes())
    results = {}
    for row in json.loads(REPORT.read_bytes()):
        name = row['name']
        if row['result'].get('C') == 'unconfirmed' and '--201' in name:
            results[name] = measure(source(args.folder, row), expected[name], reference=args.reference)
    if len(results) != 10:
        raise ValueError('incomplete hybrid corpus')
    if args.record:
        RESULTS.write_bytes((json.dumps(results, indent=2)+'\n').encode())
    elif results != json.loads(RESULTS.read_bytes()):
        raise ValueError('hybrid evidence changed')
    print('Verified', len(results), 'bases,', sum(r['members'] for r in results.values()),
          'compressed members and', sum(r['references'] for r in results.values()), 'references')


if __name__ == '__main__':
    main()
