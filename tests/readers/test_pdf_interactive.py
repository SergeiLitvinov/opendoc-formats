"""Own PDF links, annotations, widgets and opaque catalog acceptance fixtures."""

import fitz
import pytest
from opendoc_model import document_from_json, document_to_json, get_integration

from opendoc_formats import read_document, write_document


def _source(path, *, rotation=0):
    with fitz.open() as pdf:
        pdf.new_page(width=300, height=400)
        pdf.new_page(width=300, height=400)
        page = pdf[0]
        page.insert_text((20, 30), "Hello PDF")
        page.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(20, 40, 120, 55), "uri": "https://example.invalid/inert"})
        page.insert_link({"kind": fitz.LINK_GOTO, "from": fitz.Rect(20, 60, 120, 75), "page": 1, "to": fitz.Point(10, 20)})
        note = page.add_text_annot((20, 90), "Own note")
        note.set_info(title="Fixture author", subject="Own subject")
        highlight = page.add_highlight_annot(page.search_for("Hello"))
        highlight.set_info(content="Own highlight")
        page.add_rect_annot(fitz.Rect(170, 40, 210, 80))
        text = fitz.Widget()
        text.field_type, text.field_name, text.field_value = fitz.PDF_WIDGET_TYPE_TEXT, "own-text", "Value 0"
        text.rect = fitz.Rect(20, 140, 140, 160)
        text.script = "throw new Error('fixture action must remain inert');"
        page.add_widget(text)
        choice = fitz.Widget()
        choice.field_type, choice.field_name = fitz.PDF_WIDGET_TYPE_COMBOBOX, "own-choice"
        choice.choice_values, choice.field_value = ["Red", "Blue"], "Blue"
        choice.rect = fitz.Rect(20, 180, 140, 200)
        page.add_widget(choice)
        checkbox = fitz.Widget()
        checkbox.field_type, checkbox.field_name = fitz.PDF_WIDGET_TYPE_CHECKBOX, "own-check"
        checkbox.rect = fitz.Rect(20, 220, 40, 240)
        page.add_widget(checkbox)
        page.set_rotation(rotation)
        pdf.set_toc([[1, "Own chapter", 2]])
        pdf.save(path)


def test_missing_outline_xref_keeps_page_without_inventing_point(tmp_path, monkeypatch):
    from opendoc_model import get_outline

    source = tmp_path/'outline.pdf'
    with fitz.open() as pdf:
        pdf.new_page()
        pdf.set_toc([[1, 'Chapter', 1]])
        pdf.save(source)
    original = fitz.Document.get_toc

    def missing_owner(pdf, *args, **kwargs):
        rows = original(pdf, *args, **kwargs)
        for row in rows:
            if len(row) == 4:
                row[3]['xref'] = 0
        return rows

    monkeypatch.setattr(fitz.Document, 'get_toc', missing_owner)
    model = read_document(source).document
    entry, = get_outline(document_from_json(document_to_json(model))).entries
    assert entry.title == 'Chapter' and entry.target.target_id == 'pdf-page-1'
    assert entry.target.point is None


@pytest.mark.parametrize('fault', ['', 'cycle', 'parent', 'title', 'page', 'last'])
def test_direct_outline_owners_are_recovered_atomically(tmp_path, fault):
    from opendoc_formats.pdf_outline import recover_outline_owners

    source = tmp_path/'direct.pdf'
    with fitz.open() as pdf:
        pdf.new_page()
        pdf.new_page()
        pdf.set_toc([[1, 'First', 1], [2, 'Second', 2]])
        first, second = pdf.get_outline_xrefs()
        for i, owner in enumerate((first, second)):
            pdf.xref_set_key(owner, 'A', 'null')
            pdf.xref_set_key(owner, 'Dest', f'[{pdf.page_xref(i)} 0 R /XYZ 12 40 3]')
        if fault == 'cycle':
            pdf.xref_set_key(second, 'Next', f'{second} 0 R')
        elif fault == 'parent':
            pdf.xref_set_key(second, 'Parent', f'{second} 0 R')
        elif fault == 'last':
            pdf.xref_set_key(first, 'Last', f'{first} 0 R')
        rows = [[1, 'First', 1, {'kind': 1, 'xref': 0, 'page': 0}],
                [2, 'Wrong' if fault == 'title' else 'Second', 2, {'kind': 1, 'xref': 0, 'page': int(fault != 'page')}]]
        recover_outline_owners(pdf, rows)
        assert [row[3]['xref'] for row in rows] == ([0, 0] if fault else [first, second])
        if not fault:
            pdf.save(source)
    if not fault:
        from opendoc_model import get_outline

        model = read_document(source).document
        assert get_outline(model).entries[-1].target.zoom == 3


@pytest.mark.parametrize("rotation", [0, 90])
def test_pdf_interactions_and_inert_actions_survive_json(tmp_path, rotation):
    source = tmp_path / "interactive.pdf"
    _source(source, rotation=rotation)
    original = source.read_bytes()
    result = read_document(source)
    assert result.success and not result.lossless and not result.assessment_complete
    model = result.document
    assert not any(resource.media_type == 'application/pdf+vector' for resource in model.resources.values())
    ledger = get_integration(model)
    assert len(ledger.pages) == 2 and ledger.pages[0].width == 300 and ledger.pages[0].height == 400
    assert ledger.pages[0].extra["pdf_rotation"] == rotation
    assert {item.kind for item in ledger.annotations} == {"note", "highlight", "link"}
    assert {item.target for item in ledger.annotations if item.kind == "link"} == {
        "https://example.invalid/inert",
        "#pdf-page-2",
    }
    note = next(item for item in ledger.annotations if item.kind == "note")
    assert note.text == "Own note" and note.extra["info"]["title"] == "Fixture author"
    assert next(item for item in ledger.annotations if item.kind == "highlight").extra["vertices"]
    assert {item.kind for item in ledger.forms} == {"text", "choice", "checkbox"}
    text = next(item for item in ledger.forms if item.kind == "text")
    assert text.value == "Value 0" and text.extra["field_name"] == "own-text"
    assert text.action["script"] == "throw new Error('fixture action must remain inert');"
    assert next(item for item in ledger.forms if item.kind == "choice").choices == ("Red", "Blue")
    assert ledger.extra["pdf_outline"][0][:3] == [1, "Own chapter", 2]
    assert model.resources[ledger.extra["pdf_source_resource_id"]].data == source.read_bytes()
    assert any(item.state.value == "opaque" and item.issue.reason == "unsupported-annotation" for item in ledger.preservation)
    with fitz.open(source) as pdf:
        for item in ledger.preservation:
            if item.issue.code == "pdf.vector-graphics-state":
                resource = model.resources[item.issue.measurement["source_resource_id"]]
                assert item.provenance == resource.provenance
                assert resource.properties["graphics_state_unsupported"] is True
                assert item.issue.location == f"resources[{resource.id!r}]"
            else:
                assert int(item.provenance.object_id.removeprefix("xref-")) < pdf.xref_length()
    restored = document_from_json(document_to_json(model))
    assert get_integration(restored) == ledger
    transport = tmp_path / "transport.json"
    transport.write_text(document_to_json(restored), encoding="utf-8")
    assert read_document(transport).issues == result.issues
    output = tmp_path / "layout.pdf"
    report = write_document(restored, output)
    assert report.success and not report.lossless
    assert {issue.feature for issue in report.issues} >= {"pdf.link-action", "pdf.form-type", "pdf.outline", "pdf.annotation"}
    with fitz.open(output) as pdf:
        page = pdf[0]
        assert [(w.field_name, w.field_value, w.script) for w in page.widgets()] == [
            ('own-text', 'Value 0', "throw new Error('fixture action must remain inert');")
        ]
        assert {a.type[1] for a in page.annots()} == {'Text', 'Highlight'}
        assert pdf[0].rotation == rotation
        assert pdf[0].rect.width == (400 if rotation else 300)
    assert source.read_bytes() == original


def test_pdf_catalog_structure_and_layers_are_opaque_without_reading_order_claim(tmp_path):
    source = tmp_path / "catalog.pdf"
    with fitz.open() as pdf:
        page = pdf.new_page()
        page.insert_text((20, 30), "Own catalog fixture")
        root = pdf.get_new_xref()
        pdf.update_object(root, "<< /Type /StructTreeRoot /K [] >>")
        pdf.xref_set_key(pdf.pdf_catalog(), "StructTreeRoot", f"{root} 0 R")
        pdf.add_ocg("Own layer")
        pdf.xref_set_key(pdf.pdf_catalog(), "OpenAction", "<< /S /JavaScript /JS (fixture inert) >>")
        pdf.save(source)
    result = read_document(source)
    ledger = get_integration(result.document)
    assert {item.issue.reason for item in ledger.preservation} >= {
        "unsupported-StructTreeRoot",
        "unsupported-OCProperties",
        "unsupported-OpenAction",
    }
    assert all(item.state.value == "opaque" for item in ledger.preservation)
    assert all(not page.reading_order for page in ledger.pages)
    assert result.document.resources[ledger.extra["pdf_source_resource_id"]].data == source.read_bytes()


def test_unsupported_signature_and_profile_limits_do_not_fake_semantics(tmp_path, monkeypatch):
    from opendoc_model import DocumentModel

    from opendoc_formats.readers import pdf_interactive

    source = tmp_path / "signature.pdf"
    with fitz.open() as pdf:
        page = pdf.new_page()
        widget = fitz.Widget()
        widget.field_type, widget.field_name = fitz.PDF_WIDGET_TYPE_SIGNATURE, "own-unsigned-signature"
        widget.rect = fitz.Rect(20, 30, 120, 50)
        page.add_widget(widget)
        pdf.save(source)
    result = read_document(source)
    ledger = get_integration(result.document)
    assert not ledger.forms
    assert any(item.state.value == "opaque" and item.issue.reason == "unsupported-form" for item in ledger.preservation)
    monkeypatch.setattr(pdf_interactive, "MAX_SOURCE_BYTES", 1)
    with pytest.raises(ValueError, match="snapshot limit"):
        pdf_interactive.attach_pdf_interactions(DocumentModel(), source)
    monkeypatch.setattr(pdf_interactive, "MAX_SOURCE_BYTES", 10 * 1024 * 1024)
    monkeypatch.setattr(pdf_interactive, "MAX_OBJECTS", 0)
    with pytest.raises(ValueError, match="objects exceed"):
        pdf_interactive.attach_pdf_interactions(DocumentModel(), source)
