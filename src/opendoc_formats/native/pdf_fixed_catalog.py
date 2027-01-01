"""Read a bounded, inert subset of PDF catalog metadata and empty form resources."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any
from xml.parsers import expat

from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.native.pdf_syntax import Name, Reference, SyntaxBudget
from opendoc_formats.support.cancellation import checkpoint


def _check(ok: object, reason: str) -> None:
    if not ok:
        raise RevisionError('PDF catalog: '+reason)


def validate_xmp(data: bytes, budget: SyntaxBudget) -> None:
    """Validate structure without expanding external data or reserializing the packet."""
    parser = expat.ParserCreate('UTF-8', '}')
    depth = 0
    rdf = False

    def start(tag: str, attrs: dict[str, str]) -> None:
        nonlocal depth, rdf
        checkpoint()
        depth += 1
        budget.tokens += 1+len(attrs)
        _check(depth <= budget.depth and budget.tokens <= budget.maximum, 'XMP syntax budget exceeded')
        is_rdf = tag == 'http://www.w3.org/1999/02/22-rdf-syntax-ns#}RDF'
        if depth == 1:
            _check(is_rdf or tag == 'adobe:ns:meta/}xmpmeta', 'unexpected XMP root')
        if is_rdf and depth <= 2:
            rdf = True

    def end(tag: str) -> None:
        nonlocal depth
        depth -= 1

    def forbidden(*args: Any) -> None:
        raise RevisionError('PDF catalog: DTD or entity declaration in XMP')

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.StartDoctypeDeclHandler = forbidden
    parser.EntityDeclHandler = forbidden
    parser.XmlDeclHandler = lambda version, encoding, standalone: _check(
        not encoding or encoding.upper() == 'UTF-8', 'expected UTF-8 XMP')
    parser.ProcessingInstructionHandler = lambda name, text: _check(name == 'xpacket', 'unsupported XMP instruction')
    try:
        _check(b'\x00' not in data, 'expected UTF-8 XMP')
        parser.Parse(data.decode('utf-8'), True)
    except (expat.ExpatError, UnicodeDecodeError) as exc:
        raise RevisionError('PDF catalog: invalid XMP packet') from exc
    _check(rdf, 'missing XMP RDF')


@dataclass(frozen=True)
class EmptyForm:
    appearance: bytes | None
    differences: tuple[int | str, ...]


@dataclass(frozen=True)
class Catalog:
    xmp: bytes | None
    layout: str | None
    display_title: bool | None
    language: bytes | None
    form: EmptyForm | None
    info: tuple[tuple[str, bytes], ...]


def read_catalog(objects: dict[Reference, Any], catalog: dict[str, Any], trailer: dict[str, Any],
                 packets: dict[Reference, bytes]) -> Catalog:
    def resolve(value: Any) -> Any:
        return objects[value] if isinstance(value, Reference) else value

    xmp = None
    if 'Metadata' in catalog:
        key = catalog['Metadata']
        _check(isinstance(key, Reference) and key in packets, 'invalid metadata reference')
        xmp = packets[key]
    _check(len(packets) == int(xmp is not None), 'unbound metadata stream')
    layout = catalog.get('PageLayout')
    _check(layout is None or isinstance(layout, Name) and layout.value in
           ('SinglePage', 'OneColumn', 'TwoColumnLeft', 'TwoColumnRight', 'TwoPageLeft', 'TwoPageRight'),
           'unsupported page layout')
    prefs = resolve(catalog.get('ViewerPreferences', {}))
    _check(isinstance(prefs, dict) and (not prefs or set(prefs) == {'DisplayDocTitle'}
           and type(prefs['DisplayDocTitle']) is bool), 'unsupported viewer preferences')
    language = catalog.get('Lang')
    _check(language is None or isinstance(language, bytes) and len(language) <= 512, 'invalid language')
    form = None
    if 'AcroForm' in catalog:
        fields = resolve(catalog['AcroForm'])
        _check(isinstance(fields, dict) and resolve(fields.get('Fields')) == []
               and set(fields) <= {'Fields', 'DA', 'DR'}, 'expected an empty AcroForm without actions')
        appearance = fields.get('DA')
        differences: list[int | str] = []
        if set(fields) != {'Fields'}:
            _check(isinstance(appearance, bytes) and len(appearance) <= 128
                   and re.fullmatch(rb'\s*/Helv\s+0\s+Tf\s+0\s+g\s*', appearance), 'unsupported form appearance')
            resources = resolve(fields.get('DR'))
            _check(isinstance(resources, dict) and set(resources) == {'Encoding', 'Font'}, 'unsupported form resources')
            fonts, encodings = resolve(resources['Font']), resolve(resources['Encoding'])
            _check(isinstance(fonts, dict) and set(fonts) == {'Helv', 'ZaDb'} and isinstance(encodings, dict)
                   and set(encodings) == {'PDFDocEncoding'}, 'unsupported form fonts')
            shared = encodings['PDFDocEncoding']
            font = {'Type': Name('Font'), 'Subtype': Name('Type1')}
            _check(isinstance(shared, Reference) and resolve(fonts['Helv']) == {
                **font, 'BaseFont': Name('Helvetica'), 'Name': Name('Helv'), 'Encoding': shared}
                and resolve(fonts['ZaDb']) == {**font, 'BaseFont': Name('ZapfDingbats'), 'Name': Name('ZaDb')},
                'invalid form font binding')
            encoding = resolve(shared)
            _check(isinstance(encoding, dict) and set(encoding) == {'Type', 'Differences'}
                   and encoding['Type'] == Name('Encoding') and isinstance(encoding['Differences'], list)
                   and 0 < len(encoding['Differences']) <= 512, 'invalid form encoding')
            code = -1
            for value in encoding['Differences']:
                checkpoint()
                if type(value) is int:
                    _check(max(0, code) <= value <= 255 and (not differences or type(differences[-1]) is str),
                           'invalid form character index')
                    code = value
                    differences.append(code)
                else:
                    _check(0 <= code <= 255 and isinstance(value, Name)
                           and re.fullmatch(r'[A-Za-z0-9_.-]{1,127}', value.value), 'invalid form glyph')
                    differences.append(value.value)
                    code += 1
            _check(type(differences[-1]) is str, 'missing form glyph')
        form = EmptyForm(appearance, tuple(differences))
    info = resolve(trailer.get('Info', {})) if xmp else {}
    if isinstance(info, dict):
        # PDF null dictionary values are absent, including deleted metadata.
        info = {k: v for k, v in info.items() if v is not None}
    _check(isinstance(info, dict) and len(info) <= 128 and all(
        re.fullmatch(r'[A-Za-z0-9_.-]{1,127}', key) and isinstance(v, bytes) and len(v) <= 65536
        for key, v in info.items()), 'unsupported Info dictionary with XMP')
    return Catalog(xmp, layout.value if layout else None, prefs.get('DisplayDocTitle'), language, form,
                   tuple(sorted(info.items())))
