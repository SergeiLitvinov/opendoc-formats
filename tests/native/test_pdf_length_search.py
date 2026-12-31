"""Keep independent evidence separate from prior blobs and generated controls."""

import json

import pytest

from tools import pdf_length_search as search


def test_archive_excludes_renamed_prior_blob_and_repeated_input(monkeypatch, tmp_path):
    old = b'%PDF-1.7 /ObjStm startxref startxref'
    new = old+b' changed'
    monkeypatch.setattr(search, 'previous_files', lambda _: {search.blob_id(old)})
    monkeypatch.setattr(search, 'files', lambda *_: [('renamed.pdf', old), ('new.pdf', new)])
    monkeypatch.setattr(search, 'inspect_updates', lambda _: {'status': 'single'})
    sources = [dict(repo=name, commit='test') for name in ('a/x', 'b/y')]
    result = search.survey(tmp_path, sources)
    assert result['excluded'] == [search.digest(old)]
    assert result['documents'] == {'single': 1}
    with pytest.raises(ValueError, match='repeated repository'):
        search.survey(tmp_path, [dict(repo='ESIG/DSS')])


def test_tree_requires_exact_blob(tmp_path):
    item = dict(type='blob', path='sample.pdf', size=8, sha=search.blob_id(b'%PDF-1.7'))
    (tmp_path/'a_x.tree').write_text(json.dumps(dict(tree=[item], truncated=False)))
    (tmp_path/(item['sha']+'.blob')).write_bytes(b'%PDF-1.6')
    with pytest.raises(ValueError, match='blob mismatch'):
        list(search.files(tmp_path, 'a/x'))


def test_independent_report_tracks_each_state_once():
    report = json.loads(search.REPORT.read_bytes())
    rows = report['documents_checked']
    keys = {r['sha256'] for r in rows}
    assert not keys.intersection(report['excluded'])
    assert len(keys) == len(rows) == sum(report['documents'].values())
    assert sum(len(r.get('states', [])) for r in rows) == sum(report['before'].values())
    assert not set(search.baseline()).intersection(s['repo'] for s in report['sources'])
    sample, = [r for r in rows if 'ordinary_lengths' in r]
    before, after, *added = sample['ordinary_lengths']
    assert before['provider'] == after['provider'] == {'offset': 1676791}
    assert before['stream'] == after['stream'] and before['primary'] != after['primary']
    assert [r['value'] for r in added] == [0, 570]
