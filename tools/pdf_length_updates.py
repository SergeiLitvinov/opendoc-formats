"""Replay adjacent PDF revisions and track the physical provider of indirect stream lengths."""

import argparse
import hashlib
import json
import re
from collections import Counter
from io import BytesIO
from pathlib import Path

from opendoc_formats.anatomy import inspect_binary
from opendoc_formats.native.pdf_syntax import Parser, Reference, SyntaxBudget, finish_stream
from opendoc_formats.native.pdf_xref_state import resolve_xrefs
from tools.pdf_stream_search import MARKER, inspect_current
from tools.pdf_stream_search import REPORT as ORIGINAL
from tools.pdf_xref_roles import walk
from tools.pdf_xref_search import archive
from tools.pdf_xref_targets import ERRORS

REPORT = ORIGINAL.with_name('pdf-length-updates.json')
FOOTER = re.compile(rb'startxref\s+(\d{1,18})\s+%%EOF(?:[ \t]*(?:\r\n?|\n)|\Z)')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def revisions(data):
    """Keep the original bytes. Never bridge a missing or ambiguous intermediate footer."""
    chain = walk(data)[0]
    footers = list(FOOTER.finditer(data))
    if not footers or int(footers[-1][1]) != chain[0] or data[footers[-1].end():].strip():
        raise ValueError('terminal footer')
    ends = [len(data)]
    for current, previous in zip(chain, chain[1:]):
        if previous > current:
            # A linearized main section is in the same revision as its front section.
            if previous != chain[-1] or b'/Linearized' not in data[:current]:
                raise ValueError('ambiguous forward Prev')
            break
        matches = [m.end() for m in footers if int(m[1]) == previous and previous < m.start() < m.end() <= current]
        if len(matches) != 1 or len(ends) >= 64:
            raise ValueError('ambiguous or excessive revision chain')
        ends.append(matches[0])
    return ends[::-1]


def observe(data, stream, length):
    """Compare QPDF's selected entries and bytes with the native dictionary and physical scalar."""
    import pikepdf

    snapshot = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True)
    sections = [dict(i.details) for i in snapshot.items if i.kind in ('pdf-classic-xref', 'pdf-xref-stream')]
    primary = walk(data)[0][0]
    selected = resolve_xrefs(sections, primary, 800000)['effective_xref_entries']
    index = {r['object']: r for r in selected}
    with pikepdf.open(BytesIO(data), attempt_recovery=False) as doc:
        table = doc.get_xref_table()

        def address(key):
            entry = table[key]
            row = index[key[0]]
            if (entry.type != 1 or row['state'] != 'uncompressed' or row['generation'] != key[1]
                    or row['offset'] != entry.offset or not 0 < entry.offset < len(data)):
                raise ValueError('object address')
            return entry.offset

        def header(key):
            offset = address(key)
            parser = Parser(data, offset, len(data), SyntaxBudget(3000000, 96))
            if (parser.peek().start != offset or (parser.take().value, parser.take().value) != key
                    or parser.take().value != b'obj'):
                raise ValueError('header')
            return parser

        parser = header(stream)
        if parser.value()['Length'] != Reference(*length) or parser.take().value != b'stream':
            raise ValueError('changed stream dictionary')
        scalar = table[length]
        row = index[length[0]]
        if scalar.type == 2:
            number, slot = scalar.obj_stream_number, scalar.obj_stream_index
            offset = address((number, 0))
            if (row['state'] != 'compressed' or row['object_stream'] != number or row['index'] != slot
                    or length[1] != 0):
                raise ValueError('member selection')
            members = inspect_binary(data, pdf_source=True, pdf_decode_xrefs=True, pdf_object_streams=True)
            values = {m['nonnegative_integer'] for i in members.items if i.kind == 'pdf-compressed-object'
                      for m in [dict(i.details)] if (m['container_offset'], m['index'], m['object']) ==
                      (offset, slot, length[0]) and 'nonnegative_integer' in m}
            value, = values
            provider = dict(offset=offset, container=number, slot=slot)
        else:
            integer = header(length)
            value = integer.take('integer').value
            if integer.take().value != b'endobj':
                raise ValueError('scalar end')
            provider = dict(offset=address(length))
        raw = doc.get_object(*stream).read_raw_bytes()
        if type(doc.get_object(*length)) is not int or value != doc.get_object(*length) or value != len(raw):
            raise ValueError('length mismatch')
        extent = finish_stream(parser, value)
        if data[extent['encoded_start']:extent['encoded_end']] != raw:
            raise ValueError('stream bytes')
        warnings = doc.get_warnings()
        if warnings and not (len(warnings) == 1 and 'xref entry for the xref stream itself is missing' in warnings[0]):
            raise ValueError('reader warning')
        return dict(stream=address(stream), **extent, sha256=digest(raw), value=value, provider=provider,
                    primary=primary, selected=row['xref_offset'], missing_self=bool(warnings))


def compare(before, after, end):
    if before['stream'] != after['stream']:
        return 'rewritten-stream'
    if any(before[k] != after[k] for k in ('encoded_start', 'encoded_end', 'sha256', 'value')):
        return 'changed-extent'
    if before['provider'] == after['provider']:
        return 'inherited'
    if after['provider']['offset'] < end:
        return 'redirected-to-earlier-object'
    return 'compressed-replacement' if 'container' in after['provider'] else 'uncompressed-replacement'


def inspect_updates(data):
    import pikepdf

    try:
        ends = revisions(data)
    except (ValueError, IndexError):
        row = dict(status='unconfirmed-chain')
        # A standalone first revision can rule out a compressed starting value
        # even when the appended xref is malformed. Never repair its pointer.
        first = FOOTER.search(data)
        if (first and int(first[1]) and FOOTER.search(data, first.end())
                and re.search(rb'/Length\s+\d+\s+\d+\s+R', data[:first.end()])):
            base = data[:first.end()]
            try:
                result = inspect_current(base)
            except (pikepdf.PdfError, pikepdf.PasswordError, RuntimeError, ValueError, TypeError, IndexError):
                return row
            row['first'] = dict(size=len(base), sha256=digest(base), status=result['status'],
                                compressed_lengths=[h for h in result.get('hits', []) if h['kind'] == 'length'])
        return row
    if len(ends) == 1:
        return dict(status='single')
    failures = (pikepdf.PdfError, pikepdf.PasswordError, RuntimeError, ValueError, TypeError, IndexError,
                KeyError, OverflowError, *ERRORS)
    checks, states = [], []
    for left, right in zip(ends, ends[1:]):
        base = data[:left]
        if not MARKER.search(base):
            states.append('no-container')
            continue
        try:
            result = inspect_current(base)
        except failures:
            states.append('unresolved')
            continue
        states.append(result['status'])
        for hit in result.get('hits', []):
            if hit['kind'] != 'length':
                continue
            stream, length = tuple(hit['stream']), tuple(hit['member'])
            pair = dict(left=left, right=right, base_sha256=digest(base), updated_sha256=digest(data[:right]),
                        stream=list(stream), length=list(length))
            try:
                before = observe(base, stream, length)
                if 'container' not in before['provider']:
                    raise ValueError('initial scalar not compressed')
                after = observe(data[:right], stream, length)
            except failures as exc:
                pair.update(status='unresolved', reason=type(exc).__name__)
            else:
                pair.update(status=compare(before, after, left), before=before, after=after)
            checks.append(pair)
    return dict(status='incremental', states=states, checks=checks)


def scan(path, repo, commit):
    seen, rows = set(), {}
    for name, data in archive(path):
        key = digest(data)
        if key in seen:
            continue
        seen.add(key)
        if MARKER.search(data) and data.count(b'startxref') >= 2:
            rows[key] = dict(path=name, **inspect_updates(data))
    return dict(repo=repo, commit=commit, unique=len(seen), inventory=digest(''.join(sorted(seen)).encode()),
                marked=len(rows)), rows


def survey(folder, sources):
    rows, inputs = {}, []
    for source in sources:
        repo = source['repo']
        info, files = scan(folder/(repo.replace('/', '_')+'.tar.gz'), repo, source['commit'])
        inputs.append(info)
        for key, row in sorted(files.items()):
            rows.setdefault(key, dict(sha256=key, repo=repo, **row))
    for case in json.loads(ORIGINAL.read_bytes())['candidates']:
        if not any(h['kind'] == 'length' for h in case['hits']) or case['sha256'] in rows:
            continue
        key = case['sha256']
        data = (folder/(key+'.pdf')).read_bytes()
        if digest(data) != key:
            raise ValueError('original changed')
        rows[key] = dict(sha256=key, repo=case['repo'], path=case['path'], **inspect_updates(data))
    return dict(sources=inputs, documents=dict(Counter(r['status'] for r in rows.values())),
                before=dict(Counter(state for r in rows.values() for state in r.get('states', []))),
                pairs=dict(Counter(c['status'] for r in rows.values() for c in r.get('checks', []))),
                unresolved=[r for r in rows.values() if r['status'] == 'unconfirmed-chain'
                            or 'unresolved' in r.get('states', [])],
                candidates=[r for r in rows.values() if r.get('checks')])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    expected = json.loads(REPORT.read_bytes())
    actual = survey(args.folder, expected['sources'])
    if actual != expected:
        raise ValueError('revision evidence changed')
    print(actual['documents'], actual['pairs'])


if __name__ == '__main__':
    main()
