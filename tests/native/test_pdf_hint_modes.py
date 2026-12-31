"""Conditional appearances, extended glyph names and measured inline filter boundaries."""

import pytest

from tests.native.test_pdf_hint_content import usage
from tests.native.test_pdf_lzw import pack


def bits(value):
    return int(value+'0'*(-len(value) % 8), 2).to_bytes((len(value)+7)//8, 'big')


def test_conditional_groups_are_separate_from_screen():
    annotation = (b'<< /F 4 /AS /On /AP << /N 13 0 R /R << /On 12 0 R /Off 13 0 R >> '
                  b'/D << /On 13 0 R /Off 12 0 R >> >> >>')
    row = usage(annotation=annotation, program=b'', ids=(0, 1, 2, 3))
    assert row['used_groups'] == [1, 2, 3] and row['conditional_groups'] == [0]
    assert not row['unobserved_groups']
    rollover, down, printed = row['interactions']
    assert [r['mode'] for r in row['interactions']] == ['rollover', 'down', 'print']
    assert rollover['used_groups'] == [0, 1, 2, 3]
    assert down['used_groups'] == printed['used_groups'] == [1, 2, 3]
    assert all(r['status'] == 'matched' and not r['fallback'] for r in row['interactions'])
    missing = usage(annotation=annotation, program=b'')
    assert missing['interactions'][0]['missing_groups'] == [0]
    assert missing['missing_groups'] == []


@pytest.mark.parametrize('flags,modes', [(2, []), (36, ['print']), (288, ['rollover', 'down']), (256, [])])
def test_visibility_and_fallback(flags, modes):
    annotation = f'<< /F {flags} /AP << /N 13 0 R >> >>'.encode()
    row = usage(annotation=annotation, program=b'')
    assert [r['mode'] for r in row['interactions']] == modes
    for r in row['interactions']:
        assert r['fallback'] == (r['mode'] != 'print')
        assert r['appearances'][0]['object'] == 13


def test_unresolved_down_state_never_uses_an_arbitrary_stream():
    row = usage(annotation=b'<< /AS /On /AP << /N 13 0 R /D << /Off 12 0 R >> >> >>', program=b'')
    rollover, down = row['interactions']
    assert rollover['fallback'] and rollover['status'] == 'matched'
    assert down['issues'] == ['unresolved-appearance'] and not down['used_groups']


@pytest.mark.parametrize('encoding,code,name', [
    (b'/StandardEncoding', 174, b'fi'), (b'/StandardEncoding', 245, b'dotlessi'),
    (b'/WinAnsiEncoding', 128, b'Euro'), (b'/WinAnsiEncoding', 129, b'bullet'),
    (b'/WinAnsiEncoding', 173, b'hyphen'), (b'/WinAnsiEncoding', 255, b'ydieresis'),
    (b'/MacRomanEncoding', 128, b'Adieresis'), (b'/MacRomanEncoding', 219, b'currency'),
    (b'/MacRomanEncoding', 202, b'space'), (b'/MacRomanEncoding', 180, b'yen'),
    (b'<< /BaseEncoding /WinAnsiEncoding /Differences [128 /Custom] >>', 128, b'Custom'),
])
def test_extended_type3_codes(encoding, code, name):
    text = f'BT /F 10 Tf <{code:02x}> Tj ET'.encode()
    row = usage(ids=(1, 2, 3, 4), type3=True, encoding=encoding, glyph_name=name, nested=text)
    assert row['status'] == 'matched'
    assert row['glyphs'] == [{'code': code, 'name': name.decode(), 'object': 15}]


def inline(filter_spec, data, height=1):
    return usage(ids=(4,), program=(f'BI /W 8 /H {height} /IM true /F '.encode()+filter_spec+
                                   b' ID '+data+b' EI /Unused gs'))


# Structural JPEG with a fake EOI and PDF operators inside APP1, plus byte stuffing and restart.
APP = b'\xff\xd9 EI /Fm Do '
JPEG = (b'\xff\xd8\xff\xe1'+(len(APP)+2).to_bytes(2, 'big')+APP+
        b'\xff\xc0\x00\x0b\x08\x00\x01\x00\x08\x01\x01\x11\x00'
        b'\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00\x01\xff\x00\xff\xd0\x13\xff\xd9')
EOL = '000000000001'


@pytest.mark.parametrize('spec,data,height,method', [
    (b'/DCT', JPEG, 1, 'DCTDecode'),
    (b'/LZW', pack([256, 65, 257]), 1, 'LZWDecode'),
    (b'[/LZWDecode] /DP [<< /EarlyChange 0 >>]', pack([256]+[65]*600+[257], 0), 600, 'LZWDecode'),
    (b'/CCF /DP << /Columns 8 >>', bits('10011'+EOL*6), 1, 'CCITTFaxDecode'),
    (b'/CCF /DP << /Columns 8 /K -1 >>', bits('1'+EOL*2), 1, 'CCITTFaxDecode'),
    (b'/CCF /DP << /Columns 8 /K 2 /EndOfLine true >>',
     bits(EOL+'1'+'10011'+EOL+'0'+'1'+(EOL+'1')*6), 2, 'CCITTFaxDecode'),
    (b'/CCITTFaxDecode /DP << /K -1 /Columns 8 /Rows 2 /EndOfBlock false >>',
     bits('001'+'1011'+'011'+'11'), 2, 'CCITTFaxDecode'),
    (b'/CCF /DP << /Columns 8 /Rows 2 /EndOfBlock false /EncodedByteAlign true >>',
     bits('10011')*2, 2, 'CCITTFaxDecode'),
])
def test_inline_filter_end(spec, data, height, method):
    row = inline(spec, data, height)
    assert row['status'] == 'matched' and row['used_groups'] == [4]
    assert row['inline_images'] == [{'width': 8, 'height': height, 'encoded_bytes': len(data), 'filter': method}]


@pytest.mark.parametrize('spec,data', [
    (b'/DCTDecode', JPEG[:-2]), (b'/DCT', JPEG[:4]+b'\xff\xff'+JPEG[6:]),
    (b'/LZW', pack([256, 65])), (b'/LZW /DP << /EarlyChange 2 >>', pack([256, 65, 257])),
    (b'/CCF /DP << /Columns 8 /K -1 >>', bits('1'+EOL)),
    (b'/CCF /DP << /Columns 8 >>', bits('10011'+EOL*5)),
])
def test_unconfirmed_end_does_not_resume(spec, data):
    row = inline(spec, data)
    assert row['issues'] == ['inline-image'] and not row['used_groups']
