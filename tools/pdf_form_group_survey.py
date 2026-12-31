"""Recheck the pinned external V/S header survey offline using pikepdf."""

import argparse
import hashlib
import json
import re
import struct
import zipfile
from collections import Counter
from io import BytesIO
from pathlib import Path

from tools.pdf_linearized_acceptance import shared_witness, source

REPORT = Path('docs/development/pdf-form-group-survey.json')
ARCHIVES = Path('docs/development/pdf-group-archives.json')
WRITERS = Path('docs/development/pdf-group-writers.json')


def writer_header(data):
    """Reject stale /Linearized markers outside the first object."""
    from opendoc_formats.native.pdf_syntax import Parser, SyntaxBudget

    parser = Parser(data, 0, 4096, SyntaxBudget(2048, 32))
    parser.take('integer')
    generation = parser.take('integer').value
    if parser.take('keyword').value != b'obj':
        raise ValueError('expected indirect object')
    first = parser.value()
    if not isinstance(first, dict) or 'Linearized' not in first:
        return {'status': 'marker-only', 'marker_offset': data.index(b'/Linearized')}
    if (generation != 0 or type(first['Linearized']) not in (int, float) or first['Linearized'] != 1
            or parser.take('keyword').value != b'endobj' or type(first.get('L')) is not int
            or not isinstance(first.get('H'), list) or len(first['H']) != 2
            or not all(type(n) is int for n in first['H'])):
        raise ValueError('unexpected first object')
    return measure(data, base=(first['L'], *first['H']))


def measure(data, *, base=None):
    import pikepdf

    if base is None:
        match = re.search(rb'/H\s*\[\s*(\d+)\s+(\d+)', data[:4096])
        if not match:
            return {'status': 'no-header'}
        length = int(re.search(rb'/L\s+(\d+)', data[:4096])[1])
        pos, size = map(int, match.groups())
    else:
        length, pos, size = base
    if not 0 < pos < pos+size <= length <= len(data):
        raise ValueError('bad base revision boundary')
    with pikepdf.open(BytesIO(data[:length]), attempt_recovery=False) as doc:
        number = int(data[pos:pos+28].split()[0])
        if not doc.is_linearized or doc.get_xref_table()[number, 0].offset != pos:
            raise ValueError('hint object disagrees with xref')
        hints = doc.get_object(number, 0)
        raw = hints.read_bytes()
        bits = struct.unpack_from('>H', raw, hints.S+16)[0]
        links = struct.unpack_from('>I', raw, hints.V+16)[0] if '/V' in hints else None
        result = {'status': 'nonempty' if links else 'absent' if links is None else 'empty',
                  'bits': bits, 'links': links}
        if bits:
            page = int(re.search(rb'/O\s+(\d+)', data[:4096])[1])
            end = int(re.search(rb'/E\s+(\d+)', data[:4096])[1])
            positions = sorted(v.offset for v in doc.get_xref_table().values() if v.type == 1)
            first = doc.get_xref_table()[page, 0].offset
            result['first_page'] = [at for at in positions if first <= at < end]
            result['page_end'] = end
            stop = min((n for k, n in hints.items() if k in ('/T', '/O', '/A', '/E', '/V', '/C', '/I',
                                                              '/L', '/R', '/B') and n > hints.S), default=len(raw))
            if stop-hints.S <= 128:
                result['shared_hex'] = raw[hints.S:stop].hex()
        if bits and links:
            try:
                witness = shared_witness(doc, data[:length], pikepdf)
            except (pikepdf.PdfError, ValueError, KeyError, TypeError, AttributeError, struct.error):
                result['status'] = 'unconfirmed'
            else:
                result['multiple'] = [{'group': group, 'offsets': offsets} for group, offsets in zip(
                    witness['ids'], witness.get('members', [])) if len(offsets) > 1]
        return result


def archive_report(folder):
    """Scan only marked originals in the pinned archives, without extracting them."""
    import pikepdf

    sources = json.loads(ARCHIVES.with_name('pdf-linearized-survey.json').read_bytes())['sources']
    seen = set()
    result = {}
    for name, spec in sources.items():
        rows = []
        with zipfile.ZipFile(folder / name) as archive:
            if archive.comment.decode('ascii') != spec['commit']:
                raise ValueError(f'{name}: unexpected revision')
            for entry in archive.infolist():
                if not entry.filename.lower().endswith('.pdf') or entry.file_size > 64*1024*1024:
                    continue
                with archive.open(entry) as stream:
                    prefix = stream.read(4096)
                    if not re.search(rb'/Linearized\b', prefix, re.I):
                        continue
                    data = prefix+stream.read()
                sha = hashlib.sha256(data).hexdigest()
                if sha in seen:
                    continue
                seen.add(sha)
                try:
                    header = measure(data)
                except pikepdf.PasswordError:
                    header = {'status': 'password-required'}
                except (pikepdf.PdfError, ValueError, KeyError, TypeError, AttributeError, struct.error):
                    header = {'status': 'unconfirmed'}
                rows.append({'sha256': sha, 'path': entry.filename.partition('/')[2], **header})
        result[name] = {
            'status': dict(Counter(r['status'] for r in rows)),
            'manifest_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
            'inspect': [r for r in rows if r.get('bits') or r['status'] == 'unconfirmed'],
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--archives', action='store_true')
    mode.add_argument('--writers', action='store_true')
    args = parser.parse_args()
    if args.archives:
        if archive_report(args.folder) != json.loads(ARCHIVES.read_bytes()):
            raise ValueError('unexpected archive survey')
        print('Archive survey verified')
        return
    rows = json.loads((WRITERS if args.writers else REPORT).read_bytes())
    for row in rows:
        observed = (writer_header if args.writers else measure)(source(args.folder, row))
        if observed != row['header']:
            raise ValueError(f"{row['name']}: unexpected header {observed}")
    print(f'{len(rows)} files verified')


if __name__ == '__main__':
    main()
