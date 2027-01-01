"""Wrap measured horizontal Type 0 text at preserved space glyphs."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from opendoc_formats.support.cancellation import checkpoint
from opendoc_formats.writers.pdf_fixed_frames import Region, line_interval
from opendoc_formats.writers.pdf_fixed_paints import FONTS, Embedded, text_stream


def _measure(font: Any, parts: Any, trace: dict[str, Any]) -> tuple[list[Any], set[int], list[bytes], dict[int, list[float]]]:
    chars = trace['chars']
    # One physical glyph may carry multiple Unicode scalars.
    glyphs = []
    continuations = set()
    for c in chars:
        checkpoint()
        if c[1] > 0:
            glyphs.append(c)
        else:
            continuations.add(len(glyphs)-1)
    width = 1 if font[0] in FONTS else 2
    codes: list[bytes] = []
    shifts: dict[int, list[float]] = {}
    for part in parts:
        if isinstance(part, bytes):
            codes.extend(part[i:i+width] for i in range(0, len(part), width))
        else:
            shifts.setdefault(len(codes), []).append(part)
    if not codes or len(codes) != len(glyphs) or trace['dir'] != (1., 0.) or trace['bidi_lvl'] != 0:
        raise ValueError('Unverified PDF line direction or glyph count')
    return glyphs, continuations, codes, shifts


def _slice(codes: list[bytes], shifts: dict[int, list[float]], start: int, stop: int) -> tuple[bytes | float, ...]:
    chunks: list[bytes | float] = []
    buf = bytearray()
    for i in range(start, stop):
        if i in shifts:
            if buf:
                chunks.append(bytes(buf))
                buf.clear()
            chunks.extend(shifts[i])
        buf.extend(codes[i])
    chunks.append(bytes(buf))
    if stop == len(codes) and stop in shifts:
        chunks.extend(shifts[stop])
    return tuple(chunks)


def _lines(operation: tuple[Any, ...], trace: dict[str, Any], right: float,
           shape: Region | None = None, *,
           slot: Callable[[], tuple[float, float, float]] | None = None) -> list[tuple[Any, ...]]:
    _, font, (x, y), color, parts = operation
    chars = trace['chars']
    if shape:
        initial_left, right = line_interval(shape, trace['bbox'][1], trace['bbox'][3])
    if slot is None and (not chars or max(c[3][2] for c in chars) <= right):
        return [operation]
    glyphs, continuations, codes, shifts = _measure(font, parts, trace)
    result: list[tuple[Any, ...]] = []
    start = 0
    while start < len(codes):
        checkpoint()
        offset = 2*font[1]*len(result)
        start_x, baseline = x, y-offset
        if slot is not None:
            start_x, baseline, right = slot()
        if shape:
            if result and trace['bbox'][3]+offset > shape.bands[-1][3]:
                raise ValueError('No room for a PDF continuation line')
            left, right = line_interval(shape, trace['bbox'][1]+offset, trace['bbox'][3]+offset)
            if result:
                start_x = left+(x-initial_left)
        limit = right-start_x+(glyphs[start][2][0] if start else x)
        stop = start
        for i in range(start, len(codes)):
            if glyphs[i][3][2] > limit:
                break
            if (glyphs[i][0] == 32 and i > start and i not in continuations and i+1 not in shifts
                    and i+1 < len(codes) and glyphs[i+1][0] != 32):
                stop = i+1
        else:
            stop = len(codes)
        if stop == start or len(result) >= 256:
            raise ValueError('No safe PDF word boundary before overflow')
        if baseline <= 0:
            raise ValueError('No room for a PDF continuation line')
        result.append(('text', font, (start_x, baseline), color, _slice(codes, shifts, start, stop)))
        start = stop
    return result


def wrap_page(page: Any, operations: list[tuple[Any, ...]], aliases: dict[int, str],
              frames: dict[int, Region],
              planned: dict[int, list[tuple[Any, ...]]] | None = None,
              fonts: dict[Embedded | str, str] | None = None) -> list[int]:
    """Return original paint indices for all emitted operations."""
    if not aliases and not planned:
        return list(range(len(operations)))
    contents = page.get_contents()
    if len(contents) != len(operations):
        raise ValueError('Unexpected fixed page stream count')
    traces = {t['seqno']: t for t in page.get_texttrace()}
    owners: list[int] = []
    refs = []
    pdf = page.parent
    for index, ref in enumerate(contents):
        checkpoint()
        lines = [operations[index]]
        if planned and index in planned:
            lines = planned[index]
        elif index in aliases:
            if index not in traces:
                raise ValueError('Missing PDF text trace before wrapping')
            lines = _lines(operations[index], traces[index], frames[index].bands[0][2], frames[index])
        if len(owners)+len(lines) > 256:
            raise ValueError('PDF line wrapping exceeds fixed page budget')
        for n, line in enumerate(lines):
            if n:
                ref = pdf.get_new_xref()
                pdf.update_object(ref, '<<>>')
            if len(lines) > 1 or (planned and index in planned):
                alias = fonts[line[1][0]] if fonts and planned and index in planned else aliases[index]
                pdf.update_stream(ref, text_stream(line, alias))
            refs.append(f'{ref} 0 R')
            owners.append(index)
    if owners != list(range(len(contents))):
        pdf.xref_set_key(page.xref, 'Contents', '['+' '.join(refs)+']')
    return owners
