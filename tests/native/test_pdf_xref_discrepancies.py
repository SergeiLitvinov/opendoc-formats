"""Verify physical facts independently of the broken cross-reference chain."""

import json
import struct
import zlib

import pytest

from opendoc_formats.errors import InvalidDocumentError
from tools.pdf_xref_discrepancies import REPORT, SEARCH, physical
from tools.pdf_xref_search import classify


def fixture(slot=0, cut=False):
    source = bytearray(b'%PDF-1.7\n')

    def stream(number, properties, payload):
        address = len(source)
        encoded = zlib.compress(payload)
        source.extend(f'{number} 0 obj\n<< {properties} /Length {len(encoded)} /Filter /FlateDecode >>\nstream\n'.encode())
        source.extend(encoded+b'\nendstream\nendobj\n')
        return address

    container = stream(1, '/Type /ObjStm /N 1 /First 4', b'2 0 (xref trailer startxref 999 %%EOF)')
    records = [(0, 0, 65535), (1, container, 0), (2, 1, slot)]
    xref = stream(3, '/Type /XRef /Size 3 /W [1 4 2]', b''.join(struct.pack('>BIH', *r) for r in records))
    first = len(source)
    source.extend(b'xref\n0 4\n'+b'0000000000 65535 f \n'*3)
    source.extend(f'{xref+5:010} 00000 n \ntrailer\n<< /Size 4 >>\nstartxref\n{first+5}\n%%EOF\n'.encode())
    last = len(source)
    source.extend(f'xref\n0 0\ntrailer\n<< /Size 4 /Prev {first+5} /XRefStm {xref+5} >>\n'.encode())
    source.extend(f'startxref\n{last+5}\n%%EOF\n'.encode())
    return bytes(source).replace(b'/Length ', b'/Length 0 ', 1) if cut else bytes(source)


def test_physical_offsets_never_authorize_global_rebasing():
    source = fixture()
    before = classify(source)
    assert before['status'] == 'unresolved'
    details = physical(source)
    assert details['compressed_slots'] == 1
    assert details['pointer_deltas'] == [5, 5, 5]
    assert details['declared_minus_observed'] == {'0': [1], '5': [3]}
    assert classify(source) == before


def test_member_slot_and_stream_boundaries_must_match():
    with pytest.raises(ValueError, match='member index'):
        physical(fixture(slot=1))
    with pytest.raises((InvalidDocumentError, ValueError)):
        physical(fixture(cut=True))


def test_all_rejections_are_accounted_for_without_certifying_ownership():
    report = json.loads(REPORT.read_bytes())
    rows = json.loads(SEARCH.read_bytes())['screened']
    assert {v['sha256'] for v in report.values()} == {r['sha256'] for r in rows if r['status'] == 'unresolved'}
    assert all(not v['ownership_proven'] and v['qpdf'] == 'rejected-without-recovery' for v in report.values())
    bad = report['bug_1324503.pdf']
    assert bad['isolated_fragments'] and bad['tables'][-1]['supplement'] == -1
    assert report['embedded_images.pdf']['declared_minus_observed']['absent'] == [35, 36]
    assert report['issue17147.pdf']['pointer_deltas'] == [19]*3
    assert sum(v.get('compressed_slots', 0) for v in report.values()) == 26
