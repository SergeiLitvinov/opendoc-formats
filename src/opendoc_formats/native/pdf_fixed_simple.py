"""Validate one-byte WinAnsi TrueType subsets before fixed PDF reconstruction."""

from __future__ import annotations

import re
import struct
from dataclasses import dataclass
from typing import Any

from opendoc_formats.fonts.sfnt_cmap import read_unicode_mapping
from opendoc_formats.native.pdf_fixed_cmap import parse, validate_gids
from opendoc_formats.native.pdf_fixed_paints import Embedded
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.native.pdf_syntax import Name, Reference, SyntaxBudget
from opendoc_formats.native.sfnt import read_face_metrics
from opendoc_formats.support.cancellation import checkpoint


def _check(ok: object, reason: str) -> None:
    if not ok:
        raise RevisionError('PDF simple TrueType: '+reason)


@dataclass(frozen=True)
class SimpleFont:
    name: str
    family: bytes
    bbox: tuple[int, ...]
    metrics: tuple[tuple[str, int], ...]
    first: int
    widths: tuple[int, ...]
    mapping: tuple[tuple[int, str], ...]


def _inspection_copy(data: bytes) -> bytes:
    # Adobe subsets sometimes concatenate tables without the SFNT padding.
    # Only the inspection copy is aligned. Never change the embedded bytes.
    _check(data.startswith(b'\0\1\0\0') and len(data) >= 12, 'invalid program')
    count = int.from_bytes(data[4:6], 'big')
    end = 12+16*count
    _check(0 < count <= 256 and end <= len(data), 'invalid table directory')
    ranges = []
    for pos in range(12, end, 16):
        offset, size = struct.unpack_from('>II', data, pos+8)
        _check(end <= offset <= offset+size <= len(data), 'table outside program')
        ranges.append((offset, size, pos))
    cursor = end
    packed = False
    for offset, size, _ in sorted(ranges):
        _check(offset >= cursor, 'overlapping font tables')
        packed |= bool(offset % 4)
        cursor = offset+size
    if not packed:
        return data
    result = bytearray(data[:end])
    for offset, size, pos in ranges:
        checkpoint()
        result.extend(bytes(-len(result) % 4))
        struct.pack_into('>I', result, pos+8, len(result))
        result.extend(memoryview(data)[offset:offset+size])
    return bytes(result)


def simple_font(font: dict[str, Any], objects: dict[Reference, Any], files: dict[Reference, bytes],
                budget: SyntaxBudget) -> Embedded:
    _check(set(font) == {'Type', 'Subtype', 'BaseFont', 'Encoding', 'FirstChar', 'LastChar', 'Widths',
                         'FontDescriptor', 'ToUnicode'} and font['Type'] == Name('Font')
           and font['Encoding'] == Name('WinAnsiEncoding'), 'expected embedded WinAnsi with ToUnicode')
    base, first, last = font['BaseFont'], font['FirstChar'], font['LastChar']
    widths = font['Widths']
    if isinstance(widths, Reference):
        widths = objects[widths]
    _check(isinstance(base, Name) and re.fullmatch(r'[A-Za-z0-9+_.-]{1,127}', base.value), 'invalid font name')
    _check(type(first) is type(last) is int and 0 <= first <= last <= 255 and isinstance(widths, list)
           and len(widths) == last-first+1 and all(type(w) is int and 0 <= w <= 65535 for w in widths), 'invalid widths')
    desc = objects[font['FontDescriptor']]
    keys = ('Ascent', 'CapHeight', 'Descent', 'Flags', 'FontWeight', 'ItalicAngle', 'StemV', 'XHeight')
    _check(isinstance(desc, dict) and set(desc) == {'Type', 'FontName', 'FontFamily', 'FontStretch', 'FontFile2',
           'FontBBox', *keys} and desc['Type'] == Name('FontDescriptor') and desc['FontName'] == base
           and desc['FontStretch'] == Name('Normal') and isinstance(desc['FontFamily'], bytes)
           and 0 < len(desc['FontFamily']) <= 512, 'unsupported descriptor')
    bbox = desc['FontBBox']
    _check(isinstance(bbox, list) and len(bbox) == 4 and all(type(x) is int and abs(x) <= 65535
           for x in (*bbox, *(desc[k] for k in keys))) and desc['Flags'] & 36 == 32, 'invalid metrics')
    _check(desc['FontFile2'] in files, 'missing font program')
    program = files[desc['FontFile2']]
    aligned = _inspection_copy(program)
    _check(not read_face_metrics(aligned).fs_type & 0x0202, 'restricted embedding')
    cmap = read_unicode_mapping(aligned)
    raw = objects[font['ToUnicode']]
    _check(isinstance(raw, bytes), 'missing ToUnicode stream')
    mapping: dict[int, str] = {}
    glyphs = {}
    for code, text in parse(raw, budget, simple=True).items():
        if not isinstance(text, str):
            raise RevisionError('PDF simple TrueType: missing Unicode target')
        _check(text == bytes([code]).decode('cp1252') and code >= 32 and code != 127
               and first <= code <= last and widths[code-first] and ord(text) in cmap, 'unverified character')
        mapping[code] = text
        glyphs[code] = cmap[ord(text)]
    _check(len(mapping) == sum(w > 0 for w in widths), 'incomplete mapping')
    validate_gids(b''.join(glyphs.get(i, 0).to_bytes(2, 'big') for i in range(256)), aligned, budget,
                  dict(enumerate(widths, first)))
    simple = SimpleFont(base.value, desc['FontFamily'], tuple(bbox), tuple((k, desc[k]) for k in keys),
                        first, tuple(widths), tuple(sorted(mapping.items())))
    return Embedded(program, b'simple', mapped=frozenset(mapping), codes=glyphs, simple=simple)
