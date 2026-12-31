"""Plan explicit forward flow through occupied and empty PDF frames."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from typing import Any

from opendoc_formats.native.pdf_syntax import Parser, SyntaxBudget
from opendoc_formats.pdf_graphics import finite_number
from opendoc_formats.support.cancellation import checkpoint
from opendoc_formats.writers.pdf_fixed_frames import Region, Shape, line_frames, line_interval
from opendoc_formats.writers.pdf_fixed_paints import Embedded
from opendoc_formats.writers.pdf_fixed_wrap import _lines, _measure, _slice

Links = Sequence[tuple[int, int] | tuple[int, int, float, float]]
Operation = tuple[Any, ...]


@dataclass
class Layout:
    bounds: dict[int, Region]
    backgrounds: dict[int, frozenset[int]]
    aliases: dict[int, str]
    translated: dict[tuple[int, int], tuple[Any, Any, float, float]] = field(default_factory=dict)
    absorbed: set[int] = field(default_factory=set)
    planned: dict[int, list[Operation]] = field(default_factory=dict)
    owners: list[int] = field(default_factory=list)


@dataclass
class Row:
    frame: int
    page: int
    index: int
    origin: tuple[float, float]
    baseline: float
    region: Region
    output: list[Operation]
    operation: Operation = ()
    trace: dict[str, Any] = field(default_factory=dict)
    paired: bool = False
    original_end: float = 0.
    ink: tuple[float, ...] = ()
    advances: list[tuple[float, float]] = field(default_factory=list)


@dataclass
class FrameCursor:
    rows: list[Row] = field(default_factory=list)
    consumed: int = 0
    offset: float = 0.
    previous_size: float = 0.
    indent: float = 0.

    def take(self, trace: dict[str, Any]) -> tuple[Row, float, float, float] | None:
        row = self.rows[min(self.consumed, len(self.rows)-1)]
        x, y = row.origin
        size = trace['size']
        continuation = self.consumed >= len(self.rows)
        if continuation:
            self.offset += self.previous_size+size
        delta = row.baseline+self.offset-trace['chars'][0][2][1]
        top, bottom = trace['bbox'][1::2]
        if continuation and bottom+delta > row.region.bands[-1][3]:
            return None
        left, right = line_interval(row.region, top+delta, bottom+delta)
        if continuation:
            x = left+self.indent
        elif not left <= x < right:
            raise ValueError('PDF destination origin outside frame')
        self.indent = x-left
        self.previous_size = size
        self.consumed += 1
        return row, x, y-self.offset, right


def _widths(pdf: Any, ref: int, budget: SyntaxBudget) -> dict[int, float]:
    """Resolve the generated Type 0 descendant's two /W forms once per font."""
    def read(data: str) -> Any:
        raw = data.encode('ascii')
        return Parser(raw, 0, len(raw), budget).value()

    child, = read(pdf.xref_get_key(ref, 'DescendantFonts')[1])
    widths = read(pdf.xref_get_key(child.object, 'W')[1])
    values = read(pdf.xref_object(widths.object))
    result: dict[int, float] = {}
    i = 0
    while i < len(values):
        checkpoint()
        start, item = values[i:i+2]
        i += 2
        if isinstance(item, list):
            count = len(item)
        else:
            count = item-start+1
        if not 0 <= start < start+count <= 65536 or len(result)+count > 65536:
            raise ValueError('Invalid PDF width range')
        if not isinstance(item, list):
            item = [values[i]]*count
            i += 1
        for cid, value in enumerate(item, start):
            if cid % 256 == 0:
                checkpoint()
            if cid in result:
                raise ValueError('Overlapping PDF width ranges')
            result[cid] = finite_number(value)
    return result


def _positions(row: Row, codes: list[bytes], shifts: dict[int, float],
               widths: dict[int, float]) -> list[tuple[float, float]]:
    face, size = row.operation[1]
    units = 0.
    positions = []
    for j, code in enumerate(codes):
        checkpoint()
        units -= shifts.get(j, 0.)
        left = units*size/1000
        key = int.from_bytes(code, 'big')
        units += widths.get(face.codes.get(key, key), 1000.)
        positions.append((left, units*size/1000))
    return positions


def _script_pair(base: Row, rows: list[Row], trace: dict[str, Any], op: Operation, box: Any) -> bool:
    previous = rows[-1]
    y = trace['chars'][0][2][1]
    if (previous.paired or (previous.baseline-base.baseline)*(y-base.baseline) >= 0
            or len(rows) < 2 or rows[-2].baseline != base.baseline
            or abs(op[2][0]-previous.origin[0]) > min(previous.trace['size'], trace['size'])/2
            or min(previous.ink[3], box[3]) > max(previous.ink[1], box[1])):
        raise ValueError('Ambiguous adjacent PDF font runs')
    return True


def _validate_gaps(group: list[Row]) -> None:
    end = group[0].original_end
    size = group[0].trace['size']
    for i, row in enumerate(group[1:], 1):
        if row.paired:
            continue
        members = group[i:i+2] if i+1 < len(group) and group[i+1].paired else [row]
        if len(members) == 2 and max(r.origin[0] for r in members) >= min(r.original_end for r in members):
            raise ValueError('Disjoint PDF script pair')
        for member in members:
            if not -.001 <= member.origin[0]-end <= min(member.trace['size'], size):
                raise ValueError('Ambiguous adjacent PDF font runs')
        end = max(r.original_end for r in members)
        size = min(r.trace['size'] for r in members)


def _mixed(rows: list[Row], take: Callable[[dict[str, Any]], tuple[float, float, float]],
           intact: dict[tuple[int, int], Row]) -> list[list[Operation]]:
    """Measure all runs together so a later overflow can break at a space in an earlier run."""
    glyphs: list[tuple[int, int, float, float, int, bool]] = []
    parts = []
    displacement = 0.
    for i, row in enumerate(rows):
        checkpoint()
        chars, continued, codes, shifts = _measure(row.operation[1], row.operation[4], row.trace)
        parts.append((codes, shifts))
        cursor = row.origin[0]-rows[0].origin[0]+displacement
        origin = chars[0][2][0]
        for j, char in enumerate(chars):
            left, right = row.advances[j] if row.advances else (char[2][0]-origin, char[3][2]-origin)
            before_script = (row.baseline != rows[0].baseline or
                             (j == len(chars)-1 and i+1 < len(rows) and rows[i+1].baseline != rows[0].baseline))
            glyphs.append((i, j, cursor+left, cursor+right, char[0],
                           j not in continued and j+1 not in shifts and not before_script))
        # A pair occupies one horizontal interval, regardless of paint order.
        if i+1 < len(rows) and rows[i+1].paired:
            continue
        members = rows[i-1:i+1] if row.paired else [row]
        right_edge = max(r.original_end for r in members)
        adjusted = max(r.origin[0]+r.advances[-1][1] if r.advances else r.original_end for r in members)
        displacement += adjusted-right_edge

    # Reserve the full vertical envelope even when the tallest run moves to the next line.
    metrics = dict(rows[0].trace, size=max(r.trace['size'] for r in rows),
                   bbox=(0., min(r.trace['bbox'][1] for r in rows), 0., max(r.trace['bbox'][3] for r in rows)))
    start = 0
    result: list[list[Operation]] = []
    while start < len(glyphs):
        checkpoint()
        x, y, edge = take(metrics)
        base = glyphs[start][2]
        stop = start
        for n in range(start, len(glyphs)):
            _, _, _, right, scalar, safe = glyphs[n]
            if x+right-base > edge:
                break
            if scalar == 32 and safe and n > start and n+1 < len(glyphs) and glyphs[n+1][4] != 32:
                stop = n+1
        else:
            stop = len(glyphs)
        if stop == start:
            raise ValueError('No safe PDF word boundary across font runs')
        line: list[Operation] = []
        while start < stop:
            run, first, left, _, _, _ = glyphs[start]
            codes, shifts = parts[run]
            count = min(len(codes)-first, stop-start)
            op = rows[run].operation
            baseline = y+(rows[run].origin[1]-rows[0].origin[1])
            line.append(('text', op[1], (x+(left-base), baseline), op[3], _slice(codes, shifts, first, first+count)))
            if count == len(codes):
                intact[len(result), len(line)-1] = rows[run]
            start += count
        result.append(line)
    return result


def plan(baseline_pdf: Any, target: Any, pages: list[Any], layouts: list[Layout], supplied: dict[int, list[Shape]],
         links: Links, budget: SyntaxBudget, fonts: list[dict[Embedded | str, str]]) -> list[tuple[int, int]]:
    if not 2 <= len(links) <= 256:
        raise ValueError('Invalid PDF frame chain length')
    rows: list[Row] = []
    previous = 0
    used: set[tuple[int, int]] = set()
    traces: list[dict[str, Any]] = []
    for frame, pair in enumerate(links):
        checkpoint()
        if not isinstance(pair, (list, tuple)) or len(pair) not in (2, 4):
            raise ValueError('Expected PDF page and frame numbers')
        number, index = pair[:2]
        if (type(number) is not int or type(index) is not int or number < previous
                or not 1 <= index <= len(supplied.get(number, [])) or (number, index) in used):
            raise ValueError('Invalid or repeated PDF frame link')
        if previous != number:
            traces = target[number-1].get_texttrace()
            ink = baseline_pdf[number-1].get_bboxlog()
            original = {t['seqno']: t for t in baseline_pdf[number-1].get_texttrace()}
        previous = number
        used.add((number, index))
        bands = supplied[number][index-1]
        layout = layouts[number-1]
        anchor_row: Row | None = None
        members = [trace for trace in traces if any(a <= trace['chars'][0][2][0] < r and t <= trace['chars'][0][2][1] < b
                                                   for a, t, r, b in bands)]
        missing = {trace['seqno'] for trace in members} - layout.bounds.keys()
        if missing:
            bounds, backgrounds = line_frames(baseline_pdf[number-1], missing, supplied[number], pages[number-1][2])
            layout.bounds.update(bounds)
            layout.backgrounds.update(backgrounds)
        for trace in members:
            checkpoint()
            y = trace['chars'][0][2][1]
            if len(pair) == 4:
                raise ValueError('Expected empty PDF destination frame')
            seq = trace['seqno']
            op = pages[number-1][2][seq]
            if seq in layout.planned or op[0] != 'text':
                raise ValueError('Incompatible PDF text in linked frame')
            paired = False
            inline = False
            if anchor_row is not None:
                base = anchor_row.trace
                inline = y == anchor_row.baseline
                if not inline and (y < anchor_row.baseline or trace['bbox'][1] < base['bbox'][3]):
                    # A smaller adjacent run may rise or fall relative to its base.
                    # Never use the preceding script as the baseline of a new one.
                    delta = y-anchor_row.baseline
                    if (abs(delta) > base['size']/2 or trace['size'] >= base['size']
                            or trace['bbox'][3] <= base['bbox'][1]):
                        raise ValueError('Ambiguous shifted PDF baseline')
                    inline = True
            if inline:
                prev = rows[-1]
                if anchor_row is None:
                    raise ValueError('Missing PDF script base')
                if op[2][0] < prev.original_end-.001:
                    paired = _script_pair(anchor_row, rows, trace, op, ink[seq][1])
                if (seq != prev.index+1 or layout.bounds[seq] != prev.region
                        or layout.backgrounds[seq] != layout.backgrounds[prev.index]):
                    raise ValueError('Ambiguous adjacent PDF font runs')
                layout.absorbed.add(seq)
            layout.planned[seq] = []
            rows.append(Row(frame, number-1, seq, op[2], y, layout.bounds[seq], layout.planned[seq], op, trace,
                            paired, original[seq]['chars'][-1][3][2], ink[seq][1]))
            if not inline:
                anchor_row = rows[-1]
        if anchor_row is None:
            if len(pair) != 4 or not rows:
                raise ValueError('Missing PDF baseline in linked frame')
            start, baseline = map(finite_number, pair[2:])
            if not any(a <= start < r and t <= baseline < b for a, t, r, b in bands):
                raise ValueError('PDF destination origin outside frame')
            anchor = (start, pages[number-1][0][3]-baseline)
            # Negative indices distinguish appended text from all original paint operations.
            rows.append(Row(frame, number-1, -frame, anchor, baseline, Region(bands, ()), []))

    slots = [FrameCursor() for _ in links]
    groups: list[list[Row]] = []
    for row in rows:
        if row.index in layouts[row.page].absorbed:
            groups[-1].append(row)
        else:
            slots[row.frame].rows.append(row)
            groups.append([row])
    tables: dict[tuple[int, int], dict[int, float]] = {}
    for group in groups:
        if len(group) < 2:
            continue
        for i, row in enumerate(group):
            if not isinstance(row.operation[1][0], Embedded):
                continue
            _, _, codes, shifts = _measure(row.operation[1], row.operation[4], row.trace)
            for version, pdf in enumerate((baseline_pdf, target)):
                alias = fonts[row.page][row.operation[1][0]]
                ref, = (font[0] for font in pdf[row.page].get_fonts() if font[4] == alias)
                key = version, ref
                if key not in tables:
                    tables[key] = _widths(pdf, ref, budget)
                positions = _positions(row, codes, shifts, tables[key])
                if version:
                    row.advances = positions
                else:
                    row.original_end = row.origin[0]+positions[-1][1]
        _validate_gaps(group)
    current = 0
    destinations: list[Row] = []
    counts: dict[int, int] = {}

    def take(metrics: dict[str, Any]) -> tuple[float, float, float]:
        # Never pull an existing paragraph back into spare space on an earlier page.
        nonlocal current
        while current < len(slots):
            slot = slots[current].take(metrics)
            if slot is not None:
                dest, x, y, right = slot
                destinations.append(dest)
                return x, y, right
            current += 1
        raise ValueError('No room in linked PDF frames')

    for group in groups:
        checkpoint()
        source = group[0]
        if source.index < 0:
            continue
        current = max(current, source.frame)
        destinations.clear()
        intact: dict[tuple[int, int], Row] = {}
        if len(group) > 1:
            chunks = _mixed(group, take, intact)
        else:
            lines = _lines(source.operation, source.trace, 0., slot=lambda: take(group[0].trace))
            chunks = [[line] for line in lines]
        for line_no, (dest, chunk) in enumerate(zip(destinations, chunks, strict=True)):
            counts[dest.page] = counts.get(dest.page, 0)+len(chunk)
            if counts[dest.page] > 256:
                raise ValueError('PDF linked frame exceeds page budget')
            for n, (a, b) in enumerate(zip(chunk, chunk[1:])):
                first, second = intact.get((line_no, n)), intact.get((line_no, n+1))
                if first is None or second is None:
                    continue
                touched = layouts[first.page].aliases
                if first.index in touched or second.index in touched or first.index+1 != second.index:
                    continue
                dx = a[2][0]-first.origin[0]
                dy = pages[dest.page][0][3]-a[2][1]-first.baseline
                if (abs(b[2][0]-second.origin[0]-dx) < 1e-5
                        and abs(pages[dest.page][0][3]-b[2][1]-second.baseline-dy) < 1e-5):
                    key = dest.index, len(dest.output)+n
                    layouts[dest.page].translated[key] = first.ink, second.ink, dx, dy
            dest.output.extend(chunk)
    for row in rows:
        if row.index < 0 and row.output:
            layout = layouts[row.page]
            layout.planned[row.index] = row.output
            layout.bounds[row.index] = row.region
            layout.backgrounds[row.index] = frozenset()
    return [(row.page, row.index) for row in rows if row.index >= 0 or row.output]


def verify_chain(before: Any, after: Any, layouts: list[Layout], chain: list[tuple[int, int]]) -> None:
    """Compare every Unicode scalar and glyph ID across changed paint boundaries."""
    def glyphs(doc: Any, edited: bool) -> Iterator[Any]:
        page = -1
        groups: dict[int, list[Any]] = {}
        for number, index in chain:
            checkpoint()
            if (index < 0 and not edited) or (edited and index in layouts[number].absorbed):
                continue
            if number != page:
                page = number
                groups.clear()
                for trace in doc[page].get_texttrace():
                    seq = trace['seqno']
                    key = layouts[page].owners[seq] if edited else seq
                    groups.setdefault(key, []).append(trace)
            for line in groups[index]:
                for char in line['chars']:
                    yield char[:2]

    for old, new in zip(glyphs(before, False), glyphs(after, True), strict=True):
        if old != new:
            raise ValueError('PDF linked frame lost or reordered glyphs')
