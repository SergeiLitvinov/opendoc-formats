"""Read and verify a bounded fixed PDF paint program."""

from __future__ import annotations

import hashlib
from typing import Any

import opendoc_model as od

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.native import pdf_fixed_cmap
from opendoc_formats.native.pdf_fixed_catalog import Catalog, read_catalog, validate_xmp
from opendoc_formats.native.pdf_fixed_icc import Profile, profile
from opendoc_formats.native.pdf_fixed_navigation import Navigation, navigation, page_order
from opendoc_formats.native.pdf_fixed_paints import FONTS, Embedded, paints
from opendoc_formats.native.pdf_fixed_revisions import RevisionError, Sources, projection
from opendoc_formats.native.pdf_flate import inflate
from opendoc_formats.native.pdf_structure import Span, Structure, read_structure
from opendoc_formats.native.pdf_syntax import Name, Reference, SyntaxBudget, finish_stream
from opendoc_formats.pdf_graphics import finite_number
from opendoc_formats.support.cancellation import checkpoint

MAX_BYTES = 10 * 1024 * 1024


def _require(condition: object) -> None:
    if not condition:
        raise ValueError('Unverified neutral PDF page group or changed fixed layout')


def _embedded(font: dict[str, Any], objects: dict[Reference, Any], files: dict[Reference, bytes],
              budget: SyntaxBudget, encodings: dict[Reference, tuple[bytes, Name]],
              maps: dict[Reference, bytes]) -> Embedded:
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
             and set(cid)-{'CIDToGIDMap'} == {'Type', 'Subtype', 'BaseFont', 'CIDSystemInfo', 'FontDescriptor', 'W'})
    descriptor = objects[cid['FontDescriptor']]
    cff = cid['Subtype'] == Name('CIDFontType0')
    slot = 'FontFile3' if cff else 'FontFile2'
    program = files[descriptor[slot]]
    _require(program.startswith((b'OTTO', b'\x01\x00') if cff else b'\x00\x01\x00\x00'))
    cmap = objects[font['ToUnicode']]
    widths = objects[cid['W']] if isinstance(cid['W'], Reference) else cid['W']
    _require(isinstance(cmap, bytes) and isinstance(widths, list))
    gid_map = None
    cid_widths: tuple[int | float | tuple[float, ...], ...] = ()
    if 'CIDToGIDMap' in cid:
        _require(not cff)
        ref = cid['CIDToGIDMap']
        if ref == Name('Identity'):
            gid_map = b''
        else:
            gid_map = maps[ref]
            pdf_fixed_cmap.validate_gids(gid_map, program, budget, pdf_fixed_cmap.width_table(widths, budget))
            cid_widths = tuple(tuple(w) if isinstance(w, list) else w for w in widths)
        cid = {**cid, 'CIDToGIDMap': gid_map}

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
                    {key: int(value) for key, value in codes.items()}, gid_map, cid_widths)


def _source_pages(data: bytes, limits: od.DocumentLimits, *,
                  edges: bool = False, single_show: bool = False,
                  structure: list[Structure] | None = None,
                  navigation_data: list[Navigation] | None = None,
                  catalog_data: list[Catalog] | None = None,
                  geometry: list[tuple[int, list[float]]] | None = None,
                  ) -> list[tuple[list[float], bool, list[tuple[Any, ...]]]]:
    """Read verified active objects. Never execute a PDF attachment supplied in JSON."""
    remaining = min(MAX_BYTES, limits.max_bytes)
    _require(0 < len(data) <= min(remaining, limits.max_embedded_bytes) and data.startswith(b'%PDF-'))
    budget = SyntaxBudget(200_000, min(32, limits.max_depth))
    trailer: dict[str, Any] = {}
    limits_xref = AnatomyLimits(max_items=min(limits.max_nodes, 20_000), max_pdf_depth=budget.depth,
                                max_part_bytes=remaining, max_total_bytes=remaining)
    objects: dict[Reference, Any] = {}
    files: dict[Reference, bytes] = {}
    profiles: dict[Reference, Profile] = {}
    packets: dict[Reference, bytes] = {}
    encodings: dict[Reference, tuple[bytes, Name]] = {}
    cache: dict[Reference, Embedded] = {}
    pending: dict[Reference, tuple[memoryview, bool]] = {}
    sources = Sources(remaining, limits_xref.max_items, limits.max_embedded_bytes)
    for cursor, offset, key, active in projection(data, limits_xref, budget, trailer, sources, objects):
        token = cursor.take('integer')
        if (token.start != offset or token.value != key.object or cursor.take('integer').value != key.generation
                or cursor.take().value != b'obj'):
            raise RevisionError('PDF xref: object header disagrees with its record')
        value = cursor.value()
        end = cursor.take().value
        if end == b'stream':
            if isinstance(value, dict) and value.get('Type') == Name('ObjStm'):
                sources.defer(cursor, key, value)
                continue
            if isinstance(value, dict) and value.get('Type') == Name('Metadata'):
                if type(value.get('Length')) is not int or value['Length'] < 0:
                    raise RevisionError('PDF catalog: invalid metadata length')
                extent = finish_stream(cursor, value['Length'])
                if not active:
                    continue
                if (catalog_data is None or value.get('Subtype') != Name('XML')
                        or set(value)-{'Type', 'Subtype', 'Length', 'Filter'}
                        or value.get('Filter') not in (None, Name('FlateDecode'))):
                    raise RevisionError(f'PDF catalog: unsupported metadata stream at {key.object} {key.generation} R')
                raw = memoryview(data)[extent['encoded_start']:extent['encoded_end']]
                maximum = min(sources.remaining, limits.max_embedded_bytes, 1048576)
                if not value.get('Filter') and len(raw) > maximum:
                    raise RevisionError('PDF catalog: XMP byte limit exceeded')
                payload = bytes(inflate(raw, maximum, 'PDF XMP: ')) if value.get('Filter') else bytes(raw)
                sources.remaining -= len(payload)
                validate_xmp(payload, budget)
                packets[key] = payload
                continue
            if isinstance(value, dict) and 'N' in value:
                _require(set(value) <= {'Length', 'N', 'Filter'} and type(value.get('Length')) is int
                         and value['Length'] > 0 and value.get('Filter') in (None, Name('FlateDecode')))
                extent = finish_stream(cursor, value['Length'])
                if active:
                    raw = memoryview(data)[extent['encoded_start']:extent['encoded_end']]
                    maximum = min(sources.remaining, limits.max_embedded_bytes, 1048576)
                    _require(value.get('Filter') or len(raw) <= maximum)
                    payload = bytes(inflate(raw, maximum, 'PDF ICC: ')) if value.get('Filter') else bytes(raw)
                    sources.remaining -= len(payload)
                    profiles[key] = profile(payload, value['N'])
                continue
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
            if not active:
                continue
            raw = memoryview(data)[extent['encoded_start']:extent['encoded_end']]
            font_stream = 'Length1' in value or 'Subtype' in value
            if not font_stream and not is_encoding:
                # A CIDFont may occur after its map. Establish stream roles
                # before granting the larger, two-byte-per-CID decode limit.
                pending[key] = raw, bool(value.get('Filter'))
                continue
            maximum = min(sources.remaining, limits.max_embedded_bytes if font_stream else 65536)
            _require(len(raw) <= (MAX_BYTES if font_stream else 65536))
            payload = bytes(inflate(raw, maximum, 'PDF page group: ')) if value.get('Filter') else bytes(raw)
            _require(len(payload) <= maximum)
            sources.remaining -= len(payload)
            if is_encoding:
                encodings[key] = payload, value['CMapName']
                continue
            if 'Length1' in value:
                _require(type(value['Length1']) is int and value['Length1'] == len(payload))
            expected = {None: b'\x00\x01\x00\x00', Name('OpenType'): b'OTTO', Name('CIDFontType0C'): b'\x01\x00'}
            _require(payload.startswith(expected[value.get('Subtype')]))
            files[key] = payload
            continue
        else:
            _require(end == b'endobj')
            if not isinstance(value, (dict, list)) and type(value) is not int:
                raise RevisionError(f'PDF xref: unsupported scalar object {key.object}, expected integer provider')
            if type(value) is int:
                sources.integers[key.object] = value
        if active:
            objects[key] = value
    map_refs = {obj['CIDToGIDMap'] for obj in objects.values()
                if isinstance(obj, dict) and obj.get('Subtype') == Name('CIDFontType2')
                and isinstance(obj.get('CIDToGIDMap'), Reference)}
    maps: dict[Reference, bytes] = {}
    for key, (raw, compressed) in pending.items():
        checkpoint()
        maximum = min(sources.remaining, limits.max_embedded_bytes, 131072) if key in map_refs else min(sources.remaining, 65536)
        _require(len(raw) <= (131072 if key in map_refs else 65536))
        payload = bytes(inflate(raw, maximum, 'PDF page group: ')) if compressed else bytes(raw)
        _require(len(payload) <= maximum)
        sources.remaining -= len(payload)
        if key in map_refs:
            maps[key] = payload
        else:
            objects[key] = payload
    catalog = objects[trailer['Root']]
    tagged = structure is not None and 'StructTreeRoot' in catalog
    allowed = {'StructTreeRoot', 'MarkInfo', 'Lang'} if tagged else set()
    if navigation_data is not None:
        allowed.update({'PageLabels', 'Outlines', 'PageMode', 'Names', 'Dests'})
    if catalog_data is not None:
        allowed.update({'Lang', 'Metadata', 'PageLayout', 'ViewerPreferences', 'AcroForm'})
        catalog_data.append(read_catalog(objects, catalog, trailer, packets))
    ranges: list[list[Span]] = []
    property_budget = min(limits.max_bytes, MAX_BYTES)
    _require(catalog['Type'] == Name('Catalog'))
    unsupported = set(catalog)-{'Type', 'Pages', 'Info'}-allowed
    if unsupported:
        raise RevisionError('PDF xref: unsupported catalog keys '+', '.join(ascii(k)[:64] for k in sorted(unsupported)[:8]))
    ordered = page_order(objects, catalog['Pages'], limits.max_depth)
    kids = list(ordered)
    if navigation_data is not None:
        navigation_data.append(navigation(objects, catalog, kids, limits.max_depth, limits.max_nodes))
    result = []
    total = 0

    def resolve(value: Any) -> Any:
        return objects[value] if isinstance(value, Reference) else value

    for ref in kids:
        checkpoint()
        page = ordered[ref]
        allowed = {'StructParents'} if tagged else set()
        _require(set(page) <= allowed | {'Type', 'Parent', 'Group', 'Resources', 'Contents', 'MediaBox', 'Rotate', 'CropBox'}
                 and page['Type'] == Name('Page'))
        rotation = resolve(page.get('Rotate', 0))
        _require(type(rotation) is int and rotation in (0, 90, 180, 270))
        media = resolve(page['MediaBox'])
        visible = resolve(page.get('CropBox', media))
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
        _require(set(resources) <= {'Font', 'ProcSet', 'ColorSpace'} | ({'Properties'} if tagged else set()))
        spaces: dict[str, Profile] = {}
        if 'ColorSpace' in resources:
            definitions = resolve(resources['ColorSpace'])
            _require(isinstance(definitions, dict) and len(definitions) <= 64)
            for alias, definition in definitions.items():
                checkpoint()
                array = resolve(definition)
                _require(isinstance(array, list) and len(array) == 2 and array[0] == Name('ICCBased')
                         and isinstance(array[1], Reference) and array[1] in profiles)
                spaces[alias] = profiles[array[1]]
        if 'ProcSet' in resources:
            procedures = resolve(resources['ProcSet'])
            _require(isinstance(procedures, list) and 0 < len(procedures) <= 2
                     and all(item in (Name('PDF'), Name('Text')) for item in procedures))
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
                if font.get('Subtype') in (Name('Type0'), Name('TrueType')):
                    if value not in cache:
                        _require(isinstance(value, Reference) and len(cache) < 64)
                        if font['Subtype'] == Name('TrueType'):
                            from opendoc_formats.native.pdf_fixed_simple import simple_font

                            cache[value] = simple_font(font, objects, files, budget)
                        else:
                            cache[value] = _embedded(font, objects, files, budget, encodings, maps)
                    fonts[name] = cache[value]
                    continue
                base = font['BaseFont']
                expected_font = {'Type': Name('Font'), 'Subtype': Name('Type1'), 'BaseFont': base,
                                 'Encoding': Name('WinAnsiEncoding')}
                if 'Name' in font:
                    expected_font['Name'] = Name(name)
                _require(isinstance(base, Name) and base.value in FONTS and font == expected_font)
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
        commands = paints(b''.join(programs), fonts, budget, spaces=spaces, spans=spans if tagged else None,
                          named=named, edges=edges, single_show=single_show)
        _require({span.name for span in spans if span.name is not None} == named.keys())
        for span in spans:
            property_budget -= sum(len(value) for _, value in span.strings)
            _require(property_budget >= 0)
        ranges.append(spans)
        if len(programs) > 1:
            again: list[Span] = []
            _require(commands == paints(b'\n'.join(programs), fonts, budget, spaces=spaces, spans=again if tagged else None,
                                        named=named, edges=edges, single_show=single_show)
                     and again == spans)
        result.append((page['MediaBox'], grouped, commands))
    if tagged and structure is not None:
        structure.append(read_structure(objects, catalog, kids, ranges, limits.max_depth,
                                        min(limits.max_nodes, 20_000)))
    return result
