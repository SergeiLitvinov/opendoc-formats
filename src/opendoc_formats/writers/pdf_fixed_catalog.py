"""Write checked, inert catalog fields with fresh references."""

from __future__ import annotations

from typing import Any

from opendoc_formats.native.pdf_fixed_catalog import Catalog, EmptyForm
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.writers.pdf_fixed_navigation import _title


def _object(pdf: Any, body: str) -> int:
    ref = pdf.get_new_xref()
    pdf.update_object(ref, body)
    return int(ref)


def _form(pdf: Any, form: EmptyForm) -> int:
    if form.appearance is None:
        return _object(pdf, '<</Fields []>>')
    differences = ' '.join(str(v) if isinstance(v, int) else '/'+v for v in form.differences)
    encoding = _object(pdf, f'<</Type /Encoding /Differences [{differences}]>>')
    helv = _object(pdf, f'<</Type /Font /Subtype /Type1 /BaseFont /Helvetica /Name /Helv /Encoding {encoding} 0 R>>')
    ding = _object(pdf, '<</Type /Font /Subtype /Type1 /BaseFont /ZapfDingbats /Name /ZaDb>>')
    return _object(pdf, f'<</Fields [] /DA <{form.appearance.hex()}> /DR <<'
                   f'/Encoding <</PDFDocEncoding {encoding} 0 R>> /Font <</Helv {helv} 0 R /ZaDb {ding} 0 R>>>>>>')


def install(pdf: Any, source: Catalog, metadata: dict[str, Any]) -> None:
    root = pdf.pdf_catalog()
    if source.layout:
        pdf.xref_set_key(root, 'PageLayout', '/'+source.layout)
    if source.display_title is not None:
        flag = 'true' if source.display_title else 'false'
        pdf.xref_set_key(root, 'ViewerPreferences', f'<</DisplayDocTitle {flag}>>')
    if source.language is not None:
        pdf.xref_set_key(root, 'Lang', f'<{source.language.hex()}>')
    if source.form:
        pdf.xref_set_key(root, 'AcroForm', f'{_form(pdf, source.form)} 0 R')
    if source.xmp is None:
        return
    # Replaying the old XMP alongside a changed Info field could restore removed metadata.
    info = dict(source.info)
    for key in ('Title', 'Author', 'Subject', 'Keywords', 'Creator', 'Producer', 'CreationDate', 'ModDate'):
        if metadata.get(key[0].lower()+key[1:], '') != _title(info.get(key, b'')):
            raise RevisionError(f'PDF catalog: cannot synchronize edited /{key} with XMP')
    if info:
        fields = ' '.join(f'/{k} <{v.hex()}>' for k, v in source.info)
        pdf.xref_set_key(-1, 'Info', f'{_object(pdf, "<<"+fields+">>")} 0 R')
    ref = _object(pdf, '<</Type /Metadata /Subtype /XML>>')
    pdf.update_stream(ref, source.xmp, compress=False)
    pdf.xref_set_key(root, 'Metadata', f'{ref} 0 R')
