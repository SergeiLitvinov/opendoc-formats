"""Cross-check indirect edges in pinned linearized base revisions without xref recovery."""

import argparse
import hashlib
import json
import re
from collections import Counter
from io import BytesIO
from pathlib import Path

from opendoc_formats.anatomy import AnatomyLimits, inspect_binary
from tools.pdf_linearized_acceptance import EVIDENCE, source

REPORT = EVIDENCE.with_name('pdf-transitive-refs.json')
CASES = ('bookmarks', 'w3c-tables', 'fw9', 'f4506t')


def outgoing(value, pdf):
    """Descend direct values only. Keep repeated references and stop at indirect boundaries."""
    if not isinstance(value, (pdf.Dictionary, pdf.Array, pdf.Stream)):
        return
    # Python converts indirect booleans and numbers to scalars, losing objgen.
    # QPDF JSON v2 preserves those references and prefixes literal strings.
    if isinstance(value, pdf.Stream):
        value = value.stream_dict
    pending = [json.loads(value.to_json(dereference=True, schema_version=2))]
    while pending:
        obj = pending.pop()
        if isinstance(obj, dict):
            pending.extend(obj.values())
        elif isinstance(obj, list):
            pending.extend(obj)
        elif isinstance(obj, str) and (ref := re.fullmatch(r'(\d+) (\d+) R', obj)):
            yield int(ref[1]), int(ref[2])


def check(data, case):
    import pikepdf

    snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True,
                              pdf_linearized_base=True, pdf_transitive_refs=True,
                              limits=AnatomyLimits(max_items=800000, max_pdf_tokens=3000000))
    details = dict(snapshot.details)
    graph = details['transitive_references']
    direct = details['compressed_member_reference_declarations']
    length = case['native']['base_bytes']
    base = data[:length]
    if hashlib.sha256(base).hexdigest() != case['native']['base_sha256'] or graph['unresolved']:
        raise ValueError('unconfirmed base or reference')
    revision, = details['object_stream_revision_ranges']
    if revision['end'] != length:
        raise ValueError('base boundary disagreement')
    expected = Counter()
    with pikepdf.open(BytesIO(base), attempt_recovery=False) as doc:
        table = doc.get_xref_table()
        pending = [ident for ident, record in table.items() if record.type == 2]
        seen = set()
        while pending:
            ident = pending.pop()
            if ident in seen:
                continue
            seen.add(ident)
            for target in outgoing(doc.get_object(*ident), pikepdf):
                expected[ident, target] += 1
                pending.append(target)
        observed = {'current': Counter(), 'historical': Counter()}
        for edge in direct+graph['edges']:
            ref = edge['reference']
            target = ref['object'], ref['generation']
            origin = edge['source_object'], edge.get('source_generation', 0)
            if (not edge['ownership_proven'] or edge['target_revision_xref'] != revision['primary_xref']
                    or edge['source_revision_xref'] != revision['primary_xref']):
                raise ValueError('owner disagreement')
            record = table[target]
            if record.type == 1:
                if record.offset != edge['target_offset']:
                    raise ValueError('offset disagreement')
            elif (record.obj_stream_number, record.obj_stream_index) != (edge['target_object_stream'], edge['target_index']):
                raise ValueError('member disagreement')
            observed[edge['source_context']][origin, target] += 1
        for scope, actual in observed.items():
            if expected != actual:
                raise ValueError((case['name'], scope, (expected-actual).most_common(3), (actual-expected).most_common(3)))
    digest = hashlib.sha256(json.dumps(sorted(expected.items())).encode()).hexdigest()
    return {'edges_per_projection': expected.total(), 'edges_sha256': digest,
            'additional_edges': len(graph['edges']), **{k: v for k, v in graph.items() if k != 'edges'}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    cases = {c['name']: c for c in json.loads(EVIDENCE.read_bytes())['cases']}
    results = {name: check(source(args.folder, cases[name]), cases[name]) for name in CASES}
    if args.record:
        REPORT.write_bytes((json.dumps(results, indent=2)+'\n').encode())
    elif results != json.loads(REPORT.read_bytes()):
        raise ValueError('unexpected graph evidence')
    print(sum(r['edges_per_projection'] for r in results.values()), 'references per projection verified')


if __name__ == '__main__':
    main()
