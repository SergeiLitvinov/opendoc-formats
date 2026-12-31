"""Normal annotation appearances, Type 3 glyph programs and measured inline data."""

import base64
import zlib

import pytest

from tests.native.test_pdf_hint_records import records
from tests.native.test_pdf_hint_resources import fixture

STATE = b'<< /Subtype /Widget /AS /On /AP << /N << /On 13 0 R /Off 12 0 R >> /R 12 0 R >> >>'


def usage(**kwargs):
    return records(fixture(**kwargs))['pages'][1]['resource_usage']


@pytest.mark.parametrize('annotation', [STATE, b'<< /Subtype /Stamp /AP << /N 13 0 R >> >>'])
def test_normal_appearance_only(annotation):
    row = usage(annotation=annotation, program=b'')
    assert row['status'] == 'matched'
    assert row['used_groups'] == [1, 2, 3]
    assert [a['object'] for a in row['appearances']] == [13]
    assert usage(annotation=annotation, program=b'', ids=(1, 2))['missing_groups'] == [3]


def test_hidden_and_unresolved_states():
    hidden = STATE.replace(b'/AS', b'/F 2 /AS')
    assert usage(annotation=hidden, program=b'', ids=())['used_groups'] == []
    row = usage(annotation=STATE.replace(b'/AS /On', b'/AS /Unknown'), program=b'')
    assert row['issues'] == ['unresolved-appearance'] and not row['used_groups']


@pytest.mark.parametrize('show', [b'(A) Tj', br'(\101) Tj', b'[<41> 15 (A)] TJ', b"(A) '", b'0 0 <41> "'])
def test_type3_selected_glyph_only(show):
    row = usage(type3=True, ids=(1, 2, 3, 4), nested=b'BT /F 10 Tf '+show+b' ET')
    assert row['status'] == 'matched'
    assert row['glyphs'] == [{'code': 65, 'name': 'Alpha', 'object': 15}]
    assert row['used_groups'] == [1, 2, 3, 4]
    assert row['selections'][-1]['name'] == 'Ink'


def test_type3_missing_group_unused_and_recursive_glyphs():
    assert usage(type3=True, ids=(1, 2))['used_groups'] == [1, 2]
    opts = {'type3': True, 'nested': b'BT /F 10 Tf (A) Tj ET'}
    assert usage(**opts)['missing_groups'] == [4]
    assert usage(**opts, glyph=b'500 0 d0 (A) Tj')['issues'] == ['resource-cycle']
    assert usage(type3=True, nested=b'BT /F 10 Tf (Z) Tj ET')['issues'] == ['unresolved-glyph']


@pytest.mark.parametrize('method,encode', [
    (b'', bytes), (b'/F /Fl', zlib.compress), (b'/F /AHx', lambda d: d.hex().encode()+b'>'),
    (b'/F /A85', lambda d: base64.a85encode(d)+b'~>'), (b'/F /RL', lambda d: bytes([len(d)-1])+d+b'\x80'),
])
def test_inline_data_does_not_inject_operators(method, encode):
    samples = b' EI /Fm Do '
    raw = encode(samples)
    program = (b'BI /W '+str(len(samples)).encode()+b' /H 1 /BPC 8 /CS /Spot '+method+b' ID '+raw+b' EI /Unused gs')
    row = usage(program=program, color=True, ids=(3, 4))
    assert row['status'] == 'matched'
    assert row['used_groups'] == [3, 4]
    assert row['inline_images'][0]['encoded_bytes'] == len(raw)
    assert [r['name'] for r in row['selections']] == ['Spot', 'Unused']


def test_mask_rows_are_padded_separately():
    row = usage(program=b'BI /W 3 /H 2 /IM true ID \x00\xff EI /Unused gs', ids=(4,))
    assert row['status'] == 'matched' and row['inline_images'][0]['encoded_bytes'] == 2


@pytest.mark.parametrize('data', [b'/W 2 /H 1 /IM true ID xx EI', b'/W 1 /H 1 /F /Fl ID bad EI',
                                  b'/W 1 /H 1 /IM true ID x EIx', b'/W 1 /H 1 /F /Unknown ID x EI'])
def test_ambiguous_end_stops_before_fake_operator(data):
    row = usage(program=b'BI '+data+b' /Unused gs', ids=())
    assert row['issues'] == ['inline-image'] and not row['used_groups']


def test_indirect_annotation_and_nested_inline_image():
    row = usage(annotation=b'15 0 R', program=b'', ids=(1, 3, 4), nested=b'BI /IM true /W 1 /H 1 ID a EI /Unused gs')
    assert row['appearances'] == [{'annotation': 15, 'state': None, 'object': 13}]
    assert row['inline_images'][0]['encoded_bytes'] == 1
    assert row['issues'] == ['missing-resource']
    assert row['used_groups'] == [1, 3]


def test_font_state_restored_after_q():
    row = usage(type3=True, ids=(1, 2, 3, 4), nested=b'/F 10 Tf q /Missing 11 Tf Q BT (A) Tj ET')
    assert row['glyphs'] == [{'code': 65, 'name': 'Alpha', 'object': 15}]
    assert row['issues'] == ['missing-resource']
