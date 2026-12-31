"""Separate hybrid supplements and later revisions from mixed base pairs."""

import json
import zipfile
from pathlib import Path

import pytest

from tests.native.test_pdf_hint_records import single
from tests.native.test_pdf_linear_hints import mixed
from tests.native.test_pdf_revision_layouts import LINEAR, hybrid_append
from tools.pdf_linearized_survey import classify, hint_span, inventory, physical_kind


@pytest.mark.parametrize('front', [True, False])
def test_mixed_overflow_base(front):
    data = mixed(front, payload=single(), shared=36)
    for source in (data, hybrid_append(data, False)):
        row = classify(source)
        assert row['base_bytes'] == len(data)
        assert row['pair'] == ('stream-table' if front else 'table-stream')
        assert row['status'] == 'candidate'
        assert row['spans'] == [True, True]
        assert row['decoded_parts'] == 2
        assert row['records'] == 'matched'


def test_inventory_uses_declared_base(tmp_path):
    path = tmp_path/'originals.zip'
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('repo/base.PDF', hybrid_append(LINEAR.read_bytes(), False))
        archive.writestr('repo/comment.pdf', b'%PDF-1.5\n% /Linearized 1 /H [1 2 3 4]')
        archive.writestr('repo/other.pdf', b'%PDF-1.4')
    result = inventory(path)
    assert result['pdf'] == 3
    assert result['status'] == {'ordinary': 1, 'unconfirmed': 1}
    assert result['rows'][0]['pair'] == 'stream-stream'
    assert physical_kind(b'\0\0xref\n0 1', 0, 10) is None


def test_hint_range_includes_exact_indirect_length():
    part = b'7 0 obj<</Length 8 0 R>>stream\r\nabc\nendstream\nendobj\n8 0 obj\n3\nendobj\n'
    assert hint_span(part, 0, len(part), len(part))
    for broken in (part.replace(b'8 0 obj', b'9 0 obj'), part.replace(b'\n3\n', b'\n2\n')):
        assert not hint_span(broken, 0, len(part), len(part))


def test_survey_hybrid_controls():
    report = json.loads(Path('docs/development/pdf-linearized-survey.json').read_bytes())
    sources = report['sources'].values()
    assert sum(source['pdf'] for source in sources) == 5343
    assert sum(source['verified_spans'] for source in sources) == 418
    assert all(source['four_H'] == 0 and set(source['pairs']) <= {'table-table', 'stream-stream'}
               for source in sources)
    controls = [r for source in report['sources'].values() for r in source['examples'] if r['status'] == 'hybrid']
    assert len({r['sha256'] for r in controls}) == 18
    for row in controls:
        assert row['pair'] == 'table-table'
        assert row['spans'] == [True]
        assert row['supplements'] == [sum(row['H'])]
        assert row['first'] < row['H'][0] < row['supplements'][0] < row['main'] < row['base_bytes']
