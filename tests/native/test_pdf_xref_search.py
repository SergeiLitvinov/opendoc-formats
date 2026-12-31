"""The independent survey must distinguish ancestry, storage and repeated supplements."""

import hashlib
import json
import tarfile
from io import BytesIO

from tests.native.test_pdf_object_streams import custom_stream_pdf
from tests.native.test_pdf_revision_layouts import hybrid
from tests.native.test_pdf_xref_roles import deferred, repeat
from tests.native.test_pdf_xref_state import latest
from tools.pdf_xref_search import REPORT, classify, replay, survey


def test_search_detects_primary_used_by_a_later_table():
    data = custom_stream_pdf(members=[b'[1 0 R]'])[0]
    result = classify(repeat(data, latest(data)))
    assert result['status'] == 'candidate'
    assert result['pairs'] == [[len(data), latest(data)]]
    assert classify(repeat(*hybrid()))['status'] == 'shared-supplement'
    assert classify(deferred()[0])['status'] == 'distinct'


def test_replay_deduplicates_and_retains_invalid_pointers(tmp_path):
    data = b'%PDF-1.6\n/XRefStm 100\nstartxref\n100\n%%EOF'
    with tarfile.open(tmp_path/'sample_repo.tar.gz', 'w:gz') as archive:
        for path in ('root/a.pdf', 'root/b.PDF', 'root/c.txt'):
            info = tarfile.TarInfo(path)
            info.size = len(data)
            archive.addfile(info, BytesIO(data))
    result = survey(replay(tmp_path, [dict(repo='sample/repo', commit='local')]))
    assert result['new_unique'] == 1
    row, = result['screened']
    assert row['sha256'] == hashlib.sha256(data).hexdigest()
    assert row['status'] == 'unresolved'


def test_pinned_search_reports_shared_streams_without_inventing_primary_role():
    report = json.loads(REPORT.read_bytes())
    rows = report['screened']
    assert len({r['sha256'] for r in rows}) == len(rows)
    assert all(len(s['commit']) == 40 and len(s['inventory']) == 64 for s in report['sources'])
    shared = [r for r in rows if r['status'] == 'shared-supplement']
    assert shared and all(any(len(v) > 1 for v in r['supplements'].values()) for r in shared)
    assert all(not set(r['primary']).intersection(map(int, r['supplements'])) for r in shared)
    assert {r['prefix']['edges'] for r in shared if 'prefix' in r} == {184, 4112}
