"""Verify the pinned Model wheel through its public API in an isolated environment."""

import argparse
import hashlib
import json
import runpy
from copy import deepcopy
from importlib.metadata import distributions, version
from pathlib import Path
from zipfile import ZipFile

import opendoc_model as od


def boundary_checks():
    def reject(fn, obj, kind=ValueError):
        before = deepcopy(obj)
        try:
            fn()
        except kind as e:
            assert before == obj
            return str(e)
        raise AssertionError("accepted")

    edge = 2**53
    img = od.Image("x")
    s = od.Section()
    for delta in (1, 2):
        r = od.ImageSourceRect(0, edge, 1, edge + delta)
        state = od.PageSettingsState(
            height=od.PageSettingValue("source", od.Length(edge + delta)),
            margin_top=od.PageSettingValue("source", od.Length(edge)),
            margin_bottom=od.PageSettingValue("source", od.Length(0)),
        )
        for fn, obj in [(lambda: od.set_page_settings_state(s, state), s), (lambda: od.set_image_source_rect(img, r), img)]:
            if delta == 1:
                reject(fn, obj)
            else:
                fn()
    assert od.get_image_source_rect(img) == r and od.get_page_settings_state(s) == state
    reject(lambda: od.PageSettingsState.from_dict({}, limits=od.DocumentLimits(max_nodes=1)), s, od.ArtifactLimitError)
    reject(
        lambda: od.ImageSourceRect.from_dict(dict(left=0, top=0, right=1, bottom=1), limits=od.DocumentLimits(max_nodes=5)),
        img,
        od.ArtifactLimitError,
    )

    def fixture(n):
        return runpy.run_path(str(Path(__file__).with_name(n + "_consumer.py")))["fixture"]()

    doc = fixture("block_group")
    bad = od.BlockGroup([od.BlockGroup([od.Paragraph()], list_owner=od.BlockGroupListOwner("dangling"))])
    reject(lambda: od.insert_node(doc, od.resolve_anchor(doc, "quote"), "children", 0, bad), doc)
    reject(lambda: od.replace_node(doc, od.resolve_anchor(doc, "compound"), bad), doc)
    doc = fixture("outline_label")
    for key in ("base_style_id", "numbering_source_style_id"):
        for val in (False, [], {}, ""):
            tree = od.get_outline(doc)
            tree.entries[0].label.content[0].style.properties[key] = val
            assert key in reject(lambda: od.remap_outline(tree, style_ids={"label-style": "new"}), tree)
            assert key in reject(lambda: od.set_outline(doc, tree), doc)
    entry = doc.metadata[od.INTEGRATION_PROPERTY]["data"][od.OUTLINE_PROPERTY]["entries"][0]
    entry["label"]["content"] = [{"text": "x"} for i in range(30)]
    assert len(od.get_outline(doc).entries[0].label.content) == 30
    reject(lambda: od.get_outline(doc, limits=od.DocumentLimits(max_nodes=300)), doc, od.ArtifactLimitError)
    page = od.get_integration(fixture("background_gradient")).pages[0]
    for k in ("extra", "id", "width", "height", "reading_order"):
        test = deepcopy(page)
        test.extra[k] = {"x": [1]}
        for val in (None, od.get_page_background(page)):
            reject(lambda: od.with_page_background(test, val), test)
    return [
        "vertical 2**53 +1 rejects, +2 survives for page margins and source rectangle",
        "sparse page and rectangle decode limits",
        "nested insert/replace rollback",
        "8 invalid style references rejected in set and remap; 30 sparse runs limited",
        "5 extra collisions x replace/remove",
    ]


def ownership_checks():
    class D(dict):
        def __deepcopy__(self, memo):
            return self

    class L(list):
        def __deepcopy__(self, memo):
            raise AssertionError

    def rejects(fn, kind=ValueError):
        try:
            fn()
        except kind:
            return
        raise AssertionError("not rejected")

    shared = D(items=L([1]))
    run = od.TextRun("check")
    par = od.Paragraph([run])
    pic = od.Image("img")
    tab = od.Table()
    group = od.BlockGroup([tab, par, pic])
    sec = od.Section([group])
    od.set_line_spacing(par, od.LineSpacing("exact", 12))
    od.set_line_spacing(run.style, od.LineSpacing("relative", 1.25))
    od.set_font_reference(run.style, od.FontReference("font"))
    od.set_tab_stops(par, od.TabStops(inherit=False))
    od.set_table_indent(tab, od.TableIndent(-8))
    od.set_section_background(sec, od.BackgroundPaint("none"))
    od.set_page_settings_state(sec, od.PageSettingsState())
    od.set_image_source_rect(pic, od.ImageSourceRect(0, -1, 1, 1))
    od.set_anchor(group, od.Anchor("anchor"))
    doc = od.DocumentModel(
        [sec],
        resources={
            "img": od.Resource("img", od.ResourceKind.RASTER_IMAGE, "image/png", b"img"),
            "font": od.Resource("font", od.ResourceKind.FONT, "font/ttf", b"font"),
        },
    )
    keys = {k for obj in [par, tab, run.style, pic, sec, group] for k in obj.properties}
    assert len(keys) == 8
    codes = {}
    for k in sorted(keys):
        wrong = od.DocumentModel(metadata={k: {"format": k, "version": 1, "data": {}}})
        for mode in ("preserve", "error"):
            issue = od.check_extensions(wrong, [], unknown=mode)
            assert not issue.success and issue.issues and issue.issues[0].code != "extension.unknown", (k, mode, issue.issues)
            codes[k] = issue.issues[0].code
    for i in range(3):
        assert not od.check_extensions(doc, []).issues
        if i < 2:
            restored = od.document_from_json(od.document_to_json(doc))
            assert restored == doc
            doc = restored
    doc.metadata.update(a=shared, b=shared)
    encoded = od.document_to_dict(doc)
    encoded["document"]["metadata"]["a"]["items"].append(2)
    assert encoded["document"]["metadata"]["b"] == shared == {"items": [1]}
    encoded["document"]["metadata"].update(a=shared, b=shared)
    dec = od.document_from_dict(encoded)
    dec.metadata["a"]["items"].append(3)
    assert dec.metadata["b"] == shared == {"items": [1]}
    key = "org.example.independent"
    bag = {key: D(format=key, version=1, data=shared, extra=shared)}

    def change(ctx):
        ctx.data["items"].append(7)
        return ctx.data

    schema = od.ExtensionSchema(key, frozenset({1}), lambda ctx: (change(ctx), [])[1])
    assert od.check_extensions(od.DocumentModel(metadata=bag), [schema]).success
    assert shared == {"items": [1]}
    migration = od.ExtensionMigration(key, 1, 2, change)
    rejects(lambda: od.migrate_extension(bag, key, 2, [migration], schema=schema))
    assert bag[key]["version"] == 1 and shared == {"items": [1]}
    value = od.migrate_extension(bag, key, 2, [migration], schema=od.ExtensionSchema(key, frozenset({2})))
    value.data["items"].append(8)
    assert bag[key]["data"]["items"] == [1, 7] and bag[key]["extra"] == shared == {"items": [1]}
    raw = D(od.integration_to_dict(od.IntegrationModel()), future=shared)
    owner = od.DocumentModel(metadata={od.INTEGRATION_PROPERTY: raw})
    bad = od.IntegrationModel(pages=(od.DocumentPage("p", -1, 50),))
    rejects(lambda: od.set_integration(owner, bad))
    assert owner.metadata[od.INTEGRATION_PROPERTY] is raw and od.get_integration(owner) == od.IntegrationModel()
    for node, setter, cls in [
        (od.Paragraph(), od.set_anchor, od.Anchor),
        (od.TextRun("x"), od.set_internal_link, od.InternalLink),
        (od.TextRun("y"), od.set_footnote_reference, od.FootnoteReference),
        (od.Paragraph(), od.set_list_item, od.ListItem),
    ]:
        setter(node, cls("a"))
        (k,) = node.properties
        node.properties[k] = D(node.properties[k], future=shared)
        setter(node, cls("b"))
        node.properties[k]["future"]["items"].append(8)
        assert shared == {"items": [1]}
    page = od.DocumentPage("p", 100, 200, extra=D(future=shared))
    od.with_page_geometry(page, None).extra["future"]["items"].append(0)
    rejects(lambda: od.with_page_geometry(page, None, limits=od.DocumentLimits(max_bytes=1)), od.ArtifactLimitError)
    rejects(lambda: od.with_page_geometry(od.DocumentPage("p", 100, 200, extra={"width": 0}), None))
    od.WidthMeasure("absolute", 12, "pt", extra=D(future=shared)).to_dict()["future"]["items"].append(1)
    assert shared == {"items": [1]}
    return dict(
        strict=sorted(keys),
        wrong_carriers=codes,
        json_cycles=2,
        passed=[
            "repeated dict/list subclasses",
            "migration rollback",
            "integration rollback",
            "reference edits",
            "width and geometry limits",
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert version("opendoc-model") == "0.1.2"
    assert hashlib.sha256(args.wheel.read_bytes()).hexdigest() == args.sha256
    assert sorted(item.metadata["Name"] for item in distributions()) == ["opendoc-model"]
    installed = Path(od.__file__).parent.parent
    assert "site-packages" in installed.parts
    files = {}
    with ZipFile(args.wheel) as archive:
        for name in archive.namelist():
            if name.startswith("opendoc_model/") and (name.endswith(".py") or name.endswith("/py.typed")):
                digest = hashlib.sha256(archive.read(name)).hexdigest()
                assert hashlib.sha256((installed / name).read_bytes()).hexdigest() == digest
                files[name] = digest
    public = (
        "ImageSourceRect",
        "get_image_source_rect",
        "set_image_source_rect",
        "PageSettingsState",
        "get_page_settings_state",
        "set_page_settings_state",
        "BlockGroup",
        "OutlineLabel",
        "BackgroundPaint",
        "GradientPaint",
    )
    assert all(hasattr(od, name) and name in od.__all__ for name in public)
    checks = {}
    for filename, function in (
        ("page_model_consumer.py", "api_checks"),
        ("block_group_consumer.py", "checks"),
        ("outline_label_consumer.py", "checks"),
        ("background_gradient_consumer.py", "checks"),
    ):
        namespace = runpy.run_path(str(Path(__file__).with_name(filename)), run_name="formats_model_consumer")
        checks[filename] = namespace[function]()
    image = od.Image("own", box=od.Box(0, 0, 10, 10))
    document = od.DocumentModel(
        sections=[od.Section(blocks=[od.Paragraph([image])])],
        resources={
            "own": od.Resource(
                "own", od.ResourceKind.VECTOR_IMAGE, "image/svg+xml", data=b'<svg xmlns="http://www.w3.org/2000/svg"/>'
            )
        },
    )
    rectangle = od.ImageSourceRect(-0.25, 0.1, 1.5, 0.9, extra={"own": [1, 2]})
    od.set_image_source_rect(image, rectangle)
    for _ in range(2):
        document = od.document_from_json(od.document_to_json(document))
        image = document.sections[0].blocks[0].content[0]
        assert od.get_image_source_rect(image) == rectangle and image.crop is None
        assert image.box == od.Box(0, 0, 10, 10)
    checks["image_source_rect"] = "signed/outside coordinates and extra survive two JSON cycles without changing Box/crop"
    checks["boundary_checks"] = boundary_checks()
    checks["ownership_checks"] = ownership_checks()
    args.output.write_text(
        json.dumps(
            {
                "sdk_version": version("opendoc-model"),
                "wheel_sha256": args.sha256,
                "source_files": files,
                "checks": checks,
                "scope": "Public Model API and transport only; native format projection remains subject to its own gates.",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print("Pinned Model public API, source integrity, JSON, quotas and atomic refusals passed")


if __name__ == "__main__":
    main()
