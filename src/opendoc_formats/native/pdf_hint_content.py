"""Bounded inline image extents and simple font code mappings for PDF hint inspection."""

from __future__ import annotations

import zlib
from collections.abc import Callable
from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError
from opendoc_formats.native.pdf_byte_filters import BYTE_DECODERS
from opendoc_formats.native.pdf_hint_images import fax_end, jpeg_end
from opendoc_formats.native.pdf_lzw import unpack as lzw
from opendoc_formats.native.pdf_syntax import SPACE, Name, Parser
from opendoc_formats.support.cancellation import checkpoint

_KEYS = {'W': 'Width', 'H': 'Height', 'CS': 'ColorSpace', 'BPC': 'BitsPerComponent', 'F': 'Filter',
         'IM': 'ImageMask', 'DP': 'DecodeParms'}
_SPACES = {'G': 'DeviceGray', 'RGB': 'DeviceRGB', 'CMYK': 'DeviceCMYK', 'I': 'Indexed'}
_FILTERS = {'AHx': 'ASCIIHexDecode', 'A85': 'ASCII85Decode', 'RL': 'RunLengthDecode', 'Fl': 'FlateDecode',
            'DCT': 'DCTDecode', 'LZW': 'LZWDecode', 'CCF': 'CCITTFaxDecode'}
_CHANNELS = {'DeviceGray': 1, 'DeviceRGB': 3, 'DeviceCMYK': 4, 'Indexed': 1, 'CalGray': 1, 'CalRGB': 3,
             'Lab': 3, 'Separation': 1}
_ASCII = ('space exclam quotedbl numbersign dollar percent ampersand quotesingle parenleft parenright '
          'asterisk plus comma hyphen period slash zero one two three four five six seven eight nine '
          'colon semicolon less equal greater question at').split()+list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')+[
              'bracketleft', 'backslash', 'bracketright', 'asciicircum', 'underscore', 'grave'
          ]+list('abcdefghijklmnopqrstuvwxyz')+['braceleft', 'bar', 'braceright', 'asciitilde']


# ISO 32000-1 Annex D.2 uses glyph names, including PDF-specific duplicate codes.
_EXTENDED = {
    'StandardEncoding': (160, """
        - exclamdown cent sterling fraction yen florin section currency quotesingle quotedblleft guillemotleft
        guilsinglleft guilsinglright fi fl
        - endash dagger daggerdbl periodcentered - paragraph bullet quotesinglbase quotedblbase quotedblright
        guillemotright ellipsis perthousand - questiondown
        - grave acute circumflex tilde macron breve dotaccent dieresis - ring cedilla - hungarumlaut ogonek caron
        emdash - - - - - - - - - - - - - - -
        - AE - ordfeminine - - - - Lslash Oslash OE ordmasculine - - - -
        - ae - - - dotlessi - - lslash oslash oe germandbls - - - -
    """),
    'MacRomanEncoding': (128, """
        Adieresis Aring Ccedilla Eacute Ntilde Odieresis Udieresis aacute agrave acircumflex adieresis atilde
        aring ccedilla eacute egrave
        ecircumflex edieresis iacute igrave icircumflex idieresis ntilde oacute ograve ocircumflex odieresis otilde
        uacute ugrave ucircumflex udieresis
        dagger degree cent sterling section bullet paragraph germandbls registered copyright trademark acute dieresis - AE Oslash
        - plusminus - - yen mu - - - - - ordfeminine ordmasculine - ae oslash
        questiondown exclamdown logicalnot - florin - - guillemotleft guillemotright ellipsis space Agrave Atilde Otilde OE oe
        endash emdash quotedblleft quotedblright quoteleft quoteright divide - ydieresis Ydieresis fraction currency
        guilsinglleft guilsinglright fi fl
        daggerdbl periodcentered quotesinglbase quotedblbase perthousand Acircumflex Ecircumflex Aacute
        Edieresis Egrave Iacute Icircumflex Idieresis Igrave Oacute Ocircumflex
        - Ograve Uacute Ucircumflex Ugrave dotlessi circumflex tilde macron breve dotaccent ring cedilla hungarumlaut ogonek caron
    """),
    'WinAnsiEncoding': (127, """
        bullet Euro bullet quotesinglbase florin quotedblbase ellipsis dagger daggerdbl circumflex perthousand
        Scaron guilsinglleft OE bullet Zcaron bullet
        bullet quoteleft quoteright quotedblleft quotedblright bullet endash emdash tilde trademark scaron guilsinglright
        oe bullet zcaron Ydieresis
        space exclamdown cent sterling currency yen brokenbar section dieresis copyright ordfeminine guillemotleft
        logicalnot hyphen registered macron
        degree plusminus twosuperior threesuperior acute mu paragraph periodcentered cedilla onesuperior ordmasculine
        guillemotright onequarter onehalf threequarters questiondown
        Agrave Aacute Acircumflex Atilde Adieresis Aring AE Ccedilla Egrave Eacute Ecircumflex Edieresis
        Igrave Iacute Icircumflex Idieresis
        Eth Ntilde Ograve Oacute Ocircumflex Otilde Odieresis multiply Oslash Ugrave Uacute Ucircumflex Udieresis
        Yacute Thorn germandbls
        agrave aacute acircumflex atilde adieresis aring ae ccedilla egrave eacute ecircumflex edieresis
        igrave iacute icircumflex idieresis
        eth ntilde ograve oacute ocircumflex otilde odieresis divide oslash ugrave uacute ucircumflex udieresis
        yacute thorn ydieresis
    """),
}


def glyph_map(encoding: Any, resolve: Callable[[Any], Any]) -> dict[int, str]:
    encoding = resolve(encoding)
    base = resolve(encoding.get('BaseEncoding')) if isinstance(encoding, dict) else encoding
    table: dict[int, str] = {}
    if isinstance(base, Name) and base.value in _EXTENDED:
        table = dict(enumerate(_ASCII, 32))
        start, names = _EXTENDED[base.value]
        table.update((n, name) for n, name in enumerate(names.split(), start) if name != '-')
        if base.value == 'StandardEncoding':
            table.update({39: 'quoteright', 96: 'quoteleft'})
    if isinstance(encoding, dict):
        diff = resolve(encoding.get('Differences', []))
        if not isinstance(diff, list):
            raise InvalidDocumentError('invalid Type 3 Differences')
        code = -1
        for item in diff:
            checkpoint()
            if type(item) is int and 0 <= item <= 255:
                code = item
            elif isinstance(item, Name) and 0 <= code <= 255:
                table[code] = item.value
                code += 1
            else:
                raise InvalidDocumentError('invalid Type 3 glyph code')
    return table


def _flate_end(raw: memoryview, maximum: int, charge: Callable[[int], None]) -> int:
    decoder = zlib.decompressobj()
    cursor = 0
    try:
        while cursor < len(raw):
            checkpoint()
            chunk = raw[cursor:cursor+65536]
            amount = len(decoder.decompress(chunk, min(65536, maximum+1)))
            charge(amount)
            maximum -= amount
            if maximum < 0:
                raise ResourceLimitError('pdf:inline: decoded byte budget exceeded')
            if decoder.eof:
                return cursor+len(chunk)-len(decoder.unused_data)
            consumed = len(chunk)-len(decoder.unconsumed_tail)
            if not consumed and not amount:
                raise InvalidDocumentError('stalled inline Flate stream')
            cursor += consumed
    except zlib.error as error:
        raise InvalidDocumentError('invalid inline Flate stream') from error
    raise InvalidDocumentError('unterminated inline Flate stream')


def inline_image(parser: Parser, select: Callable[[str], Any], resolve: Callable[[Any], Any],
                 maximum: int, charge: Callable[[int], None]) -> dict[str, Any]:
    """Resume tokenization only after a measured image and a separate EI token."""
    attrs: dict[str, Any] = {}
    while parser.peek().kind == 'name':
        key = parser.take().value.value
        key = _KEYS.get(key, key)
        if key in attrs:
            parser.error('duplicate inline image key')
        attrs[key] = parser.value()
    marker = parser.take('keyword')
    if marker.value != b'ID' or marker.end >= parser.end or parser.data[marker.end] not in SPACE:
        parser.error('missing inline ID delimiter')
    start = marker.end+1
    width, height = attrs.get('Width'), attrs.get('Height')
    if type(width) is not int or type(height) is not int or min(width, height) <= 0:
        parser.error('invalid inline dimensions')
    mask = attrs.get('ImageMask', False)
    bpc = attrs.get('BitsPerComponent', 1 if mask else None)
    space = attrs.get('ColorSpace')
    if isinstance(space, Name):
        name = _SPACES.get(space.value, space.value)
        if name in ('DeviceGray', 'DeviceRGB', 'DeviceCMYK'):
            select(name)
            space = Name(name)
        else:
            space = select(name)
    family = space[0] if isinstance(space, list) and space else space
    kind = _SPACES.get(family.value, family.value) if isinstance(family, Name) else ''
    channels = 1 if mask is True else _CHANNELS.get(kind)
    if isinstance(space, list) and len(space) > 1:
        if kind == 'ICCBased':
            profile = resolve(space[1])
            channels = profile.get('N') if isinstance(profile, dict) else None
        elif kind == 'DeviceN' and isinstance(space[1], list):
            channels = len(space[1])
    filters = attrs.get('Filter', [])
    if not isinstance(filters, list):
        filters = [filters]
    raw = memoryview(parser.data)[start:parser.end]
    if filters:
        if not isinstance(filters[0], Name):
            parser.error('invalid inline filter')
        method = _FILTERS.get(filters[0].value, filters[0].value)
        params = attrs.get('DecodeParms')
        if isinstance(params, list):
            if len(params) != len(filters):
                parser.error('unaligned inline DecodeParms')
            params = params[0]
        if params is None:
            params = {}
        if not isinstance(params, dict):
            parser.error('invalid inline DecodeParms')
        if method == 'DCTDecode':
            size = jpeg_end(raw)
        elif method == 'LZWDecode':
            decoded, size = lzw(raw, maximum, 'pdf:inline: ', early_change=params.get('EarlyChange', 1))
            charge(len(decoded))
        elif method == 'CCITTFaxDecode':
            size = fax_end(raw, params, width, height, maximum, charge)
        elif method == 'FlateDecode':
            size = _flate_end(raw, maximum, charge)
        elif method in BYTE_DECODERS:
            decoded, size = BYTE_DECODERS[method](raw, maximum, 'pdf:inline: ')
            charge(len(decoded))
        else:
            parser.error('unsupported inline filter')
    else:
        if (type(channels) is not int or channels <= 0 or type(bpc) is not int or bpc not in (1, 2, 4, 8, 16)
                or type(mask) is not bool or (mask and bpc != 1)):
            parser.error('unknown inline sample layout')
        size = height*((width*channels*bpc+7)//8)
    end = start+size
    if end >= parser.end or parser.data[end] not in SPACE:
        parser.error('missing inline EI delimiter')
    parser.pos = end
    if parser.take('keyword').value != b'EI':
        parser.error('missing inline EI')
    return {'width': width, 'height': height, 'encoded_bytes': size, 'filter': method if filters else None}
