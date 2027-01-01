"""Compare CIDFontType2 streams in pinned PDFBox originals with independent decoders."""

import hashlib
import json
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf
from fontTools.ttLib import TTFont
from pypdf import PdfReader
from pypdf.generic import ContentStream

from opendoc_formats import ExportOptions, read_document, write_document
from opendoc_formats.native.pdf_fixed_cmap import validate_gids, width_table
from opendoc_formats.native.pdf_fixed_paints import Embedded
from opendoc_formats.native.pdf_syntax import SyntaxBudget

REVISION = 'ede6ad6c0c72584dd83fe89fe7cff3d675642b57'
FILES = {
    'pdfbox-layout-awt/src/test/resources/pdf/GlyphLayoutLigaturesAndKerning.pdf':
        'b00f9d515e0ba59180432fa51be96343085492bc66cbdb5fcdef8782f3a609be',
    'pdfbox-layout-awt/src/test/resources/pdf/GlyphLayoutLigaturesAndKerning_ActualText.pdf':
        'ffffab6c95b97f472d0ac727baa51d86a53205825c8cee448e61dd6cb93398f9',
    'pdfbox-layout-fop/src/test/resources/pdf/GlyphLayoutLigaturesAndKerning.pdf':
        '4e25eb2849f9290a498416077cb68ff6a9e695061f88ad54917447e986944e38',
    'pdfbox/src/test/resources/input/PDFBOX-4322-Empty-ToUnicode-reduced.pdf':
        'c3b4a465b7664677f13aa3079ef4e5223eac9a1cf82719a863d07034388d2798',
}


def numbers(value):
    if isinstance(value, list):
        return [numbers(item) for item in value]
    return int(value) if isinstance(value, int) else float(value)


def check(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Original PDFBox file has changed')
    reader = PdfReader(BytesIO(data))
    page, = reader.pages
    stream = page.get_contents()
    if any(op == b'Do' for _, op in stream.operations):
        (alias,), op = stream.operations[0]
        if len(stream.operations) != 1 or op != b'Do':
            raise ValueError('Unexpected Form placement')
        page = page['/Resources']['/XObject'][alias]
        stream = ContentStream(page, reader)
    budget = SyntaxBudget(200_000, 32)
    faces = {}
    mapped = 0
    permutations = 0
    policies = []
    for alias, entry in page['/Resources']['/Font'].items():
        font = entry.get_object()
        child, = font['/DescendantFonts']
        child = child.get_object()
        if font['/Encoding'] != '/Identity-H' or child['/Subtype'] != '/CIDFontType2':
            raise ValueError('Unexpected encoding')
        raw = child['/CIDToGIDMap'].get_data()
        program = child['/FontDescriptor']['/FontFile2'].get_data()
        face = Embedded(program, b'', gid_map=raw)
        widths = width_table(numbers(child['/W']), budget)
        validate_gids(raw, program, budget, widths)
        nearest = floor = True
        pairs = []
        with TTFont(BytesIO(program)) as tt:
            order = tt.getGlyphOrder()
            for cid in range(len(raw)//2):
                gid = face.glyph(cid)
                if not gid:
                    continue
                mapped += 1
                pairs.append((cid, gid))
                advance = tt['hmtx'][order[gid]][0]*1000/tt['head'].unitsPerEm
                width = widths.get(cid, child.get('/DW', 1000))
                nearest &= abs(width-advance) <= .5
                floor &= width == int(advance)
        if not (nearest or floor):
            raise ValueError(('Inconsistent widths', alias))
        if not any(cid != gid for cid, gid in pairs) or len(pairs) == len(raw)//2:
            raise ValueError('Expected a sparse non-identity map')
        permutations += int(pairs != sorted(pairs, key=lambda pair: pair[1]))
        policies.append('nearest' if nearest else 'floor')
        faces[alias] = face
    expected = []
    for args, op in stream.operations:
        if op == b'Tf':
            face = faces[args[0]]
        elif op == b'TJ':
            for item in args[0]:
                if isinstance(item, (int, float)):
                    continue
                codes = item.original_bytes
                if len(codes) % 2:
                    raise ValueError('Truncated CID')
                expected.extend(face.glyph(int.from_bytes(codes[i:i+2], 'big')) for i in range(0, len(codes), 2))
        elif op in (b'Tj', b"'", b'"', b'Do'):
            raise ValueError('Unexpected text or Form operation')
    with pymupdf.open(stream=data, filetype='pdf') as pdf:
        actual = [g[1] for trace in pdf[0].get_texttrace() for g in trace['chars'] if g[1] != -1]
    if not expected or 0 in expected or actual != expected:
        raise ValueError(('Glyph trace mismatch', len(expected), len(actual)))
    with TemporaryDirectory() as folder:
        source, target = Path(folder)/'input.pdf', Path(folder)/'output.pdf'
        source.write_bytes(data)
        target.write_bytes(b'prior')
        gate = ExportOptions(quality_gate=lambda report, _: report.lossless and not report.issues)
        report = write_document(read_document(source).document, target, options=gate)
        if not report.success and target.read_bytes() != b'prior':
            raise ValueError('Refused export overwrote its destination')
    return dict(maps=len(faces), mapped=mapped, glyphs=len(actual), floor_only=policies.count('floor'),
                permutations=permutations, strict_export=report.success,
                issues=sorted({i.feature for i in report.issues if i.feature}))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    print(json.dumps({name: check((root/name).read_bytes(), digest) for name, digest in FILES.items()}, indent=2))
