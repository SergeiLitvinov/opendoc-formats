"""Rebuild verified tagged table paints where semantic cells group several PDF operations."""

from __future__ import annotations

import json
from decimal import Decimal
from typing import Any

import opendoc_model as od

from opendoc_formats.native.pdf_fixed_icc import Ink, Profile
from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.support.artifacts import ArtifactWorkspace
from opendoc_formats.support.cancellation import cancellation_requested, checkpoint
from opendoc_formats.writers.pdf_fixed_cmap import install_simple
from opendoc_formats.writers.pdf_fixed_paints import Embedded, append_stream, ink_command, text_stream


def _check(ok: object, reason: str) -> None:
    if not ok:
        raise RevisionError('PDF fixed table: '+reason)


def _projection(model: od.DocumentModel, limits: od.DocumentLimits) -> str:
    value = od.document_to_dict(model, limits=limits)['document']
    # File locations depend on the import workspace. Keep all other evidence,
    # including table topology, runs, font bytes, vector IDs and clip ownership.
    resources = value['resources']
    resources.pop('pdf-original-source')
    projection = [value['sections'], resources]
    pending: list[Any] = list(projection)
    while pending:
        checkpoint()
        node = pending.pop()
        if isinstance(node, dict):
            if isinstance(node.get('provenance'), dict):
                node['provenance'].pop('source_path', None)
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
    return json.dumps(projection, sort_keys=True, allow_nan=False, separators=(',', ':'))


def verify_model(model: od.DocumentModel, data: bytes, limits: od.DocumentLimits) -> None:
    from opendoc_formats.readers.pdf_model import read_pdf_model

    with ArtifactWorkspace(max_bytes=limits.max_bytes) as workspace:
        path = workspace.write_bytes('source.pdf', data)
        expected = read_pdf_model(path=path, limits=limits, fixed_layout=True, cancelled=cancellation_requested)
        _check(_projection(model, limits) == _projection(expected, limits), 'changed table, text, geometry or resources')


def emit(page: Any, operations: list[tuple[Any, ...]], profiles: dict[Profile, int],
         installed: dict[int, Embedded]) -> tuple[int, int]:
    aliases: dict[Embedded, str] = {}
    texts = 0
    for index, op in enumerate(operations):
        checkpoint()
        if op[0] == 'rect':
            _check(isinstance(op[2], Ink), 'expected calibrated fill')
            coords = ' '.join(format(Decimal(str(v)), 'f') for v in op[1])
            fill = 'f*' if op[3] else 'f'
            append_stream(page, f'q {ink_command(op[2], profiles)}{coords} re {fill} Q\n'.encode())
            continue
        _check(op[0] == 'text', 'unsupported paint')
        face, size = op[1]
        _check(isinstance(face, Embedded) and face.simple and size == 1 and len(op[5]) == 6
               and face.mapped and all(c in face.mapped for c in face.character_codes(op[4])),
               'unverified simple font or character')
        if face not in aliases:
            aliases[face] = f'Fixed{len(aliases)}'
            install_simple(page, aliases[face], face, installed)
        inherit = op[5][5] and operations[index-1][3] == op[3]
        append_stream(page, text_stream(op, aliases[face], profiles, inherit_ink=inherit))
        texts += 1
    return texts, len(operations)-texts


def verify_pages(before: Any, after: Any) -> None:
    for a, b in zip(before, after, strict=True):
        checkpoint()
        _check(a.get_texttrace() == b.get_texttrace(), 'glyphs or text positions changed')
        _check(a.get_text('words') == b.get_text('words'), 'word boundaries changed')
        _check(a.get_drawings(extended=True) == b.get_drawings(extended=True), 'drawing or clip changed')
        _check(a.get_bboxlog() == b.get_bboxlog() and not b.get_images(), 'paint order changed')
