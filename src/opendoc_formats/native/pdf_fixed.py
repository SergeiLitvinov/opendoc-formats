"""Read and verify a bounded fixed PDF paint program."""

from __future__ import annotations

import hashlib
from typing import Any

import opendoc_model as od

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.native import pdf_fixed_cmap
from opendoc_formats.native.pdf_fixed_paints import FONTS, Embedded, paints
from opendoc_formats.native.pdf_flate import inflate
from opendoc_formats.native.pdf_revisions import inspect_pdf_source
from opendoc_formats.native.pdf_structure import Span, Structure, read_structure
from opendoc_formats.native.pdf_syntax import Name, Parser, Reference, SyntaxBudget, finish_stream
from opendoc_formats.pdf_graphics import finite_number
from opendoc_formats.support.cancellation import checkpoint

MAX_BYTES = 10 * 1024 * 1024


def _require(condition: object) -> None:
    if not condition:
        raise ValueError('Unverified neutral PDF page group or changed fixed layout')


def _embedded(font: dict[str, Any], objects: dict[Reference, Any], files: dict[Reference, bytes],
              budget: SyntaxBudget, encodings: dict[Reference, tuple[bytes, Name]]) -> Embedded:
    # Only generated equivalents are accepted. Compare the complete graph
    # without object numbers, compression or dictionary ordering.
    encoding, name = b'', None
    if font['Encoding'] != Name('Identity-H'):
        if font['Encoding'] in encodings:
            encoding, name = encodings[font['Encoding']]
        else:
            encoding = objects[font['Encoding']]
    if not isinstance(encoding, bytes) or (not encoding and font['Encoding'] != Name('Identity-H')):
        raise ValueError('Missing PDF font encoding')
    _require(font['Type'] == Name('Font')
             and set(font) == {'Type', 'Subtype', 'Encoding', 'DescendantFonts', 'BaseFont', 'ToUnicode'})
    child, = font['DescendantFonts']
    cid = objects[child]
    _require(cid['Subtype'] in (Name('CIDFontType2'), Name('CIDFontType0'))
             and set(cid) == {'Type', 'Subtype', 'BaseFont', 'CIDSystemInfo', 'FontDescriptor', 'W'})
    descriptor = objects[cid['FontDescriptor']]
    cff = cid['Subtype'] == Name('CIDFontType0')
    slot = 'FontFile3' if cff else 'FontFile2'
    program = files[descriptor[slot]]
    _require(program.startswith((b'OTTO', b'\x01\x00') if cff else b'\x00\x01\x00\x00'))
    cmap = objects[font['ToUnicode']]
    widths = objects[cid['W']]
    _require(isinstance(cmap, bytes) and isinstance(widths, list))

    def canonical(value: Any) -> Any:
        if isinstance(value, dict):
            return {k: canonical(v) for k, v in sorted(value.items())}
        if isinstance(value, list):
            return [canonical(v) for v in value]
        return value

    unicode_map = pdf_fixed_cmap.unicode_signature(cmap, budget)
    codes = pdf_fixed_cmap.parse(encoding, budget, cid=True, name=name) if encoding else {}
    graph = {**font, 'ToUnicode': unicode_map, 'Encoding': codes,
             'DescendantFonts': [{**cid, 'W': widths, 'FontDescriptor': {**descriptor, slot: None}}]}
    return Embedded(program, hashlib.sha256(repr(canonical(graph)).encode()).digest(), cmap, encoding,
                    frozenset(unicode_map) if isinstance(unicode_map, dict) else None,
                    {key: int(value) for key, value in codes.items()})


def _source_pages(data: bytes, limits: od.DocumentLimits, *,
                  edges: bool = False,
                  structure: list[Structure] | None = None,
                  geometry: list[tuple[int, list[float]]] | None = None,
                  ) -> list[tuple[list[float], bool, list[tuple[Any, ...]]]]:
    """Read only simple classic objects. Never execute a PDF attachment supplied in JSON."""
    remaining = min(MAX_BYTES, limits.max_bytes)
    _require(0 < len(data) <= min(remaining, limits.max_embedded_bytes) and data.startswith(b'%PDF-'))
    budget = SyntaxBudget(200_000, min(32, limits.max_depth))
    items, _ = inspect_pdf_source(data, AnatomyLimits(max_items=min(limits.max_nodes, 20_000)), False, budget=budget)
    _require(len(items) == 1 and items[0].kind == 'pdf-classic-xref')
    table = dict(items[0].details)
    trailer = Parser(data, table['dictionary_start'], len(data), budget).value()
    _require(set(trailer) <= {'Size', 'Root', 'Info', 'ID'})
    objects: dict[Reference, Any] = {}
    files: dict[Reference, bytes] = {}
    encodings: dict[Reference, tuple[bytes, Name]] = {}
    cache: dict[Reference, Embedded] = {}
    cursor = Parser(data, 0, len(data), budget, stop=table['offset'], content_strings=True)
    records = []
    for entry in table['entries']:
        checkpoint()
        if entry['in_use']:
            _require(entry['object_header_matches'] and entry['generation'] == 0)
            records.append((entry['offset_or_next_free'], entry['object']))
    records.sort()
    for offset, number in records:
        checkpoint()
        _require(table['offset'] > offset and number > 0)
        token = cursor.take('integer')
        _require(token.start == offset and token.value == number and cursor.take('integer').value == 0
                 and cursor.take().value == b'obj')
        key = Reference(number, 0)
        value = cursor.value()
        end = cursor.take().value
        if end == b'stream':
            is_encoding = isinstance(value, dict) and value.get('Type') == Name('CMap')
            if is_encoding:
                _require(set(value) <= {'Length', 'Filter', 'Type', 'CIDSystemInfo', 'CMapName', 'WMode'}
                         and value.get('WMode', 0) == 0 and isinstance(value['CMapName'], Name)
                         and value['CIDSystemInfo'] == {'Registry': b'Adobe', 'Ordering': b'Identity', 'Supplement': 0})
            _require(isinstance(value, dict) and (is_encoding or set(value) <= {'Length', 'Length1', 'Filter', 'Subtype'})
                     and ('Subtype' not in value or value['Subtype'] in (Name('OpenType'), Name('CIDFontType0C')))
                     and type(value.get('Length')) is int and value['Length'] >= 0
                     and value.get('Filter') in (None, Name('FlateDecode')))
            extent = finish_stream(cursor, value['Length'])
            raw = memoryview(data)[extent['encoded_start']:extent['encoded_end']]
            font_stream = 'Length1' in value or 'Subtype' in value
            maximum = min(remaining, limits.max_embedded_bytes if font_stream else 65536)
            _require(len(raw) <= (MAX_BYTES if font_stream else 65536))
            payload = bytes(inflate(raw, maximum, 'PDF page group: ')) if value.get('Filter') else bytes(raw)
            _require(len(payload) <= maximum)
            remaining -= len(payload)
            if is_encoding:
                encodings[key] = payload, value['CMapName']
                continue
            if font_stream:
                if 'Length1' in value:
                    _require(type(value['Length1']) is int and value['Length1'] == len(payload))
                expected = {None: b'\x00\x01\x00\x00', Name('OpenType'): b'OTTO', Name('CIDFontType0C'): b'\x01\x00'}
                _require(payload.startswith(expected[value.get('Subtype')]))
                files[key] = payload
                continue
            value = payload
        else:
            _require(end == b'endobj' and isinstance(value, (dict, list)))
        objects[key] = value
    cursor.take('eof')
    catalog = objects[trailer['Root']]
    tagged = structure is not None and 'StructTreeRoot' in catalog
    allowed = {'StructTreeRoot', 'MarkInfo', 'Lang'} if tagged else set()
    ranges: list[list[Span]] = []
    property_budget = min(limits.max_bytes, MAX_BYTES)
    _require(catalog['Type'] == Name('Catalog') and set(catalog) <= {'Type', 'Pages', 'Info'} | allowed)
    tree = objects[catalog['Pages']]
    _require(set(tree) == {'Type', 'Kids', 'Count'} and tree['Type'] == Name('Pages')
             and isinstance(tree['Kids'], list) and 0 < len(tree['Kids']) == tree['Count'] <= 1024)
    result = []
    total = 0

    def resolve(value: Any) -> Any:
        return objects[value] if isinstance(value, Reference) else value

    for ref in tree['Kids']:
        checkpoint()
        page = objects[ref]
        allowed = {'StructParents'} if tagged else set()
        _require(set(page) <= allowed | {'Type', 'Parent', 'Group', 'Resources', 'Contents', 'MediaBox', 'Rotate', 'CropBox'}
                 and page['Type'] == Name('Page') and page['Parent'] == catalog['Pages'])
        rotation = page.get('Rotate', 0)
        _require(type(rotation) is int and rotation in (0, 90, 180, 270))
        media = page['MediaBox']
        visible = page.get('CropBox', media)
        _require(isinstance(media, list) and isinstance(visible, list) and len(media) == len(visible) == 4)
        mx, my, mw, mh = map(finite_number, media)
        x0, y0, x1, y1 = map(finite_number, visible)
        _require(mx == my == 0 and 0 <= x0 < x1 <= mw <= 14400 and 0 <= y0 < y1 <= mh <= 14400)
        if geometry is None:
            _require(not rotation and visible == media)
        else:
            geometry.append((rotation, visible))
        grouped = 'Group' in page
        if grouped:
            group = resolve(page['Group'])
            _require(isinstance(group, dict) and group.get('Type', Name('Group')) == Name('Group')
                     and group.get('S') == Name('Transparency') and group.get('CS') == Name('DeviceRGB')
                     and group.get('I') is True and group.get('K', False) is False
                     and set(group) <= {'Type', 'S', 'CS', 'I', 'K'})
        resources = resolve(page.get('Resources', {}))
        _require(isinstance(resources, dict))
        fonts: dict[str, str | Embedded] = {}
        named: dict[str, Any] = {}
        _require(set(resources) <= ({'Font', 'Properties'} if tagged else {'Font'}))
        if 'Properties' in resources:
            entries = resolve(resources['Properties'])
            _require(isinstance(entries, dict) and len(entries) <= min(1024, limits.max_nodes))
            for alias, entry in entries.items():
                checkpoint()
                _require(0 < len(alias) <= 127 and chr(0) not in alias)
                named[alias] = resolve(entry)
        if 'Font' in resources:
            slots = resolve(resources['Font'])
            _require(isinstance(slots, dict) and len(slots) <= 64)
            for name, value in slots.items():
                checkpoint()
                font = resolve(value)
                if font.get('Subtype') == Name('Type0'):
                    if value not in cache:
                        _require(len(cache) < 64)
                        cache[value] = _embedded(font, objects, files, budget, encodings)
                    fonts[name] = cache[value]
                    continue
                base = font['BaseFont']
                _require(isinstance(base, Name) and base.value in FONTS
                         and font == {'Type': Name('Font'), 'Subtype': Name('Type1'), 'BaseFont': base,
                                      'Encoding': Name('WinAnsiEncoding')})
                fonts[name] = base.value
        contents = resolve(page.get('Contents', []))
        if isinstance(contents, bytes):
            contents = [page['Contents']]
        _require(isinstance(contents, list) and len(contents) <= 256)
        programs = []
        for key in contents:
            program = objects[key]
            _require(isinstance(program, bytes))
            total += len(program)
            _require(total <= limits.max_bytes and total <= MAX_BYTES)
            programs.append(program)
        # A boundary inside a token or a comment can be interpreted differently
        # by readers that insert a separator between streams. Require agreement.
        spans: list[Span] = []
        commands = paints(b''.join(programs), fonts, budget, spans=spans if tagged else None, named=named, edges=edges)
        _require({span.name for span in spans if span.name is not None} == named.keys())
        for span in spans:
            property_budget -= sum(len(value) for _, value in span.strings)
            _require(property_budget >= 0)
        ranges.append(spans)
        if len(programs) > 1:
            again: list[Span] = []
            _require(commands == paints(b'\n'.join(programs), fonts, budget, spans=again if tagged else None,
                                        named=named, edges=edges)
                     and again == spans)
        result.append((page['MediaBox'], grouped, commands))
    if tagged and structure is not None:
        structure.append(read_structure(objects, catalog, tree['Kids'], ranges, limits.max_depth,
                                        min(limits.max_nodes, 20_000)))
    return result
