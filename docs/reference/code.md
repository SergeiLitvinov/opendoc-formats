# Навигатор по коду

Создан автоматически из AST. Ссылки тестов показывают связь, а не покрытие.

## src/opendoc_formats/__init__.py

Document format readers and writers built on the OpenDoc model.


Импорты: `api`, `docx_profile`, `export`, `importlib.metadata`, `native.ooxml_metadata`, `native.pdf_metadata`, `pptx_profile`, `support.mapping_composition`, `support.object_mapping`, `support.pdf_mapping_history`, `text_profile`

## src/opendoc_formats/anatomy.py

Read-only inventories: ZIP/XML, PDF, CFBF, Ole10Native envelopes, PNG chunks and sfnt programs.

- `AnatomyLimits` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L33)
- `XmlNodeInfo` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L52)
- `BinaryItem` — [строка 63](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L63)
- `OpcRelationship` — [строка 75](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L75)
- `OpcFinding` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L85)
- `OpcAudit` — [строка 92](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L92)
- `to_dict(self) -> dict[str, Any]` — [строка 100](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L100)
- `EpubManifestReference` — [строка 112](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L112)
- `EpubAudit` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L124)
- `to_dict(self) -> dict[str, Any]` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L127)
- `BinarySnapshot` — [строка 136](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L136)
- `to_dict(self) -> dict[str, Any]` — [строка 145](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L145)
- `compare_snapshots(before: BinarySnapshot, after: BinarySnapshot) -> dict[str, Any]` — [строка 164](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L164)
- `inspect_binary(source: Source, *, container: str | None=None, limits: AnatomyLimits=AnatomyLimits(), parse_xml: bool=True, capture: bool=False, sfnt_checksums: bool=False, sfnt_structure: bool=False, pdf_source: bool=False, pdf_decode_xrefs: bool=False, pdf_object_streams: bool=False, pdf_resolve_xrefs: bool=False, pdf_linearized_base: bool=False, pdf_diagnose_updates: bool=False, pdf_transitive_refs: bool=False, sfnt_face_index: int | None=None, cancelled: Callable[[], bool] | None=None) -> BinarySnapshot` — [строка 451](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy.py#L451)

Импорты: `__future__`, `collections.abc`, `copy`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.native.cfbf`, `opendoc_formats.native.common`, `opendoc_formats.native.epub`, `opendoc_formats.native.ole_native`, `opendoc_formats.native.opc`, `opendoc_formats.native.opc_audit`, `opendoc_formats.native.pdf_revisions`, `opendoc_formats.native.png`, `opendoc_formats.native.sfnt`, `opendoc_formats.pdf`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `typing`, `xml.parsers`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_cfbf_colors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_colors.py#L1), [test_cfbf_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_fields.py#L1), [test_cfbf_header_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_header_fields.py#L1), [test_cfbf_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_names.py#L1), [test_cfbf_windows.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_windows.py#L1), [test_pdf_ascii.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_ascii.py#L1), [test_pdf_compressed_parameters.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_compressed_parameters.py#L1), [test_pdf_current_extends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_extends.py#L1), [test_pdf_current_object_links.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_object_links.py#L1), [test_pdf_current_parameters.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_parameters.py#L1), [test_pdf_extends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_extends.py#L1), [test_pdf_filter_pipeline.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_filter_pipeline.py#L1), [test_pdf_hint_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hint_resources.py#L1), [test_pdf_hybrid_linearized.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hybrid_linearized.py#L1), [test_pdf_inherited_xref_length.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_inherited_xref_length.py#L1), [test_pdf_linear_hints.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_linear_hints.py#L1), [test_pdf_lzw.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_lzw.py#L1), [test_pdf_member_references.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_member_references.py#L1), [test_pdf_object_links.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_object_links.py#L1), [test_pdf_object_reuse.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_object_reuse.py#L1), [test_pdf_object_streams.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_object_streams.py#L1), [test_pdf_predictors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_predictors.py#L1), [test_pdf_primary_xref_length.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_primary_xref_length.py#L1), [test_pdf_reference_graph.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_reference_graph.py#L1), [test_pdf_revision_views.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revision_views.py#L1), [test_pdf_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revisions.py#L1), [test_pdf_runlength.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_runlength.py#L1), [test_pdf_source_integers.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_source_integers.py#L1), [test_pdf_stream_search.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_stream_search.py#L1), [test_pdf_tiff_predictor.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_tiff_predictor.py#L1), [test_pdf_xref_roles.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_roles.py#L1), [test_pdf_xref_state.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_state.py#L1), [test_pdf_xref_streams.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_streams.py#L1), [test_pdf_xref_work_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_work_budget.py#L1), [test_epub_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_package.py#L1), [test_pptx_source_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_source_package.py#L1), [test_pdf_probe.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_pdf_probe.py#L1), [test_anatomy.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy.py#L1), [test_anatomy_cfbf.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_cfbf.py#L1), [test_anatomy_content_types.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_content_types.py#L1), [test_anatomy_epub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_epub.py#L1), [test_anatomy_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_font_collection.py#L1), [test_anatomy_ole_native.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_ole_native.py#L1), [test_anatomy_opc.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_opc.py#L1), [test_anatomy_png.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_png.py#L1), [test_anatomy_png_metadata.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_png_metadata.py#L1), [test_anatomy_sfnt.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_sfnt.py#L1), [test_anatomy_tree.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_tree.py#L1), [test_sfnt_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_structure.py#L1), [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1)

## src/opendoc_formats/anatomy_tree.py

Bounded physical ZIP/CFBF/Ole10Native nesting and PNG leaves; no object activation.

- `ContainerOccurrence` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy_tree.py#L18)
- `ContainerTree` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy_tree.py#L26)
- `to_dict(self) -> dict[str, Any]` — [строка 31](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy_tree.py#L31)
- `inspect_container_tree(source: Source, *, limits: AnatomyLimits=AnatomyLimits(), max_depth: int=8, max_containers: int=128, capture: bool=False, cancelled: Callable[[], bool] | None=None) -> ContainerTree` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy_tree.py#L50)
- `compare_container_trees(before: ContainerTree, after: ContainerTree) -> dict[str, Any]` — [строка 125](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/anatomy_tree.py#L125)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.cfbf`, `opendoc_formats.native.common`, `opendoc_formats.native.png`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_anatomy_ole_native.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_ole_native.py#L1), [test_anatomy_png.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_png.py#L1), [test_anatomy_tree.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_tree.py#L1)

## src/opendoc_formats/api.py

Format reader registry using the OpenDoc model and validation contract.

- `ImportOptions` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L19)
- `ImportResult` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L55)
- `success(self) -> bool` — [строка 62](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L62)
- `assessment_complete(self) -> bool` — [строка 66](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L66)
- `lossless(self) -> bool` — [строка 77](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L77)
- `AdapterSpec` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L94)
- `AdapterRegistry` — [строка 114](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L114)
- `__init__(self) -> None` — [строка 115](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L115)
- `register(self, adapter: AdapterSpec) -> None` — [строка 119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L119)
- `adapters(self) -> tuple[AdapterSpec, ...]` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L127)
- `read(self, path: str | Path, *, format_id: str | None=None, options: ImportOptions | None=None) -> ImportResult` — [строка 130](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L130)
- `default_registry() -> AdapterRegistry` — [строка 243](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L243)
- `read_document(path: str | Path, *, format_id: str | None=None, options: ImportOptions | None=None) -> ImportResult` — [строка 257](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/api.py#L257)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `importlib`, `opendoc_formats.errors`, `opendoc_formats.html_tables`, `opendoc_formats.ooxml.widths`, `opendoc_formats.pdf_outline`, `opendoc_formats.readers.tex_model`, `opendoc_formats.support.backends`, `opendoc_formats.support.document_limits`, `opendoc_formats.text_profile`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_djvu_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_djvu_text.py#L1), [test_docx_layout_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_layout_roundtrip.py#L1), [test_docx_typed_widths.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_typed_widths.py#L1)

## src/opendoc_formats/docx.py

Public immutable DOCX snapshots and transactional native text editing.

- `DocxLimits` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L19)
- `RunStyle` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L37)
- `RunSnapshot` — [строка 47](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L47)
- `ParagraphSnapshot` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L55)
- `in_table(self) -> bool` — [строка 74](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L74)
- `BodyItem` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L79)
- `CellSnapshot` — [строка 88](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L88)
- `RowSnapshot` — [строка 100](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L100)
- `TableSnapshot` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L113)
- `PackagePartInfo` — [строка 125](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L125)
- `DocxPackageInfo` — [строка 133](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L133)
- `RelationshipSnapshot` — [строка 143](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L143)
- `ReplaceTextSpan` — [строка 160](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L160)
- `SetParagraphText` — [строка 168](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L168)
- `InsertParagraph` — [строка 175](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L175)
- `InsertTableRow` — [строка 182](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L182)
- `SetTableRowText` — [строка 189](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L189)
- `DocxEditResult` — [строка 198](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L198)
- `DocxPackage` — [строка 205](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L205)
- `__init__(self, source: Source, *, limits: DocxLimits=DocxLimits(), allow_macros: bool=False, inspection_only: bool=False, cancelled: Cancellation | None=None) -> None` — [строка 208](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L208)
- `close(self) -> None` — [строка 236](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L236)
- `closed(self) -> bool` — [строка 240](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L240)
- `paragraphs(self) -> tuple[ParagraphSnapshot, ...]` — [строка 244](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L244)
- `body(self) -> tuple[BodyItem, ...]` — [строка 249](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L249)
- `tables(self) -> tuple[TableSnapshot, ...]` — [строка 254](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L254)
- `info(self) -> DocxPackageInfo` — [строка 259](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L259)
- `relationships(self) -> tuple[RelationshipSnapshot, ...]` — [строка 264](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L264)
- `to_bytes(self, patches: Sequence[DocxPatch]=()) -> bytes` — [строка 268](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L268)
- `write(self, output: str | Path, patches: Sequence[DocxPatch]=()) -> DocxEditResult` — [строка 272](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx.py#L272)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `hashlib`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.docx_package`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_docx_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_access.py#L1), [test_docx_consumer_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_consumer_contract.py#L1), [test_docx_inspection_only.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_inspection_only.py#L1), [test_docx_relationship_snapshots.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_relationship_snapshots.py#L1), [test_docx_target_encoding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_target_encoding.py#L1), [test_docx_uri_aliases.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_uri_aliases.py#L1), [test_docx_whitespace.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_whitespace.py#L1)

## src/opendoc_formats/docx_profile.py

Explicit Word layout policy; preservation remains the default.

- `DocxProfile` — [строка 7](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/docx_profile.py#L7)

Импорты: `dataclasses`

## src/opendoc_formats/epub_metadata.py

Finite Dublin Core text metadata profile shared by EPUB readers and writers.

- `read_dc_values(package: ET.Element) -> dict[str, tuple[str, ...]]` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/epub_metadata.py#L19)
- `export_dc_values(metadata: Mapping[str, Any], defaults: Mapping[str, str], report: ConversionReport) -> dict[str, tuple[str, ...]]` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/epub_metadata.py#L29)

Импорты: `__future__`, `collections.abc`, `opendoc_model`, `typing`

## src/opendoc_formats/errors.py

Format-specific errors, independent of consumers.

- `FormatError` — [строка 4](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L4)
- `ExtractError` — [строка 8](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L8)
- `ConvertError` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L12)
- `NativeAccessError` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L16)
- `BackendUnavailableError` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L22)
- `InvalidDocumentError` — [строка 28](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L28)
- `EncryptedDocumentError` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L34)
- `UnsupportedDocumentError` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L40)
- `ResourceLimitError` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L46)
- `OperationCancelledError` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L52)
- `DocumentClosedError` — [строка 58](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L58)
- `PageIndexError` — [строка 64](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L64)
- `PatchConflictError` — [строка 70](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L70)
- `OfficeTimeoutError` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/errors.py#L76)

Импорты: отсутствуют

Тесты: [test_cfbf_colors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_colors.py#L1), [test_cfbf_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_fields.py#L1), [test_cfbf_header_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_header_fields.py#L1), [test_cfbf_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_names.py#L1), [test_docx_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_access.py#L1), [test_docx_consumer_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_consumer_contract.py#L1), [test_docx_inspection_only.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_inspection_only.py#L1), [test_docx_relationship_snapshots.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_relationship_snapshots.py#L1), [test_docx_target_encoding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_target_encoding.py#L1), [test_docx_uri_aliases.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_docx_uri_aliases.py#L1), [test_office_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_office_access.py#L1), [test_ooxml_metadata.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_ooxml_metadata.py#L1), [test_package_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_package_resources.py#L1), [test_pdf_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_access.py#L1), [test_pdf_ascii.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_ascii.py#L1), [test_pdf_compressed_parameters.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_compressed_parameters.py#L1), [test_pdf_current_extends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_extends.py#L1), [test_pdf_current_object_links.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_object_links.py#L1), [test_pdf_current_parameters.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_parameters.py#L1), [test_pdf_extends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_extends.py#L1), [test_pdf_extends_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_extends_revisions.py#L1), [test_pdf_filter_pipeline.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_filter_pipeline.py#L1), [test_pdf_hint_optional.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hint_optional.py#L1), [test_pdf_hint_records.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hint_records.py#L1), [test_pdf_hint_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hint_resources.py#L1), [test_pdf_hybrid_linearized.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hybrid_linearized.py#L1), [test_pdf_inherited_xref_length.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_inherited_xref_length.py#L1), [test_pdf_linear_hints.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_linear_hints.py#L1), [test_pdf_lzw.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_lzw.py#L1), [test_pdf_member_references.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_member_references.py#L1), [test_pdf_object_links.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_object_links.py#L1), [test_pdf_object_reuse.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_object_reuse.py#L1), [test_pdf_object_streams.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_object_streams.py#L1), [test_pdf_paired_base.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_paired_base.py#L1), [test_pdf_placements.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_placements.py#L1), [test_pdf_predictors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_predictors.py#L1), [test_pdf_primary_xref_length.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_primary_xref_length.py#L1), [test_pdf_reference_graph.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_reference_graph.py#L1), [test_pdf_revision_ownership.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revision_ownership.py#L1), [test_pdf_revision_views.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revision_views.py#L1), [test_pdf_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revisions.py#L1), [test_pdf_runlength.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_runlength.py#L1), [test_pdf_source_integers.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_source_integers.py#L1), [test_pdf_stream_ownership.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_stream_ownership.py#L1), [test_pdf_stream_search.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_stream_search.py#L1), [test_pdf_text_spans.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_text_spans.py#L1), [test_pdf_tiff_predictor.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_tiff_predictor.py#L1), [test_pdf_xmp.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xmp.py#L1), [test_pdf_xref_discrepancies.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_discrepancies.py#L1), [test_pdf_xref_roles.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_roles.py#L1), [test_pdf_xref_state.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_state.py#L1), [test_pdf_xref_streams.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_streams.py#L1), [test_pdf_xref_work_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_xref_work_budget.py#L1), [test_djvu_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_djvu_text.py#L1), [test_docx_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_diagnostics.py#L1), [test_docx_heading_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_heading_cancellation.py#L1), [test_docx_layout_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_layout_roundtrip.py#L1), [test_docx_page_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_page_geometry.py#L1), [test_docx_whitespace.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_whitespace.py#L1), [test_epub_anchor_identity.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_anchor_identity.py#L1), [test_epub_diagnostic_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_diagnostic_limits.py#L1), [test_epub_interactive_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_interactive_diagnostics.py#L1), [test_epub_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_package.py#L1), [test_epub_parser_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_parser_limits.py#L1), [test_epub_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_text.py#L1), [test_epub_uri_binding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_uri_binding.py#L1), [test_fix_encoding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_fix_encoding.py#L1), [test_html_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_fonts.py#L1), [test_office_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_office_import_cancellation.py#L1), [test_pdf_font_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_font_bindings.py#L1), [test_pdf_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_import_cancellation.py#L1), [test_pdf_layout_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_bindings.py#L1), [test_pdf_layout_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_budget.py#L1), [test_pdf_model_ocr_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_model_ocr_diagnostics.py#L1), [test_pdf_paint_matching.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_paint_matching.py#L1), [test_pdf_resource_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_resource_diagnostics.py#L1), [test_pdf_table_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_table_diagnostics.py#L1), [test_pdf_text_fallback.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_fallback.py#L1), [test_pdf_text_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_layout.py#L1), [test_pptx_background_styles.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_background_styles.py#L1), [test_pptx_chart_themes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_chart_themes.py#L1), [test_pptx_inheritance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_inheritance.py#L1), [test_pptx_source_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_source_package.py#L1), [test_tex_clines.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_clines.py#L1), [test_tex_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_model.py#L1), [test_tex_optional_arguments.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_optional_arguments.py#L1), [test_tex_tables.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_tables.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1), [test_ooxml_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_ooxml_package.py#L1), [test_pdf_probe.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_pdf_probe.py#L1), [test_anatomy.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy.py#L1), [test_anatomy_cfbf.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_cfbf.py#L1), [test_anatomy_content_types.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_content_types.py#L1), [test_anatomy_epub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_epub.py#L1), [test_anatomy_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_font_collection.py#L1), [test_anatomy_ole_native.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_ole_native.py#L1), [test_anatomy_opc.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_opc.py#L1), [test_anatomy_png.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_png.py#L1), [test_anatomy_png_metadata.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_png_metadata.py#L1), [test_anatomy_sfnt.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_sfnt.py#L1), [test_anatomy_tree.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_tree.py#L1), [test_font_subset_cache.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cache.py#L1), [test_font_subset_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cancellation.py#L1), [test_native_font_cmap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_cmap.py#L1), [test_native_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_collection.py#L1), [test_native_font_context_classes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_classes.py#L1), [test_native_font_context_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_gsub.py#L1), [test_native_font_context_rules.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_rules.py#L1), [test_native_font_face.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_face.py#L1), [test_native_font_ligatures.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_ligatures.py#L1), [test_native_font_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_names.py#L1), [test_native_font_reverse_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_reverse_gsub.py#L1), [test_native_fvar.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_fvar.py#L1), [test_opc_orphans.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_opc_orphans.py#L1), [test_opc_reference_paths.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_opc_reference_paths.py#L1), [test_sfnt_checksums.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_checksums.py#L1), [test_sfnt_inspection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_inspection.py#L1), [test_sfnt_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_structure.py#L1), [test_text_projection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_projection.py#L1), [test_txt_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_txt_cancellation.py#L1), [test_word_font_metrics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_word_font_metrics.py#L1), [test_docx_flow.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_flow.py#L1), [test_html_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_resource_fonts.py#L1), [test_latex_lists.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_lists.py#L1), [test_latex_math.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_math.py#L1), [test_office_export_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_office_export_cancellation.py#L1), [test_office_nested_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_office_nested_cancellation.py#L1), [test_pdf_docx_preparation_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_preparation_cancellation.py#L1), [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1), [test_pdf_gid_map.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_gid_map.py#L1), [test_pdf_neutral_cff.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral_cff.py#L1), [test_pdf_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resource_fonts.py#L1), [test_web_tex_export_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_web_tex_export_cancellation.py#L1)

## src/opendoc_formats/export.py

Extensible model export with validation and atomic publication.

- `ExportOptions` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L25)
- `ExporterSpec` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L79)
- `ExporterRegistry` — [строка 108](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L108)
- `__init__(self) -> None` — [строка 109](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L109)
- `register(self, exporter: ExporterSpec) -> None` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L113)
- `exporters(self) -> tuple[ExporterSpec, ...]` — [строка 121](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L121)
- `write(self, document: DocumentModel, path: str | Path, *, format_id: str | None=None, options: ExportOptions | None=None) -> ConversionReport` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L124)
- `default_exporter_registry() -> ExporterRegistry` — [строка 409](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L409)
- `write_document(document: DocumentModel, path: str | Path, *, format_id: str | None=None, options: ExportOptions | None=None) -> ConversionReport` — [строка 434](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/export.py#L434)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `importlib`, `opendoc_formats.docx_profile`, `opendoc_formats.errors`, `opendoc_formats.ooxml.page_geometry`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.pptx_profile`, `opendoc_formats.support.backends`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.document_limits`, `opendoc_formats.support.object_mapping`, `opendoc_formats.support.output_validation`, `opendoc_formats.text_profile`, `opendoc_formats.writers.txt_writer`, `opendoc_model`, `pathlib`, `tempfile`, `typing`

Тесты: [test_docx_layout_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_layout_roundtrip.py#L1), [test_import_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_import_limits.py#L1), [test_text_layout_export.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_layout_export.py#L1)

## src/opendoc_formats/fonts/__init__.py

Детерминированное разрешение, подмена и аудит шрифтов.


Импорты: `opendoc_formats.fonts.cff2_instance`, `opendoc_formats.fonts.resolver`

## src/opendoc_formats/fonts/cff2_instance.py

Validate CFF2 variation metadata and prepare an explicit face before PDF layout.

- `check_avar(data: bytes, axes: int) -> None` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/cff2_instance.py#L19)
- `check_hvar(data: bytes, axes: int, glyphs: int) -> None` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/cff2_instance.py#L44)
- `check_vvar(data: bytes, axes: int, glyphs: int) -> None` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/cff2_instance.py#L52)
- `instantiate_cff2(data: bytes, coordinates: Mapping[str, float]) -> bytes` — [строка 206](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/cff2_instance.py#L206)

Импорты: `__future__`, `collections.abc`, `fontTools.misc.roundTools`, `fontTools.pens.boundsPen`, `fontTools.ttLib`, `fontTools.varLib.instancer`, `fontTools.varLib.models`, `fontTools.varLib.varStore`, `io`, `opendoc_formats.fonts.fixed_cff`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_neutral_cff.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral_cff.py#L1)

## src/opendoc_formats/fonts/docx_embedding.py

Embed deterministic obfuscated OpenType subsets into DOCX packages.

- `embed_docx_fonts(target: object, document: DocumentModel, report: ConversionReport) -> None` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/docx_embedding.py#L19)
- `verify_docx_font_embedding(output: str | Path, report: ConversionReport) -> None` — [строка 109](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/docx_embedding.py#L109)

Импорты: `__future__`, `docx.opc.constants`, `docx.opc.packuri`, `docx.opc.part`, `docx.oxml`, `docx.oxml.ns`, `lxml`, `opendoc_formats.fonts.embedding`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`, `uuid`

## src/opendoc_formats/fonts/embedding.py

Shared font usage collection and deterministic OpenType subsetting.

- `FontUsage` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/embedding.py#L32)
- `collect_font_usages(document: DocumentModel) -> list[FontUsage]` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/embedding.py#L42)
- `subset_font(usage: FontUsage) -> bytes` — [строка 93](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/embedding.py#L93)

Импорты: `__future__`, `dataclasses`, `fontTools`, `fontTools.ttLib`, `io`, `opendoc_formats.errors`, `opendoc_formats.fonts.subset_cache`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `pathlib`

Тесты: [test_font_subset_cache.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cache.py#L1), [test_font_subset_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cancellation.py#L1), [test_pdf_docx_complex.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_complex.py#L1)

## src/opendoc_formats/fonts/fixed_cff.py

Bounded CFF inventories for unchanged PDF programs, without interpreting charstrings.

- `glyph_count(data: bytes, *, two: bool=False, axes: int=0) -> int` — [строка 96](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/fixed_cff.py#L96)
- `check_opentype(data: bytes) -> None` — [строка 104](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/fixed_cff.py#L104)
- `charset(data: bytes, *, collection: list[tuple[str, int]] | None=None) -> tuple[dict[int, int], dict[int, str]]` — [строка 193](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/fixed_cff.py#L193)

Импорты: `__future__`, `opendoc_formats.fonts.cff2_instance`, `opendoc_formats.native.fvar`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`

Тесты: [test_pdf_neutral_cff.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral_cff.py#L1)

## src/opendoc_formats/fonts/html_embedding.py

Target-specific embedding of resolved fonts into self-contained HTML.

- `embedded_font_stylesheet(document: DocumentModel, report: ConversionReport, *, target: str='html', subset_fonts: bool=False) -> str` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/html_embedding.py#L18)
- `archived_font_stylesheet(document: DocumentModel, workspace: object, report: ConversionReport, *, full_program_paths: frozenset[str]=frozenset()) -> str` — [строка 81](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/html_embedding.py#L81)

Импорты: `__future__`, `opendoc_formats.fonts.embedding`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`

## src/opendoc_formats/fonts/resolver.py

Cross-platform font registry and metric-aware deterministic substitutions.

- `FontFace` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L26)
- `normalized_family(self) -> str` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L39)
- `FontResolution` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L44)
- `to_dict(self) -> dict[str, object]` — [строка 54](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L54)
- `FontResolutionReport` — [строка 68](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L68)
- `substitutions(self) -> list[FontResolution]` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L72)
- `missing_glyphs(self) -> dict[str, tuple[str, ...]]` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L76)
- `to_dict(self) -> dict[str, object]` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L79)
- `FontResolver` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L87)
- `__init__(self, faces: Iterable[FontFace]=()) -> None` — [строка 92](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L92)
- `system(cls, search_paths: Iterable[str | Path] | None=None) -> FontResolver` — [строка 96](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L96)
- `faces(self) -> tuple[FontFace, ...]` — [строка 103](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L103)
- `resolve_style(self, style: TextStyle, text: str='') -> FontResolution` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L106)
- `inherits_face(self, reference: od.FontReference, origin: TextStyle, effective: TextStyle) -> bool` — [строка 109](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L109)
- `resolve(self, family: str, text: str='', *, bold: bool=False, italic: bool=False) -> FontResolution` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L113)
- `prepare_document_fonts(document: DocumentModel, resolver: FontResolver | None=None, *, limits: od.DocumentLimits | None=None) -> tuple[DocumentModel, FontResolutionReport]` — [строка 162](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resolver.py#L162)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `fontTools.ttLib`, `functools`, `io`, `opendoc_formats.errors`, `opendoc_formats.fonts.sfnt_cmap`, `opendoc_formats.fonts.sfnt_names`, `opendoc_formats.native.common`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `pathlib`, `typing`

Тесты: [test_html_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_fonts.py#L1), [test_font_subset_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cancellation.py#L1), [test_native_font_cmap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_cmap.py#L1), [test_native_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_collection.py#L1), [test_native_font_face.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_face.py#L1), [test_native_font_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_names.py#L1), [test_native_fvar.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_fvar.py#L1), [test_docx_font_inheritance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_font_inheritance.py#L1), [test_html_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_resource_fonts.py#L1), [test_pdf_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resource_fonts.py#L1)

## src/opendoc_formats/fonts/resource_fonts.py

Use document-owned font programs during export without shared installs.

- `font_program_names(data: bytes) -> tuple[str, tuple[str, ...]]` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L35)
- `ResourceFontResolver` — [строка 65](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L65)
- `__init__(self, embedded: FontResolver, aliases: dict[str, str], system: FontResolver, native_names: dict[str, str], bindings: dict[tuple[str, bool, bool], FontFace], *, strict: bool, resource_faces: dict[str, FontFace] | None=None, ambiguous: set[str] | None=None, resource_names: dict[str, set[str]] | None=None, word_slots: set[Path] | None=None, report: Any=None, limits: DocumentLimits | None=None) -> None` — [строка 68](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L68)
- `inherits_face(self, reference: FontReference, origin: TextStyle, effective: TextStyle) -> bool` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L87)
- `resolve_style(self, style: TextStyle, text: str='') -> FontResolution` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L94)
- `resolve(self, family: str, text: str='', *, bold: bool=False, italic: bool=False) -> FontResolution` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L113)
- `document_font_resolver(document: DocumentModel, report: Any, *, limits: DocumentLimits | None=None, target: str='docx') -> Iterator[ResourceFontResolver]` — [строка 137](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L137)
- `check_resource_font_usages(document: DocumentModel, paths: frozenset[str], report: Any, *, target: str, limits: DocumentLimits | None) -> None` — [строка 219](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/resource_fonts.py#L219)

Импорты: `__future__`, `contextlib`, `dataclasses`, `fontTools.ttLib`, `io`, `opendoc_formats.errors`, `opendoc_formats.fonts.resolver`, `opendoc_formats.fonts.sfnt_names`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_native_font_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_names.py#L1), [test_docx_font_inheritance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_font_inheritance.py#L1)

## src/opendoc_formats/fonts/sfnt_cmap.py

Finite Unicode cmap declarations, without glyph-name decoding or shaping.

- `read_unicode_coverage(data: bytes, *, max_codepoints: int=131072, face_index: int | None=None) -> frozenset[int]` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/sfnt_cmap.py#L16)
- `read_unicode_mapping(data: bytes, *, max_codepoints: int=131072, face_index: int | None=None) -> dict[int, int]` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/sfnt_cmap.py#L21)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`

Тесты: [test_native_font_cmap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_cmap.py#L1), [test_native_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_collection.py#L1)

## src/opendoc_formats/fonts/sfnt_ligatures.py

Finite GSUB ligature evidence for generated ToUnicode maps; never a shaping engine.

- `read_ligature_mapping(data: bytes, *, fixed_cff: bool=False) -> dict[int, str]` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/sfnt_ligatures.py#L13)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.fonts.fixed_cff`, `opendoc_formats.fonts.sfnt_cmap`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`

Тесты: [test_native_font_context_classes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_classes.py#L1), [test_native_font_context_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_gsub.py#L1), [test_native_font_context_rules.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_rules.py#L1), [test_native_font_ligatures.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_ligatures.py#L1), [test_native_font_reverse_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_reverse_gsub.py#L1)

## src/opendoc_formats/fonts/sfnt_names.py

Native finite name-table reader; unfamiliar encodings require the established engine.

- `read_program_names(data: bytes, *, face_index: int | None=None) -> dict[int, str]` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/sfnt_names.py#L25)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`

Тесты: [test_native_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_collection.py#L1), [test_native_font_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_names.py#L1)

## src/opendoc_formats/fonts/subset_cache.py

Process-local LRU bounded by retained font/text payload and entry count.

- `SubsetCache` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/subset_cache.py#L13)
- `__init__(self, *, maximum_bytes: int=32 * 1024 * 1024, maximum_entries: int=32) -> None` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/subset_cache.py#L14)
- `get(self, key: SubsetKey, engine: tuple[object, ...]) -> bytes | None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/subset_cache.py#L34)
- `put(self, key: SubsetKey, engine: tuple[object, ...], result: bytes) -> bool` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/subset_cache.py#L42)
- `discard(self, key: SubsetKey, engine: tuple[object, ...]) -> None` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/subset_cache.py#L55)

Импорты: `__future__`, `collections`, `opendoc_formats.native.common`, `threading`

Тесты: [test_font_subset_cache.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cache.py#L1)

## src/opendoc_formats/fonts/word_metrics.py

OpenType baseline metrics used by the fixed-layout Word writer.

- `word_line_ascent(style: TextStyle) -> float | None` — [строка 84](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/word_metrics.py#L84)
- `word_line_descent(style: TextStyle) -> float | None` — [строка 92](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/fonts/word_metrics.py#L92)

Импорты: `__future__`, `fontTools.ttLib`, `functools`, `io`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`, `opendoc_model`

Тесты: [test_word_font_metrics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_word_font_metrics.py#L1)

## src/opendoc_formats/html_tables.py

Bridge explicit HTML table declarations to the common model contract.

- `import_table_semantics(table: Table, *, identifier: Callable[[], str], resources: dict, styles: dict, ambiguous_ids: frozenset[str]=frozenset()) -> str | None` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/html_tables.py#L29)
- `migrate_html_tables(document: DocumentModel, *, limits: DocumentLimits | None=None) -> None` — [строка 101](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/html_tables.py#L101)
- `import_caption_semantics(table: Table, captions: list, *, identifier: Callable[[], str], resources: dict, styles: dict, ambiguous_ids: frozenset[str]=frozenset()) -> str | None` — [строка 196](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/html_tables.py#L196)

Импорты: `__future__`, `collections`, `collections.abc`, `dataclasses`, `opendoc_model`, `typing`

## src/opendoc_formats/native/__init__.py

Internal primitives shared by backend-independent native document APIs.


Импорты: отсутствуют

## src/opendoc_formats/native/cfbf.py

Bounded physical CFBF observations, without OLE interpretation or execution.

- `inspect_cfbf(data: bytes, limits: AnatomyLimits, capture: bool) -> tuple[tuple[BinaryItem, ...], dict[str, Any]]` — [строка 366](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf.py#L366)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.cfbf_fields`, `opendoc_formats.native.cfbf_names`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_cfbf_colors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_colors.py#L1), [test_anatomy_cfbf.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_cfbf.py#L1)

## src/opendoc_formats/native/cfbf_fields.py

Finite MS-CFB directory-field audit; MUST, SHOULD and legacy compatibility stay distinct.

- `header_fields(raw: memoryview, version: int, sector_size: int) -> dict[str, Any]` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_fields.py#L12)
- `DirectoryFields` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_fields.py#L33)
- `__init__(self, version: int, maximum: int) -> None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_fields.py#L34)
- `finding(self, code: str, index: int, offset: int, field: str, relative: int, size: int, *, rule: str='must') -> None` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_fields.py#L40)
- `entry(self, index: int, offset: int, raw: memoryview, kind: int, name: str | None) -> None` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_fields.py#L53)
- `result(self) -> dict[str, Any]` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_fields.py#L94)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_cfbf_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_fields.py#L1)

## src/opendoc_formats/native/cfbf_names.py

CFBF sibling-name order: UTF-16 unit length, then simple uppercase unit values.

- `directory_name_order(entries: tuple[_Entry, ...], links_valid: bool) -> dict[str, Any]` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/cfbf_names.py#L34)

Импорты: `__future__`, `opendoc_formats.native.cfbf`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_cfbf_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_cfbf_names.py#L1)

## src/opendoc_formats/native/common.py

Bounded inputs, cooperative cancellation and atomic publication.

- `check_cancel(cancelled: Cancellation | None) -> None` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/common.py#L19)
- `positive_int(value: int, name: str, *, zero: bool=False) -> None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/common.py#L24)
- `positive_number(value: float, name: str) -> float` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/common.py#L29)
- `backend(module: str, extra: str) -> ModuleType` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/common.py#L35)
- `read_source(source: Source, maximum: int, cancelled: Cancellation | None) -> bytes` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/common.py#L42)
- `publish(data: bytes, output: str | Path, maximum: int, cancelled: Cancellation | None) -> Path` — [строка 60](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/common.py#L60)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `pathlib`, `types`, `uuid`

## src/opendoc_formats/native/docx_package.py

Private ZIP/XML implementation of immutable DOCX snapshots and patches.

- `parse_xml(data: bytes, engine: Any) -> Any` — [строка 69](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L69)
- `NativePackage` — [строка 218](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L218)
- `__init__(self, source: Source, limits: DocxLimits, allow_macros: bool, cancelled: Cancellation | None, *, inspection_only: bool=False, build_snapshot: bool=True) -> None` — [строка 219](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L219)
- `check_open(self) -> None` — [строка 237](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L237)
- `flat_text(self, *, include_tables: bool) -> tuple[list[str], list[list[list[str]]]]` — [строка 242](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L242)
- `close(self) -> None` — [строка 308](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L308)
- `edit(self, patches: Sequence[DocxPatch]) -> tuple[bytes, tuple[str, ...]]` — [строка 736](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_package.py#L736)

Импорты: `__future__`, `collections`, `collections.abc`, `opendoc_formats.docx`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.docx_uri`, `opendoc_formats.ooxml.docx_whitespace`, `opendoc_formats.support.io`, `opendoc_model`, `pathlib`, `typing`, `weakref`

Тесты: [test_docx_whitespace.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_whitespace.py#L1)

## src/opendoc_formats/native/docx_uri.py

Finite native DOCX URI-to-ZIP bindings; never lossy decoding or an alias guess.

- `candidates(source: str | None, target: str, location: str, cancelled: Cancellation | None=None) -> tuple[str, str]` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_uri.py#L13)
- `bind(source: str | None, target: str, names: set[str], location: str, cancelled: Cancellation | None=None) -> str` — [строка 49](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/docx_uri.py#L49)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `pathlib`, `urllib.parse`

## src/opendoc_formats/native/epub.py

Local EPUB paths and manifest inspection, without XHTML or Office backends.

- `idpf_font_key(identifier: str) -> bytes` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/epub.py#L27)
- `xor_idpf_font(data: bytes, key: bytes) -> bytes` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/epub.py#L34)
- `local_path(base: str, href: str) -> str` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/epub.py#L39)
- `inspection_content_types(read_xml: Callable[[str], tuple[XmlNodeInfo, ...]]) -> tuple[dict[str, str], tuple[str, ...], EpubAudit]` — [строка 92](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/epub.py#L92)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `typing`, `urllib.parse`

## src/opendoc_formats/native/fvar.py

Bounded physical fvar records; fixed values stay exact and no instance is selected.

- `FvarAxis` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/fvar.py#L15)
- `FvarInstance` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/fvar.py#L25)
- `FvarInventory` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/fvar.py#L32)
- `inspect_fvar_table(data: bytes | memoryview, *, max_bytes: int=8 * 1024 * 1024, max_axes: int=64, max_instances: int=4096, max_coordinates: int=262144, cancelled: Callable[[], bool] | None=None) -> FvarInventory` — [строка 43](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/fvar.py#L43)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.native.common`

Тесты: [test_native_fvar.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_fvar.py#L1)

## src/opendoc_formats/native/ole_native.py

Strict MS-OLEDS 2.3.6 envelope; application-specific NativeData stays inert.

- `inspect_ole_native(data: bytes, limits: AnatomyLimits, capture: bool) -> tuple[tuple[BinaryItem, ...], dict[str, Any]]` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/ole_native.py#L16)

Импорты: `__future__`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/ooxml_metadata.py

Read physical OOXML core properties without loading an Office backend.

- `read_ooxml_core_properties(path: str | Path, *, cancelled: Callable[[], bool] | None=None) -> dict[str, str]` — [строка 67](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/ooxml_metadata.py#L67)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.opc`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `pathlib`, `zipfile`

## src/opendoc_formats/native/opc.py

Finite OPC declarations and URI handling over bounded inventories; no Office backend.

- `relationship_owner(name: str) -> str | None` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc.py#L42)
- `resolve_target(owner: str, value: str) -> str` — [строка 51](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc.py#L51)
- `part_name(value: str) -> str` — [строка 78](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc.py#L78)
- `content_types(nodes: Iterable[XmlNodeInfo]) -> tuple[dict[str, str], dict[str, str]]` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc.py#L85)
- `xml_content_type(value: str) -> bool` — [строка 114](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc.py#L114)
- `declared_content_type(name: str, defaults: Mapping[str, str], overrides: Mapping[str, str]) -> str | None` — [строка 119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc.py#L119)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.package_resources`, `opendoc_formats.support.cancellation`, `pathlib`, `typing`, `urllib.parse`

Тесты: [test_opc_reference_paths.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_opc_reference_paths.py#L1)

## src/opendoc_formats/native/opc_audit.py

Physical OPC graph audit over bounded inventories; no conformance or fidelity certificate.

- `audit_package(items: Iterable[BinaryItem], overrides: Mapping[str, str]) -> OpcAudit` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/opc_audit.py#L55)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.opc`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_byte_filters.py

Bounded parameterless PDF byte filters, without PDF/image backends or input rewriting.

- `ascii_hex(raw: memoryview, maximum: int, location: str, *, expected: int | None=None) -> tuple[bytearray, int]` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_byte_filters.py#L34)
- `ascii85(raw: memoryview, maximum: int, location: str, *, expected: int | None=None) -> tuple[bytearray, int]` — [строка 63](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_byte_filters.py#L63)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_runlength`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`

Тесты: [test_pdf_ascii.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_ascii.py#L1)

## src/opendoc_formats/native/pdf_current_parameters.py

Revision-specific scalar witnesses for previously decoded containers.

- `assess_context(parameters: Parameters, integers: SourceIntegers, context: int, *, item_limit: int, byte_limit: int, scope: str) -> dict[str, Any]` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_current_parameters.py#L17)
- `assess(parameters: dict[str, Parameters], integers: SourceIntegers, *, item_limit: int, byte_limit: int) -> dict[Key, dict[str, Any]]` — [строка 57](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_current_parameters.py#L57)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_source_integers`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_extends.py

Revision-specific ObjStm collections and physical ownership without member inheritance.

- `additional_collections(data: bytes, sections: list[dict[str, Any]], known: set[Key], budget: SyntaxBudget, window: int) -> set[Key]` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_extends.py#L25)
- `confirm_collections(links: list[tuple[str, dict[str, Any]]], indexes: dict[int, dict[int, dict[str, Any]]], containers: dict[str, BinaryItem], integers: SourceIntegers, assessments: dict[tuple[str, int], dict[str, Any]], owner: Callable[[str, int, int], int | None], work: Callable[[], None], reserve: Callable[[], None]) -> list[dict[str, Any]]` — [строка 66](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_extends.py#L66)
- `collection_members(rows: list[dict[str, Any]], indexes: dict[int, dict[int, dict[str, Any]]], slots: dict[tuple[str, int], BinaryItem], revisions: dict[int, Any], aliases: dict[int, int], work: Callable[[], None], reserve: Callable[[], None]) -> list[dict[str, Any]]` — [строка 123](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_extends.py#L123)
- `discover_current_extends(data: bytes, sections: list[dict[str, Any]], candidates: dict[Key, set[int]], budget: SyntaxBudget, maximum: int, window: int, *, declarations: set[Key], primary: int | None=None) -> dict[str, Any]` — [строка 169](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_extends.py#L169)
- `discover_extends(data: bytes, sections: list[dict[str, Any]], candidates: dict[Key, set[int]], budget: SyntaxBudget, maximum: int, window: int, *, profiles: dict[Key, bool] | None=None) -> dict[str, Any]` — [строка 235](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_extends.py#L235)

Импорты: `__future__`, `collections`, `collections.abc`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_source_integers`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.pdf_xref_state`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_current_extends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_extends.py#L1)

## src/opendoc_formats/native/pdf_fixed.py

Read and verify a bounded fixed PDF paint program.


Импорты: `__future__`, `opendoc_formats.anatomy`, `opendoc_formats.native`, `opendoc_formats.native.pdf_fixed_catalog`, `opendoc_formats.native.pdf_fixed_icc`, `opendoc_formats.native.pdf_fixed_navigation`, `opendoc_formats.native.pdf_fixed_paints`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.native.pdf_fixed_simple`, `opendoc_formats.native.pdf_flate`, `opendoc_formats.native.pdf_structure`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_fixed_catalog.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_catalog.py#L1), [test_pdf_fixed_icc.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_icc.py#L1), [test_pdf_fixed_navigation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_navigation.py#L1), [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1), [test_pdf_fixed_simple.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_simple.py#L1), [test_pdf_fixed_table.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_table.py#L1), [test_pdf_gid_map.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_gid_map.py#L1)

## src/opendoc_formats/native/pdf_fixed_catalog.py

Read a bounded, inert subset of PDF catalog metadata and empty form resources.

- `validate_xmp(data: bytes, budget: SyntaxBudget) -> None` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_catalog.py#L20)
- `EmptyForm` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_catalog.py#L61)
- `Catalog` — [строка 67](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_catalog.py#L67)
- `read_catalog(objects: dict[Reference, Any], catalog: dict[str, Any], trailer: dict[str, Any], packets: dict[Reference, bytes]) -> Catalog` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_catalog.py#L76)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`, `xml.parsers`

## src/opendoc_formats/native/pdf_fixed_cmap.py

Finite horizontal PDF CMaps. Never run or forward a source PostScript program.

- `validate_gids(mapping: bytes, program: bytes, budget: SyntaxBudget, widths: dict[int, float]) -> None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_cmap.py#L24)
- `width_table(values: list[Any], budget: SyntaxBudget) -> dict[int, float]` — [строка 57](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_cmap.py#L57)
- `parse(data: bytes, budget: SyntaxBudget, *, cid: bool=False, name: Name | None=None, simple: bool=False) -> dict[int, int | str]` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_cmap.py#L85)
- `unicode_signature(data: bytes, budget: SyntaxBudget) -> bytes | dict[int, int | str]` — [строка 184](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_cmap.py#L184)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.sfnt`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_gid_map.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_gid_map.py#L1)

## src/opendoc_formats/native/pdf_fixed_icc.py

Bounded ICC matrix/TRC profile inventory for fixed PDF paints.

- `Profile` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_icc.py#L13)
- `Ink` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_icc.py#L19)
- `profile(data: bytes, channels: int) -> Profile` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_icc.py#L29)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.support.cancellation`

Тесты: [test_pdf_fixed_icc.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_icc.py#L1)

## src/opendoc_formats/native/pdf_fixed_navigation.py

Normalize inert page destinations and number ranges independently of object numbers.

- `page_order(objects: dict[Reference, Any], root: Reference, depth: int) -> dict[Reference, dict[str, Any]]` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_navigation.py#L19)
- `Bookmark` — [строка 86](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_navigation.py#L86)
- `Navigation` — [строка 102](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_navigation.py#L102)
- `navigation(objects: dict[Reference, Any], catalog: dict[str, Any], pages: list[Reference], depth: int, maximum: int) -> Navigation` — [строка 110](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_navigation.py#L110)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_fixed_paints.py

Compare a closed subset of PDF paint operations, without executing source content.

- `TextSpacing` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_paints.py#L29)
- `Embedded` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_paints.py#L35)
- `character_codes(self, parts: tuple[Any, ...]) -> list[int]` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_paints.py#L46)
- `glyph(self, code: int) -> int` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_paints.py#L52)
- `paints(data: bytes, fonts: dict[str, str | Embedded], budget: SyntaxBudget, *, spaces: dict[str, Profile] | None=None, spans: list[Span] | None=None, named: dict[str, Any] | None=None, edges: bool=False, single_show: bool=False) -> list[tuple[Any, ...]]` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_paints.py#L95)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.native.pdf_fixed_icc`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.native.pdf_fixed_simple`, `opendoc_formats.native.pdf_structure`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.pdf_graphics`, `typing`

## src/opendoc_formats/native/pdf_fixed_revisions.py

Verify physical ownership before projecting a fixed PDF revision chain.

- `RevisionError` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L22)
- `Container` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L35)
- `Sources` — [строка 43](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L43)
- `discard(self, number: int) -> None` — [строка 54](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L54)
- `defer(self, cursor: Parser, key: Reference, fields: dict[str, Any]) -> None` — [строка 59](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L59)
- `resolve(self, data: bytes, known: dict[int, tuple[int, int]], slots: dict[int, tuple[int, int]], budget: SyntaxBudget) -> None` — [строка 68](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L68)
- `unpack(decoded: bytes, owner: int, count: int, first: int, budget: SyntaxBudget) -> list[tuple[int, Any]]` — [строка 128](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L128)
- `projection(data: bytes, limits: AnatomyLimits, budget: SyntaxBudget, trailer: dict[str, Any], sources: Sources, objects: dict[Reference, Any]) -> Iterator[tuple[Parser, int, Reference, bool]]` — [строка 166](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_revisions.py#L166)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_flate`, `opendoc_formats.native.pdf_object_streams`, `opendoc_formats.native.pdf_revision_inventory`, `opendoc_formats.native.pdf_revisions`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_fixed_catalog.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_catalog.py#L1), [test_pdf_fixed_icc.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_icc.py#L1), [test_pdf_fixed_navigation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_navigation.py#L1), [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1)

## src/opendoc_formats/native/pdf_fixed_simple.py

Validate one-byte WinAnsi TrueType subsets before fixed PDF reconstruction.

- `SimpleFont` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_simple.py#L25)
- `simple_font(font: dict[str, Any], objects: dict[Reference, Any], files: dict[Reference, bytes], budget: SyntaxBudget) -> Embedded` — [строка 64](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_fixed_simple.py#L64)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.fonts.sfnt_cmap`, `opendoc_formats.native.pdf_fixed_cmap`, `opendoc_formats.native.pdf_fixed_paints`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_fixed_simple.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_simple.py#L1)

## src/opendoc_formats/native/pdf_flate.py

Bounded Flate stream decoding shared by physical PDF inventories.

- `inflate(raw: memoryview, maximum: int, location: str, *, expected: int | None=None) -> bytearray` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_flate.py#L11)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`

## src/opendoc_formats/native/pdf_hint_content.py

Bounded inline image extents and simple font code mappings for PDF hint inspection.

- `glyph_map(encoding: Any, resolve: Callable[[Any], Any]) -> dict[int, str]` — [строка 77](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_content.py#L77)
- `inline_image(parser: Parser, select: Callable[[str], Any], resolve: Callable[[Any], Any], maximum: int, charge: Callable[[int], None]) -> dict[str, Any]` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_content.py#L127)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_byte_filters`, `opendoc_formats.native.pdf_hint_images`, `opendoc_formats.native.pdf_lzw`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_hint_images.py

Physical JPEG segments and T.4/T.6 scan lines in PDF inline image data.

- `jpeg_end(raw: memoryview) -> int` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_images.py#L13)
- `fax_end(raw: memoryview, params: dict[str, Any], width: int, height: int, maximum: int, charge: Callable[[int], None]) -> int` — [строка 168](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_images.py#L168)

Импорты: `__future__`, `bisect`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_hint_records.py

ISO 32000-1 F.4 hint columns and independent physical layout checks.

- `decode_records(data: bytearray, tables: list[dict[str, Any]], n: int, p: dict[str, int], s: dict[str, int], reserve: Callable[[int], None]) -> dict[str, Any]` — [строка 116](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_records.py#L116)
- `verify_records(report: dict[str, Any], pair: dict[str, Any], p: dict[str, int], s: dict[str, int], objects: dict[int, tuple[int, int, int, int]], values: dict[int, Any], streams: set[int], containers: dict[int, dict[str, Any]], reserve: Callable[[int], None]) -> None` — [строка 273](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_records.py#L273)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_structure_ranges.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_structure_ranges.py#L1)

## src/opendoc_formats/native/pdf_hint_resources.py

Trace resource selections in linearized base-page content without rendering it.

- `compare_resources(report: dict[str, Any], values: dict[int, Any], read: Callable[[int], bytearray], budget: SyntaxBudget, reserve: Callable[[int], None], limit: int, encrypted: bool, programs: dict[int, tuple[int, int]], remaining: Callable[[], int], charge: Callable[[int], None], denominator: int, pair: dict[str, Any], containers: dict[int, dict[str, Any]]) -> None` — [строка 374](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_resources.py#L374)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_hint_content`, `opendoc_formats.native.pdf_hint_semantics`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_hint_semantics.py

Base-revision catalog reachability and dependency order for PDF linearization hints.

- `catalog_groups(report: dict[str, Any], pair: dict[str, Any], values: dict[int, Any], groups: dict[int, int], containers: dict[int, dict[str, Any]], reserve: Callable[[int], None], streams: Container[int]) -> None` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_semantics.py#L22)
- `loading_order(page: dict[str, Any], fractions: list[dict[str, Any]], groups: dict[int, int], selected: dict[int, int], values: dict[int, Any], dependencies: set[tuple[int, int]], reserve: Callable[[int], None]) -> dict[str, Any]` — [строка 287](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_hint_semantics.py#L287)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_hint_semantics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hint_semantics.py#L1)

## src/opendoc_formats/native/pdf_lzw.py

Bounded PDF LZWDecode with a fixed prefix table; no PDF/image dependencies.

- `unpack(raw: memoryview, maximum: int, location: str, *, expected: int | None=None, early_change: int=1) -> tuple[bytearray, int]` — [строка 9](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_lzw.py#L9)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`

Тесты: [test_pdf_lzw.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_lzw.py#L1)

## src/opendoc_formats/native/pdf_metadata.py

Bounded fallback for xref-addressed PDF metadata and page trees.

- `read_page_count(source: Source) -> int` — [строка 99](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_metadata.py#L99)
- `read_pdf_xmp(path: str | Path, *, cancelled: Callable[[], bool] | None=None) -> bytes | None` — [строка 185](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_metadata.py#L185)
- `read_info(path: str | Path) -> dict[str, str]` — [строка 269](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_metadata.py#L269)

Импорты: `__future__`, `bisect`, `collections.abc`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.pdf_object_streams`, `opendoc_formats.native.pdf_revisions`, `opendoc_formats.native.pdf_stream_decode`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `pathlib`, `typing`

Тесты: [test_office_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_office_access.py#L1), [test_pdf_compressed_parameters.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_compressed_parameters.py#L1), [test_pdf_revision_views.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revision_views.py#L1)

## src/opendoc_formats/native/pdf_object_links.py

Context-specific declared ObjStm links, without claiming source ownership or active bodies.

- `declared_object_links(sections: list[dict[str, Any]], references: list[dict[str, int]], items: list[BinaryItem], budget: SyntaxBudget, maximum: int, *, current_parameters: dict[Key, dict[str, Any]], parameters: dict[str, Parameters], integers: SourceIntegers, byte_limit: int, transitive_refs: bool=False, collection_links: list[tuple[str, dict[str, Any]]]) -> dict[str, Any]` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_object_links.py#L22)

Импорты: `__future__`, `collections.abc`, `itertools`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_current_parameters`, `opendoc_formats.native.pdf_extends`, `opendoc_formats.native.pdf_reference_graph`, `opendoc_formats.native.pdf_revision_inventory`, `opendoc_formats.native.pdf_source_integers`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.pdf_xref_state`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_object_streams.py

Physical xref-addressed ObjStm containers; historical candidates are never active resolution.

- `member_ranges(decoded: bytes | bytearray, count: int, start: int, part_limit: int, budget: SyntaxBudget) -> Iterator[tuple[int, int, int, int]]` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_object_streams.py#L26)
- `inspect_object_streams(data: bytes, sections: list[dict[str, Any]], limits: AnatomyLimits, capture: bool, budget: SyntaxBudget, remaining_items: int, remaining_bytes: int, *, info_member: tuple[int, int, int] | None=None, capture_scalar_members: bool=False, transitive_refs: bool=False, page_members: dict[str, Any] | None=None) -> tuple[tuple[BinaryItem, ...], dict[str, Any]]` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_object_streams.py#L72)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_current_parameters`, `opendoc_formats.native.pdf_extends`, `opendoc_formats.native.pdf_object_links`, `opendoc_formats.native.pdf_source_integers`, `opendoc_formats.native.pdf_stream_decode`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_placements.py

Immutable MuPDF text-device observations, with actual affine glyph matrices.

- `placement_budget(limits: PdfLimits) -> Iterator[_PlacementBudget]` — [строка 31](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_placements.py#L31)
- `text_placements(page: Any, page_index: int, limits: PdfLimits, cancelled: Callable[[], bool] | None, *, include_bounds: bool=True, _budget: _PlacementBudget | None=None) -> tuple[PdfTextPlacement, ...]` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_placements.py#L42)

Импорты: `__future__`, `collections.abc`, `contextlib`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.pdf`, `typing`

Тесты: [test_pdf_layout_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_budget.py#L1)

## src/opendoc_formats/native/pdf_predictors.py

PDF TIFF/PNG predictor rows, decoded in place without image/PDF dependencies.

- `shape(parameters: dict[str, Any], location: str) -> tuple[int, int, int]` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_predictors.py#L11)
- `layout(parameters: dict[str, Any], expected: int, location: str) -> tuple[int, int, int, int]` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_predictors.py#L27)
- `undo_tiff(data: bytearray, colors: int, bits: int, columns: int, location: str) -> None` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_predictors.py#L37)
- `undo_png(data: bytearray, row_bytes: int, stride: int, location: str) -> None` — [строка 63](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_predictors.py#L63)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_predictors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_predictors.py#L1), [test_pdf_tiff_predictor.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_tiff_predictor.py#L1)

## src/opendoc_formats/native/pdf_reference_graph.py

Iterative traversal of physically confirmed PDF references, scoped by xref view.

- `walk(roots: list[Row], children: Callable[[Row], Iterator[Row]], work: Callable[[], None], reserve: Callable[[], None], depth: int) -> dict[str, Any]` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_reference_graph.py#L14)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `typing`

## src/opendoc_formats/native/pdf_revision_inventory.py

Physical top-level object boundaries for a strict, append-only PDF revision chain.

- `footer_matches(data: bytes, section: dict[str, Any], part_limit: int) -> bool` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revision_inventory.py#L25)
- `linearized_length(data: bytes, budget: SyntaxBudget, part_limit: int) -> int` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revision_inventory.py#L32)
- `linear_pair(data: bytes, sections: list[dict[str, Any]], budget: SyntaxBudget, part_limit: int) -> dict[str, Any] | None` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revision_inventory.py#L46)
- `RevisionInventory` — [строка 183](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revision_inventory.py#L183)
- `__init__(self, data: bytes, sections: list[dict[str, Any]], budget: SyntaxBudget, part_limit: int, item_limit: int, byte_limit: int, indexes: dict[int, dict[int, dict[str, Any]]], scalars: dict[tuple[int, int, int], dict[str, Any]], linear: dict[str, Any] | None, compressed: dict[int, list[tuple[dict[str, Any], Any]]], *, declared_links: list[dict[str, Any]], compressed_length: Callable[[Reference, int, set[Witness]], int | None]) -> None` — [строка 186](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revision_inventory.py#L186)
- `owner(self, offset: int, end: int, number: int, generation: int, declared: int, primary: int) -> int | None` — [строка 758](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revision_inventory.py#L758)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_hint_records`, `opendoc_formats.native.pdf_hint_resources`, `opendoc_formats.native.pdf_stream_decode`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.pdf_xref_state`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_revision_ownership.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_revision_ownership.py#L1)

## src/opendoc_formats/native/pdf_revisions.py

Physical xref/trailer links and classic entries; no backend normalization.

- `inspect_pdf_source(data: bytes, limits: AnatomyLimits, capture: bool, *, decode_streams: bool=False, object_streams: bool=False, resolve_records: bool=False, budget: SyntaxBudget | None=None, linearized_base: bool=False, diagnose_updates: bool=False, transitive_refs: bool=False) -> tuple[tuple[BinaryItem, ...], dict[str, Any]]` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_revisions.py#L17)

Импорты: `__future__`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_object_streams`, `opendoc_formats.native.pdf_revision_inventory`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.pdf_xref_state`, `opendoc_formats.native.pdf_xref_streams`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1)

## src/opendoc_formats/native/pdf_runlength.py

Bounded PDF RunLengthDecode; no image/PDF backend and no input rewriting.

- `unpack(raw: memoryview, maximum: int, location: str, *, expected: int | None=None) -> tuple[bytearray, int]` — [строка 9](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_runlength.py#L9)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`

Тесты: [test_pdf_runlength.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_runlength.py#L1)

## src/opendoc_formats/native/pdf_source_integers.py

Bounded scalar observations at a container's declared xref contexts, not global object resolution.

- `reported(value: Any) -> Any` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L21)
- `DifferentParametersError` — [строка 67](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L67)
- `PendingContainerError` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L71)
- `__init__(self, key: ContainerKey, location: str) -> None` — [строка 74](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L74)
- `SourceIntegers` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L79)
- `__init__(self, data: bytes, sections: list[dict[str, Any]], part_limit: int, budget: SyntaxBudget) -> None` — [строка 80](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L80)
- `primary_for(self, context: int) -> int` — [строка 121](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L121)
- `view(self, key: ContainerKey, primary: int) -> str` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L124)
- `selection(self, context: int, *, item_limit: int, location: str, explicit_primary: bool=False) -> tuple[int, dict[int, dict[str, Any]]]` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L127)
- `read(self, reference: Reference, contexts: set[int], *, item_limit: int, byte_limit: int, location: str, explicit_primary: bool=False, allow_compressed: bool=True) -> tuple[int, list[dict[str, Any]]]` — [строка 144](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L144)
- `read_length(self, reference: Reference, contexts: set[int], *, item_limit: int, byte_limit: int, location: str, explicit_primary: bool=False) -> tuple[int, list[dict[str, Any]]]` — [строка 150](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L150)
- `read_filter(self, reference: Reference, contexts: set[int], *, item_limit: int, byte_limit: int, location: str, explicit_primary: bool=False) -> tuple[FilterNames, list[dict[str, Any]]]` — [строка 155](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L155)
- `read_parameters(self, reference: Reference, contexts: set[int], *, item_limit: int, byte_limit: int, location: str, explicit_primary: bool=False) -> tuple[FilterParameters, list[dict[str, Any]]]` — [строка 160](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_source_integers.py#L160)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_revision_inventory`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.pdf_xref_state`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_current_parameters.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_current_parameters.py#L1)

## src/opendoc_formats/native/pdf_stream_decode.py

Physical PDF filter pipelines with shared work quotas and explicit stage coordinates.

- `decode(raw: memoryview, encoding: Any, parameters: Any, *, source_start: int, part_limit: int, byte_limit: int, location: str, budget: SyntaxBudget, expected: int | None=None, charge_output: Callable[[int], None] | None=None) -> tuple[bytearray, dict[str, Any]]` — [строка 66](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_stream_decode.py#L66)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_byte_filters`, `opendoc_formats.native.pdf_flate`, `opendoc_formats.native.pdf_lzw`, `opendoc_formats.native.pdf_predictors`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_filter_pipeline.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_filter_pipeline.py#L1), [test_pdf_lzw.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_lzw.py#L1)

## src/opendoc_formats/native/pdf_structure.py

Cross-check structure elements, marked paint ranges and the reverse ParentTree.

- `Span` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L16)
- `canonical(self) -> tuple[Any, ...]` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L26)
- `properties(value: Any) -> tuple[int, tuple[tuple[str, bytes], ...]]` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L35)
- `Element` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L52)
- `Structure` — [строка 62](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L62)
- `digest(self) -> str` — [строка 73](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L73)
- `require(condition: object) -> None` — [строка 89](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L89)
- `read_structure(objects: dict[Reference, Any], catalog: dict[str, Any], pages: list[Reference], spans: list[list[Span]], depth: int, maximum: int) -> Structure` — [строка 160](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure.py#L160)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.native.pdf_structure_attributes`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_structure.py#L1)

## src/opendoc_formats/native/pdf_structure_attributes.py

Bounded structure attribute dictionaries and class references for fixed PDF pages.

- `Attributes` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L85)
- `AttributeReader` — [строка 91](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L91)
- `__init__(self, objects: dict[Reference, Any], tree: dict[str, Any], maximum: int) -> None` — [строка 92](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L92)
- `spend(self, count: int) -> None` — [строка 108](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L108)
- `resolve(self, value: Any) -> Any` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L113)
- `dictionary(self, value: Any) -> dict[str, Any]` — [строка 160](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L160)
- `sequence(self, raw: Any, revision: int | None, classes: bool) -> Any` — [строка 202](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L202)
- `check_context(self, attrs: Attributes | None, table: int | None, role: str) -> None` — [строка 226](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L226)
- `read(self, entry: dict[str, Any]) -> Attributes | None` — [строка 252](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_structure_attributes.py#L252)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_structure_attributes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_structure_attributes.py#L1), [test_pdf_structure_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_structure_fields.py#L1)

## src/opendoc_formats/native/pdf_syntax.py

Bounded PDF object syntax for source dictionaries, never execution or repair.

- `Name` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L21)
- `Reference` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L26)
- `Token` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L32)
- `SyntaxBudget` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L40)
- `string_bytes(raw: bytes) -> bytes` — [строка 63](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L63)
- `Parser` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L72)
- `__init__(self, data: bytes | bytearray, start: int, window: int, budget: SyntaxBudget, *, stop: int | None=None, window_quota: str='max_part_bytes', content_strings: bool=False, reference_observer: Callable[[Reference, int, int], None] | None=None) -> None` — [строка 73](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L73)
- `error(self, message: str) -> NoReturn` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L87)
- `bounded(self) -> None` — [строка 90](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L90)
- `skip(self) -> None` — [строка 98](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L98)
- `peek(self, index: int=0) -> Token` — [строка 185](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L185)
- `take(self, kind: str | None=None) -> Token` — [строка 190](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L190)
- `value(self, depth: int=0, *, allow_duplicate_keys: bool=False) -> Any` — [строка 196](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L196)
- `finish_stream(parser: Parser, length: int) -> dict[str, int]` — [строка 237](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_syntax.py#L237)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_extends_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_extends_revisions.py#L1), [test_pdf_filter_pipeline.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_filter_pipeline.py#L1), [test_pdf_hint_semantics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_hint_semantics.py#L1), [test_pdf_lzw.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_lzw.py#L1), [test_pdf_member_references.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_member_references.py#L1), [test_pdf_predictors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_predictors.py#L1), [test_pdf_tiff_predictor.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_tiff_predictor.py#L1), [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1), [test_pdf_frame_wrap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_frame_wrap.py#L1), [test_pdf_gid_map.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_gid_map.py#L1), [test_pdf_neutral.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral.py#L1), [test_pdf_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_structure.py#L1), [test_pdf_structure_attributes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_structure_attributes.py#L1), [test_pdf_structure_fields.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_structure_fields.py#L1)

## src/opendoc_formats/native/pdf_text.py

Bounded immutable copies of native PDF text observations; no layout or Unicode repair.

- `text_spans(raw: Any, page_index: int, limits: PdfLimits, cancelled: Cancellation | None) -> tuple[PdfTextSpan, ...]` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_text.py#L79)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.pdf`, `typing`

## src/opendoc_formats/native/pdf_xref_state.py

Select declared PDF xref records: current table, hybrid supplement, then Prev.

- `resolve_xrefs(sections: list[dict[str, Any]], startxref: int, maximum: int, *, budget: SyntaxBudget | None=None) -> dict[str, Any]` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_xref_state.py#L12)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/pdf_xref_streams.py

Bounded, opt-in decoding of physical PDF xref records, never object streams.

- `hybrid_length(data: bytes, reference: Reference, table: dict[str, Any], *, seen: dict[int, dict[str, Any]], part_limit: int, budget: SyntaxBudget) -> dict[str, int] | None` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_xref_streams.py#L13)
- `decode_xref(data: bytes, start: int, dictionary: dict[str, Any], *, part_limit: int, byte_limit: int, item_limit: int, budget: SyntaxBudget, isolate_self: int | None=None, length_source: dict[str, int] | None=None) -> tuple[list[dict[str, Any]], int, dict[str, Any]]` — [строка 98](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/pdf_xref_streams.py#L98)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_stream_decode`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_predictors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_predictors.py#L1), [test_pdf_tiff_predictor.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_tiff_predictor.py#L1)

## src/opendoc_formats/native/png.py

Physical PNG chunks and finite IHDR/critical-order audit, without pixel decoding.

- `inspect_png(data: bytes, limits: AnatomyLimits, capture: bool) -> tuple[tuple[BinaryItem, ...], dict[str, Any]]` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/png.py#L21)

Импорты: `__future__`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.png_metadata`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/png_metadata.py

Finite source PNG declarations; no pixel decoding or color-profile precedence.

- `inspect_metadata(data: bytes, items: list[BinaryItem], header: dict[str, Any]) -> dict[str, Any]` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/png_metadata.py#L14)

Импорты: `__future__`, `opendoc_formats.anatomy`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/native/sfnt.py

Bounded, inert table inventories for standalone OpenType and explicitly selected collection faces.

- `SfntLimits` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L15)
- `SfntTable` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L29)
- `SfntInventory` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L40)
- `SfntFaceMetrics` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L53)
- `SfntTableChecksum` — [строка 63](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L63)
- `SfntChecksumReport` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L71)
- `SfntFinding` — [строка 82](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L82)
- `SfntStructureReport` — [строка 90](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L90)
- `inspect_sfnt_structure(source: Source, *, limits: SfntLimits=SfntLimits(), face_index: int | None=None, cancelled: Callable[[], bool] | None=None) -> SfntStructureReport` — [строка 98](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L98)
- `inspect_sfnt_checksums(source: Source, *, limits: SfntLimits=SfntLimits(), cancelled: Callable[[], bool] | None=None) -> SfntChecksumReport` — [строка 147](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L147)
- `inspect_sfnt(source: Source, *, capture: bool=False, limits: SfntLimits=SfntLimits(), face_index: int | None=None, cancelled: Callable[[], bool] | None=None) -> SfntInventory` — [строка 221](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L221)
- `read_face_metrics(data: bytes, *, cancelled: Callable[[], bool] | None=None, default_variations: bool=False, face_index: int | None=None) -> SfntFaceMetrics` — [строка 282](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/native/sfnt.py#L282)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.fvar`

Тесты: [test_pdf_font_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_font_bindings.py#L1), [test_anatomy_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_font_collection.py#L1), [test_anatomy_sfnt.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_sfnt.py#L1), [test_native_font_collection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_collection.py#L1), [test_native_font_face.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_face.py#L1), [test_native_font_ligatures.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_ligatures.py#L1), [test_native_fvar.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_fvar.py#L1), [test_sfnt_checksums.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_checksums.py#L1), [test_sfnt_inspection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_inspection.py#L1), [test_sfnt_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_sfnt_structure.py#L1), [test_word_font_metrics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_word_font_metrics.py#L1)

## src/opendoc_formats/office.py

Managed LibreOffice conversion into validated PDF with atomic publication.

- `OfficeLimits` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/office.py#L48)
- `OfficeConversionResult` — [строка 59](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/office.py#L59)
- `find_libreoffice() -> Path | None` — [строка 66](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/office.py#L66)
- `convert_office_to_pdf(source: str | Path, output: str | Path, *, executable: str | Path | None=None, timeout: float=180, limits: OfficeLimits=OfficeLimits(), cancelled: Cancellation | None=None) -> OfficeConversionResult` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/office.py#L95)

Импорты: `__future__`, `dataclasses`, `hashlib`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.pdf_metadata`, `opendoc_formats.pdf`, `opendoc_formats.support.cancellation`, `pathlib`

Тесты: [test_office_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_office_access.py#L1)

## src/opendoc_formats/ooxml/__init__.py

Shared OOXML package, relationship, namespace, and unit helpers.


Импорты: `opendoc_formats.ooxml.package`

## src/opendoc_formats/ooxml/borders.py

Direct OOXML borders through the common model, with inert native extras.

- `native_only(node: Any) -> bool` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/borders.py#L29)
- `import_borders(source: Table | TableCell, owner: Any) -> None` — [строка 60](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/borders.py#L60)
- `export_borders(source: Table | TableCell, owner: Any, report: Any, location: str) -> None` — [строка 135](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/borders.py#L135)

Импорты: `__future__`, `collections`, `dataclasses`, `docx.oxml`, `lxml`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/color.py

Shared OOXML DrawingML color resolution.

- `resolve_drawingml_color(node: Any, theme_colors: Mapping[str, str]) -> tuple[ColorValue | None, dict[str, Any]]` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/color.py#L24)

Импорты: `__future__`, `collections.abc`, `colorsys`, `math`, `opendoc_formats.support.cancellation`, `opendoc_model.color`, `typing`

Тесты: [test_ooxml_color.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_ooxml_color.py#L1)

## src/opendoc_formats/ooxml/docx_defaults.py

Preserve absent Word defaults/settings without inventing template declarations.

- `source_settings(document: Any) -> dict[str, Any]` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_defaults.py#L18)
- `restore_absent_settings(target: Any, document: DocumentModel, report: ConversionReport, *, limits: Any=None) -> None` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_defaults.py#L32)
- `source_defaults(document: Any) -> dict[str, Any]` — [строка 82](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_defaults.py#L82)
- `restore_absent_defaults(target: Any, document: DocumentModel, report: ConversionReport) -> None` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_defaults.py#L95)
- `created_defaults(document: DocumentModel) -> bool` — [строка 112](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_defaults.py#L112)

Импорты: `__future__`, `docx.opc.constants`, `docx.oxml`, `opendoc_formats.anatomy`, `opendoc_formats.ooxml.docx_profile`, `opendoc_formats.ooxml.package`, `opendoc_formats.support.cancellation`, `opendoc_model`, `opendoc_model.diagnostics`, `typing`

Тесты: [test_docx_defaults.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_defaults.py#L1)

## src/opendoc_formats/ooxml/docx_profile.py

DOCX source evidence is private format data, not a Model extension envelope.

- `matches_profile(state: object, key: str) -> TypeGuard[dict[str, Any]]` — [строка 6](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_profile.py#L6)

Импорты: `typing`

Тесты: [test_docx_defaults.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_defaults.py#L1)

## src/opendoc_formats/ooxml/docx_whitespace.py

Word-observed visible w:t text; raw native snapshots keep their original strings.

- `visible_text(node: Any, root: Any=None) -> str` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_whitespace.py#L16)
- `source_text_profile(element: Any, text: str) -> dict[str, Any] | None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_whitespace.py#L34)
- `write_text_profile(run: Any, text: str, properties: Any, report: Any, location: str) -> bool` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_whitespace.py#L61)
- `run_text(element: Any, root: Any=None) -> str` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_whitespace.py#L85)
- `paragraph_text(paragraph: Any) -> str` — [строка 104](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_whitespace.py#L104)
- `paragraph_element_text(paragraph: Any, root: Any=None) -> str` — [строка 109](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/docx_whitespace.py#L109)

Импорты: `__future__`, `docx.oxml`, `opendoc_formats.ooxml.docx_profile`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_docx_defaults.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_defaults.py#L1), [test_docx_whitespace.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_whitespace.py#L1)

## src/opendoc_formats/ooxml/group_geometry.py

Finite editable DrawingML rectangle groups, using official Model scene types.

- `axis_transform(value: AffineTransform) -> tuple[float, float, float, float]` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/group_geometry.py#L15)
- `paint_style(path: VectorPath) -> tuple[str, float]` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/group_geometry.py#L21)
- `rectangle(path: VectorPath) -> Box` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/group_geometry.py#L36)
- `scene_profile(scene: VectorScene) -> dict[str, Box]` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/group_geometry.py#L52)
- `preview_svg(scene: VectorScene) -> bytes` — [строка 111](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/group_geometry.py#L111)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_model`, `xml.etree`

## src/opendoc_formats/ooxml/headings.py

Map native Word outline levels to OpenDoc's explicit heading contract.

- `import_heading(native: Any, paragraph: Paragraph) -> None` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/headings.py#L20)
- `export_heading(paragraph: Paragraph, native: Any) -> None` — [строка 56](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/headings.py#L56)
- `retain_derived_styles(part: Any, graph: PackageGraph, *, copy_defaults: bool=False, limits: Any=None) -> PackageGraph` — [строка 97](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/headings.py#L97)

Импорты: `__future__`, `copy`, `dataclasses`, `docx.enum.style`, `docx.oxml`, `docx.oxml.ns`, `lxml`, `opendoc_formats.anatomy`, `opendoc_formats.ooxml.package`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_docx_heading_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_heading_cancellation.py#L1)

## src/opendoc_formats/ooxml/layout.py

Direct Word layout declarations using existing versioned property bags.

- `native_layout_supported(node: Any) -> bool` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/layout.py#L79)
- `import_layout(properties: MutableMapping[str, Any], owner: Any, *, table: bool=False) -> None` — [строка 89](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/layout.py#L89)
- `import_common_layout(source: Table | Paragraph) -> None` — [строка 108](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/layout.py#L108)
- `inherited_tab_positions(source: Paragraph, document: DocumentModel) -> tuple[float, ...]` — [строка 137](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/layout.py#L137)
- `export_layout(properties: Mapping[str, Any], owner: Any, report: Any, location: str, *, table: bool=False, inherited: tuple[float, ...]=()) -> None` — [строка 208](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/layout.py#L208)
- `retain_layout_styles(graph: PackageGraph, styles: Mapping[str, TextStyle], report: Any, *, limits: DocumentLimits | None=None) -> PackageGraph` — [строка 267](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/layout.py#L267)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `decimal`, `docx.oxml`, `lxml`, `opendoc_formats.ooxml.package`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.ooxml.run_spacing`, `opendoc_formats.ooxml.spacing`, `opendoc_formats.ooxml.word_color`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/merged_cell_borders.py

Map whole merged-cell borders onto Word's physical continuation cells.

- `export_merge_borders(target: Any, placements: list, report: Any, location: str) -> None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/merged_cell_borders.py#L15)
- `import_merge_borders(origin: TableCell, owner: Any) -> None` — [строка 51](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/merged_cell_borders.py#L51)

Импорты: `__future__`, `dataclasses`, `docx.oxml.ns`, `lxml`, `opendoc_formats.ooxml.borders`, `opendoc_formats.ooxml.widths`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/orphans.py

Preserve physically present, unreachable OPC components without inventing root links.

- `capture_orphans(document: Any, model: DocumentModel, source: bytes, path: Path, *, loaded_parts: Collection[str], limits: DocumentLimits | None=None) -> None` — [строка 131](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/orphans.py#L131)
- `orphan_names(model: DocumentModel, *, limits: DocumentLimits | None=None) -> set[str]` — [строка 206](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/orphans.py#L206)
- `retained_original(model: DocumentModel, name: str, data: bytes) -> bool` — [строка 237](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/orphans.py#L237)
- `reserve_orphan_names(root_part: Any, graph: PackageGraph, names: set[str]) -> None` — [строка 244](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/orphans.py#L244)
- `relocate_root(root_part: Any, name: str) -> None` — [строка 266](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/orphans.py#L266)
- `restore_detached_parts(staged: Path, model: DocumentModel, native_parts: dict[str, Any], *, limits: DocumentLimits | None=None) -> None` — [строка 284](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/orphans.py#L284)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `docx.opc.packuri`, `lxml`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.docx_package`, `opendoc_formats.native.opc`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_opc_orphans.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_opc_orphans.py#L1)

## src/opendoc_formats/ooxml/package.py

Reusable helpers for importing and restoring OOXML package topology.

- `load_package_graph(root_part: Any, *, format_name: str, supported_relationships: Collection[str], recursive_relationships: Collection[str]=(), include: RelationshipFilter | None=None) -> PackageGraph | None` — [строка 49](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/package.py#L49)
- `package_part_for_relationship(graph: PackageGraph | None, relationship_type: str) -> PackagePart | None` — [строка 82](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/package.py#L82)
- `restore_package_graph(root_part: Any, graph: PackageGraph, *, protected_roots: Collection[Any]=(), source_parts: Mapping[str, Any] | None=None) -> dict[str, Any]` — [строка 88](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/package.py#L88)

Импорты: `__future__`, `collections.abc`, `docx.opc.packuri`, `docx.opc.part`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `opendoc_model.units`, `pathlib`, `pptx.opc.constants`, `pptx.opc.package`, `pptx.opc.packuri`, `typing`

Тесты: [test_pptx_source_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_source_package.py#L1), [test_ooxml_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_ooxml_package.py#L1), [test_ooxml_pptx_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_ooxml_pptx_package.py#L1)

## src/opendoc_formats/ooxml/page_geometry.py

Source DOCX page declarations and explicit edits, without treating defaults as evidence.

- `values(section: Section) -> dict[str, float | None]` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/page_geometry.py#L23)
- `source_geometry(native: Any, page: PageSettings, properties: dict[str, Any], *, section_present: bool) -> dict[str, Any]` — [строка 28](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/page_geometry.py#L28)
- `unresolved(section: Section) -> list[str]` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/page_geometry.py#L76)
- `restore_geometry(native: Any, section: Section, *, limits: Any=None) -> None` — [строка 84](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/page_geometry.py#L84)

Импорты: `__future__`, `docx.oxml`, `lxml`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.ooxml.docx_profile`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_docx_defaults.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_defaults.py#L1), [test_docx_page_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_page_geometry.py#L1)

## src/opendoc_formats/ooxml/paragraph_flow.py

Finite direct paragraph spacing and pagination, with live style inheritance.

- `import_flow(properties: MutableMapping[str, Any], owner: Any) -> None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_flow.py#L24)
- `unresolved_flow(properties: Mapping[str, Any], key: str) -> bool` — [строка 60](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_flow.py#L60)
- `native_flow_supported(node: Any) -> bool` — [строка 67](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_flow.py#L67)
- `flow_needs_patch(properties: Mapping[str, Any]) -> bool` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_flow.py#L76)
- `export_flow(properties: Mapping[str, Any], owner: Any, report: Any, location: str) -> None` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_flow.py#L85)
- `effective_flow(document: DocumentModel, paragraph: Paragraph, key: str) -> Any` — [строка 128](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_flow.py#L128)

Импорты: `__future__`, `collections.abc`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/paragraph_frame.py

Finite page-anchored editable paragraph frames for fixed-layout conversion.

- `import_frame(source: Any, target: Paragraph) -> None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_frame.py#L15)
- `export_frame(source: Paragraph, target: Any, report: Any, location: str, *, pdf: bool=False) -> None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_frame.py#L34)

Импорты: `__future__`, `docx.oxml`, `opendoc_formats.fonts.word_metrics`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/paragraph_indent.py

Finite direct Word paragraph indents and live native inheritance.

- `import_indents(properties: MutableMapping[str, Any], owner: Any) -> None` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_indent.py#L35)
- `native_indents_supported(node: Any) -> bool` — [строка 59](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_indent.py#L59)
- `indents_need_patch(properties: Mapping[str, Any]) -> bool` — [строка 65](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_indent.py#L65)
- `unresolved_indent(properties: Mapping[str, Any], key: str) -> bool` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_indent.py#L76)
- `export_indents(properties: Mapping[str, Any], owner: Any, report: Any, location: str) -> None` — [строка 82](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_indent.py#L82)
- `effective_indent(document: DocumentModel, paragraph: Paragraph, key: str) -> Any` — [строка 119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/paragraph_indent.py#L119)

Импорты: `__future__`, `collections.abc`, `docx.oxml`, `opendoc_model`, `typing`

Тесты: [test_docx_paragraph_indents.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_paragraph_indents.py#L1)

## src/opendoc_formats/ooxml/positioned_text.py

Editable page-positioned Word text boxes on the native drawing layer.

- `create_positioned_text(container: Any, source: Paragraph, report: Any, location: str, *, pdf: bool) -> Any` — [строка 45](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/positioned_text.py#L45)
- `positioned_text_source(paragraph: Any) -> tuple[Any, Box, int] | None` — [строка 93](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/positioned_text.py#L93)
- `native_positioned_content_supported(node: Any) -> bool` — [строка 171](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/positioned_text.py#L171)

Импорты: `__future__`, `docx.oxml`, `docx.text.paragraph`, `opendoc_formats.fonts.word_metrics`, `opendoc_formats.ooxml.package`, `opendoc_model`, `opendoc_model.units`, `types`, `typing`

Тесты: [test_pdf_model_docx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_model_docx.py#L1)

## src/opendoc_formats/ooxml/pptx_crop.py

Native picture viewport edits, preserving media, SVG companions and effects.

- `read_crop(rectangle: Any) -> od.ImageCrop | None` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_crop.py#L21)
- `contained_crop(crop: od.ImageCrop | None) -> bool` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_crop.py#L33)
- `CropBinding` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_crop.py#L39)
- `mask(self) -> None` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_crop.py#L46)
- `bind_image_crop(native: GeometryBinding, model: od.Block, document: od.DocumentModel) -> CropBinding | None` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_crop.py#L50)
- `project_image_crop(binding: CropBinding) -> bool` — [строка 105](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_crop.py#L105)

Импорты: `__future__`, `copy`, `dataclasses`, `lxml`, `opendoc_formats.ooxml.pptx_source_geometry`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pptx_source_crop.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_crop.py#L1)

## src/opendoc_formats/ooxml/pptx_gradient.py

Bounded native DrawingML gradient hint; visible stops remain authoritative.

- `capture_gradient(fill: Any, palette: dict[str, str], stops: list[dict[str, Any]]) -> dict[str, Any]` — [строка 119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_gradient.py#L119)
- `gradient_xml(stops: object, hint: object) -> Any` — [строка 144](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_gradient.py#L144)

Импорты: `__future__`, `copy`, `lxml`, `opendoc_formats.ooxml.color`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_pptx_background_gradients.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_background_gradients.py#L1)

## src/opendoc_formats/ooxml/pptx_placeholders.py

Shared unambiguous native placeholder ancestry and source frame overrides.

- `placeholder_chain(element: Any, layout: Any, master: Any) -> list[Any]` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_placeholders.py#L25)
- `inherited_source_frame(shape: Any, part: str, graph: Any, roots: Any) -> Any` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_placeholders.py#L53)

Импорты: `__future__`, `copy`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/ooxml/pptx_source_cells.py

Physical PPTX cell/run bindings, retaining native merge topology and caret styles.

- `CellBinding` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_cells.py#L24)
- `text(self) -> str` — [строка 31](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_cells.py#L31)
- `cell_bindings(document: od.DocumentModel, roots: SourceRoots, *, fields: bool=False) -> list[CellBinding]` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_cells.py#L52)
- `apply_cell_text(binding: CellBinding) -> bool` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_cells.py#L124)

Импорты: `__future__`, `copy`, `dataclasses`, `lxml`, `opendoc_formats.ooxml.pptx_source_xml`, `opendoc_formats.ooxml.pptx_table_grid`, `opendoc_formats.ooxml.pptx_text_slots`, `opendoc_formats.ooxml.table_grid`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pptx_source_cells.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_cells.py#L1)

## src/opendoc_formats/ooxml/pptx_source_chart_frame.py

Prove classic chart frame ownership without rebuilding chart or workbook parts.

- `chart_frame(binding: GeometryBinding, document: od.DocumentModel, roots: SourceRoots) -> bool` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_chart_frame.py#L16)

Импорты: `__future__`, `opendoc_formats.ooxml.pptx_source_geometry`, `opendoc_formats.ooxml.pptx_source_xml`, `opendoc_formats.support.cancellation`

Тесты: [test_pptx_source_chart_frame.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_chart_frame.py#L1)

## src/opendoc_formats/ooxml/pptx_source_geometry.py

Invert source DrawingML group frames for native Box edits; no guessed geometry.

- `GeometryBinding` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_geometry.py#L22)
- `geometry_bindings(document: od.DocumentModel, roots: SourceRoots | None=None, *, placeholders: bool=False) -> list[GeometryBinding]` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_geometry.py#L33)
- `project_geometry(binding: GeometryBinding, target: od.Box, *, frame_resize: bool=False) -> bool` — [строка 108](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_geometry.py#L108)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.ooxml.pptx_placeholders`, `opendoc_formats.ooxml.pptx_source_xml`, `opendoc_formats.ooxml.pptx_transforms`, `opendoc_formats.support.cancellation`, `opendoc_model.units`, `typing`

Тесты: [test_pptx_source_chart_frame.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_chart_frame.py#L1)

## src/opendoc_formats/ooxml/pptx_source_table_grid.py

Formats-owned source table dimensions, synchronized with native local extents.

- `TableGridBinding` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_table_grid.py#L16)
- `mask(self) -> None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_table_grid.py#L24)
- `bind_table_grid(geometry: GeometryBinding, model: od.Block) -> TableGridBinding | None` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_table_grid.py#L32)
- `project_table_grid(binding: TableGridBinding) -> bool` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_table_grid.py#L94)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.ooxml.pptx_source_geometry`, `opendoc_formats.ooxml.pptx_table_grid`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/ooxml/pptx_source_text.py

Formats-owned source-text bindings and freshness checks, never a Model codec.

- `source_bindings(document: od.DocumentModel, roots: SourceRoots | None=None, *, structured: bool=False) -> list[tuple[int, int, int, str, Any]]` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_text.py#L21)
- `source_digest(document: od.DocumentModel, *, limits: od.DocumentLimits | None=None, geometry: bool=True, tables: bool=True, table_geometry: bool=False, image_crops: bool=False, structured_text: bool=False, placeholder_geometry: bool=False) -> str` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_text.py#L76)
- `remember_source_text(document: od.DocumentModel, *, limits: od.DocumentLimits | None=None) -> None` — [строка 120](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_text.py#L120)

Импорты: `__future__`, `copy`, `opendoc_formats.errors`, `opendoc_formats.ooxml.pptx_crop`, `opendoc_formats.ooxml.pptx_source_cells`, `opendoc_formats.ooxml.pptx_source_geometry`, `opendoc_formats.ooxml.pptx_source_table_grid`, `opendoc_formats.ooxml.pptx_source_xml`, `opendoc_formats.ooxml.pptx_text_slots`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pptx_logical_grid.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_logical_grid.py#L1), [test_pptx_source_cells.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_cells.py#L1), [test_pptx_source_chart_frame.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_chart_frame.py#L1), [test_pptx_source_crop.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_crop.py#L1), [test_pptx_source_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_geometry.py#L1), [test_pptx_source_placeholders.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_placeholders.py#L1), [test_pptx_source_table_grid.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_table_grid.py#L1), [test_pptx_source_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_text.py#L1), [test_pptx_structured_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_structured_text.py#L1)

## src/opendoc_formats/ooxml/pptx_source_xml.py

Shared bounded source-slide DOMs for native PPTX projections.

- `SourceRoots` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_xml.py#L14)
- `__init__(self, limits: DocumentLimits | None=None) -> None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_xml.py#L15)
- `load(self, graph: PackageGraph, part: str) -> Any` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_source_xml.py#L24)

Импорты: `__future__`, `lxml`, `opendoc_formats.anatomy`, `opendoc_formats.native.docx_package`, `opendoc_model`, `typing`

Тесты: [test_pptx_source_chart_frame.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_chart_frame.py#L1)

## src/opendoc_formats/ooxml/pptx_table_grid.py

Validate physical DrawingML table merge ownership before semantic projection.

- `merge_origins(table: Any) -> set[tuple[int, int]] | None` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_table_grid.py#L12)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/ooxml/pptx_text_slots.py

Shared native text slots; breaks and field caches stay protected structural data.

- `TextSlot` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_text_slots.py#L16)
- `paragraph_slots(paragraph: Any, *, breaks: bool=True, fields: bool=False) -> list[TextSlot] | None` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_text_slots.py#L22)
- `matched_slots(slots: list[TextSlot], content: list[Any]) -> list[Any] | None` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/pptx_text_slots.py#L42)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/ooxml/pptx_transforms.py

Shared finite DrawingML group-coordinate math, owned by Formats.


Импорты: `__future__`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_model.units`, `typing`

## src/opendoc_formats/ooxml/run_position.py

Direct native Word baseline shifts in half-point units.

- `import_run_position(run: Any, properties: Any) -> None` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_position.py#L13)
- `native_position(properties: Mapping[str, Any]) -> int | None` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_position.py#L25)
- `export_run_position(properties: Mapping[str, Any], owner: Any) -> None` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_position.py#L39)

Импорты: `__future__`, `collections.abc`, `docx.oxml`, `typing`

## src/opendoc_formats/ooxml/run_spacing.py

Word character spacing is a signed twip value on rPr, independent of pPr.

- `has_spacing(properties: Mapping[str, Any]) -> bool` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_spacing.py#L23)
- `read_spacing(owner: Any) -> dict[str, Any]` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_spacing.py#L27)
- `spacing_value(properties: Mapping[str, Any]) -> int | None` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_spacing.py#L42)
- `write_spacing(owner: Any, properties: Mapping[str, Any]) -> None` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/run_spacing.py#L52)

Импорты: `__future__`, `collections.abc`, `docx.oxml`, `typing`

Тесты: [test_docx_run_spacing.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_run_spacing.py#L1)

## src/opendoc_formats/ooxml/source_grid.py

Explicit native grid snapshot, bound by a whole-table hidden Word bookmark.

- `capture_source_grid(table: Table) -> None` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/source_grid.py#L20)
- `import_source_grid(source: Any, target: Table) -> None` — [строка 57](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/source_grid.py#L57)
- `export_source_grid(source: Table, target: Any, report: Any, location: str) -> None` — [строка 126](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/source_grid.py#L126)
- `verify_source_grid(package: Any, root: Any, number: int, record: dict) -> None` — [строка 178](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/source_grid.py#L178)

Импорты: `__future__`, `docx.opc.constants`, `docx.opc.packuri`, `docx.opc.part`, `docx.oxml`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`, `uuid`, `xml.etree`

Тесты: [test_docx_source_grid.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_source_grid.py#L1)

## src/opendoc_formats/ooxml/spacing.py

Finite Word line-spacing declarations, separate from their numeric units.

- `common_spacing(properties: Mapping[str, Any], limits: DocumentLimits | None=None) -> LineSpacing | None` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L50)
- `prepare_legacy_spacing_view(owner: Paragraph | TextStyle, limits: DocumentLimits | None=None) -> None` — [строка 63](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L63)
- `default_spacing_owner(root: Any) -> Any` — [строка 81](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L81)
- `native_spacing_supported(node: Any) -> bool` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L106)
- `spacing_needs_patch(properties: Mapping[str, Any]) -> bool` — [строка 116](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L116)
- `import_spacing(properties: MutableMapping[str, Any], formats: list[Any]) -> None` — [строка 120](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L120)
- `import_spacing_nodes(properties: MutableMapping[str, Any], owners: list[Any]) -> None` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L124)
- `export_spacing(properties: Mapping[str, Any], owner: Any, report: Any, location: str, *, limits: DocumentLimits | None=None) -> None` — [строка 155](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/spacing.py#L155)

Импорты: `__future__`, `collections.abc`, `copy`, `docx.oxml`, `lxml`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/table_grid.py

Bounded projection of sparse Model spans onto a native Word table grid.

- `native_grid(table: Table, *, limits: DocumentLimits | None=None) -> tuple[int, list[tuple[int, int, TableCell]]]` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/table_grid.py#L12)

Импорты: `__future__`, `bisect`, `opendoc_formats.support.cancellation`, `opendoc_model`

Тесты: [test_docx_flow_borders.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_flow_borders.py#L1), [test_pptx_logical_grid.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_logical_grid.py#L1), [test_pptx_source_cells.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_source_cells.py#L1)

## src/opendoc_formats/ooxml/table_position.py

Finite page-relative Word table placement and measured native row heights.

- `export_table_position(source: Table, target: Any, report: Any, location: str) -> None` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/table_position.py#L20)
- `import_table_position(source: Any, target: Table) -> None` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/table_position.py#L46)

Импорты: `__future__`, `docx.oxml`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/widths.py

Bridge native preferred widths to the shared model without layout guesses.

- `native_width(value: object, *, cell: bool) -> WidthMeasure | None` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/widths.py#L14)
- `import_width(source: Table | TableCell) -> None` — [строка 58](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/widths.py#L58)
- `export_width(source: Table | TableCell, owner: Any, tag: str) -> None` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/widths.py#L72)

Импорты: `__future__`, `decimal`, `docx.oxml`, `docx.oxml.ns`, `opendoc_formats.errors`, `opendoc_model`, `typing`

## src/opendoc_formats/ooxml/word_color.py

Own direct Word color declarations without flattening the style cascade.

- `color_record(style: TextStyle) -> Any` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/word_color.py#L11)
- `color_needs_patch(style: TextStyle) -> bool` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/word_color.py#L15)
- `default_color_owner(root: Any) -> Any` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/word_color.py#L20)
- `apply_color(owner: Any, style: TextStyle) -> None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/ooxml/word_color.py#L34)

Импорты: `__future__`, `docx.oxml`, `docx.oxml.ns`, `opendoc_model.color`, `opendoc_model.document_model`, `typing`

Тесты: [test_docx_color_spacing.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_color_spacing.py#L1)

## src/opendoc_formats/package_resources.py

Attach explicitly selected native DOCX resources to the official OpenDoc package graph.

- `assemble_docx_package_resources(document: DocumentModel, resource_roles: Mapping[str, DocxResourceRole], *, consume_resources: bool=False, max_bytes: int=128 * 1024 * 1024, cancelled: Cancellation | None=None) -> DocumentModel` — [строка 47](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/package_resources.py#L47)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_package_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_package_resources.py#L1)

## src/opendoc_formats/pdf.py

Public, bounded PDF page access without exposing the optional rendering engine.

- `PdfLimits` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L25)
- `PdfPageInfo` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L46)
- `RenderedPage` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L55)
- `PdfGlyphInfo` — [строка 64](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L64)
- `PdfTextSpan` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L76)
- `text(self) -> str | None` — [строка 90](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L90)
- `PdfPlacedGlyph` — [строка 98](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L98)
- `PdfTextPlacement` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L106)
- `PdfObjectInfo` — [строка 117](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L117)
- `PdfDocument` — [строка 125](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L125)
- `__init__(self, source: Source, *, limits: PdfLimits=PdfLimits(), cancelled: Cancellation | None=None) -> None` — [строка 128](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L128)
- `close(self) -> None` — [строка 168](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L168)
- `closed(self) -> bool` — [строка 176](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L176)
- `page_count(self) -> int` — [строка 185](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L185)
- `object_count(self) -> int` — [строка 190](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L190)
- `trailer(self) -> str` — [строка 199](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L199)
- `repaired(self) -> bool` — [строка 208](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L208)
- `iter_objects(self) -> Iterator[PdfObjectInfo]` — [строка 212](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L212)
- `page_info(self, index: int) -> PdfPageInfo` — [строка 251](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L251)
- `page_text_spans(self, index: int) -> tuple[PdfTextSpan, ...]` — [строка 266](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L266)
- `page_text_placements(self, index: int) -> tuple[PdfTextPlacement, ...]` — [строка 283](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L283)
- `render_page(self, index: int, *, dpi: float | None=None, scale: float | None=None, max_dimension: int | None=None, rotation: float=0) -> RenderedPage` — [строка 316](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf.py#L316)

Импорты: `__future__`, `collections`, `collections.abc`, `contextlib`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.pdf_placements`, `opendoc_formats.native.pdf_text`, `typing`

Тесты: [test_format_audit.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_format_audit.py#L1), [test_office_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_office_access.py#L1), [test_pdf_access.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_access.py#L1), [test_pdf_placements.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_placements.py#L1), [test_pdf_text_spans.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_text_spans.py#L1), [test_text_layout_consumer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_text_layout_consumer.py#L1), [test_pdf_layout_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_bindings.py#L1), [test_pdf_layout_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_budget.py#L1), [test_pdf_paint_matching.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_paint_matching.py#L1), [test_pdf_text_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_layout.py#L1), [test_anatomy.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy.py#L1), [test_pdf_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resource_fonts.py#L1)

## src/opendoc_formats/pdf_font_coordinates.py

Explicit coordinate changes in verified fixed PDF pages.

- `with_pdf_font_coordinates(model: od.DocumentModel, resource_id: str, coordinates: Mapping[str, float], *, frames: PageFrames | None=None, linked_frames: Links | None=None, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> od.DocumentModel` — [строка 254](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_font_coordinates.py#L254)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.fonts.cff2_instance`, `opendoc_formats.native.pdf_fixed`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.readers.pdf_model`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_fixed_flow`, `opendoc_formats.writers.pdf_fixed_frames`, `opendoc_formats.writers.pdf_fixed_paints`, `opendoc_formats.writers.pdf_fixed_wrap`, `opendoc_formats.writers.pdf_neutral`, `opendoc_formats.writers.pdf_writer`, `typing`

Тесты: [test_pdf_frame_wrap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_frame_wrap.py#L1), [test_pdf_linked_frames.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_linked_frames.py#L1), [test_pdf_neutral_cff.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral_cff.py#L1)

## src/opendoc_formats/pdf_graphics.py

Validate adapter-owned native PDF paint evidence before a target projection.

- `glyph_digest(glyphs: Any) -> str` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L11)
- `text_group_candidate(evidence: Any) -> bool` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L21)
- `finite_number(value: Any) -> float` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L36)
- `paint_clips(evidence: dict[str, Any], sequence: int, kinds: set[str], *, compositing: bool=False) -> tuple[dict[str, Any], list[dict[str, Any]]]` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L42)
- `rectangle_points(clip: dict[str, Any]) -> list[tuple[float, float]] | None` — [строка 103](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L103)
- `axis_rectangle(points: list[tuple[float, float]], *, tolerance: float=0.0001) -> list[float] | None` — [строка 112](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L112)
- `contains(bounds: list[float], inner: list[float]) -> bool` — [строка 131](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_graphics.py#L131)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/pdf_outline.py

Bridge inert native PDF outlines to the shared Model contract.

- `recover_outline_owners(pdf: Any, rows: list[Any]) -> None` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_outline.py#L23)
- `import_pdf_outline(document: DocumentModel, *, pdf: Any=None, source: str='', limits: DocumentLimits | None=None) -> None` — [строка 77](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_outline.py#L77)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.pdf_page_geometry`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_pdf_interactive.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_interactive.py#L1)

## src/opendoc_formats/pdf_page_geometry.py

Native PDF regions in the shared top-down source coordinate contract.

- `native_xyz_destination(pdf: Any, xref: int) -> tuple[int, float | None, float | None, float | None] | None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_page_geometry.py#L15)
- `read_page_geometry(page: Any, identifier: str) -> DocumentPage` — [строка 28](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_page_geometry.py#L28)
- `apply_page_geometry(page: Any, geometry: PageGeometry, source_origin: tuple[float, float]) -> tuple[float, float]` — [строка 51](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_page_geometry.py#L51)
- `translate_generated_links(pdf: Any, placements: dict[int, tuple[float, float]], links: dict[int, list[int]]) -> None` — [строка 80](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pdf_page_geometry.py#L80)

Импорты: `__future__`, `opendoc_model`, `typing`

## src/opendoc_formats/pptx_profile.py

Explicit PPTX policy: generated slides or bound source text edits.

- `PptxProfile` — [строка 7](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/pptx_profile.py#L7)

Импорты: `dataclasses`

## src/opendoc_formats/readers/__init__.py

Optional backends are imported only when selected.


Импорты: отсутствуют

## src/opendoc_formats/readers/_djvu_text.py

Bounded external DjVu text extraction, using only the standard library.

- `extract_djvu_text(path: str | Path, *, timeout: float, max_output_bytes: int, cancelled: Callable[[], bool] | None) -> Text` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/_djvu_text.py#L20)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.support.text_diagnostics`, `opendoc_formats.types`, `opendoc_model`, `pathlib`, `typing`

## src/opendoc_formats/readers/_txt_model.py

Plain-text input without application types or optional dependencies.

- `read_txt_model(path: str | Path, *, profile: TextProfile | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/_txt_model.py#L14)

Импорты: `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_formats.text_profile`, `opendoc_model`, `pathlib`

## src/opendoc_formats/readers/css_selectors.py

Shared bounded selectors for static HTML and EPUB CSS.

- `parse_selector(selector: str, *, compound: re.Pattern[str]=SIMPLE_SELECTOR) -> tuple[Selector, Specificity] | None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/css_selectors.py#L24)
- `matches_selector(node: Any, selector: Selector, cancelled: Callable[[], bool] | None) -> bool` — [строка 38](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/css_selectors.py#L38)

Импорты: `collections.abc`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/readers/docx.py

DOCX readers for extracted text and editable OpenDoc documents.

- `read_docx(path: Union[str, Path], *, include_tables: bool=True, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx.py#L42)
- `read_docx_model(path: Union[str, Path], *, mode: ConversionMode=ConversionMode.BALANCED, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 115](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx.py#L115)

Импорты: `__future__`, `collections.abc`, `docx`, `docx.oxml.ns`, `docx.oxml.table`, `docx.oxml.text.paragraph`, `docx.table`, `docx.text.paragraph`, `lxml`, `opendoc_formats.docx`, `opendoc_formats.native.common`, `opendoc_formats.native.docx_package`, `opendoc_formats.ooxml.docx_defaults`, `opendoc_formats.ooxml.docx_whitespace`, `opendoc_formats.ooxml.orphans`, `opendoc_formats.ooxml.package`, `opendoc_formats.readers.docx_diagnostics`, `opendoc_formats.readers.docx_features`, `opendoc_formats.readers.docx_fonts`, `opendoc_formats.readers.docx_groups`, `opendoc_formats.readers.docx_section`, `opendoc_formats.readers.docx_style`, `opendoc_formats.readers.docx_table`, `opendoc_formats.readers.docx_text`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.types`, `opendoc_model`, `opendoc_model.document_model`, `opendoc_model.units`, `pathlib`, `typing`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_format_audit.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_format_audit.py#L1), [test_docx_layout_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_layout_roundtrip.py#L1), [test_docx_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_model.py#L1), [test_docx_typed_widths.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_typed_widths.py#L1), [test_docx_whitespace.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_whitespace.py#L1), [test_anatomy_opc.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_opc.py#L1), [test_full_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_full_contract.py#L1), [test_opc_orphans.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_opc_orphans.py#L1), [test_docx_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_writer.py#L1), [test_html_normalize.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_normalize.py#L1), [test_pdf_flow_pagination.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_flow_pagination.py#L1)

## src/opendoc_formats/readers/docx_diagnostics.py

Evidence-based partial preservation assessment of advanced DOCX objects.

- `attach_docx_diagnostics(document: Any, model: DocumentModel, source: Path, *, limits: DocumentLimits | None=None) -> None` — [строка 125](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_diagnostics.py#L125)

Импорты: `__future__`, `collections`, `dataclasses`, `lxml`, `opendoc_formats.ooxml.borders`, `opendoc_formats.ooxml.docx_whitespace`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.orphans`, `opendoc_formats.ooxml.page_geometry`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.ooxml.positioned_text`, `opendoc_formats.ooxml.spacing`, `opendoc_formats.readers.docx_features`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_docx_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_diagnostics.py#L1)

## src/opendoc_formats/readers/docx_drawing.py

DOCX drawing importer for raster/vector resources and anchor geometry.

- `read_run_images(run: Any, model: DocumentModel) -> list[Image]` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_drawing.py#L26)
- `read_run_vml_colors(run: Any) -> tuple[list[dict[str, Any]], list[str]]` — [строка 83](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_drawing.py#L83)

Импорты: `__future__`, `docx.oxml.ns`, `lxml`, `opendoc_formats.ooxml.color`, `opendoc_formats.readers.docx_groups`, `opendoc_formats.readers.docx_style`, `opendoc_formats.readers.svg_color`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `opendoc_model.units`, `pathlib`, `typing`

## src/opendoc_formats/readers/docx_features.py

Inventory advanced DOCX features and their preservation level.

- `inspect_docx_features(document: Any) -> dict[str, Any]` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_features.py#L29)

Импорты: `__future__`, `collections`, `docx.opc.constants`, `functools`, `itertools`, `lxml`, `opendoc_formats.ooxml.package`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_docx_relationship_profiles.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_relationship_profiles.py#L1)

## src/opendoc_formats/readers/docx_fonts.py

Decode document-owned Word font programs into bounded Model resources.

- `read_embedded_fonts(document: object, *, limits: DocumentLimits | None=None) -> dict[str, Resource]` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_fonts.py#L15)
- `attach_font_references(model: DocumentModel, *, limits: DocumentLimits | None=None) -> None` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_fonts.py#L55)

Импорты: `__future__`, `docx.opc.constants`, `lxml`, `opendoc_formats.fonts.docx_embedding`, `opendoc_formats.support.cancellation`, `opendoc_model`, `uuid`

## src/opendoc_formats/readers/docx_groups.py

Parse native Word groups into editable official vector paths and groups.

- `stage_groups(run: Any, model: DocumentModel) -> list[Image]` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_groups.py#L44)
- `attach_groups(model: DocumentModel, *, limits: DocumentLimits | None) -> None` — [строка 80](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_groups.py#L80)
- `parse_group(drawing: Any, identifier: str, node_id: str, *, limits: DocumentLimits | None) -> VectorScene` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_groups.py#L95)

Импорты: `__future__`, `dataclasses`, `lxml`, `opendoc_formats.ooxml.group_geometry`, `opendoc_formats.readers.docx_drawing`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

## src/opendoc_formats/readers/docx_notes.py

Чтение ссылок на сноски из текстовых runs DOCX.

- `append_note_references(content: list[Any], run: Any, style: TextStyle) -> None` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_notes.py#L12)

Импорты: `__future__`, `docx.oxml.ns`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/docx_section.py

DOCX section importer for page geometry and running content.

- `read_section(source: Any, blocks: list[Block], model: DocumentModel, section_index: int, read_blocks: BlockReader, *, odd_and_even_pages: bool, section_present: bool=True) -> Section` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_section.py#L13)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.ooxml.page_geometry`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/docx_style.py

DOCX style resolver for inheritance, themes, defaults, and numbering.

- `read_document_styles(document: Any, model: DocumentModel | None=None) -> dict[str, TextStyle]` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_style.py#L16)
- `read_document_defaults(document: Any, model: DocumentModel) -> TextStyle | None` — [строка 38](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_style.py#L38)
- `read_run_style(run: Any, paragraph: Any, model: DocumentModel | None=None) -> TextStyle` — [строка 91](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_style.py#L91)
- `read_paragraph_properties(paragraph: Any) -> dict[str, Any]` — [строка 138](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_style.py#L138)
- `document_theme_colors(model: DocumentModel) -> dict[str, str]` — [строка 182](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_style.py#L182)

Импорты: `__future__`, `docx.enum.style`, `docx.oxml.ns`, `lxml`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.package`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.ooxml.run_spacing`, `opendoc_formats.ooxml.spacing`, `opendoc_formats.support.cancellation`, `opendoc_model.color`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/docx_table.py

DOCX table importer for spans, geometry, fills, margins, and styles.

- `read_table(table: Any, model: DocumentModel, read_blocks: BlockReader) -> Table` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_table.py#L18)

Импорты: `__future__`, `collections.abc`, `docx.oxml.ns`, `docx.table`, `lxml`, `opendoc_formats.ooxml.borders`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.merged_cell_borders`, `opendoc_formats.ooxml.source_grid`, `opendoc_formats.ooxml.table_position`, `opendoc_formats.ooxml.widths`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/docx_text.py

Чтение абзацев и строчного содержимого DOCX.

- `read_paragraph(paragraph: Any, model: DocumentModel) -> Paragraph` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_text.py#L17)
- `read_block_ooxml(element: Any) -> Paragraph` — [строка 117](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/docx_text.py#L117)

Импорты: `__future__`, `docx.oxml.ns`, `docx.text.hyperlink`, `docx.text.run`, `lxml`, `opendoc_formats.ooxml.docx_whitespace`, `opendoc_formats.ooxml.headings`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.paragraph_frame`, `opendoc_formats.ooxml.positioned_text`, `opendoc_formats.ooxml.run_position`, `opendoc_formats.readers.docx_drawing`, `opendoc_formats.readers.docx_notes`, `opendoc_formats.readers.docx_style`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/epub.py

EPUB → Text.

- `read_epub(path: Union[str, Path], *, backend: str='native', include_nonlinear: bool=False, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub.py#L20)
- `read_epub_model(path: Union[str, Path], *, backend: str='native', include_nonlinear: bool=False, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> od.DocumentModel` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub.py#L37)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.readers.epub_model`, `opendoc_formats.readers.epub_package`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.document_adapters`, `opendoc_formats.types`, `pathlib`, `typing`

Тесты: [test_epub_interactive_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_interactive_diagnostics.py#L1), [test_epub_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_model.py#L1), [test_epub_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_package.py#L1), [test_epub_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_text.py#L1), [test_epub_uri_binding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_uri_binding.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1), [test_text_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_diagnostics.py#L1)

## src/opendoc_formats/readers/epub_anchors.py

Import-local EPUB source identities; this is not a Model transport or general ID codec.

- `EpubAnchors` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_anchors.py#L15)
- `__init__(self, maximum: int, cancelled: Callable[[], bool] | None=None, *, root_directory: str='') -> None` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_anchors.py#L16)
- `begin_chapter(self, chapter: str) -> None` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_anchors.py#L29)
- `get(self, chapter: str, fragment: str='') -> str` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_anchors.py#L36)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_model`

Тесты: [test_epub_anchor_identity.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_anchor_identity.py#L1)

## src/opendoc_formats/readers/epub_diagnostics.py

Located, partial EPUB preservation assessment using the OpenDoc contract.

- `EpubDiagnostics` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L36)
- `__init__(self, source: Path, root_directory: str='', resources: dict[str, Resource] | None=None, *, source_chapters: dict[str, bytes] | None=None, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> None` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L37)
- `claim_table_cell(self, part: str) -> None` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L61)
- `retain_chapter(self, part: str) -> str | None` — [строка 70](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L70)
- `checkpoint(self) -> None` — [строка 93](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L93)
- `lost(self, feature: str, reason: str, message: str, part: str, node: Any=None, *, measurement: dict[str, Any] | None=None, attribute: str | None=None) -> None` — [строка 96](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L96)
- `opaque(self, feature: str, reason: str, message: str, part: str, resource_id: str, node: Any=None) -> None` — [строка 101](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L101)
- `internal_link(self, target: str, part: str, node: Any) -> None` — [строка 149](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L149)
- `bind_mathml_anchors(self, root: Any, part: str) -> bool` — [строка 157](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L157)
- `bind_embedded_anchors(self, root: Any, part: str) -> dict[str, str]` — [строка 166](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L166)
- `attach(self, document: DocumentModel, *, limits: DocumentLimits | None=None) -> None` — [строка 213](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L213)
- `chapter(self, body: Any, part: str, blocks: set[str]) -> None` — [строка 226](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_diagnostics.py#L226)

Импорты: `__future__`, `collections`, `collections.abc`, `itertools`, `opendoc_formats.readers.epub_anchors`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.mathml`, `opendoc_model`, `pathlib`, `typing`, `urllib.parse`

Тесты: [test_epub_compound_source.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_compound_source.py#L1), [test_epub_diagnostic_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_diagnostic_limits.py#L1), [test_epub_interactive_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_interactive_diagnostics.py#L1), [test_epub_uri_binding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_uri_binding.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1)

## src/opendoc_formats/readers/epub_model.py

Rich EPUB spine importer with links, media, and a small deterministic CSS cascade.

- `read_epub_model(path: str | Path, *, backend: str='native', include_nonlinear: bool=False, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_model.py#L72)

Импорты: `__future__`, `collections.abc`, `math`, `opendoc_formats.native.epub`, `opendoc_formats.readers.css_selectors`, `opendoc_formats.readers.epub_anchors`, `opendoc_formats.readers.epub_diagnostics`, `opendoc_formats.readers.epub_package`, `opendoc_formats.readers.epub_xhtml`, `opendoc_formats.readers.html_fonts`, `opendoc_formats.readers.html_resources`, `opendoc_formats.readers.svg_color`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.inline_svg`, `opendoc_model.document_model`, `pathlib`, `typing`, `urllib.parse`

Тесты: [test_epub_anchor_identity.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_anchor_identity.py#L1), [test_epub_diagnostic_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_diagnostic_limits.py#L1), [test_epub_interactive_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_interactive_diagnostics.py#L1), [test_epub_parser_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_parser_limits.py#L1), [test_epub_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_structure.py#L1), [test_epub_uri_binding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_uri_binding.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1), [test_source_coverage.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_source_coverage.py#L1)

## src/opendoc_formats/readers/epub_package.py

Original, bounded EPUB container reader; no network or XML entity expansion.

- `EpubItem` — [строка 31](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_package.py#L31)
- `EpubPackage` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_package.py#L40)
- `read_epub_metadata(path: str | Path, *, cancelled: Callable[[], bool] | None=None) -> dict[str, tuple[str, ...]]` — [строка 202](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_package.py#L202)
- `read_epub_package(path: str | Path, *, cancelled: Callable[[], bool] | None=None) -> EpubPackage` — [строка 210](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_package.py#L210)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.epub_metadata`, `opendoc_formats.errors`, `opendoc_formats.native.epub`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `pathlib`, `urllib.parse`, `xml.parsers`

Тесты: [test_epub_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_package.py#L1), [test_epub_parser_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_parser_limits.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1), [test_anatomy_epub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_epub.py#L1), [test_epub_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_epub_writer.py#L1)

## src/opendoc_formats/readers/epub_xhtml.py

Strict XHTML tree and compatibility recovery for EPUB chapters.

- `XhtmlTag` — [строка 45](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L45)
- `__init__(self, element: ET.Element, cancelled: Callable[[], bool] | None, positions: dict[ET.Element, tuple[int, int]], parent: XhtmlTag | None=None) -> None` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L48)
- `body(self) -> XhtmlTag | None` — [строка 67](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L67)
- `parents(self) -> Iterator[XhtmlTag]` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L71)
- `previous_siblings(self) -> Iterator[XhtmlTag | str]` — [строка 78](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L78)
- `next_siblings(self) -> Iterator[XhtmlTag | str]` — [строка 84](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L84)
- `get(self, name: str, default: str | list[str] | None=None) -> str | list[str] | None` — [строка 92](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L92)
- `has_attr(self, name: str) -> bool` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L95)
- `find_all(self, names: str | Collection[str] | Literal[True], *, recursive: bool=True, href: bool=False) -> Iterator[XhtmlTag]` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L106)
- `find(self, names: str | Collection[str], *, recursive: bool=True) -> XhtmlTag | None` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L113)
- `find_parents(self, names: str | Collection[str]) -> list[XhtmlTag]` — [строка 116](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L116)
- `find_parent(self, names: str | Collection[str]) -> XhtmlTag | None` — [строка 119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L119)
- `get_text(self) -> str` — [строка 122](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L122)
- `parse_xhtml(payload: bytes, *, cancelled: Callable[[], bool] | None=None) -> XhtmlTag` — [строка 135](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L135)
- `parse_chapter(payload: bytes, *, cancelled: Callable[[], bool] | None=None) -> XhtmlTag | BeautifulSoup` — [строка 331](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/epub_xhtml.py#L331)

Импорты: `__future__`, `bisect`, `bs4`, `codecs`, `collections.abc`, `copy`, `html.entities`, `html.parser`, `opendoc_formats.errors`, `opendoc_formats.readers.epub_package`, `opendoc_formats.support.cancellation`, `typing`, `xml.etree`, `xml.parsers.expat`

Тесты: [test_epub_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_text.py#L1)

## src/opendoc_formats/readers/fix_encoding.py

- `fix_encoding(file_path: str | Path, output_path: str | Path | None=None) -> str` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/fix_encoding.py#L19)

Импорты: `opendoc_formats.errors`, `opendoc_formats.support.io`, `pathlib`

Тесты: [test_fix_encoding.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_fix_encoding.py#L1), [test_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_text.py#L1)

## src/opendoc_formats/readers/html.py

Static HTML to editable document blocks, without browser or network execution.

- `read_html_model(path: str | Path, *, resource_root: str | Path | None=None, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L40)
- `HtmlReader` — [строка 86](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L86)
- `__init__(self, soup: Any, source: Path, resource_root: str | Path | None, *, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> None` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L87)
- `semantic_id(self) -> str` — [строка 105](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L105)
- `language(node: Any) -> str | None` — [строка 114](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L114)
- `blocks(self, root: Any) -> list[od.Block]` — [строка 120](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L120)
- `link(self, href: str | None) -> str | None` — [строка 255](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L255)
- `list_blocks(self, node: Any) -> list[od.Block]` — [строка 263](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L263)
- `table(self, node: Any) -> od.Table` — [строка 297](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html.py#L297)

Импорты: `__future__`, `bs4`, `collections`, `collections.abc`, `opendoc_formats.html_tables`, `opendoc_formats.readers.html_css`, `opendoc_formats.readers.html_diagnostics`, `opendoc_formats.readers.html_fonts`, `opendoc_formats.readers.html_resources`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`, `urllib.parse`

Тесты: [test_html_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_fonts.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1), [test_html_reader.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_html_reader.py#L1)

## src/opendoc_formats/readers/html_css.py

Bounded static CSS cascade; unsupported syntax is never silently accepted.

- `Cascade` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_css.py#L72)
- `__init__(self, soup: Any, warn: Callable[..., None], *, fonts: FontFaces, cancelled: Callable[[], bool] | None=None) -> None` — [строка 73](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_css.py#L73)
- `declarations(self, raw: Any, warn: Callable[..., None] | None=None) -> list[tuple[str, str, bool]]` — [строка 261](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_css.py#L261)
- `style(self, node: Any) -> dict[str, str]` — [строка 297](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_css.py#L297)
- `matches(self, node: Any, selector: Selector) -> bool` — [строка 362](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_css.py#L362)
- `text_style(self, css: dict[str, str], node: Any=None) -> od.TextStyle` — [строка 365](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_css.py#L365)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.native.common`, `opendoc_formats.readers.css_selectors`, `opendoc_formats.readers.html_fonts`, `opendoc_formats.readers.svg_color`, `opendoc_formats.support.cancellation`, `opendoc_model`, `types`, `typing`

Тесты: [test_html_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_fonts.py#L1), [test_html_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_model.py#L1)

## src/opendoc_formats/readers/html_diagnostics.py

Resolve source-node diagnostics to stable, JSON-persisted imported blocks.

- `HtmlDiagnostics` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L16)
- `__init__(self, *, cancelled: Callable[[], bool] | None=None) -> None` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L17)
- `at(self, node: Any) -> Iterator[None]` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L25)
- `warn(self, feature: str, message: str, node: Any=None) -> None` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L33)
- `bind(self, block: od.Block, root: Any, nodes: Iterable[Any]=()) -> None` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L39)
- `resolve(self, node: Any) -> str` — [строка 60](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L60)
- `finish(self) -> dict[str, Any]` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L79)
- `attach(self, document: od.DocumentModel, source: Path, data: bytes, *, limits: od.DocumentLimits | None=None) -> None` — [строка 99](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_diagnostics.py#L99)

Импорты: `__future__`, `collections.abc`, `contextlib`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_html_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_diagnostics.py#L1), [test_web_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_web_import_cancellation.py#L1)

## src/opendoc_formats/readers/html_fonts.py

Inert, bounded data-URI font-face bindings for the static HTML profile.

- `simple_font_face(block: str, *, allow_local: bool=False) -> tuple[str, str, str, str] | None` — [строка 38](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L38)
- `FontFaces` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L71)
- `__init__(self, resources: dict[str, Resource], warn: Callable[..., None], *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> None` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L72)
- `read(self, rule: Any, node: Any) -> None` — [строка 82](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L82)
- `read_simple(self, face: tuple[str, str, str, str], node: Any) -> None` — [строка 143](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L143)
- `read_local(self, face: tuple[str, str, str, str], resource: Resource | None, node: Any) -> None` — [строка 149](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L149)
- `bind(self, style: TextStyle, node: Any) -> None` — [строка 228](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_fonts.py#L228)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.sfnt`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

## src/opendoc_formats/readers/html_resources.py

Embedded HTML resources with explicit opt-in for a bounded local directory.

- `clean_xml(value: str, kind: str, warn: Callable[..., None], *, cancelled: Callable[[], bool] | None=None) -> str | None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_resources.py#L24)
- `Resources` — [строка 72](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_resources.py#L72)
- `__init__(self, warn: Callable[..., None], root: str | Path | None=None, *, cancelled: Callable[[], bool] | None=None) -> None` — [строка 73](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_resources.py#L73)
- `image(self, src: str, alt: str='') -> od.Image | None` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_resources.py#L79)
- `svg(self, xml: str, alt: str='') -> od.Image | None` — [строка 119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_resources.py#L119)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `urllib.parse`

Тесты: [test_epub_structure.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_structure.py#L1)

## src/opendoc_formats/readers/html_text.py

Lazy public HTML readers.

- `read_html_model(path: str | Path, *, resource_root: str | Path | None=None, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> od.DocumentModel` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_text.py#L16)
- `read_html(path: str | Path, *, limits: od.DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/html_text.py#L23)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.readers.html`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.document_adapters`, `opendoc_formats.support.text_diagnostics`, `opendoc_formats.types`, `pathlib`

Тесты: [test_html_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_diagnostics.py#L1), [test_html_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_html_model.py#L1), [test_text_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_diagnostics.py#L1), [test_text_projection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_projection.py#L1), [test_html_normalize.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_normalize.py#L1)

## src/opendoc_formats/readers/latex.py

- `docx_to_latex(input_path: str | Path, output_path: str | Path | None=None, doc_type: str='manuscript') -> str` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/latex.py#L52)
- `docx_to_latex_pandoc(input_path: str | Path, output_path: str | Path, doc_type: str='manuscript') -> str` — [строка 116](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/latex.py#L116)

Импорты: `__future__`, `docx`, `docx.enum.text`, `opendoc_formats.errors`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.io`, `opendoc_formats.support.latex`, `pathlib`, `typing`

Тесты: [test_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_text.py#L1), [test_latex.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex.py#L1)

## src/opendoc_formats/readers/pdf.py

Текстовый ридер с цепочкой fallback-движков.

- `read_pdf_geometry(path: str | Path, *, cancelled: Callable[[], bool] | None=None) -> PdfGeometryDocument` — [строка 118](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf.py#L118)
- `read_pdf(path: str, *, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf.py#L124)
- `get_pdf_info(path: str) -> dict[str, str]` — [строка 169](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf.py#L169)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_semantic`, `opendoc_formats.support.backends`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.pdf_probe`, `opendoc_formats.support.text_diagnostics`, `opendoc_formats.types`, `opendoc_model`, `pathlib`, `pypdf`, `typing`

Тесты: [test_pdf_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_geometry.py#L1), [test_pdf_ocr_merge.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_ocr_merge.py#L1), [test_pdf_probe.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_pdf_probe.py#L1)

## src/opendoc_formats/readers/pdf_classify.py

Семантическая классификация геометрических блоков PDF.

- `PdfSemanticClassification` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_classify.py#L23)
- `repeated_margin_roles(document: PdfGeometryDocument) -> dict[tuple[int, int], str]` — [строка 30](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_classify.py#L30)
- `classify_text_block(block: PdfTextBlockGeometry, page: PdfPageGeometry, *, repeated_role: str | None=None) -> PdfSemanticClassification` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_classify.py#L50)

Импорты: `__future__`, `collections`, `dataclasses`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.types`

## src/opendoc_formats/readers/pdf_composition_policy.py

Conservative native-dictionary audit for the finite RGB compositor profile.

- `unsupported_policy(document: Any, limits: DocumentLimits) -> str | None` — [строка 10](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_composition_policy.py#L10)

Импорты: `__future__`, `opendoc_model`, `typing`

## src/opendoc_formats/readers/pdf_content.py

Disposable native content view without interactive appearances or stale caches.

- `content_only_pdf(path: str | Path, *, cancelled: Callable[[], bool] | None=None) -> Iterator[Any]` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_content.py#L16)

Импорты: `__future__`, `collections.abc`, `contextlib`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

## src/opendoc_formats/readers/pdf_diagnostics.py

Located PDF import uncertainty, recorded without classifying warning prose.

- `append_pdf_warning(warnings: list[str], records: list[PreservationRecord] | None, issue: DiagnosticIssue, provenance: Provenance, state: PreservationState=PreservationState.OPAQUE) -> None` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_diagnostics.py#L27)
- `bind_warning_records(records: Sequence[PreservationRecord], offset: int=0, *, cancelled: Callable[[], bool] | None=None) -> list[PreservationRecord]` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_diagnostics.py#L39)
- `collect_pdf_diagnostics(path: str | Path | None, mode: str, geometry: PdfGeometryDocument, pages: Sequence[OcrPageResult] | None, failures: Sequence[tuple[str, str, int]], *, cancelled: Callable[[], bool] | None=None) -> list[PreservationRecord]` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_diagnostics.py#L53)
- `attach_pdf_diagnostics(document: DocumentModel, path: str | Path, mode: str, geometry: PdfGeometryDocument, pages: Sequence[OcrPageResult] | None, failures: Sequence[tuple[str, str, int]], *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> None` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_diagnostics.py#L87)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_ocr_types`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`

Тесты: [test_pdf_resource_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_resource_diagnostics.py#L1)

## src/opendoc_formats/readers/pdf_fields.py

Bounded AcroForm tree audit independent of widget appearance extraction.

- `canonical_field_names(pdf: Any) -> set[str]` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_fields.py#L25)
- `audit_field_tree(pdf: Any, widgets: set[int], record: Callable[..., None]) -> None` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_fields.py#L71)

Импорты: `__future__`, `collections.abc`, `opendoc_model`, `typing`

Тесты: [test_pdf_field_tree.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_field_tree.py#L1)

## src/opendoc_formats/readers/pdf_font_bindings.py

Bind painted glyph origins to actual native font bytes, never family guesses.

- `font_program_inventory(resource: Resource, budget: DocumentLimits, cancelled: Callable[[], bool] | None) -> SfntInventory | None` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_font_bindings.py#L20)
- `font_program_candidates(resources: dict[str, Resource], budget: DocumentLimits, cancelled: Callable[[], bool] | None) -> dict[str, list[str]]` — [строка 60](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_font_bindings.py#L60)
- `painted_font_programs(page: Any, resources: dict[str, Resource], origins: set[tuple[float, float]], *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> ProgramBindings` — [строка 81](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_font_bindings.py#L81)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_placements`, `opendoc_formats.native.sfnt`, `opendoc_formats.pdf`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_pdf_font_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_font_bindings.py#L1)

## src/opendoc_formats/readers/pdf_fonts.py

Preserve embedded PDF font programs as bounded public Model resources.

- `extract_pdf_fonts(path: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> dict[str, Resource]` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_fonts.py#L13)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`

## src/opendoc_formats/readers/pdf_geometry.py

Геометрический слой импорта PDF без семантических эвристик.

- `PdfSpanGeometry` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L22)
- `PdfLineGeometry` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L35)
- `text(self) -> str` — [строка 43](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L43)
- `PdfTextBlockGeometry` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L48)
- `text(self) -> str` — [строка 54](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L54)
- `PdfImageGeometry` — [строка 59](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L59)
- `PdfTableCellGeometry` — [строка 69](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L69)
- `PdfTableGeometry` — [строка 77](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L77)
- `text(self) -> str` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L87)
- `row_count(self) -> int` — [строка 91](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L91)
- `column_count(self) -> int` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L95)
- `PdfPageGeometry` — [строка 100](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L100)
- `content_size(self) -> tuple[float, float]` — [строка 110](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L110)
- `PdfGeometryDocument` — [строка 118](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L118)
- `extract_pdf_geometry(path: str | Path, *, exclude_interactions: bool=False, cancelled: Callable[[], bool] | None=None) -> PdfGeometryDocument` — [строка 126](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L126)
- `measured_spans(raw: dict[str, Any]) -> list[dict[str, Any]]` — [строка 518](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L518)
- `script_spans(raw: dict[str, Any]) -> list[dict[str, Any]] | None` — [строка 527](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_geometry.py#L527)

Импорты: `__future__`, `bisect`, `collections.abc`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.readers.pdf_content`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `statistics`, `typing`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_pdf_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_geometry.py#L1), [test_pdf_images.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_images.py#L1), [test_pdf_ocr_merge.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_ocr_merge.py#L1), [test_pdf_table_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_table_diagnostics.py#L1)

## src/opendoc_formats/readers/pdf_graphics_state.py

Bounded native PDF paint states, including Form XObject clip/group scopes.

- `native_paint_states(page: Any, *, limits: DocumentLimits | None=None) -> dict` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_graphics_state.py#L15)

Импорты: `__future__`, `opendoc_formats.readers.pdf_composition_policy`, `opendoc_formats.readers.pdf_scopes`, `opendoc_model`, `typing`

Тесты: [test_pdf_docx_graphics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_graphics.py#L1)

## src/opendoc_formats/readers/pdf_image_alpha.py

Combine straight PDF image samples and a soft mask without alpha roundoff.

- `straight_alpha_png(image: bytes, mask: bytes) -> bytes` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_image_alpha.py#L11)

Импорты: `__future__`, `opendoc_formats.errors`

Тесты: [test_pdf_docx_complex.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_complex.py#L1)

## src/opendoc_formats/readers/pdf_image_clips.py

Read a bounded single-image quadrilateral clip profile, without executing content.

- `image_clip_profiles(page: Any) -> list[tuple[int, tuple[float, ...], tuple[float, ...], ImageCrop]]` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_image_clips.py#L21)
- `clipped_image_placement(info: dict[str, Any], profiles: list[tuple[int, tuple[float, ...], tuple[float, ...], ImageCrop]]) -> tuple[tuple[float, ...], tuple[float, ...], ImageCrop] | None` — [строка 89](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_image_clips.py#L89)

Импорты: `__future__`, `opendoc_model`, `typing`

## src/opendoc_formats/readers/pdf_images.py

Extract raster images and vector drawings from PDF pages.

- `ExtractedPdfImage` — [строка 41](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L41)
- `media_type(self) -> str` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L61)
- `PdfVectorDrawing` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L79)
- `is_path(self) -> bool` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L106)
- `extract_pdf_images(path: str | Path, *, cancelled: Callable[[], bool] | None=None, diagnostics: list[PreservationRecord] | None=None) -> tuple[list[ExtractedPdfImage], list[str]]` — [строка 128](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L128)
- `extract_pdf_vector_drawings(path: str | Path, *, cancelled: Callable[[], bool] | None=None, diagnostics: list[PreservationRecord] | None=None) -> tuple[list[PdfVectorDrawing], list[str]]` — [строка 227](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L227)
- `enrich_geometry_with_images(geometry: PdfGeometryDocument, images: list[ExtractedPdfImage] | None=None, vector_drawings: list[PdfVectorDrawing] | None=None, *, cancelled: Callable[[], bool] | None=None) -> PdfGeometryDocument` — [строка 345](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_images.py#L345)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.readers.pdf_content`, `opendoc_formats.readers.pdf_diagnostics`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_image_alpha`, `opendoc_formats.readers.pdf_image_clips`, `opendoc_formats.support.cancellation`, `opendoc_model`, `opendoc_model.color`, `pathlib`, `typing`

Тесты: [test_format_audit.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_format_audit.py#L1), [test_pdf_images.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_images.py#L1)

## src/opendoc_formats/readers/pdf_interactive.py

Finite PDF interaction profile; actions are inert data, never executed.

- `attach_pdf_interactions(model: DocumentModel, source: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None, fixed_layout: bool=False) -> None` — [строка 70](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_interactive.py#L70)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_fixed`, `opendoc_formats.native.pdf_fixed_navigation`, `opendoc_formats.native.pdf_structure`, `opendoc_formats.pdf_graphics`, `opendoc_formats.pdf_outline`, `opendoc_formats.pdf_page_geometry`, `opendoc_formats.readers.pdf_fields`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

## src/opendoc_formats/readers/pdf_layout.py

Детерминированный порядок чтения для геометрических блоков PDF.

- `PdfOrderedBlock` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout.py#L13)
- `PdfPageReadingOrder` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout.py#L20)
- `analyze_page_reading_order(page: PdfPageGeometry) -> PdfPageReadingOrder` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout.py#L26)
- `analyze_reading_order(blocks: list[PdfPositionedBlock], page_width: float) -> PdfPageReadingOrder` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout.py#L32)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.readers.pdf_geometry`

## src/opendoc_formats/readers/pdf_layout_bindings.py

Exact source-observed Unicode groups to logical ranges; never reading-order inference.

- `LogicalBindings` — [строка 64](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout_bindings.py#L64)
- `__init__(self, document: DocumentModel, integration: IntegrationModel, budget: DocumentLimits, cancelled: Callable[[], bool] | None) -> None` — [строка 65](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout_bindings.py#L65)
- `read_source_styles(self, page: Any, engine: Any) -> None` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout_bindings.py#L113)
- `bind(self, layout: TextLayout, observation: PdfTextPlacement) -> TextLayout` — [строка 136](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_layout_bindings.py#L136)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.pdf`, `opendoc_formats.readers.pdf_styles`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_pdf_layout_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_bindings.py#L1), [test_pdf_layout_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_budget.py#L1)

## src/opendoc_formats/readers/pdf_model.py

PDF → модель OpenDoc: геометрия, семантические блоки и внедряемый OCR.

- `read_pdf_model(*, path: str | Path, use_ocr: bool=False, ocr_backend: str='', handwriting: bool=False, use_gpu: bool=False, mode: str | None=None, ocr_engine_factory: Callable[..., Any] | None=None, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None, capture_text_layouts: bool=False, fixed_layout: bool=False) -> DocumentModel` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_model.py#L44)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.readers.pdf_diagnostics`, `opendoc_formats.readers.pdf_fonts`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_images`, `opendoc_formats.readers.pdf_interactive`, `opendoc_formats.readers.pdf_ocr_merge`, `opendoc_formats.readers.pdf_paint`, `opendoc_formats.readers.pdf_scopes`, `opendoc_formats.readers.pdf_styles`, `opendoc_formats.readers.pdf_table_model`, `opendoc_formats.readers.pdf_text_layout`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.object_mapping`, `opendoc_formats.support.pdf_mapping_history`, `opendoc_formats.types`, `opendoc_model`, `opendoc_model.document_model`, `opendoc_model.units`, `pathlib`, `typing`

Тесты: [test_pdf_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_import_cancellation.py#L1), [test_pdf_model_ocr_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_model_ocr_diagnostics.py#L1), [test_pdf_text_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_layout.py#L1)

## src/opendoc_formats/readers/pdf_ocr_merge.py

Объединение текстового слоя PDF и OCR с координатами и уверенностью.

- `merge_pdf_with_ocr(geometry: PdfGeometryDocument, ocr_pages: list[OcrPageResult] | None=None, *, use_text_layer: bool=True, cancelled: Callable[[], bool] | None=None, source_path: str | None=None, mode: str='direct', ocr_failures: tuple[tuple[str, str, int], ...]=()) -> Text` — [строка 152](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_merge.py#L152)
- `read_pdf_scenario(path: str, mode: str=PDF_SCENARIO_STRUCTURE, ocr_engine: Any=None, scale: int=3, handwriting: bool=False, *, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 319](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_merge.py#L319)
- `read_pdf_with_ocr(path: str, ocr_engine: Any=None, scale: int=3, handwriting: bool=False, *, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 385](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_merge.py#L385)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.readers.pdf_classify`, `opendoc_formats.readers.pdf_diagnostics`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_layout`, `opendoc_formats.readers.pdf_ocr_types`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.text_diagnostics`, `opendoc_formats.types`, `opendoc_model`, `typing`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_pdf_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_geometry.py#L1), [test_pdf_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_import_cancellation.py#L1), [test_pdf_model_ocr_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_model_ocr_diagnostics.py#L1), [test_pdf_ocr_merge.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_ocr_merge.py#L1)

## src/opendoc_formats/readers/pdf_ocr_types.py

Типы для OCR-блоков с координатами и уверенностью.

- `OcrBlockGeometry` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_types.py#L14)
- `OcrPageResult` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_types.py#L27)
- `plain(self) -> str` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_types.py#L34)
- `MergedTextBlock` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_ocr_types.py#L42)

Импорты: `__future__`, `dataclasses`, `typing`

Тесты: [test_pdf_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_geometry.py#L1), [test_pdf_model_ocr_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_model_ocr_diagnostics.py#L1), [test_pdf_ocr_merge.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_ocr_merge.py#L1), [test_pdf_table_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_table_diagnostics.py#L1)

## src/opendoc_formats/readers/pdf_paint.py

PDF paint evidence, independent of semantic reading order and Word layout.

- `attach_text_paint(document: DocumentModel, path: str | Path, *, limits: DocumentLimits | None, cancelled: Callable[[], bool] | None=None, fixed_layout: bool=False) -> None` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_paint.py#L52)

Импорты: `__future__`, `collections`, `collections.abc`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_text`, `opendoc_formats.pdf`, `opendoc_formats.pdf_graphics`, `opendoc_formats.readers.pdf_content`, `opendoc_formats.readers.pdf_font_bindings`, `opendoc_formats.readers.pdf_graphics_state`, `opendoc_formats.readers.pdf_image_clips`, `opendoc_formats.readers.pdf_images`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_pdf_paint_matching.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_paint_matching.py#L1)

## src/opendoc_formats/readers/pdf_scopes.py

Bind measured PDF paint scopes to the official mixed VectorScene contract.

- `scope_color_spaces(evidence: dict) -> dict[int | None, GroupColorSpace]` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_scopes.py#L36)
- `needs_scene(evidence: dict) -> bool` — [строка 54](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_scopes.py#L54)
- `attach_pdf_scopes(document: DocumentModel, *, limits: DocumentLimits | None, include_neutral: bool=False, cancelled: Callable[[], bool] | None=None) -> None` — [строка 74](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_scopes.py#L74)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `opendoc_model`

Тесты: [test_pdf_docx_preparation_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_preparation_cancellation.py#L1)

## src/opendoc_formats/readers/pdf_semantic.py

Семантическая интерпретация геометрического слоя PDF.

- `analyze_pdf_geometry(document: PdfGeometryDocument, *, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_semantic.py#L15)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.readers.pdf_classify`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_layout`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.text_diagnostics`, `opendoc_formats.types`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_pdf_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_geometry.py#L1), [test_pdf_table_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_table_diagnostics.py#L1)

## src/opendoc_formats/readers/pdf_styles.py

Declared semantic style of an observed PDF text span.

- `native_text_style(font: str, size: float, flags: int, color: int) -> TextStyle` — [строка 8](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_styles.py#L8)

Импорты: `__future__`, `opendoc_model`

## src/opendoc_formats/readers/pdf_table_model.py

Retain native PDF cell geometry and text styling in reconstructed Model tables.

- `pdf_table_rows(page: PdfPageGeometry, meta: dict[str, Any], run_builder: Callable[[Any, str, dict[str, Any]], list[TextRun]], warnings: list[str], *, diagnostics: list[PreservationRecord] | None=None, source_path: str='', location: str='pdf.table', cancelled: Callable[[], bool] | None=None) -> list[TableRow]` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_table_model.py#L16)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.readers.pdf_diagnostics`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

## src/opendoc_formats/readers/pdf_text_layout.py

Source-backed native glyph observations in the public Model layout registry.

- `capture_pdf_text_layouts(document: DocumentModel, source: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 57](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pdf_text_layout.py#L57)

Импорты: `__future__`, `collections.abc`, `copy`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.native.pdf_placements`, `opendoc_formats.pdf`, `opendoc_formats.pdf_page_geometry`, `opendoc_formats.readers.pdf_font_bindings`, `opendoc_formats.readers.pdf_layout_bindings`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`

Тесты: [test_pdf_layout_bindings.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_bindings.py#L1), [test_pdf_layout_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_layout_budget.py#L1), [test_pdf_text_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_layout.py#L1)

## src/opendoc_formats/readers/pptx.py

PPTX → Text / DocumentModel импортёры.

- `read_pptx(path: Union[str, Path], *, include_tables: bool=True, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 352](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx.py#L352)
- `read_pptx_model(path: Union[str, Path], *, mode: ConversionMode=ConversionMode.BALANCED, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 411](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx.py#L411)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `io`, `lxml`, `opendoc_formats.native.common`, `opendoc_formats.ooxml.color`, `opendoc_formats.ooxml.pptx_gradient`, `opendoc_formats.ooxml.pptx_source_text`, `opendoc_formats.ooxml.pptx_transforms`, `opendoc_formats.readers.pptx_background`, `opendoc_formats.readers.pptx_chart_data`, `opendoc_formats.readers.pptx_diagnostics`, `opendoc_formats.readers.pptx_flat`, `opendoc_formats.readers.pptx_geometry`, `opendoc_formats.readers.pptx_inheritance`, `opendoc_formats.readers.pptx_numeric_cache`, `opendoc_formats.readers.pptx_package`, `opendoc_formats.readers.pptx_paragraph`, `opendoc_formats.readers.pptx_picture`, `opendoc_formats.readers.pptx_placeholder`, `opendoc_formats.readers.pptx_table`, `opendoc_formats.readers.pptx_theme_colors`, `opendoc_formats.readers.pptx_theme_fonts`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.types`, `opendoc_model`, `opendoc_model.color`, `opendoc_model.document_model`, `opendoc_model.units`, `pathlib`, `pptx`, `typing`

Тесты: [test_pptx_inheritance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_inheritance.py#L1), [test_pptx_source_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_source_package.py#L1), [test_pptx_visual_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_visual_roundtrip.py#L1), [test_source_coverage.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_source_coverage.py#L1), [test_mathml_decorations.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_decorations.py#L1), [test_mathml_pptx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_pptx.py#L1), [test_pptx_chart_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_chart_roundtrip.py#L1), [test_pptx_combo_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_combo_roundtrip.py#L1), [test_pptx_custom_errors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_custom_errors.py#L1), [test_pptx_error_directions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_error_directions.py#L1), [test_pptx_geometry_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_geometry_roundtrip.py#L1), [test_pptx_label_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_label_roundtrip.py#L1), [test_pptx_multiple_trends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_multiple_trends.py#L1), [test_pptx_office_regressions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_office_regressions.py#L1), [test_pptx_placeholder_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_placeholder_roundtrip.py#L1), [test_pptx_plot_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_plot_roundtrip.py#L1), [test_pptx_point_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_point_roundtrip.py#L1), [test_pptx_statistics_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_statistics_roundtrip.py#L1), [test_pptx_table_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_table_roundtrip.py#L1), [test_pptx_text_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_text_roundtrip.py#L1), [test_pptx_theme_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_theme_fonts.py#L1), [test_pptx_trend_forecast.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_trend_forecast.py#L1), [test_pptx_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_writer.py#L1)

## src/opendoc_formats/readers/pptx_background.py

Resolve nearest PPTX background through its actual theme style matrix and color map.

- `background_style(slide: Any, diagnostics: Any=None, *, work_state: Any=None) -> tuple[ColorValue | None, list[dict[str, Any]], bool, dict[str, Any] | None]` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_background.py#L36)

Импорты: `__future__`, `copy`, `opendoc_formats.ooxml.color`, `opendoc_formats.ooxml.pptx_gradient`, `opendoc_formats.readers.pptx_theme_colors`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_pptx_background_styles.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_background_styles.py#L1)

## src/opendoc_formats/readers/pptx_chart_data.py

Indexed chart caches: preserve absent points and numeric XY dimensions.

- `cached_values(node: Any) -> list[str | None]` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_chart_data.py#L12)
- `numeric_series(series: Any) -> dict[str, Any]` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_chart_data.py#L32)
- `plot_settings(node: Any) -> dict[str, str | None]` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_chart_data.py#L48)
- `plot_appearance(node: Any) -> dict[str, Any]` — [строка 58](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_chart_data.py#L58)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/readers/pptx_diagnostics.py

Partial, source-located PPTX preservation diagnostics; never execute content.

- `PptxDiagnostics` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_diagnostics.py#L26)
- `__init__(self, source: Path) -> None` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_diagnostics.py#L27)
- `record(self, feature: str, reason: str, message: str, node: Any=None, *, state: PreservationState=PreservationState.LOST, resource_id: str | None=None) -> None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_diagnostics.py#L34)
- `slide(self, slide: Any, page: int, original_part: str) -> None` — [строка 56](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_diagnostics.py#L56)
- `graphic(self, element: Any, *, resource_id: str | None=None) -> None` — [строка 76](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_diagnostics.py#L76)
- `attach(self, document: DocumentModel, *, limits: DocumentLimits | None=None) -> None` — [строка 89](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_diagnostics.py#L89)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pathlib`, `typing`

## src/opendoc_formats/readers/pptx_flat.py

Flat text from the physical PPTX package in presentation order.

- `read_pptx_flat(source: Path, *, include_tables: bool) -> Text` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_flat.py#L37)

Импорты: `opendoc_formats.errors`, `opendoc_formats.native.common`, `opendoc_formats.readers.pptx_package`, `opendoc_formats.support.cancellation`, `opendoc_formats.types`, `opendoc_model`, `pathlib`, `xml.etree`

## src/opendoc_formats/readers/pptx_geometry.py

Format-local native geometry and identity needed by the PPTX reverse path.

- `shape_geometry(element: Any) -> dict[str, Any]` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_geometry.py#L16)
- `remember_shape_identity(block: od.Block, element: Any) -> None` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_geometry.py#L48)

Импорты: `__future__`, `dataclasses`, `lxml`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/readers/pptx_inheritance.py

Materialize ordinary master/layout objects per slide, with physical provenance.

- `collect_inherited_shapes(slide: Any, state: Any, blocks: list[Any], style_context: Any) -> None` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_inheritance.py#L23)

Импорты: `__future__`, `opendoc_formats.errors`, `opendoc_formats.readers.pptx`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_pptx_inheritance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_inheritance.py#L1)

## src/opendoc_formats/readers/pptx_numeric_cache.py

Чтение числовых массивов диаграммы с сохранением пропущенных индексов.

- `indexed_numbers(node: Any) -> list[str | None]` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_numeric_cache.py#L12)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pptx_custom_errors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_custom_errors.py#L1)

## src/opendoc_formats/readers/pptx_package.py

Physical PPTX source package, distinct from the engine's repaired/reordered view.

- `capture_pptx_package(source: bytes, *, limits: DocumentLimits | None=None) -> tuple[PackageGraph, BinarySnapshot]` — [строка 30](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_package.py#L30)
- `package_records(source: Path, snapshot: BinarySnapshot) -> list[PreservationRecord]` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_package.py#L95)

Импорты: `__future__`, `collections`, `opendoc_formats.anatomy`, `opendoc_formats.errors`, `opendoc_formats.native.opc`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_model`, `opendoc_model.diagnostics`, `pathlib`

Тесты: [test_pptx_source_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_source_package.py#L1)

## src/opendoc_formats/readers/pptx_paragraph.py

Explicit paragraph and frame formatting from DrawingML.

- `merge_text_styles(inherited: od.TextStyle | None, explicit: od.TextStyle) -> od.TextStyle` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_paragraph.py#L14)
- `paragraph_metadata(element: Any, alignments: dict[str, str]) -> dict[str, Any]` — [строка 31](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_paragraph.py#L31)
- `paragraph_properties(properties: dict[str, Any], alignments: dict[str, str]) -> dict[str, Any]` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_paragraph.py#L36)
- `merge_paragraph_settings(inherited: dict[str, Any], explicit: dict[str, Any]) -> dict[str, Any]` — [строка 80](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_paragraph.py#L80)
- `frame_metadata(body: Any) -> dict[str, Any]` — [строка 98](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_paragraph.py#L98)

Импорты: `__future__`, `copy`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/pptx_picture.py

Read SVG companions and cropping without flattening vector resources.

- `read_picture(element: Any, slide_part: Any, state: Any, box: od.Box | None) -> od.Image | None` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_picture.py#L18)

Импорты: `__future__`, `opendoc_formats.ooxml.pptx_crop`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/pptx_placeholder.py

Наследование оформления текстовых заполнителей из макета и образца.

- `inherited_frame(chain: list[Any], element: Any) -> dict[str, Any]` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_placeholder.py#L22)
- `inherited_paragraph(chain: list[Any], body: Any, level: int, meta: dict[str, Any], style: Any, *, parse_style: Any, alignments: dict[str, str], colors: dict[str, str]) -> tuple[dict[str, Any], Any]` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_placeholder.py#L32)

Импорты: `__future__`, `opendoc_formats.ooxml.pptx_placeholders`, `opendoc_formats.readers.pptx_paragraph`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pptx_placeholder_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_placeholder_roundtrip.py#L1)

## src/opendoc_formats/readers/pptx_table.py

Editable table cells, including paragraph structure and explicit cell appearance.

- `read_table(element: Any, box: od.Box | None, slide_part: Any, theme_colors: dict[str, str], parse_runs: Callable[..., None], resolve_color: Callable[..., Any], alignments: dict[str, str]) -> od.Table` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_table.py#L18)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.ooxml.pptx_table_grid`, `opendoc_formats.readers.pptx_paragraph`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/readers/pptx_theme_colors.py

Effective consumer-slide theme, overrides and color map; cached only within one import.

- `charge_theme(node: Any, state: Any, part: str) -> None` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_theme_colors.py#L17)
- `theme_root(part: Any, state: Any=None) -> Any` — [строка 28](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_theme_colors.py#L28)
- `theme_context(slide: Any, state: Any=None, *, chart_part: Any=None, chart_root: Any=None, chart_owner: Any=None) -> tuple[dict[str, str], Any]` — [строка 45](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_theme_colors.py#L45)

Импорты: `__future__`, `lxml`, `opendoc_formats.errors`, `opendoc_formats.readers.pptx_theme_fonts`, `opendoc_formats.support.cancellation`, `opendoc_model`, `pptx.opc.constants`, `typing`

Тесты: [test_pptx_chart_themes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_chart_themes.py#L1), [test_pptx_theme_colors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_theme_colors.py#L1)

## src/opendoc_formats/readers/pptx_theme_fonts.py

Материализация ссылок на шрифты темы в текстовых фрагментах PPTX.

- `slide_theme_fonts(slide: Any) -> dict[str, str]` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_theme_fonts.py#L44)
- `materialize_theme_fonts(blocks: list[Any], fonts: dict[str, str]) -> None` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/pptx_theme_fonts.py#L61)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.document_model`, `pptx.opc.constants`, `typing`

Тесты: [test_pptx_theme_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_theme_fonts.py#L1)

## src/opendoc_formats/readers/svg_color.py

Safe SVG color discovery for canonical resource metadata.

- `parse_static_css_color(token: str) -> ColorValue | None` — [строка 91](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/svg_color.py#L91)
- `parse_svg_color(value: str, *, opacity: float | None=None) -> ColorValue | None` — [строка 126](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/svg_color.py#L126)
- `svg_color_catalog(data: bytes) -> list[dict[str, object]]` — [строка 140](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/svg_color.py#L140)

Импорты: `__future__`, `colorsys`, `opendoc_model.color`, `xml.etree`

Тесты: [test_svg_color.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_svg_color.py#L1)

## src/opendoc_formats/readers/tex_model.py

Finite source LaTeX parsing into OpenDoc, with inert original bytes and located losses.

- `read_tex_model(path: str | Path, *, max_input_bytes: int=10 * 1024 * 1024, cancelled: Callable[[], bool] | None=None, limits: DocumentLimits | None=None) -> DocumentModel` — [строка 789](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/tex_model.py#L789)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.readers.tex_source`, `opendoc_formats.support.cancellation`, `opendoc_formats.tex_headings`, `opendoc_formats.tex_lists`, `opendoc_formats.tex_math`, `opendoc_formats.tex_tables`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_tex_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_model.py#L1), [test_tex_optional_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_optional_acceptance.py#L1), [test_tex_optional_arguments.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_optional_arguments.py#L1)

## src/opendoc_formats/readers/tex_source.py

Bounded lexical LaTeX source reader; no TeX engine, file commands or macro execution.

- `TexToken` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/tex_source.py#L16)
- `tokenize_tex(text: str, *, max_tokens: int=250000) -> list[TexToken]` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/tex_source.py#L23)
- `load_tex_source(path: Path, max_bytes: int) -> tuple[bytes, str, list[TexToken]]` — [строка 47](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/tex_source.py#L47)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `pathlib`

Тесты: [test_tex_model.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_model.py#L1)

## src/opendoc_formats/readers/text.py

- `extract_text(input_path: str | Path, output_path: str | Path | None=None) -> str` — [строка 7](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/text.py#L7)
- `extract_text_with_tables(input_path: str | Path, output_path: str | Path | None=None) -> str` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/text.py#L25)

Импорты: `opendoc_formats.errors`, `opendoc_formats.readers.docx`, `opendoc_formats.support.io`, `pathlib`

Тесты: [test_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_text.py#L1)

## src/opendoc_formats/readers/txt.py

TXT и DjVu → Text.

- `read_txt(path: Union[str, Path], *, profile: TextProfile | None=None, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/txt.py#L15)
- `read_djvu(path: Union[str, Path], *, timeout: float=30, max_output_bytes: int=10 * 1024 * 1024, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/readers/txt.py#L42)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.readers._djvu_text`, `opendoc_formats.readers._txt_model`, `opendoc_formats.support.cancellation`, `opendoc_formats.text_profile`, `opendoc_formats.types`, `pathlib`, `typing`

Тесты: [test_djvu_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_djvu_text.py#L1), [test_text_profile.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_profile.py#L1), [test_txt_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_txt_cancellation.py#L1)

## src/opendoc_formats/support/__init__.py

Format adapter implementation helpers.


Импорты: отсутствуют

## src/opendoc_formats/support/artifacts.py

Safe lifecycle management for temporary conversion artifacts.

- `ArtifactWorkspace` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L26)
- `__init__(self, *, parent: str | Path | None=None, prefix: str='opendoc_formats_', max_bytes: int=DEFAULT_ARTIFACT_QUOTA) -> None` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L33)
- `artifact_path(self, name: str, *, fallback: str='artifact') -> Path` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L48)
- `write_bytes(self, name: str, data: bytes, *, fallback: str='artifact') -> Path` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L55)
- `write_upload(self, upload: Any, name: str | None=None, *, chunk_size: int=1024 * 1024) -> Path` — [строка 70](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L70)
- `validate_artifact(self, artifact: str | Path) -> Path` — [строка 89](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L89)
- `cleanup(self) -> None` — [строка 105](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L105)
- `safe_artifact_filename(name: str, *, fallback: str) -> str` — [строка 129](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/artifacts.py#L129)

Импорты: `__future__`, `opendoc_model.storage`, `pathlib`, `types`, `typing`

Тесты: [test_artifacts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_artifacts.py#L1), [test_io.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_io.py#L1)

## src/opendoc_formats/support/backends.py

Availability checks for optional modules, including missing dotted parents.

- `missing_backends(requirements: tuple[str, ...]) -> list[str]` — [строка 6](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/backends.py#L6)

Импорты: `importlib`

## src/opendoc_formats/support/cancellation.py

Cooperative checkpoints for native format work; never interrupt a backend call.

- `check_cancelled(cancelled: Callable[[], bool] | None, operation: str) -> None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/cancellation.py#L15)
- `cancellation_scope(cancelled: Callable[[], bool] | None, operation: str, *, check_on_exit: bool=True, inherit: bool=False) -> Iterator[None]` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/cancellation.py#L23)
- `checkpoint() -> None` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/cancellation.py#L44)
- `cancellation_requested() -> bool` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/cancellation.py#L50)
- `cancellable_items(items: Iterable[_Item]) -> Iterator[_Item]` — [строка 56](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/cancellation.py#L56)

Импорты: `collections.abc`, `contextlib`, `contextvars`, `opendoc_formats.errors`, `typing`

Тесты: [test_pdf_ascii.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_ascii.py#L1), [test_pdf_lzw.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_pdf_lzw.py#L1), [test_docx_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_diagnostics.py#L1), [test_docx_heading_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_heading_cancellation.py#L1), [test_office_import_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_office_import_cancellation.py#L1), [test_pdf_text_fallback.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_fallback.py#L1), [test_pptx_background_styles.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_background_styles.py#L1), [test_pptx_chart_themes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_chart_themes.py#L1), [test_ooxml_package.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_ooxml_package.py#L1), [test_anatomy_tree.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_anatomy_tree.py#L1), [test_font_subset_cache.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cache.py#L1), [test_font_subset_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cancellation.py#L1), [test_native_font_cmap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_cmap.py#L1), [test_native_font_context_classes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_classes.py#L1), [test_native_font_context_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_gsub.py#L1), [test_native_font_context_rules.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_rules.py#L1), [test_native_font_face.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_face.py#L1), [test_native_font_ligatures.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_ligatures.py#L1), [test_native_font_names.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_names.py#L1), [test_native_font_reverse_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_reverse_gsub.py#L1), [test_text_projection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_projection.py#L1), [test_txt_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_txt_cancellation.py#L1), [test_word_font_metrics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_word_font_metrics.py#L1), [test_docx_flow.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_flow.py#L1), [test_office_export_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_office_export_cancellation.py#L1), [test_office_nested_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_office_nested_cancellation.py#L1), [test_pdf_docx_preparation_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_preparation_cancellation.py#L1), [test_pdf_fixed_revisions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_revisions.py#L1), [test_web_tex_export_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_web_tex_export_cancellation.py#L1)

## src/opendoc_formats/support/document_adapters.py

Совместимые адаптеры между старым ``Text`` и богатым ``DocumentModel``.

- `text_to_document(text: Text, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/document_adapters.py#L34)
- `document_to_text(document: DocumentModel, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> Text` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/document_adapters.py#L106)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.text_diagnostics`, `opendoc_formats.support.text_projection`, `opendoc_formats.types`, `opendoc_model`, `opendoc_model.document_model`, `opendoc_model.properties`, `typing`

Тесты: [test_binary_compatibility.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_binary_compatibility.py#L1), [test_epub_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_text.py#L1), [test_full_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_full_contract.py#L1), [test_text_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_diagnostics.py#L1), [test_text_projection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_projection.py#L1)

## src/opendoc_formats/support/document_limits.py

Located SDK quota failures, preserving unknown error text without guessed fields.

- `limit_diagnostic(error: ArtifactLimitError, limits: DocumentLimits, source: str, code: str) -> DiagnosticIssue` — [строка 10](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/document_limits.py#L10)

Импорты: `__future__`, `opendoc_model`

Тесты: [test_import_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_import_limits.py#L1)

## src/opendoc_formats/support/inline_svg.py

Finite inert SVG profile for exposing shape anchors in HTML and EPUB.

- `inline_svg_tree(value: str) -> ET.Element` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/inline_svg.py#L29)
- `remap_svg_paint(root: ET.Element, identifiers: dict[str, str]) -> None` — [строка 141](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/inline_svg.py#L141)
- `serialize_inline_svg(root: ET.Element) -> str` — [строка 150](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/inline_svg.py#L150)

Импорты: `opendoc_formats.support.cancellation`, `xml.etree`

Тесты: [test_epub_anchor_identity.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_anchor_identity.py#L1)

## src/opendoc_formats/support/inspection.py

Структурная инспекция документов и промежуточной модели.

- `inspect_path(path: str | Path, *, options: ImportOptions | None=None) -> DocumentInspection` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/inspection.py#L34)

Импорты: `__future__`, `collections`, `collections.abc`, `html.parser`, `opendoc_formats.api`, `opendoc_formats.errors`, `opendoc_formats.readers.docx`, `opendoc_formats.readers.pdf_fields`, `opendoc_formats.readers.pptx`, `opendoc_formats.readers.txt`, `opendoc_formats.support.document_limits`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_codec`, `opendoc_model.inspection`, `opendoc_model.text_flow`, `pathlib`, `typing`

Тесты: [test_import_limits.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_import_limits.py#L1), [test_emphasis_quality.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_emphasis_quality.py#L1), [test_text_edit_budget.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_text_edit_budget.py#L1), [test_text_flow.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_text_flow.py#L1), [test_text_quality.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_text_quality.py#L1)

## src/opendoc_formats/support/io.py

Файловые утилиты: хеширование, безопасные архивы и атомарная запись.

- `ArchiveSafetyError` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L29)
- `ArchiveLimitError` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L33)
- `__init__(self, message: str, *, quota: str | None=None, maximum: int | None=None, path: str | None=None) -> None` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L36)
- `open_checked_archive(path: PathLike | io.BytesIO, *, max_entries: int=DEFAULT_MAX_ARCHIVE_ENTRIES, max_total_size: int=DEFAULT_MAX_ARCHIVE_SIZE, max_ratio: int=DEFAULT_MAX_COMPRESSION_RATIO, check: Callable[[], None]=checkpoint) -> Iterator[zipfile.ZipFile]` — [строка 43](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L43)
- `iter_archive_member(archive: zipfile.ZipFile, member: str | zipfile.ZipInfo, *, check: Callable[[], None]=checkpoint) -> Iterator[bytes]` — [строка 100](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L100)
- `read_archive_member(archive: zipfile.ZipFile, member: str | zipfile.ZipInfo, *, check: Callable[[], None]=checkpoint) -> bytes` — [строка 112](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L112)
- `check_archive_safety(path: PathLike | io.BytesIO, *, max_entries: int=DEFAULT_MAX_ARCHIVE_ENTRIES, max_total_size: int=DEFAULT_MAX_ARCHIVE_SIZE, max_ratio: int=DEFAULT_MAX_COMPRESSION_RATIO) -> None` — [строка 121](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L121)
- `compute_hash(path: PathLike, algorithm: str='sha256', chunk: int=65536) -> str` — [строка 133](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L133)
- `find_duplicates_by_paths(paths: Iterable[PathLike]) -> list[set[Path]]` — [строка 143](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L143)
- `find_duplicates_in_folder(folder: PathLike) -> dict[Path, list[Path]]` — [строка 153](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L153)
- `sanitize_filename(name: str, replacement: str='_') -> str` — [строка 171](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L171)
- `sanitize_path(path: str) -> str` — [строка 178](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L178)
- `ensure_dir(path: PathLike) -> Path` — [строка 183](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L183)
- `ensure_folder(folder: PathLike) -> Path` — [строка 190](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L190)
- `read_text_file(path: PathLike) -> str` — [строка 195](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L195)
- `write_text_file(path: PathLike, content: str) -> None` — [строка 204](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L204)
- `atomic_write_text(path: PathLike, content: str, encoding: str='utf-8', *, max_bytes: int | None=100 * 1024 * 1024) -> Path` — [строка 216](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L216)
- `atomic_write_bytes(path: PathLike, data: bytes, *, max_bytes: int | None=100 * 1024 * 1024, before_replace: Callable[[], None] | None=None) -> Path` — [строка 240](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L240)
- `atomic_copy(src: PathLike, dst: PathLike, *, max_bytes: int | None=100 * 1024 * 1024, before_replace: Callable[[], None] | None=None) -> Path` — [строка 259](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L259)
- `atomic_replace_directory(src: PathLike, dst: PathLike) -> Path` — [строка 293](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L293)
- `progress_bar(current: int, total: int, width: int=30) -> str` — [строка 333](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L333)
- `validate_pdf(file_path: PathLike) -> bool` — [строка 340](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L340)
- `get_file_info(file_path: PathLike) -> dict` — [строка 351](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L351)
- `list_files(folder: PathLike, extensions: Optional[list[str]]=None, recursive: bool=False) -> list[dict]` — [строка 365](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L365)
- `create_zip_archive(files: list[Path], output_path: Path) -> Path` — [строка 383](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/io.py#L383)

Импорты: `__future__`, `collections`, `collections.abc`, `contextlib`, `opendoc_formats.errors`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.pdf_probe`, `pathlib`, `typing`

Тесты: [test_io.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_io.py#L1), [test_pdf_probe.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_pdf_probe.py#L1), [test_text_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_diagnostics.py#L1)

## src/opendoc_formats/support/latex.py

Утилиты для работы с LaTeX.

- `escape_latex(text: str) -> str` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/latex.py#L25)

Импорты: отсутствуют

Тесты: [test_tex_optional_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_optional_acceptance.py#L1), [test_tex_tables.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_tables.py#L1), [test_latex.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/support/test_latex.py#L1), [test_full_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_full_contract.py#L1), [test_latex_chapter_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_chapter_acceptance.py#L1), [test_latex_class_options.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_class_options.py#L1), [test_latex_class_options_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_class_options_acceptance.py#L1), [test_latex_heading_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_heading_acceptance.py#L1), [test_latex_list_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_list_acceptance.py#L1), [test_latex_math_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_math_acceptance.py#L1), [test_latex_native_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_native_text.py#L1), [test_latex_tables.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_tables.py#L1), [test_latex_text_scripts_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_text_scripts_acceptance.py#L1)

## src/opendoc_formats/support/mapping_composition.py

Bounded composition of explicit occurrence relations using OpenDoc's public codec.

- `compose_object_mappings(first: ObjectMapping, second: ObjectMapping, bridges: Mapping[str, tuple[str, ...] | None], *, source: DocumentModel | None=None, target: DocumentModel | None=None) -> ObjectMapping` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/mapping_composition.py#L26)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_model`

## src/opendoc_formats/support/mathml.py

MathML vocabulary shared by import and HTML rendering.


Импорты: отсутствуют

## src/opendoc_formats/support/object_mapping.py

Measured PDF fallback occurrences using the public OpenDoc mapping contract.

- `get_object_mapping(report: ConversionReport) -> ObjectMapping | None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L34)
- `mapping_publication(report: ConversionReport, state: MappingPublication, *, code: str | None=None, reason: str | None=None) -> None` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L40)
- `mapping_result_matches(report: ConversionReport, path: Path) -> bool` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L53)
- `PdfFallbackMapping` — [строка 68](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L68)
- `__init__(self, report: ConversionReport) -> None` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L71)
- `record(self, image: Image, location: str, replacement_id: str | None, message: str, *, rejected: bool=False, history: dict[str, Any] | None=None, generated: bool=False, provenance: Provenance | None=None) -> int` — [строка 83](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L83)
- `bind(self, image: Image, index: int, location: str='') -> None` — [строка 120](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L120)
- `source_for(self, image: Image, location: str='') -> int | None` — [строка 123](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L123)
- `placed(self, index: int | None, page: int, occurrence: int, digest: bytes) -> None` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L127)
- `embed(self, pdf: Any) -> None` — [строка 131](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L131)
- `story_resource(self, image: Image, location: str, resource: Resource, *, layout: bool=True) -> Resource` — [строка 136](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L136)
- `prepare_story(self, document: Any) -> None` — [строка 167](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L167)
- `resolve_story(self, pdf: Any, page_offset: int) -> None` — [строка 175](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L175)
- `materialize(self, path: Path) -> None` — [строка 219](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/object_mapping.py#L219)

Импорты: `__future__`, `copy`, `dataclasses`, `opendoc_formats.readers.pdf_model`, `opendoc_formats.support.pdf_mapping_history`, `opendoc_formats.writers.html_resources`, `opendoc_model`, `opendoc_model.object_mapping`, `pathlib`, `typing`

Тесты: [test_pdf_mapping.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_mapping.py#L1), [test_pdf_svg_mapping.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_svg_mapping.py#L1)

## src/opendoc_formats/support/output_validation.py

Readability checks for staged exports; these do not measure visual fidelity.

- `validate_output(path: Path, format_id: str) -> None` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/output_validation.py#L33)

Импорты: `__future__`, `docx`, `html.parser`, `opendoc_formats.readers.epub_package`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_model`, `pathlib`, `pptx`, `zipfile`

Тесты: [test_release_contracts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_release_contracts.py#L1)

## src/opendoc_formats/support/pdf_mapping_history.py

Bounded inert vector-origin declarations, bound anew to measured native rasters.

- `origin_history(source: ObjectOccurrence, issue: DiagnosticIssue) -> dict[str, Any]` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_mapping_history.py#L40)
- `checked_history(raw: Any) -> dict[str, Any]` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_mapping_history.py#L53)
- `embed_history(pdf: Any, histories: dict[int, dict[str, Any]], placements: dict[int, list[tuple[int, int, bytes]]]) -> None` — [строка 69](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_mapping_history.py#L69)
- `load_history(path: str | Path) -> tuple[dict[tuple[int, int], dict[str, Any]], list[DiagnosticIssue]]` — [строка 124](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_mapping_history.py#L124)
- `attach_history_map(document: DocumentModel, path: str | Path, matched: list[tuple[Any, dict[str, Any]]], issues: list[DiagnosticIssue], *, limits: DocumentLimits | None=None) -> ObjectMapping | None` — [строка 184](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_mapping_history.py#L184)
- `read_pdf_origin_mapping(path: str | Path) -> ObjectMapping | None` — [строка 230](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_mapping_history.py#L230)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.readers.pdf_model`, `opendoc_formats.support.object_mapping`, `opendoc_formats.writers.html_resources`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_pdf_mapping_history.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_mapping_history.py#L1)

## src/opendoc_formats/support/pdf_probe.py

Small PDF checks use an already installed profile instead of requiring another parser.

- `probe_pdf(path: str | Path, *, metadata: bool=False) -> tuple[int | None, dict[str, str]]` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/pdf_probe.py#L17)

Импорты: `__future__`, `importlib`, `opendoc_formats.errors`, `opendoc_formats.native.pdf_metadata`, `pathlib`

## src/opendoc_formats/support/text_diagnostics.py

Source-only diagnostics for lossy legacy text views; Model owns the codec.

- `ledger(records: tuple[PreservationRecord, ...], *, extra: dict[str, Any] | None=None) -> IntegrationModel` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/text_diagnostics.py#L25)
- `append_text_warning(text: Text, issue: DiagnosticIssue, provenance: Provenance, state: PreservationState=PreservationState.OPAQUE) -> None` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/text_diagnostics.py#L37)
- `offset_records(value: IntegrationModel | None, offset: int) -> tuple[PreservationRecord, ...]` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/text_diagnostics.py#L50)
- `source_diagnostics(document: DocumentModel, *, limits: DocumentLimits | None=None) -> tuple[list[str], IntegrationModel | None]` — [строка 65](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/text_diagnostics.py#L65)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.types`, `opendoc_model`, `typing`

Тесты: [test_text_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_diagnostics.py#L1)

## src/opendoc_formats/support/text_projection.py

Inventory what the legacy text view drops; all addresses belong to the source.

- `in_body(reference: NodeLocation[ModelNode]) -> bool` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/text_projection.py#L39)
- `projection_losses(document: DocumentModel, references: Sequence[NodeLocation[ModelNode]], *, limits: DocumentLimits | None=None) -> list[PreservationRecord]` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/support/text_projection.py#L48)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.types`, `opendoc_model`, `typing`

## src/opendoc_formats/tex_headings.py

Finite standard TeX heading hierarchies; source classes are never executable paths.

- `PreambleProfileError` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_headings.py#L18)
- `class_options(carrier: object) -> str | None` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_headings.py#L22)
- `heading_commands(document_class: object=None) -> dict[int, str]` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_headings.py#L35)
- `heading_preamble(document_class: object=None, *, options: object=_LEGACY) -> str` — [строка 42](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_headings.py#L42)
- `metadata_preamble(metadata: Mapping[str, object]) -> str` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_headings.py#L50)
- `known_preamble_length(data: bytes) -> int` — [строка 54](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_headings.py#L54)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.latex`

Тесты: [test_latex_class_options.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_class_options.py#L1), [test_latex_class_options_acceptance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_class_options_acceptance.py#L1)

## src/opendoc_formats/tex_lists.py

Inert TeX paragraph identity comments, not an alternate document model.

- `paragraph_marker(anchor: Anchor | None, item: ListItem | None) -> str` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_lists.py#L15)
- `paragraph_markers(text: str, *, limits: DocumentLimits | None=None) -> list[tuple[int, dict]]` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_lists.py#L33)

Импорты: `opendoc_formats.errors`, `opendoc_model`

## src/opendoc_formats/tex_math.py

Finite native TeX formula syntax and inert fallback metadata; no math conversion.

- `validate_math(value: str) -> None` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_math.py#L33)
- `formula_tex(formula: Formula, *, block: bool=False) -> str` — [строка 121](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_math.py#L121)
- `formula_markers(text: str, tokens: list[TexToken], *, limits: DocumentLimits | None) -> list[tuple[int, dict]]` — [строка 149](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_math.py#L149)

Импорты: `opendoc_formats.errors`, `opendoc_formats.readers.tex_source`, `opendoc_formats.support.cancellation`, `opendoc_model`

## src/opendoc_formats/tex_tables.py

Finite tabular layout and source boundaries; never TeX expansion or execution.

- `TableProfileError` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L18)
- `column_tokens(value: str) -> list[str] | None` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L22)
- `column_spec(value: str) -> str | None` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L46)
- `column_count(value: str) -> int` — [строка 51](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L51)
- `layout(value: Any, rows: int, columns: int) -> tuple[str, list[list[list[int] | None]], bool]` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L55)
- `multicolumn_layout(value: Any) -> str` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L85)
- `CellSpan` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L95)
- `CellContent` — [строка 103](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L103)
- `multicolumn(text: str, tokens: list[TexToken], span: CellSpan) -> CellContent | None` — [строка 130](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L130)
- `TabularSource` — [строка 158](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L158)
- `declaration(self, columns: str) -> dict[str, Any]` — [строка 165](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L165)
- `split_tabular(tokens: list[TexToken], index: int, start: int, columns: int, maximum: int) -> TabularSource | None` — [строка 181](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/tex_tables.py#L181)

Импорты: `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.readers.tex_source`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_tex_clines.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_clines.py#L1), [test_tex_multicolumn.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_multicolumn.py#L1), [test_tex_tables.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_tex_tables.py#L1)

## src/opendoc_formats/text_profile.py

Finite, dependency-free text encoding and newline policies.

- `TextProfile` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L17)
- `TextEncodingError` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L35)
- `__init__(self, reason: str, message: str) -> None` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L36)
- `decode_text(data: bytes, profile: TextProfile) -> tuple[str, str, bool]` — [строка 41](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L41)
- `normalize_newlines(text: str) -> str` — [строка 69](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L69)
- `source_profile(text: str, encoding: str, bom: bool) -> dict[str, Any]` — [строка 74](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L74)
- `encode_text(text: str, profile: TextProfile, original: dict[str, Any]) -> tuple[bytes, dict[str, Any], bool]` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/text_profile.py#L79)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/types.py

Lightweight extraction results; rich documents use OpenDoc.DocumentModel.

- `DocFormat` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/types.py#L12)
- `BlockType` — [строка 26](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/types.py#L26)
- `Block` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/types.py#L39)
- `Table` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/types.py#L50)
- `Text` — [строка 58](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/types.py#L58)
- `to_dict(self, *, limits: DocumentLimits | None=None) -> dict[str, Any]` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/types.py#L79)

Импорты: `__future__`, `dataclasses`, `enum`, `opendoc_model`, `typing`

Тесты: [test_epub_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_epub_text.py#L1), [test_pdf_geometry.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_geometry.py#L1), [test_pdf_ocr_merge.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_ocr_merge.py#L1), [test_pdf_text_fallback.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pdf_text_fallback.py#L1), [test_full_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_full_contract.py#L1), [test_text_diagnostics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_diagnostics.py#L1), [test_text_projection.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_text_projection.py#L1)

## src/opendoc_formats/writers/__init__.py

Format adapter implementation helpers.


Импорты: отсутствуют

## src/opendoc_formats/writers/base.py

- `ConversionResult` — [строка 7](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/base.py#L7)
- `__init__(self, input_path: str | Path, output_path: str | Path, success: bool, error: str | None=None) -> None` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/base.py#L14)
- `error(self) -> str | None` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/base.py#L27)
- `to_dict(self) -> dict[str, object]` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/base.py#L33)
- `BaseConverter` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/base.py#L40)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionReport` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/base.py#L55)

Импорты: `abc`, `opendoc_model.diagnostics`, `pathlib`

## src/opendoc_formats/writers/color_inheritance.py

Resolve DOCX color and spacing in a private renderer view, preserving public declarations.

- `materialize_docx_colors(document: DocumentModel, limits: DocumentLimits | None=None) -> DocumentModel` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/color_inheritance.py#L23)

Импорты: `__future__`, `copy`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.ooxml.spacing`, `opendoc_formats.support.cancellation`, `opendoc_model`, `opendoc_model.color`, `opendoc_model.limits`

Тесты: [test_docx_common_spacing.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_common_spacing.py#L1), [test_docx_paragraph_flow.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_paragraph_flow.py#L1), [test_docx_paragraph_indents.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_paragraph_indents.py#L1)

## src/opendoc_formats/writers/color_preflight.py

Target-specific diagnostics for canonical color metadata.

- `preflight_colors(document: DocumentModel, report: ConversionReport, *, target: str) -> None` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/color_preflight.py#L14)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_model.color`, `opendoc_model.diagnostics`, `opendoc_model.document_model`

Тесты: [test_pptx_background_gradients.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_background_gradients.py#L1), [test_color_preflight.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_color_preflight.py#L1)

## src/opendoc_formats/writers/docx_drawing_writer.py

DOCX drawing exporter for raster and vector images.

- `write_image(paragraph: Any, image: Image, document: DocumentModel, report: ConversionReport, location: str, *, limits: DocumentLimits | None=None) -> None` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_drawing_writer.py#L19)

Импорты: `__future__`, `docx.opc.constants`, `docx.opc.part`, `docx.oxml`, `docx.oxml.ns`, `docx.shared`, `io`, `lxml`, `opendoc_formats.errors`, `opendoc_formats.ooxml.package`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.docx_groups`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.units`, `pathlib`, `typing`

## src/opendoc_formats/writers/docx_flow.py

Explicit semantic Word flow, with verified finite PDF grid replacement.

- `FlowProfileError` — [строка 47](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow.py#L47)
- `__init__(self, message: str, location: str) -> None` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow.py#L48)
- `prepare_flow(document: DocumentModel, report: ConversionReport, *, limits: DocumentLimits | None) -> DocumentModel` — [строка 170](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow.py#L170)
- `remap_flow_issues(report: ConversionReport, start: int) -> None` — [строка 387](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow.py#L387)
- `finalize_flow_mapping(report: ConversionReport, path: Path, *, limits: DocumentLimits | None=None) -> None` — [строка 527](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow.py#L527)

Импорты: `__future__`, `copy`, `dataclasses`, `opendoc_formats.ooxml.source_grid`, `opendoc_formats.ooxml.table_grid`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.docx_flow_borders`, `opendoc_formats.writers.pdf_vectors`, `opendoc_model`, `pathlib`, `xml.etree`, `zipfile`

## src/opendoc_formats/writers/docx_flow_borders.py

Measured PDF cell edges projected onto physical native Word cell borders.

- `plan_cell_borders(matches: list, placements: list, *, limits: DocumentLimits | None=None) -> list` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow_borders.py#L16)
- `verify_cell_borders(table: ET.Element, plan: list) -> None` — [строка 68](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_flow_borders.py#L68)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_model`, `xml.etree`

Тесты: [test_docx_flow_borders.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_flow_borders.py#L1)

## src/opendoc_formats/writers/docx_groups.py

Write bound Model vector scopes as editable Word group/shape objects.

- `bound_scene(document: DocumentModel, image: Image, *, limits: DocumentLimits | None=None) -> VectorScene | None` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_groups.py#L19)
- `write_group(paragraph: Any, image: Image, scene: VectorScene) -> None` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_groups.py#L32)

Импорты: `__future__`, `docx.oxml`, `docx.oxml.ns`, `lxml`, `opendoc_formats.ooxml.group_geometry`, `opendoc_formats.ooxml.package`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.docx_drawing_writer`, `opendoc_model`, `typing`

## src/opendoc_formats/writers/docx_html_links.py

Stable Word bookmark names for arbitrary HTML fragment identifiers.

- `bookmark_name(identifier: str) -> str` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_html_links.py#L11)
- `add_bookmark(paragraph: Any, identifier: str) -> None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_html_links.py#L15)

Импорты: `__future__`, `docx.oxml`, `docx.oxml.ns`, `hashlib`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/writers/docx_html_lists.py

Native Word numbering for independently editable HTML lists.

- `apply_html_list(paragraph: Any, properties: dict[str, Any]) -> None` — [строка 10](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_html_lists.py#L10)

Импорты: `__future__`, `docx.oxml`, `docx.oxml.ns`, `docx.shared`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/writers/docx_notes_writer.py

Запись ссылок на сноски в текстовый поток DOCX.

- `write_note_reference(paragraph: Any, item: TextRun) -> bool` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_notes_writer.py#L12)

Импорты: `__future__`, `docx.oxml`, `docx.oxml.ns`, `opendoc_formats.writers.docx_style_writer`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/writers/docx_postprocess.py

Пост-обработка DOCX: восстановление структуры (заголовки) после конвертации.

- `apply_heading_styles(path: str | Path) -> None` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_postprocess.py#L36)
- `ensure_min_font(path: str | Path, min_pt: float=8.0) -> None` — [строка 100](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_postprocess.py#L100)

Импорты: `__future__`, `docx`, `opendoc_formats.support.io`, `pathlib`, `typing`

## src/opendoc_formats/writers/docx_section_writer.py

DOCX section exporter for page geometry and running content.

- `section_start_type(source: Section, section_enum: Any) -> Any` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_section_writer.py#L20)
- `add_section(target: Any, start_type: Any, previous: Section) -> Any` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_section_writer.py#L25)
- `configure_section(target: Any, source: Section, document: DocumentModel, report: ConversionReport, section_index: int, counters: dict[str, int], write_blocks: BlockWriter, *, limits: Any=None) -> None` — [строка 47](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_section_writer.py#L47)

Импорты: `__future__`, `collections.abc`, `docx.shared`, `lxml`, `opendoc_formats.errors`, `opendoc_formats.ooxml.page_geometry`, `opendoc_formats.support.cancellation`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/writers/docx_style_writer.py

DOCX style exporter for definitions, font formatting, and numbering.

- `write_styles(target: Any, styles: dict[str, TextStyle], report: ConversionReport, *, limits: DocumentLimits | None=None) -> None` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_style_writer.py#L17)
- `apply_paragraph_format(paragraph_format: Any, properties: Mapping[str, Any], report: ConversionReport, location: str, *, limits: DocumentLimits | None=None) -> None` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_style_writer.py#L106)
- `apply_numbering(paragraph_properties: Any, properties: Mapping[str, Any]) -> None` — [строка 120](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_style_writer.py#L120)
- `apply_text_style(run: Any, style: TextStyle) -> None` — [строка 140](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_style_writer.py#L140)
- `apply_font_style(font: Any, style: TextStyle) -> None` — [строка 155](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_style_writer.py#L155)

Импорты: `__future__`, `collections.abc`, `copy`, `docx.enum.style`, `docx.oxml`, `docx.oxml.ns`, `docx.shared`, `docx.text.font`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.ooxml.run_position`, `opendoc_formats.ooxml.run_spacing`, `opendoc_formats.ooxml.spacing`, `opendoc_formats.ooxml.word_color`, `opendoc_formats.support.cancellation`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.limits`, `typing`

## src/opendoc_formats/writers/docx_table_writer.py

DOCX table exporter for spans, geometry, fills, margins, and styles.

- `write_table(container: Any, source: Table, document: DocumentModel, report: ConversionReport, location: str, counters: dict[str, int], write_blocks: BlockWriter, *, limits: DocumentLimits | None=None) -> None` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_table_writer.py#L23)

Импорты: `__future__`, `collections.abc`, `docx.enum.table`, `docx.oxml`, `docx.oxml.ns`, `docx.shared`, `lxml`, `opendoc_formats.ooxml.borders`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.merged_cell_borders`, `opendoc_formats.ooxml.source_grid`, `opendoc_formats.ooxml.table_grid`, `opendoc_formats.ooxml.table_position`, `opendoc_formats.ooxml.widths`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_docx_cells`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.properties`, `typing`

## src/opendoc_formats/writers/docx_text_writer.py

Запись абзацев и строчного содержимого в DOCX.

- `add_paragraph(container: Any, source: Paragraph, document: DocumentModel, report: ConversionReport, location: str, *, limits: DocumentLimits | None=None) -> Any` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_text_writer.py#L21)
- `write_paragraph_content(paragraph: Any, source: Paragraph, document: DocumentModel, report: ConversionReport, location: str, counters: dict[str, int], *, limits: DocumentLimits | None=None) -> None` — [строка 111](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_text_writer.py#L111)
- `write_formula(paragraph: Any, formula: Formula, report: ConversionReport, location: str) -> None` — [строка 211](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_text_writer.py#L211)

Импорты: `__future__`, `docx.enum.text`, `docx.opc.constants`, `docx.oxml`, `docx.oxml.ns`, `opendoc_formats.errors`, `opendoc_formats.ooxml.docx_whitespace`, `opendoc_formats.ooxml.headings`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.package`, `opendoc_formats.ooxml.paragraph_flow`, `opendoc_formats.ooxml.paragraph_frame`, `opendoc_formats.ooxml.paragraph_indent`, `opendoc_formats.ooxml.positioned_text`, `opendoc_formats.ooxml.run_position`, `opendoc_formats.ooxml.run_spacing`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.docx_drawing_writer`, `opendoc_formats.writers.docx_html_links`, `opendoc_formats.writers.docx_html_lists`, `opendoc_formats.writers.docx_notes_writer`, `opendoc_formats.writers.docx_style_writer`, `opendoc_formats.writers.mathml_to_omml`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.limits`, `typing`, `urllib.parse`

## src/opendoc_formats/writers/docx_to_latex.py

Конвертер DOCX → LaTeX.

- `DocxToLatexConverter` — [строка 59](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_to_latex.py#L59)
- `name(self) -> str` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_to_latex.py#L61)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 64](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_to_latex.py#L64)

Импорты: `__future__`, `docx`, `docx.oxml.ns`, `opendoc_formats.errors`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.support.latex`, `opendoc_formats.types`, `opendoc_formats.writers.base`, `pathlib`, `typing`

Тесты: [test_pdf_to_docx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_to_docx.py#L1)

## src/opendoc_formats/writers/docx_writer.py

Экспорт богатой промежуточной модели в редактируемый DOCX.

- `write_docx_model(document: DocumentModel, output_path: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None, profile: DocxProfile | None=None) -> ConversionReport` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/docx_writer.py#L39)

Импорты: `__future__`, `collections.abc`, `docx`, `docx.enum.section`, `docx.oxml`, `functools`, `opendoc_formats.docx_profile`, `opendoc_formats.errors`, `opendoc_formats.fonts`, `opendoc_formats.fonts.docx_embedding`, `opendoc_formats.fonts.resource_fonts`, `opendoc_formats.ooxml.docx_defaults`, `opendoc_formats.ooxml.group_geometry`, `opendoc_formats.ooxml.headings`, `opendoc_formats.ooxml.layout`, `opendoc_formats.ooxml.orphans`, `opendoc_formats.ooxml.package`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.support.object_mapping`, `opendoc_formats.writers.color_preflight`, `opendoc_formats.writers.docx_drawing_writer`, `opendoc_formats.writers.docx_flow`, `opendoc_formats.writers.docx_section_writer`, `opendoc_formats.writers.docx_style_writer`, `opendoc_formats.writers.docx_table_writer`, `opendoc_formats.writers.docx_text_writer`, `opendoc_formats.writers.font_preflight`, `opendoc_formats.writers.html_resources`, `opendoc_formats.writers.pdf_docx_cells`, `opendoc_formats.writers.pdf_docx_model`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.limits`, `pathlib`, `typing`

Тесты: [test_format_audit.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/native/test_format_audit.py#L1), [test_docx_layout_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_layout_roundtrip.py#L1), [test_docx_typed_widths.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_docx_typed_widths.py#L1), [test_font_subset_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_font_subset_cancellation.py#L1), [test_opc_orphans.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_opc_orphans.py#L1), [test_docx_flow.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_flow.py#L1), [test_docx_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_writer.py#L1), [test_html_normalize.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_normalize.py#L1), [test_pdf_docx_preparation_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_preparation_cancellation.py#L1)

## src/opendoc_formats/writers/epub_writer.py

Finite EPUB 3 export using the shared HTML renderer and Python's standard library.

- `write_epub_model(document: DocumentModel, output_path: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> ConversionReport` — [строка 267](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/epub_writer.py#L267)

Импорты: `__future__`, `collections.abc`, `copy`, `dataclasses`, `datetime`, `html.parser`, `opendoc_formats.epub_metadata`, `opendoc_formats.native.epub`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.inline_svg`, `opendoc_formats.support.io`, `opendoc_formats.writers.html_resources`, `opendoc_formats.writers.html_writer`, `opendoc_model`, `pathlib`, `tempfile`, `urllib.parse`, `zipfile`

Тесты: [test_epub_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_epub_writer.py#L1)

## src/opendoc_formats/writers/extracted_text.py

Serialize extracted plain text independently of OCR engines or applications.

- `write_extracted_text(text: str, output_path: str | Path, *, format_id: str) -> Path` — [строка 8](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/extracted_text.py#L8)

Импорты: `docx`, `opendoc_formats.support.io`, `opendoc_formats.support.latex`, `pathlib`

Тесты: [test_full_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_full_contract.py#L1)

## src/opendoc_formats/writers/font_preflight.py

Shared font preflight for model exporters.

- `prepare_fonts(document: DocumentModel, report: ConversionReport, *, limits: DocumentLimits | None=None, resolver: FontResolver | None=None) -> DocumentModel` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/font_preflight.py#L14)

Импорты: `__future__`, `opendoc_formats.fonts`, `opendoc_formats.fonts.resolver`, `opendoc_formats.support.cancellation`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.limits`

Тесты: [test_docx_font_inheritance.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_docx_font_inheritance.py#L1)

## src/opendoc_formats/writers/html_borders.py

Bounded visual projection of common table borders to static CSS.

- `table_border_styles(table: Table, report: ConversionReport, location: str) -> tuple[list[str], dict[int, list[str]]]` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_borders.py#L37)

Импорты: `__future__`, `opendoc_model`

## src/opendoc_formats/writers/html_layout.py

Подготовка геометрии отображаемых объектов для браузерного HTML.

- `HtmlLayoutStage` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_layout.py#L24)
- `execute(self, value: StageValue, context: StageContext) -> StageResult` — [строка 30](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_layout.py#L30)
- `geometry_styles(box: Box | None, properties: Any, *, positioned: bool, browser: bool=False) -> list[str]` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_layout.py#L87)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.stages`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.units`, `typing`

Тесты: [test_html_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_layout.py#L1)

## src/opendoc_formats/writers/html_lists.py

Serialize model list paragraphs as nested semantic HTML lists.

- `render_blocks(blocks: Iterable[od.Block], render: Callable[[od.Block], str]) -> str` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_lists.py#L11)

Импорты: `__future__`, `collections.abc`, `opendoc_model.document_model`

## src/opendoc_formats/writers/html_normalize.py

Нормализация ссылок и закладок модели для HTML без изменения источника.

- `HtmlNormalizeStage` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_normalize.py#L22)
- `execute(self, value: StageValue, context: StageContext) -> StageResult` — [строка 28](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_normalize.py#L28)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.stages`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `urllib.parse`

Тесты: [test_html_normalize.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_normalize.py#L1)

## src/opendoc_formats/writers/html_resources.py

Подготовка снимка изображений для переносимого HTML до записи результата.

- `HtmlResourceStage` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_resources.py#L40)
- `execute(self, value: StageValue, context: StageContext) -> StageResult` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_resources.py#L46)
- `document_images(document: DocumentModel) -> Iterator[tuple[Image, str]]` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_resources.py#L94)
- `image_data_uri(resource: Resource) -> str` — [строка 102](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_resources.py#L102)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.stages`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`

Тесты: [test_html_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_resources.py#L1), [test_pdf_mapping_history.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_mapping_history.py#L1), [test_pdf_svg_mapping.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_svg_mapping.py#L1)

## src/opendoc_formats/writers/html_verify.py

Проверка внутренних ссылок сериализованного HTML перед публикацией.

- `HtmlVerifyStage` — [строка 38](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_verify.py#L38)
- `execute(self, value: StageValue, context: StageContext) -> StageResult` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_verify.py#L44)
- `publish_verified_html(html: str, output: Path, report: ConversionReport) -> None` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_verify.py#L79)

Импорты: `__future__`, `collections`, `dataclasses`, `html.parser`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.stages`, `opendoc_model.diagnostics`, `pathlib`, `urllib.parse`

## src/opendoc_formats/writers/html_writer.py

Экспорт богатой промежуточной модели в самодостаточный HTML.

- `write_html_model(document: DocumentModel, output_path: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> ConversionReport` — [строка 71](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/html_writer.py#L71)

Импорты: `__future__`, `html`, `opendoc_formats.fonts.html_embedding`, `opendoc_formats.fonts.resource_fonts`, `opendoc_formats.html_tables`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.inline_svg`, `opendoc_formats.support.mathml`, `opendoc_formats.writers.color_inheritance`, `opendoc_formats.writers.color_preflight`, `opendoc_formats.writers.font_preflight`, `opendoc_formats.writers.html_borders`, `opendoc_formats.writers.html_layout`, `opendoc_formats.writers.html_lists`, `opendoc_formats.writers.html_normalize`, `opendoc_formats.writers.html_resources`, `opendoc_formats.writers.html_verify`, `opendoc_formats.writers.pptx_to_html._omml`, `opendoc_formats.writers.pptx_to_html._pptx_lib`, `opendoc_formats.writers.stages`, `opendoc_model`, `opendoc_model.color`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.limits`, `opendoc_model.units`, `pathlib`, `typing`, `urllib.parse`

Тесты: [test_html_chart_statistics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_chart_statistics.py#L1), [test_html_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_layout.py#L1), [test_html_normalize.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_normalize.py#L1), [test_html_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_resource_fonts.py#L1), [test_html_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_resources.py#L1), [test_html_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_writer.py#L1), [test_pdf_cell_images.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_cell_images.py#L1), [test_pptx_custom_errors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_custom_errors.py#L1), [test_pptx_error_directions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_error_directions.py#L1), [test_pptx_multiple_trends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_multiple_trends.py#L1), [test_pptx_trend_forecast.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_trend_forecast.py#L1)

## src/opendoc_formats/writers/latex_lists.py

Project SDK list membership into native TeX scopes and counters.

- `list_paragraphs(document: DocumentModel, paragraphs: list[tuple[Paragraph, str]], *, limits: DocumentLimits | None) -> str` — [строка 9](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/latex_lists.py#L9)

Импорты: `opendoc_formats.support.cancellation`, `opendoc_formats.tex_lists`, `opendoc_model`

## src/opendoc_formats/writers/latex_tables.py

Editable finite tabular output, without an Office intermediate or images.

- `table_tex(table: Table, render: Callable[[Paragraph], str | None], *, limits: DocumentLimits | None=None) -> str | None` — [строка 11](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/latex_tables.py#L11)

Импорты: `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_formats.tex_tables`, `opendoc_model`

## src/opendoc_formats/writers/latex_text.py

Dependency-free finite TeX text/table profile; other objects retain the DOCX route.

- `native_text(document: DocumentModel, *, limits: DocumentLimits | None) -> str | None` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/latex_text.py#L40)
- `paragraph_tex(document: DocumentModel, block: Paragraph, *, limits: DocumentLimits | None) -> str | None` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/latex_text.py#L94)

Импорты: `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.latex`, `opendoc_formats.tex_headings`, `opendoc_formats.tex_math`, `opendoc_formats.writers.latex_lists`, `opendoc_formats.writers.latex_tables`, `opendoc_model`

## src/opendoc_formats/writers/latex_writer.py

Native text-to-TeX export, with the established bridge for other objects.

- `write_latex_model(document: DocumentModel, output_path: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> ConversionReport` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/latex_writer.py#L16)

Импорты: `collections.abc`, `opendoc_formats.support.backends`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.support.latex`, `opendoc_formats.tex_headings`, `opendoc_formats.tex_tables`, `opendoc_formats.writers.docx_to_latex`, `opendoc_formats.writers.docx_writer`, `opendoc_formats.writers.latex_text`, `opendoc_model`, `pathlib`, `tempfile`

Тесты: [test_latex_native_text.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_latex_native_text.py#L1)

## src/opendoc_formats/writers/mathml_to_omml.py

Compatibility entry point for the shared MathML-to-Office-Math structure converter.


Импорты: `opendoc_model.mathml`

Тесты: [test_mathml_decorations.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_decorations.py#L1), [test_mathml_pptx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_pptx.py#L1)

## src/opendoc_formats/writers/pdf_docx_borders.py

Project only proven complete PDF grid strokes into editable Word cell borders.

- `project_table_borders(document: DocumentModel, section: Section) -> None` — [строка 10](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_borders.py#L10)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_model`

## src/opendoc_formats/writers/pdf_docx_cells.py

Measured native PDF cell baselines after Word font resolution.

- `prepare_cell_baselines(cell: TableCell) -> None` — [строка 23](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_cells.py#L23)
- `fit_virtual_tables(document: DocumentModel, *, limits: DocumentLimits | None) -> None` — [строка 58](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_cells.py#L58)

Импорты: `__future__`, `opendoc_formats.fonts.word_metrics`, `opendoc_formats.support.cancellation`, `opendoc_model`

## src/opendoc_formats/writers/pdf_docx_graphics.py

Project verified native PDF clip scopes into Word pictures without page rasterization.

- `prepare_section_graphics(document: DocumentModel, section: Section, *, limits: DocumentLimits | None) -> None` — [строка 31](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_graphics.py#L31)
- `verify_text_clip(properties: dict, evidence: dict) -> None` — [строка 105](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_graphics.py#L105)
- `clip_svg(root: ET.Element, clips: list[dict], box: Box, *, max_commands: int=50000) -> None` — [строка 169](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_graphics.py#L169)
- `install_svg(document: DocumentModel, image: Image, source: Resource, root: ET.Element, box: Box) -> None` — [строка 249](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_graphics.py#L249)
- `word_svg_bytes(root: ET.Element) -> bytes` — [строка 261](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_graphics.py#L261)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_group_compositor`, `opendoc_formats.writers.pdf_native_groups`, `opendoc_formats.writers.pdf_scope_projection`, `opendoc_model`, `xml.etree`

## src/opendoc_formats/writers/pdf_docx_images.py

Represent orthogonal native PDF image matrices using editable Word pictures.

- `prepare_image_transform(image: Image) -> None` — [строка 12](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_images.py#L12)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_model`

Тесты: [test_pdf_docx_complex.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_complex.py#L1)

## src/opendoc_formats/writers/pdf_docx_model.py

Private fixed-layout Word view of the public PDF model; source stays unchanged.

- `prepare_pdf_docx(document: DocumentModel, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None) -> DocumentModel` — [строка 41](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_model.py#L41)

Импорты: `__future__`, `collections.abc`, `copy`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.fonts.resource_fonts`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_model`, `opendoc_formats.readers.pdf_scopes`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_docx_borders`, `opendoc_formats.writers.pdf_docx_graphics`, `opendoc_formats.writers.pdf_docx_images`, `opendoc_formats.writers.pdf_docx_paint`, `opendoc_formats.writers.pdf_docx_vectors`, `opendoc_model`, `opendoc_model.limits`

Тесты: [test_pdf_docx_preparation_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_preparation_cancellation.py#L1), [test_pdf_group_scopes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_group_scopes.py#L1)

## src/opendoc_formats/writers/pdf_docx_paint.py

Map measured PDF paint order to Word's drawing and body-text planes.

- `prepare_text_paint(paragraph: Paragraph) -> None` — [строка 10](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_paint.py#L10)
- `prepare_page_paint(section: Section, *, limits: DocumentLimits | None) -> None` — [строка 38](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_paint.py#L38)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_model`

## src/opendoc_formats/writers/pdf_docx_vectors.py

Keep supported PDF path objects as separate, positioned Word SVG pictures.

- `convert_vector(document: DocumentModel, image: Image, location: str) -> None` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_docx_vectors.py#L13)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_docx_graphics`, `opendoc_formats.writers.pdf_vectors`, `opendoc_model`, `xml.etree`

## src/opendoc_formats/writers/pdf_fixed_catalog.py

Write checked, inert catalog fields with fresh references.

- `install(pdf: Any, source: Catalog, metadata: dict[str, Any]) -> None` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_catalog.py#L29)

Импорты: `__future__`, `opendoc_formats.native.pdf_fixed_catalog`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.writers.pdf_fixed_navigation`, `typing`

## src/opendoc_formats/writers/pdf_fixed_cmap.py

Finite horizontal PDF CMaps. Never run or forward a source PostScript program.

- `emit(mapping: dict[int, int | str], *, cid: bool, simple: bool=False) -> bytes` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_cmap.py#L15)
- `install_simple(page: Any, alias: str, face: Embedded, installed: dict[int, Embedded]) -> None` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_cmap.py#L37)
- `generated_widths(pdf: Any, ref: int, budget: SyntaxBudget) -> dict[int, float]` — [строка 68](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_cmap.py#L68)
- `install(pdf: Any, xref: int, program: bytes, face: Embedded, budget: SyntaxBudget) -> None` — [строка 103](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_cmap.py#L103)

Импорты: `__future__`, `decimal`, `opendoc_formats.fonts.fixed_cff`, `opendoc_formats.fonts.sfnt_ligatures`, `opendoc_formats.native.pdf_fixed_cmap`, `opendoc_formats.native.pdf_fixed_paints`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_fixed_simple.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_fixed_simple.py#L1)

## src/opendoc_formats/writers/pdf_fixed_flow.py

Plan explicit forward flow through occupied and empty PDF frames.

- `Layout` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_flow.py#L22)
- `Row` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_flow.py#L33)
- `FrameCursor` — [строка 50](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_flow.py#L50)
- `take(self, trace: dict[str, Any]) -> tuple[Row, float, float, float] | None` — [строка 57](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_flow.py#L57)
- `plan(baseline_pdf: Any, target: Any, pages: list[Any], layouts: list[Layout], supplied: dict[int, list[Shape]], links: Links, budget: SyntaxBudget, fonts: list[dict[Embedded | str, str]]) -> list[tuple[int, int]]` — [строка 185](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_flow.py#L185)
- `verify_chain(before: Any, after: Any, layouts: list[Layout], chain: list[tuple[int, int]]) -> None` — [строка 348](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_flow.py#L348)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_fixed_cmap`, `opendoc_formats.writers.pdf_fixed_frames`, `opendoc_formats.writers.pdf_fixed_paints`, `opendoc_formats.writers.pdf_fixed_wrap`, `typing`

## src/opendoc_formats/writers/pdf_fixed_frames.py

Bound horizontal PDF edits using original geometry, before new glyphs can cross a gutter.

- `checked_frames(pages: list[Any], frames: PageFrames | None) -> dict[int, list[Shape]]` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L18)
- `Contour` — [строка 135](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L135)
- `interval(self, top: float, bottom: float) -> tuple[float, float]` — [строка 145](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L145)
- `Polygon` — [строка 182](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L182)
- `interval(self, top: float, bottom: float) -> tuple[float, float]` — [строка 186](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L186)
- `Region` — [строка 225](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L225)
- `line_interval(shape: Shape | Region, top: float, bottom: float) -> tuple[float, float]` — [строка 230](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L230)
- `outline_bands(items: list[Any], width: float) -> Shape` — [строка 287](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L287)
- `Branches` — [строка 490](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L490)
- `select(self, x: float, y: float) -> Shape` — [строка 494](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L494)
- `CurvedBranches` — [строка 560](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L560)
- `select(self, x: float, y: float) -> Contour | Shape` — [строка 569](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L569)
- `frame_outline(items: list[Any], width: float, *, miter: bool=True) -> Shape | Contour | Polygon | Branches | CurvedBranches` — [строка 689](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L689)
- `line_frames(page: Any, changed: set[int], supplied: list[Shape], operations: list[tuple[Any, ...]]) -> tuple[dict[int, Region], dict[int, frozenset[int]]]` — [строка 869](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_frames.py#L869)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `math`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `typing`

Тесты: [test_pdf_frame_wrap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_frame_wrap.py#L1)

## src/opendoc_formats/writers/pdf_fixed_navigation.py

Rebuild only checked, inert PDF navigation with fresh object references.

- `project(nav: Navigation, outline: od.Outline | None, integration: Any, limits: od.DocumentLimits) -> Navigation` — [строка 47](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_navigation.py#L47)
- `install(pdf: Any, nav: Navigation) -> None` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_navigation.py#L113)

Импорты: `__future__`, `dataclasses`, `decimal`, `opendoc_formats.native.pdf_fixed_navigation`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/writers/pdf_fixed_paints.py

Compare a closed subset of PDF paint operations, without executing source content.

- `stroke_dashes(value: str, expected: tuple[tuple[float, ...], float]) -> str | None` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_paints.py#L17)
- `install_profiles(page: Any, operations: list[tuple[Any, ...]], installed: dict[Profile, int]) -> None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_paints.py#L34)
- `ink_command(ink: Ink, profiles: dict[Profile, int] | None) -> str` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_paints.py#L55)
- `text_stream(operation: tuple[Any, ...], resource: str, profiles: dict[Profile, int] | None=None, *, inherit_ink: bool=False) -> bytes` — [строка 62](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_paints.py#L62)
- `show(page: Any, operation: tuple[Any, ...], resource: str, profiles: dict[Profile, int] | None=None) -> None` — [строка 101](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_paints.py#L101)
- `append_stream(page: Any, data: bytes) -> None` — [строка 106](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_paints.py#L106)

Импорты: `__future__`, `decimal`, `opendoc_formats.native.pdf_fixed_icc`, `opendoc_formats.native.pdf_fixed_paints`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.pdf_graphics`, `typing`

Тесты: [test_pdf_frame_wrap.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_frame_wrap.py#L1), [test_pdf_neutral.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral.py#L1)

## src/opendoc_formats/writers/pdf_fixed_table.py

Rebuild verified tagged table paints where semantic cells group several PDF operations.

- `verify_model(model: od.DocumentModel, data: bytes, limits: od.DocumentLimits) -> None` — [строка 44](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_table.py#L44)
- `emit(page: Any, operations: list[tuple[Any, ...]], profiles: dict[Profile, int], installed: dict[int, Embedded]) -> tuple[int, int]` — [строка 53](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_table.py#L53)
- `verify_pages(before: Any, after: Any) -> None` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_table.py#L79)

Импорты: `__future__`, `decimal`, `opendoc_formats.native.pdf_fixed_icc`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.readers.pdf_model`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_fixed_cmap`, `opendoc_formats.writers.pdf_fixed_paints`, `typing`

## src/opendoc_formats/writers/pdf_fixed_wrap.py

Wrap measured horizontal Type 0 text at preserved space glyphs.

- `wrap_page(page: Any, operations: list[tuple[Any, ...]], aliases: dict[int, str], frames: dict[int, Region], planned: dict[int, list[tuple[Any, ...]]] | None=None, fonts: dict[Embedded | str, str] | None=None) -> list[int]` — [строка 96](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_fixed_wrap.py#L96)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_fixed_frames`, `opendoc_formats.writers.pdf_fixed_paints`, `typing`

Тесты: [test_pdf_neutral_cff.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral_cff.py#L1)

## src/opendoc_formats/writers/pdf_flow.py

Reserve inline image space and capture its actual Story page position.

- `PdfFlowRenderer` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_flow.py#L15)
- `__init__(self, document: DocumentModel, report: ConversionReport, flow_ids: dict[str, str], mapping: Any=None, *, limits: DocumentLimits | None=None) -> None` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_flow.py#L16)
- `record_position(positions: dict[tuple[str, int], tuple[float, ...]], position: Any) -> None` — [строка 94](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_flow.py#L94)
- `next_flow_break(html: str, positions: dict[tuple[str, int], tuple[float, ...]], bottom: float, forced: set[str]) -> tuple[str, str] | None` — [строка 105](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_flow.py#L105)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.ooxml.table_grid`, `opendoc_formats.writers.html_resources`, `opendoc_formats.writers.html_writer`, `opendoc_model`, `opendoc_model.limits`, `typing`

Тесты: [test_pdf_cell_images.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_cell_images.py#L1), [test_pdf_flow_pagination.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_flow_pagination.py#L1)

## src/opendoc_formats/writers/pdf_group_compositor.py

Exact planar RGB rectangle composition; no bitmap or SVG filter fallback.

- `project_rectangular_groups(document: DocumentModel, section: Section, evidence: dict, *, limits: DocumentLimits | None) -> dict` — [строка 61](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_group_compositor.py#L61)

Импорты: `__future__`, `copy`, `dataclasses`, `opendoc_formats.pdf_graphics`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_docx_graphics`, `opendoc_formats.writers.pdf_vectors`, `opendoc_model`, `xml.etree`

## src/opendoc_formats/writers/pdf_interactive.py

Bounded native PDF interactions; source actions are never executed.

- `write_interactions(pdf: Any, document: DocumentModel, report: ConversionReport, pages: dict[str, tuple[int, tuple[float, float], bool]], cancelled: Callable[[], bool], *, limits: DocumentLimits | None=None) -> None` — [строка 14](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_interactive.py#L14)

Импорты: `__future__`, `opendoc_formats.writers.pdf_outline`, `opendoc_model`, `opendoc_model.limits`, `typing`

## src/opendoc_formats/writers/pdf_native_groups.py

Translate verified PDF vector occurrences into native editable scene groups.

- `project_native_groups(document: DocumentModel, section: Section, scene: VectorScene | None, evidence: dict, *, limits: DocumentLimits | None) -> dict` — [строка 33](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_native_groups.py#L33)

Импорты: `__future__`, `copy`, `dataclasses`, `opendoc_formats.ooxml.group_geometry`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pdf_vectors`, `opendoc_model`

## src/opendoc_formats/writers/pdf_neutral.py

Rebuild fixed RGB pages only when their original paint programs can be proved.

- `rebuild(model: od.DocumentModel, integration: Any, limits: od.DocumentLimits, metadata: dict[str, Any]) -> tuple[bytes, int, int]` — [строка 357](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_neutral.py#L357)

Импорты: `__future__`, `dataclasses`, `decimal`, `opendoc_formats.fonts.fixed_cff`, `opendoc_formats.native.pdf_fixed`, `opendoc_formats.native.pdf_fixed_catalog`, `opendoc_formats.native.pdf_fixed_icc`, `opendoc_formats.native.pdf_fixed_navigation`, `opendoc_formats.native.pdf_structure`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.native.sfnt`, `opendoc_formats.pdf_graphics`, `opendoc_formats.pdf_page_geometry`, `opendoc_formats.readers.pdf_font_bindings`, `opendoc_formats.readers.pdf_geometry`, `opendoc_formats.readers.pdf_graphics_state`, `opendoc_formats.readers.pdf_paint`, `opendoc_formats.readers.pdf_styles`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers`, `opendoc_formats.writers.pdf_fixed_frames`, `opendoc_formats.writers.pdf_fixed_paints`, `opendoc_formats.writers.pdf_structure`, `opendoc_formats.writers.pdf_vectors`, `typing`

Тесты: [test_pdf_neutral.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_neutral.py#L1)

## src/opendoc_formats/writers/pdf_outline.py

Write shared outline hierarchy with explicit page and anchor destination maps.

- `write_outline(pdf: Any, document: DocumentModel, report: ConversionReport, pages: dict[str, tuple[int, tuple[float, float], bool]], anchors: dict[str, tuple[int, tuple[float, float]]], source_origins: dict[int, tuple[float, float]] | None=None, *, limits: DocumentLimits | None=None) -> None` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_outline.py#L22)

Импорты: `__future__`, `opendoc_model`, `opendoc_model.limits`, `typing`, `urllib.parse`

## src/opendoc_formats/writers/pdf_rasters.py

Bounded native raster transforms and placement in PDF page and Story coordinates.

- `PdfRaster` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_rasters.py#L27)
- `prepare_rasters(document: DocumentModel, report: ConversionReport, cancelled: Callable[[], bool], mapping: Any=None, *, limits: DocumentLimits | None=None) -> tuple[DocumentModel, list[list[PdfRaster]]]` — [строка 73](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_rasters.py#L73)
- `draw_rasters(page: Any, rasters: list[PdfRaster], cancelled: Callable[[], bool], *, mapping: Any=None, page_index: int=0) -> None` — [строка 229](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_rasters.py#L229)

Импорты: `__future__`, `collections.abc`, `dataclasses`, `opendoc_formats.support.pdf_mapping_history`, `opendoc_model`, `opendoc_model.limits`, `typing`

## src/opendoc_formats/writers/pdf_resources.py

Подготовка изображений для PDF Story без изменения исходной модели.

- `PdfResourceStage` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_resources.py#L17)
- `execute(self, value: StageValue, context: StageContext) -> StageResult` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_resources.py#L24)

Импорты: `__future__`, `dataclasses`, `opendoc_formats.writers.html_resources`, `opendoc_formats.writers.stages`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `typing`

Тесты: [test_pdf_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resources.py#L1), [test_pdf_svg_mapping.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_svg_mapping.py#L1)

## src/opendoc_formats/writers/pdf_scope_projection.py

Resolve authoritative SDK scopes into a private native-evidence projection.

- `project_scopes(document: DocumentModel, section: Section, *, limits: DocumentLimits | None) -> dict` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_scope_projection.py#L24)

Импорты: `__future__`, `copy`, `opendoc_formats.readers.pdf_scopes`, `opendoc_formats.support.cancellation`, `opendoc_model`

## src/opendoc_formats/writers/pdf_structure.py

Emit validated structure elements with fresh page and object references.

- `join_text(page: Any, operations: list[tuple[Any, ...]]) -> None` — [строка 93](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_structure.py#L93)
- `install(target: Any, tree: Structure, pages: list[Any] | None=None) -> None` — [строка 107](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_structure.py#L107)

Импорты: `decimal`, `opendoc_formats.native.pdf_structure`, `opendoc_formats.native.pdf_syntax`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/writers/pdf_text_verify.py

Bounded check of rendered plain text before PDF publication.

- `verify_section_text(pdf: Any, section: Section, report: ConversionReport, location: str) -> None` — [строка 40](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_text_verify.py#L40)

Импорты: `__future__`, `collections.abc`, `opendoc_model`, `typing`

Тесты: [test_pdf_text_content.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_text_content.py#L1)

## src/opendoc_formats/writers/pdf_to_docx.py

- `PdfModelConverter` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L18)
- `name(self) -> str` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L22)
- `__init__(self, *, import_options: ImportOptions | None=None, export_options: ExportOptions | None=None) -> None` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L25)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L29)
- `Pdf2DocxConverter` — [строка 108](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L108)
- `name(self) -> str` — [строка 110](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L110)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 113](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L113)
- `PyMuPdfConverter` — [строка 134](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L134)
- `name(self) -> str` — [строка 144](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L144)
- `__init__(self, render_dpi: int=150, text_threshold: int=50) -> None` — [строка 147](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L147)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 151](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L151)
- `LibreOfficeConverter` — [строка 222](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L222)
- `name(self) -> str` — [строка 231](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L231)
- `__init__(self, libreoffice_path: str | None=None) -> None` — [строка 234](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L234)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 253](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L253)
- `FanOutConverter` — [строка 268](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L268)
- `name(self) -> str` — [строка 278](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L278)
- `__init__(self, tools: list[str] | None=None) -> None` — [строка 281](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L281)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 286](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L286)
- `create_converter(tool: str) -> BaseConverter` — [строка 334](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_to_docx.py#L334)

Импорты: `__future__`, `dataclasses`, `docx`, `docx.shared`, `opendoc_formats`, `opendoc_formats.errors`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.document_limits`, `opendoc_formats.support.io`, `opendoc_formats.support.object_mapping`, `opendoc_formats.writers.base`, `opendoc_formats.writers.docx_postprocess`, `opendoc_model`, `pathlib`, `typing`

Тесты: [test_pdf_docx_complex.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_complex.py#L1), [test_pdf_docx_graphics.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_graphics.py#L1), [test_pdf_docx_preparation_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_docx_preparation_cancellation.py#L1), [test_pdf_group_scopes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_group_scopes.py#L1), [test_pdf_model_docx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_model_docx.py#L1), [test_pdf_to_docx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_to_docx.py#L1)

## src/opendoc_formats/writers/pdf_unicode.py

Restore unambiguous ligature text in PDFs generated by the Story backend.

- `restore_ligature_unicode(pdf: Any, report: ConversionReport, location: str) -> None` — [строка 28](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_unicode.py#L28)

Импорты: `__future__`, `fontTools.ttLib`, `io`, `opendoc_formats.errors`, `opendoc_formats.fonts.sfnt_ligatures`, `opendoc_formats.support.cancellation`, `opendoc_model`, `typing`

Тесты: [test_native_font_context_classes.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_classes.py#L1), [test_native_font_context_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_gsub.py#L1), [test_native_font_context_rules.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_context_rules.py#L1), [test_native_font_ligatures.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_ligatures.py#L1), [test_native_font_reverse_gsub.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_native_font_reverse_gsub.py#L1), [test_pdf_unicode.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_unicode.py#L1)

## src/opendoc_formats/writers/pdf_vectors.py

Bounded native PDF paths, separated from raster HTML resources.

- `PdfVector` — [строка 21](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_vectors.py#L21)
- `prepare_vectors(document: DocumentModel, report: ConversionReport, cancelled: Callable[[], bool], mapping: Any=None, *, guarded: set[str] | None=None, revision_error: str | None=None) -> tuple[DocumentModel, list[list[PdfVector]]]` — [строка 116](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_vectors.py#L116)
- `draw_vectors(page: Any, vectors: list[PdfVector], cancelled: Callable[[], bool]) -> None` — [строка 212](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_vectors.py#L212)

Импорты: `__future__`, `dataclasses`, `opendoc_model`, `opendoc_model.color`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `typing`

## src/opendoc_formats/writers/pdf_writer.py

Экспорт DocumentModel в PDF через встроенный HTML-layout PyMuPDF.

- `write_pdf_model(document: DocumentModel, output_path: str | Path, *, cancelled: Callable[[], bool] | None=None, limits: DocumentLimits | None=None) -> ConversionReport` — [строка 27](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pdf_writer.py#L27)

Импорты: `__future__`, `contextlib`, `dataclasses`, `opendoc_formats.errors`, `opendoc_formats.fonts.embedding`, `opendoc_formats.fonts.html_embedding`, `opendoc_formats.fonts.resource_fonts`, `opendoc_formats.native.pdf_fixed_revisions`, `opendoc_formats.pdf_graphics`, `opendoc_formats.pdf_page_geometry`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.support.object_mapping`, `opendoc_formats.writers.color_inheritance`, `opendoc_formats.writers.color_preflight`, `opendoc_formats.writers.font_preflight`, `opendoc_formats.writers.html_writer`, `opendoc_formats.writers.pdf_flow`, `opendoc_formats.writers.pdf_interactive`, `opendoc_formats.writers.pdf_neutral`, `opendoc_formats.writers.pdf_outline`, `opendoc_formats.writers.pdf_rasters`, `opendoc_formats.writers.pdf_resources`, `opendoc_formats.writers.pdf_text_verify`, `opendoc_formats.writers.pdf_unicode`, `opendoc_formats.writers.pdf_vectors`, `opendoc_formats.writers.stages`, `opendoc_model`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`, `typing`

Тесты: [test_pdf_flow_pagination.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_flow_pagination.py#L1), [test_pdf_raster_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_raster_roundtrip.py#L1), [test_pdf_resource_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resource_fonts.py#L1), [test_pdf_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resources.py#L1), [test_pdf_vectors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_vectors.py#L1), [test_pdf_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_writer.py#L1)

## src/opendoc_formats/writers/pptx_background_writer.py

Editable background gradient using a bounded native hint and current visible stops.

- `write_gradient(slide: Any, properties: dict[str, Any]) -> bool` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_background_writer.py#L13)

Импорты: `__future__`, `opendoc_formats.ooxml.pptx_gradient`, `opendoc_formats.support.cancellation`, `typing`

## src/opendoc_formats/writers/pptx_cell_writer.py

Explicit cell appearance; no dependency on source table style IDs.

- `configure_cell(cell: Any, properties: dict[str, Any], report: od.ConversionReport, location: str) -> None` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_cell_writer.py#L16)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pptx_text_writer`, `opendoc_model.color`, `opendoc_model.diagnostics`, `pptx.dml.color`, `pptx.enum.text`, `pptx.oxml.xmlchemy`, `pptx.util`, `typing`

## src/opendoc_formats/writers/pptx_chart_settings.py

Native axis scales and titles, independent of chart data/workbook generation.

- `configure_chart(chart: Any, data: dict[str, Any], report: od.ConversionReport, location: str) -> None` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_chart_settings.py#L16)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `pptx.chart.axis`, `pptx.enum.chart`, `typing`

## src/opendoc_formats/writers/pptx_chart_writer.py

Native chart data export, including stacking and independent XY series.

- `write_chart(slide: Any, data: dict[str, Any], geometry: tuple[int, int, int, int], report: od.ConversionReport, location: str) -> bool` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_chart_writer.py#L95)

Импорты: `__future__`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pptx_chart_settings`, `opendoc_formats.writers.pptx_combo_writer`, `opendoc_formats.writers.pptx_label_writer`, `opendoc_formats.writers.pptx_plot_writer`, `opendoc_formats.writers.pptx_point_writer`, `opendoc_formats.writers.pptx_statistics_writer`, `opendoc_formats.writers.pptx_text_writer`, `opendoc_model.diagnostics`, `pptx.chart.data`, `pptx.enum.chart`, `typing`

## src/opendoc_formats/writers/pptx_combo_writer.py

Compose native category plots against one shared embedded workbook.

- `is_combo(data: dict[str, Any]) -> bool` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_combo_writer.py#L15)
- `compose_combo(data: dict[str, Any], chart_data: Any, kind_for: Callable[[dict[str, Any]], Any]) -> tuple[list[Any], list[Any]]` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_combo_writer.py#L22)
- `install_combo(chart: Any, scene: tuple[list[Any], list[Any]]) -> None` — [строка 95](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_combo_writer.py#L95)

Импорты: `__future__`, `collections.abc`, `copy`, `itertools`, `opendoc_formats.support.cancellation`, `pptx.chart.xmlwriter`, `pptx.oxml`, `typing`

## src/opendoc_formats/writers/pptx_geometry_writer.py

Restore editable DrawingML shapes instead of substituting text boxes.

- `write_shape(slide: Any, meta: dict[str, Any], geometry: tuple[int, int, int, int], report: od.ConversionReport, location: str) -> Any` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_geometry_writer.py#L16)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pptx_text_writer`, `opendoc_model.diagnostics`, `pptx.enum.shapes`, `pptx.util`, `typing`

## src/opendoc_formats/writers/pptx_image_writer.py

Native raster and SVG package resources for PPTX.

- `write_image(slide: Any, image: od.Image, document: od.DocumentModel, geometry: tuple[int, int, int, int], report: od.ConversionReport, location: str) -> Any` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_image_writer.py#L15)

Импорты: `__future__`, `io`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `pathlib`, `pptx.opc.constants`, `pptx.opc.package`, `pptx.oxml`, `pptx.oxml.ns`, `typing`

## src/opendoc_formats/writers/pptx_label_writer.py

Нативные подписи данных на уровне набора диаграмм и отдельного ряда.

- `configure_labels(*, chart: Any, data: dict[str, Any], report: ConversionReport, location: str) -> None` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_label_writer.py#L24)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `typing`

## src/opendoc_formats/writers/pptx_objects_writer.py

Native PPTX tables and category charts.

- `write_table(slide: Any, block: od.Table, geometry: tuple[int, int, int, int], report: od.ConversionReport, location: str, *, limits: od.DocumentLimits | None=None) -> None` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_objects_writer.py#L17)
- `write_chart(slide: Any, data: dict[str, Any], geometry: tuple[int, int, int, int], report: od.ConversionReport, location: str) -> bool` — [строка 108](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_objects_writer.py#L108)

Импорты: `__future__`, `opendoc_formats.ooxml.table_grid`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pptx_cell_writer`, `opendoc_formats.writers.pptx_chart_writer`, `opendoc_formats.writers.pptx_text_writer`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pptx.util`, `typing`

## src/opendoc_formats/writers/pptx_paragraph_writer.py

Native paragraph/list and text-frame settings, independent of run writing.

- `configure_frame(frame: Any, block: od.Block, report: od.ConversionReport, location: str) -> None` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_paragraph_writer.py#L15)
- `configure_paragraph(paragraph: Any, block: od.Block, index: int) -> None` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_paragraph_writer.py#L55)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `pptx.enum.text`, `pptx.util`, `typing`

## src/opendoc_formats/writers/pptx_plot_writer.py

Нативная геометрия столбцов и секторов с независимостью наборов диаграммы.

- `configure_plots(*, chart: Any, data: dict[str, Any], report: ConversionReport, location: str) -> None` — [строка 20](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_plot_writer.py#L20)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `typing`

## src/opendoc_formats/writers/pptx_point_writer.py

Перенос явной заливки точек и отрыва секторов в нативные диаграммы.

- `configure_points(*, source: dict[str, Any], target: Any, kind: str, report: ConversionReport, location: str) -> None` — [строка 13](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_point_writer.py#L13)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.pptx_text_writer`, `opendoc_model.diagnostics`, `typing`

## src/opendoc_formats/writers/pptx_scene_writer.py

Slide-local transforms, connector identities and native group hierarchy.

- `apply_transform(shape: Any, block: od.Block, report: od.ConversionReport, location: str) -> None` — [строка 19](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_scene_writer.py#L19)
- `restore_connections(entries: list[tuple[od.Block, Any, str]], report: od.ConversionReport, groups: dict[str, list[Any]] | None=None) -> None` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_scene_writer.py#L55)
- `restore_groups(slide: Any, entries: list[tuple[od.Block, Any, str]], report: od.ConversionReport) -> dict[str, list[Any]]` — [строка 89](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_scene_writer.py#L89)

Импорты: `__future__`, `collections`, `itertools`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.diagnostics`, `pptx.util`, `typing`

## src/opendoc_formats/writers/pptx_source_writer.py

Bound text edits in original PPTX parts; untouched payloads remain exact.

- `write_source_text(document: od.DocumentModel, output: Path, *, limits: od.DocumentLimits | None=None) -> od.ConversionReport` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_source_writer.py#L25)

Импорты: `__future__`, `lxml`, `opendoc_formats.errors`, `opendoc_formats.native.opc`, `opendoc_formats.ooxml.pptx_crop`, `opendoc_formats.ooxml.pptx_source_cells`, `opendoc_formats.ooxml.pptx_source_chart_frame`, `opendoc_formats.ooxml.pptx_source_geometry`, `opendoc_formats.ooxml.pptx_source_table_grid`, `opendoc_formats.ooxml.pptx_source_text`, `opendoc_formats.ooxml.pptx_source_xml`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `pathlib`, `tempfile`, `zipfile`

## src/opendoc_formats/writers/pptx_statistics_writer.py

Нативные линии тренда и планки погрешностей рядов диаграмм.

- `configure_statistics(*, source: dict[str, Any], target: Any, options: dict[str, Any], report: Any, location: str) -> None` — [строка 152](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_statistics_writer.py#L152)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_model.color`, `opendoc_model.diagnostics`, `typing`

## src/opendoc_formats/writers/pptx_text_writer.py

Native DrawingML text and Office Math, without importing PPTX at package import.

- `set_color(color_format: Any, value: od.ColorValue | str | dict[str, Any] | None, report: od.ConversionReport, location: str) -> None` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_text_writer.py#L16)
- `write_text(frame: Any, block: od.Block, report: od.ConversionReport, location: str, *, append: bool=False) -> None` — [строка 34](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_text_writer.py#L34)
- `write_formula(paragraph: Any, formula: od.Formula, report: od.ConversionReport, location: str) -> None` — [строка 85](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_text_writer.py#L85)

Импорты: `__future__`, `lxml`, `opendoc_formats.support.cancellation`, `opendoc_formats.writers.mathml_to_omml`, `opendoc_formats.writers.pptx_paragraph_writer`, `opendoc_model.color`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pptx.dml.color`, `pptx.util`, `typing`

## src/opendoc_formats/writers/pptx_to_html/__init__.py

Пакет ``opendoc_formats.writers.pptx_to_html``.


Импорты: `converter`

## src/opendoc_formats/writers/pptx_to_html/_omml.py

Convert OMML (Office Math Markup Language) to MathML.

- `convert_omml(omml_xml: str | Any) -> str` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_omml.py#L79)
- `escape_xml(s: str) -> str` — [строка 132](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_omml.py#L132)
- `convert_math_elem(elem: Any, parent: Any) -> None` — [строка 136](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_omml.py#L136)
- `extract_math_from_paragraph(p_elem: Any) -> list[dict]` — [строка 396](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_omml.py#L396)
- `has_math(p_elem: Any) -> bool` — [строка 429](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_omml.py#L429)

Импорты: `__future__`, `lxml`, `typing`

Тесты: [test_mathml_decorations.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_decorations.py#L1), [test_mathml_pptx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_pptx.py#L1), [test_pptx_to_html.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_to_html.py#L1)

## src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py

Convert a .pptx file to a self-contained HTML viewer.

- `qn(t: str) -> str` — [строка 35](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L35)
- `emu_to_in(emu: int | str | None) -> float` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L46)
- `fmt(v: float) -> str` — [строка 52](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L52)
- `pos_style(left_in: float, top_in: float, width_in: float, height_in: float, rotation: float=0.0) -> str` — [строка 57](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L57)
- `color_to_hex(elem: Any) -> Optional[str]` — [строка 87](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L87)
- `apply_lum(r: float, g: float, b: float, lm_val: float=1.0, lo_val: float=0.0, shd_val: float=1.0, tint_val: float=0.0) -> tuple[int, int, int]` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L127)
- `rgb_to_hls(r: float, g: float, b: float) -> tuple[float, float, float]` — [строка 149](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L149)
- `hls_to_rgb(h: float, lightness: float, s: float) -> tuple[float, float, float]` — [строка 168](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L168)
- `size_to_pt(sz: int | str | None) -> str` — [строка 193](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L193)
- `safe_id(s: str) -> str` — [строка 200](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_pptx_lib.py#L200)

Импорты: `__future__`, `opendoc_model.units`, `typing`

Тесты: [test_pptx_to_html.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_to_html.py#L1)

## src/opendoc_formats/writers/pptx_to_html/_renderer.py

Convert a .pptx to a self-contained HTML viewer.

- `extract_resources(pptx_path: Path, out_dir: Path) -> dict[str, str]` — [строка 48](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L48)
- `resolve_image(media_index: dict[str, str], rels: dict[str, str], rid: str) -> Optional[str]` — [строка 88](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L88)
- `parse_xfrm(spPr_elem: Any, parent_xfrm: tuple[float, float, float, float, float] | None=None) -> tuple[float, float, float, float, float]` — [строка 103](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L103)
- `get_ph_position(sp_elem: Any, slide: Any, ph_cache: dict[tuple[str, int | None], tuple[float, float, float, float, float]] | None=None) -> tuple[float, float, float, float, float] | None` — [строка 127](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L127)
- `get_fill(sp_elem: Any) -> dict[str, Any] | None` — [строка 168](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L168)
- `get_line(sp_elem: Any) -> dict[str, Any] | None` — [строка 207](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L207)
- `build_path_for_prst(prst: str, avLst: Any=None) -> Optional[str]` — [строка 231](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L231)
- `render_shape_svg(sp_elem: Any, width_in: float, height_in: float, xfrm_pos: tuple[float, float, float, float, float], fill_info: dict[str, Any] | None, line_info: dict[str, Any] | None) -> str` — [строка 241](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L241)
- `render_custgeom(cust: Any, width_in: float, height_in: float, fill_info: dict[str, Any] | None, line_info: dict[str, Any] | None) -> str` — [строка 368](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L368)
- `build_arrow_markers(line_info: dict[str, Any] | None) -> str` — [строка 432](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L432)
- `arrow_marker_attrs(line_info: dict[str, Any] | None) -> str` — [строка 445](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L445)
- `render_text_body(txBody_elem: Any, placeholder_type: str | None=None) -> str` — [строка 459](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L459)
- `render_paragraph(p: Any) -> str` — [строка 494](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L494)
- `render_paragraph_with_math(p: Any, align: str, marL: float, indent_first: float, bullet_char: str | None, bullet_color: str | None, bullet_font: str | None) -> str` — [строка 562](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L562)
- `render_run(r: float) -> str` — [строка 666](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L666)
- `run_style(rpr: Any) -> str` — [строка 674](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L674)
- `html_escape(s: str) -> str` — [строка 726](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L726)
- `render_slide(slide: Any, slide_num: int, media_index: dict[str, str], slide_rels: dict[str, str], slide_size_in: tuple[float, float]) -> str` — [строка 733](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L733)
- `render_background(bg: Any, slide_rels: dict[str, str], media_index: dict[str, str], slide_size_in: tuple[float, float]) -> str` — [строка 799](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L799)
- `render_sp(sp: Any, media_index: dict[str, str], slide_rels: dict[str, str], slide: Any=None) -> str` — [строка 825](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L825)
- `render_pic(pic: Any, media_index: dict[str, str], slide_rels: dict[str, str], slide: Any=None) -> str` — [строка 877](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L877)
- `render_grpSp(grp: Any, media_index: dict[str, str], slide_rels: dict[str, str], slide: Any=None) -> str` — [строка 900](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L900)
- `render_graphicFrame(gf: Any, media_index: dict[str, str], slide_rels: dict[str, str], slide: Any=None) -> str` — [строка 982](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L982)
- `render_table(tbl: Any, pos: str, w: float, h: float) -> str` — [строка 1015](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1015)
- `get_slide_rels(pptx_path: Path, slide_part: Any) -> dict[str, str]` — [строка 1056](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1056)
- `get_placeholder_xfrm(slide: Any) -> dict[tuple[str, int | None], tuple[float, float, float, float, float]]` — [строка 1066](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1066)
- `ph_type_to_xml(ph_type: Any) -> str` — [строка 1119](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1119)
- `convert_pptx(pptx_path: str | Path, out_dir: str | Path) -> None` — [строка 1135](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1135)
- `extract_title(slide: Any) -> str` — [строка 1185](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1185)
- `write_index(out: Path, slides_html: list[str], titles: list[str], size: tuple[float, float]) -> None` — [строка 1723](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1723)
- `write_css(out: Path) -> None` — [строка 1781](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1781)
- `write_js(out: Path) -> None` — [строка 1785](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/_renderer.py#L1785)

Импорты: `PIL`, `__future__`, `_omml`, `_pptx_lib`, `lxml`, `opendoc_formats.support.io`, `opendoc_model.units`, `pathlib`, `pptx`, `pptx.enum.shapes`, `typing`

## src/opendoc_formats/writers/pptx_to_html/converter.py

Конвертация .pptx в автономный HTML-просмотрщик.

- `PptxToHtmlConverter` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/converter.py#L32)
- `__init__(self, copy_assets: bool=True) -> None` — [строка 46](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/converter.py#L46)
- `convert(self, input_path: str | Path, output_path: str | Path) -> ConversionResult` — [строка 49](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/converter.py#L49)
- `convert(input_path: str | Path, output_path: str | Path, **kwargs: Any) -> ConversionResult` — [строка 97](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_to_html/converter.py#L97)

Импорты: `__future__`, `_renderer`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.io`, `opendoc_formats.writers.base`, `pathlib`, `typing`

## src/opendoc_formats/writers/pptx_writer.py

DocumentModel → editable PPTX. One model section becomes one slide.

- `write_pptx_model(document: DocumentModel, output_path: str | Path, *, limits: DocumentLimits | None=None, cancelled: Callable[[], bool] | None=None, profile: PptxProfile | None=None) -> ConversionReport` — [строка 24](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/pptx_writer.py#L24)

Импорты: `__future__`, `collections.abc`, `lxml`, `opendoc_formats.pptx_profile`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.writers.color_inheritance`, `opendoc_formats.writers.color_preflight`, `opendoc_formats.writers.pptx_background_writer`, `opendoc_formats.writers.pptx_chart_writer`, `opendoc_formats.writers.pptx_geometry_writer`, `opendoc_formats.writers.pptx_image_writer`, `opendoc_formats.writers.pptx_objects_writer`, `opendoc_formats.writers.pptx_scene_writer`, `opendoc_formats.writers.pptx_source_writer`, `opendoc_formats.writers.pptx_text_writer`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `opendoc_model.limits`, `pathlib`, `pptx`, `pptx.util`, `tempfile`, `typing`

Тесты: [test_pptx_visual_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/readers/test_pptx_visual_roundtrip.py#L1), [test_mathml_decorations.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_decorations.py#L1), [test_mathml_pptx.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_mathml_pptx.py#L1), [test_pptx_chart_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_chart_roundtrip.py#L1), [test_pptx_combo_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_combo_roundtrip.py#L1), [test_pptx_custom_errors.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_custom_errors.py#L1), [test_pptx_error_directions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_error_directions.py#L1), [test_pptx_geometry_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_geometry_roundtrip.py#L1), [test_pptx_label_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_label_roundtrip.py#L1), [test_pptx_multiple_trends.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_multiple_trends.py#L1), [test_pptx_office_regressions.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_office_regressions.py#L1), [test_pptx_placeholder_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_placeholder_roundtrip.py#L1), [test_pptx_plot_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_plot_roundtrip.py#L1), [test_pptx_point_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_point_roundtrip.py#L1), [test_pptx_statistics_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_statistics_roundtrip.py#L1), [test_pptx_table_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_table_roundtrip.py#L1), [test_pptx_text_roundtrip.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_text_roundtrip.py#L1), [test_pptx_theme_fonts.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_theme_fonts.py#L1), [test_pptx_trend_forecast.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_trend_forecast.py#L1), [test_pptx_writer.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pptx_writer.py#L1)

## src/opendoc_formats/writers/protocols.py

Public protocols for executable document conversion components.

- `DocumentImporter` — [строка 15](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L15)
- `read(self, input_path: Path) -> DocumentModel` — [строка 18](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L18)
- `DocumentExporter` — [строка 22](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L22)
- `write(self, document: DocumentModel, output_path: Path) -> ConversionReport` — [строка 25](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L25)
- `PathConverter` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L29)
- `convert(self, input_path: Path, output_path: Path) -> ConversionReport` — [строка 32](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L32)
- `ConversionBackend` — [строка 36](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L36)
- `execute(self, value: ConversionValue, output_path: Path) -> tuple[ConversionValue, ConversionReport | None]` — [строка 39](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/protocols.py#L39)

Импорты: `__future__`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`, `typing`

## src/opendoc_formats/writers/stages.py

Типизированные контракты стадий конверсионного конвейера.

- `StageKind` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L17)
- `StageContext` — [строка 29](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L29)
- `StageResult` — [строка 37](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L37)
- `ConversionStage` — [строка 45](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L45)
- `execute(self, value: StageValue, context: StageContext) -> StageResult` — [строка 51](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L51)
- `FormatExtension` — [строка 55](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L55)
- `apply_to(self, properties: dict[str, Any]) -> dict[str, Any]` — [строка 65](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L65)
- `from_properties(cls, properties: Any, namespace: str) -> FormatExtension | None` — [строка 69](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/stages.py#L69)

Импорты: `__future__`, `dataclasses`, `enum`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`, `typing`

Тесты: [test_html_layout.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_layout.py#L1), [test_html_normalize.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_normalize.py#L1), [test_html_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_html_resources.py#L1), [test_pdf_resources.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_resources.py#L1), [test_pdf_svg_mapping.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_pdf_svg_mapping.py#L1), [test_stages.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/writers/test_stages.py#L1)

## src/opendoc_formats/writers/text_render.py

Text extraction-result rendering, independent of application operations.

- `render_latex(*, text: Text, title: str='Document', author: str='Author') -> str` — [строка 16](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/text_render.py#L16)
- `render_latex_pandoc(*, text: Text, input_path: Union[str, Path, None]=None) -> str` — [строка 79](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/text_render.py#L79)
- `render_docx(*, text: Text, output_path: Union[str, Path]) -> Path` — [строка 121](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/text_render.py#L121)

Импорты: `__future__`, `docx`, `opendoc_formats.support.artifacts`, `opendoc_formats.support.io`, `opendoc_formats.support.latex`, `opendoc_formats.types`, `pathlib`, `typing`

Тесты: [test_full_contract.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_full_contract.py#L1)

## src/opendoc_formats/writers/txt_writer.py

UTF-8 plain-text export with explicit flattening diagnostics.

- `write_txt_model(document: od.DocumentModel, output_path: str | Path, *, profile: TextProfile | None=None, cancelled: Callable[[], bool] | None=None) -> od.ConversionReport` — [строка 17](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/src/opendoc_formats/writers/txt_writer.py#L17)

Импорты: `__future__`, `collections.abc`, `opendoc_formats.support.cancellation`, `opendoc_formats.support.io`, `opendoc_formats.text_profile`, `opendoc_model.diagnostics`, `opendoc_model.document_model`, `pathlib`

Тесты: [test_txt_cancellation.py](https://github.com/SergeiLitvinov/opendoc-formats/blob/main/tests/test_txt_cancellation.py#L1)
