import json

import pytest

from tests.native.test_pdf_current_extends import revised
from tests.native.test_pdf_extends import collection, stream, xref
from tools.pdf_extends_forms import REPORT as FORMS
from tools.pdf_extends_forms import paired_tables
from tools.pdf_extends_originals import REPORT, control, inputs, native, observe, screen


def test_original_survey_inventory_and_coverage():
    report = json.loads(REPORT.read_bytes())
    inventory = {key: url for key, url, _ in inputs()}
    assert len(inventory) == 4520 and report['screened'].keys() == inventory.keys()
    assert report['observed'].keys() == {k for k, row in report['screened'].items() if row[0]}
    assert report['controls'].keys() <= report['native'].keys() <= report['observed'].keys()
    checked = []
    for key, revisions in report['native'].items():
        assert [r['selected'] for r in revisions] == report['observed'][key]['counts']
        owners = set()
        for revision in revisions:
            assert revision['selected'] == revision['confirmed']
            assert not revision['missing'] and not revision['warnings']
            for edge in revision['without_users']:
                assert edge['source_revision_xref'] in owners
                assert edge['target_revision_xref'] in owners | {revision['primary']}
                checked.append(edge)
            owners.add(revision['primary'])
    assert len(checked) == 131
    examples = [edge for edge in checked if edge['source_object'] == 1500 and edge['source_offset'] == 106199]
    assert len(examples) == 2 and examples[0] == examples[1]
    assert examples[0]['target_object'] == 95 and examples[0]['target_offset'] == 100528
    assert examples[0]['source_revision_xref'] == 109718 and examples[0]['target_revision_xref'] == 116


def test_escaped_marker_is_only_a_candidate():
    assert screen(b'/#45xtend#73 5 0 R /ExtendsExtra /Obj#53tm')[0:2] == [1, True]


def test_additional_forms_are_disjoint_and_separate_independent_checks():
    forms = json.loads(FORMS.read_bytes())
    assert len(forms) == 2374 and not forms.keys() & json.loads(REPORT.read_bytes())['screened'].keys()
    groups = {'observed': [], 'hybrid': [], 'paired': []}
    views = []
    for row in forms.values():
        assert row['url'].startswith('https://www.irs.gov/pub/irs-')
        evidence = row['evidence']
        if not evidence['screen'][0]:
            assert 'observed' not in evidence
            continue
        kind = 'observed'
        result = evidence[kind]
        if result['status'] == 'unconfirmed-chain':
            kind = 'hybrid'
            detail = evidence[kind]
            result = detail['result']
            ranges = detail['ranges']
            assert len(ranges) == len(result['counts'])
            if 'inner_xref' in ranges[0]:
                kind = 'paired'
                assert detail['owners']['transitions'] == result['compared']
                for r, view, count in zip(ranges, detail['owners']['views'], result['counts'], strict=True):
                    assert r['start'] <= r['inner_xref'] < r['primary_xref'] == view['primary']
                    assert len(view['links']) == count
                    for link in view['links']:
                        for side in ('source', 'target'):
                            assert link[side+'_revision_xref'] == ranges[0]['primary_xref']
                            assert link[side+'_offset'] < ranges[0]['end']
                    views.append(view)
        assert result['status'] == 'checked' and not result['changes']
        assert result['missing'] == result['removed'] == result['indirect'] == 0
        assert result['compared'] == sum(result['counts'][:-1])
        assert result['added'] == result['counts'][-1] - result['counts'][0]
        groups[kind].append(result)
    assert [(len(g), sum(r['compared'] for r in g)) for g in groups.values()] == [
        (1944, 34307), (57, 885), (6, 39)]
    assert sum(r['added'] for g in groups.values() for r in g) == 329
    assert len(views) == 14 and sum(len(v['links']) for v in views) == 69


def test_paired_tables_reject_ordinary_revisions():
    with pytest.raises(ValueError, match='unexpected footer chain'):
        paired_tables(revised(redeclare_user=False)[0])


def test_survey_separates_replaced_parent_from_removed_link():
    pytest.importorskip('pikepdf')
    source, offsets, _, _, replacement = revised(redeclare_user=False)
    row, = observe(source)['changes']
    assert row['before']['offset'] == offsets[5] and row['parent']['offset'] == replacement
    assert row['old'] == row['child']
    assert [r['confirmed'] for r in native(source)] == [1, 1]
    removed = observe(revised(state='root-ordinary')[0])
    assert removed['removed'] == 1 and not removed['changes']


def test_survey_detects_different_parent_reference():
    pytest.importorskip('pikepdf')
    data, _, previous = collection((5, None, None))
    body = b'4 0 obj\n'+stream(100, 'Other parent', 6)+b'\nendobj\n'
    source, _ = xref(data+body, 120, {4: (1, len(data), 0)}, previous=previous)
    row, = observe(source)['changes']
    assert row['old']['parent'] == '5 0 R' and row['child']['parent'] == '6 0 R'


def test_survey_detects_indirect_parameter_replacement_without_replacing_parent_again():
    pytest.importorskip('pikepdf')
    first, second = control(collection()[0])['views']
    assert first['parent_revision'] == second['parent_revision'] == first['primary']
    assert second['primary'] > first['primary']
    assert first['scalar_offset'] != second['scalar_offset']
    assert first['locator'] != second['locator']
