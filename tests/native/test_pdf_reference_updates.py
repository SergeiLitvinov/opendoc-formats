"""Replay invariants for the pinned PDF revision graph survey."""

import json
import sys
from collections import Counter
from io import BytesIO

import pytest

from tests.native.test_pdf_object_streams import custom_stream_pdf
from tools import pdf_reference_updates
from tools.pdf_reference_updates import REPORT, boundaries, cases, changes, path_to, verify
from tools.pdf_transitive_refs import outgoing


def test_footer_replay_skips_front_marker_and_preserves_exact_end():
    base = b'startxref\n0\n%%EOF\nstartxref\r\n120\r\n%%EOF\r\n'
    data = base+b'startxref\n288\n%%EOF'
    assert boundaries(data, len(base), 1) == [(len(base), 120), (len(data), 288)]
    with pytest.raises(ValueError):
        boundaries(data, len(base), 2)
    with pytest.raises(ValueError):
        boundaries(data+b'junk', len(base), 1)


def test_record_and_replay_object_generation_pairs(tmp_path, monkeypatch):
    report = tmp_path/'report.json'
    monkeypatch.setattr(pdf_reference_updates, 'REPORT', report)
    monkeypatch.setattr(pdf_reference_updates, 'cases', lambda: [({'name': 'own'},)])
    monkeypatch.setattr(pdf_reference_updates, 'source', lambda *_: b'')
    monkeypatch.setattr(pdf_reference_updates, 'measure', lambda _: [{'path': [(7, 0), (3, 1)]}])
    monkeypatch.setattr(sys, 'argv', ['check', str(tmp_path), '--record'])
    pdf_reference_updates.main()
    sys.argv.pop()
    pdf_reference_updates.main()
    report.write_text('{"own": [{"path": [[7, 0], [3, 0]]}]}', encoding='utf-8')
    with pytest.raises(ValueError, match='unexpected revision evidence'):
        pdf_reference_updates.main()


def test_indirect_scalar_and_string_spelling_are_distinct():
    pdf = pytest.importorskip('pikepdf')
    data = custom_stream_pdf(members=[b'<< /Flag 8 0 R /Other [(8 0 R) 8 0 R 9 0 R] >>', b'true', b'45'])[0]
    with pdf.open(BytesIO(data), attempt_recovery=False) as doc:
        assert Counter(outgoing(doc.get_object(7, 0), pdf)) == {(8, 0): 2, (9, 0): 1}


def test_replacement_requires_inherited_source_and_full_container_identity():
    src, dst = (5, 0), (6, 0)
    pairs = Counter({(src, dst): 2})
    before = ({src: (10,), dst: (20, 7, 2)}, pairs, {dst: 'old'})
    after = ({src: (10,), dst: (120, 7, 2)}, pairs, {dst: 'new'})
    assert changes(before, after, 100) == [(src, dst, (10,), (20, 7, 2), (120, 7, 2), 2, 'old', 'new')]
    with pytest.raises(ValueError, match='multiplicity'):
        changes(before, (after[0], Counter({(src, dst): 1}), after[2]), 100)
    after[0][src] = (110,)
    assert not changes(before, after, 100)


def test_wrong_owner_and_missing_edge_are_rejected():
    ref = ({(7, 0): (20, 4, 0), (2, 0): (200,)}, {(7, 0): [(2, 0)], (2, 0): [(7, 0)]})
    assert path_to(ref, (2, 0)) == [(7, 0), (2, 0)]
    revisions = [(120, 90), (300, 240)]
    with pytest.raises(ValueError, match='reference disagreement'):
        verify([], {}, ref, revisions)
    edge = dict(source_object=7, source_member_locator='member', source_revision_xref=90,
                reference=dict(object=2, generation=0), primary_xref=240, ownership_proven=True,
                target_offset=200, target_revision_xref=90)
    with pytest.raises(ValueError, match='physical owner'):
        verify([edge], {'member': (7, (20, 4, 0), 'digest')}, ref, revisions)


def test_originals_cover_intermediate_changes_and_unchanged_final_edges():
    evidence = json.loads(REPORT.read_bytes())
    assert len(evidence) == 29
    counts = Counter()
    for case, length, sha, updates, _ in cases():
        versions = evidence[case['name']]
        assert len(versions) == updates+1 and versions[0]['end'] == length
        assert versions[0]['sha256'] == sha and versions[-1]['sha256'] == case['sha256']
        for old, new in zip(versions, versions[1:]):
            assert old['end'] < new['end'] and new['transitive'] <= new['changed'] <= new['moved']
            counts.update({k: new[k] for k in ('moved', 'changed', 'transitive')})
            if new['changed']:
                example = new['example']
                assert example['position'][0] < old['end']
                assert example['before'][0] < old['end'] <= example['after'][0] < new['end']
                assert example['before_sha256'] != example['after_sha256']
                for key in ('old_path', 'new_path'):
                    assert example[key][-2:] == [example['source'], example['target']]
                    if new['transitive']:
                        assert len(example[key]) >= 3
    assert counts == {'moved': 1779, 'changed': 1777, 'transitive': 825}
    for name in ('f1040a--2010', 'f1040se--2010', 'f1040sh--2010'):
        _, middle, final = evidence[name]
        assert middle['transitive'] and not final['moved']
