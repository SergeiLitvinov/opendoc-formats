"""Compare synthetic C-DOCX-05 printed pages in Word, MuPDF and Poppler."""

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

import pymupdf
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Twips

from opendoc_formats import ImportOptions, read_document, write_document


def build(path):
    doc = Document()
    control = doc.styles.add_style('Control', WD_STYLE_TYPE.PARAGRAPH)
    control.font.name = 'Arial'
    control.paragraph_format.left_indent = Twips(247)
    control.paragraph_format.first_line_indent = Twips(123)

    def put(paragraph, text, spacing, scale, face=None):
        run = paragraph.add_run(text)
        if face:
            run.font.name = face
        props = run._r.get_or_add_rPr()
        for key, value in [('spacing', spacing), ('w', scale), ('kern', 16)]:
            node = OxmlElement('w:'+key)
            node.set(qn('w:val'), str(value))
            props.append(node)

    p = doc.add_paragraph(style=control)
    for _ in range(5):
        put(p, 'AVATAR To Wa ', 3, 97)
        put(p, 'Reference line and pair spacing. ', -1, 103)
    p = doc.add_paragraph(style=control)
    p.paragraph_format.left_indent = Twips(293)
    for _ in range(6):
        put(p, 'Independent override 12345 ', 4, 100, 'Courier New')
        put(p, 'AV To 123 ', 0, 98, 'Courier New')
    table = doc.add_table(rows=2, cols=2)
    table.autofit = False
    for j, width in enumerate((2407, 4403)):
        table.columns[j].width = Twips(width)
        for cell in table.columns[j].cells:
            cell.width = Twips(width)
            margins = OxmlElement('w:tcMar')
            for side, size in [('top', 80), ('left', 181+j*40), ('bottom', 100), ('right', 201)]:
                node = OxmlElement('w:'+side)
                node.set(qn('w:type'), 'dxa')
                node.set(qn('w:w'), str(size))
                margins.append(node)
            cell._tc.get_or_add_tcPr().append(margins)
            p = cell.paragraphs[0]
            put(p, 'AVATAR Width ', 3, 97, 'Arial')
            put(p, '12345 test', 4, 103, 'Courier New')
    doc.save(path)


def convert(source, output):
    model = read_document(source).document
    transport = output.with_suffix('.json')
    for target in (transport, output):
        report = write_document(model, target)
        if not report.success:
            raise RuntimeError(report.issues)
        if target == transport:
            model = read_document(transport, options=ImportOptions(max_input_bytes=67108864)).document


def measure(path):
    pages = []
    with pymupdf.open(path) as pdf:
        for i, page in enumerate(pdf, 1):
            glyphs = [(chr(code), span['font'].split('+')[-1], *origin)
                      for span in page.get_texttrace() for code, _, origin, _ in span['chars']
                      if not chr(code).isspace()]
            if not glyphs:
                raise ValueError('Missing text layer')
            fonts = {glyph[1] for glyph in glyphs}
            if not {'ArialMT', 'CourierNewPSMT'} <= fonts:
                raise ValueError('Missing expected print fonts')
            pixels = []
            for dpi in (72, 144, 300):
                pixels.append(hashlib.sha256(page.get_pixmap(dpi=dpi).samples).digest())
                ppm = subprocess.check_output(['pdftoppm', '-f', str(i), '-l', str(i), '-r', str(dpi),
                                               '-singlefile', str(path)])
                if not ppm.startswith(b'P6'):
                    raise ValueError('Missing Poppler RGB output')
                pixels.append(hashlib.sha256(ppm).digest())
            pages.append((glyphs, pixels))
    return pages


def verify(root):
    results = {name: measure(root/(name+'.pdf')) for name in ('base', 'repeat', 'first', 'edited', 'second')}
    ok = True
    for before, after in [('base', 'repeat'), ('base', 'first'), ('edited', 'second')]:
        for (a, rgb), (b, out) in zip(results[before], results[after], strict=True):
            if [x[:2] for x in a] != [x[:2] for x in b]:
                raise ValueError(f'{after}: glyph or font mismatch')
            delta = [max(abs(x[i]-y[i]) for x, y in zip(a, b, strict=True)) for i in (2, 3)]
            print(root.name, after, len(a), delta, 'RGB', sum(x == y for x, y in zip(rgb, out, strict=True)), '/6')
            ok &= a == b and rgb == out
    if root.name == 'embedded':
        for name in ('base', 'first', 'edited', 'second'):
            with ZipFile(root/(name+'.docx')) as archive:
                table = ElementTree.fromstring(archive.read('word/fontTable.xml'))
                names = {node.get(qn('w:name')) for node in table if node.find(qn('w:embedRegular')) is not None}
                if not {'Arial', 'Courier New'} <= names:
                    raise ValueError('Missing embedded fonts in '+name)
    if not ok:
        raise ValueError('Printed pages differ')


def run(directory):
    from win32com.client import DispatchEx

    directory.mkdir()
    word = DispatchEx('Word.Application')
    try:
        word.Visible = False
        word.DisplayAlerts = 0
        word.AutomationSecurity = 3
        print(word.Build)
        for case in ('plain', 'embedded'):
            folder = directory/case
            folder.mkdir()
            build(folder/'input.docx')
            for stage, source in [('base', 'input'), ('repeat', 'base'), ('first', 'base'),
                                  ('edited', 'first'), ('second', 'edited')]:
                print(case, stage, flush=True)
                path = folder/(stage+'.docx')
                original = folder/(source+'.docx')
                if stage in ('base', 'edited'):
                    shutil.copyfile(original, path)
                    doc = word.Documents.Open(str(path), False, False, False)
                    try:
                        doc.EmbedTrueTypeFonts = case == 'embedded'
                        doc.DoNotEmbedSystemFonts = False
                        doc.SaveSubsetFonts = False
                        if stage == 'edited':
                            doc.Range(0, 0).InsertBefore('MARK ')
                        doc.Saved = False
                        doc.Save()
                    finally:
                        doc.Close(0)
                elif stage == 'repeat':
                    path = original
                else:
                    convert(original, path)
                doc = word.Documents.Open(str(path), False, True, False)
                try:
                    doc.ExportAsFixedFormat(str(folder/(stage+'.pdf')), 17)
                finally:
                    doc.Close(0)
    finally:
        word.Quit(0)
    for case in ('plain', 'embedded'):
        verify(directory/case)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
