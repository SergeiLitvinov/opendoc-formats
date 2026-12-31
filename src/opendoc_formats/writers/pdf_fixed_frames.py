"""Bound horizontal PDF edits using original geometry, before new glyphs can cross a gutter."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from math import hypot
from typing import Any

from opendoc_formats.pdf_graphics import finite_number
from opendoc_formats.support.cancellation import checkpoint

Frame = tuple[float, float, float, float]
Shape = tuple[Frame, ...]
PageFrames = Mapping[int, Sequence[Frame | Shape]]


def checked_frames(pages: list[Any], frames: PageFrames | None) -> dict[int, list[Shape]]:
    result: dict[int, list[Shape]] = {}
    if frames is None:
        return result
    for number, rectangles in frames.items():
        checkpoint()
        if type(number) is not int or not 1 <= number <= len(pages) or not 1 <= len(rectangles) <= 256:
            raise ValueError('Invalid PDF frame page or count')
        _, _, width, height = pages[number-1][0]
        boxes: list[Frame] = []
        shapes: list[Shape] = []
        for shape in rectangles:
            if not shape:
                raise ValueError('Empty PDF frame')
            bands = shape if isinstance(shape[0], (tuple, list)) else (shape,)
            if len(boxes)+len(bands) > 256:
                raise ValueError('Too many PDF frame bands')
            parts: list[Frame] = []
            for box in bands:
                checkpoint()
                if not isinstance(box, (tuple, list)) or len(box) != 4:
                    raise ValueError('Invalid PDF frame band')
                x, y, r, b = map(finite_number, box)
                if not (0 <= x < r <= width and 0 <= y < b <= height):
                    raise ValueError('PDF text frame outside page')
                if parts:
                    left, _, right, floor = parts[-1]
                    if y != floor or max(left, x) >= min(right, r):
                        raise ValueError('Disconnected PDF frame bands')
                if any(max(x, x0) < min(r, u) and max(y, t) < min(b, v) for x0, t, u, v in boxes):
                    raise ValueError('Overlapping PDF text frames')
                parts.append((x, y, r, b))
                boxes.append(parts[-1])
            shapes.append(tuple(parts))
        result[number] = shapes
    return result


Point = tuple[float, float]
Arc = tuple[Point, ...]


def _split(arc: Arc, t: float) -> tuple[Arc, Arc]:
    left, right = [arc[0]], [arc[-1]]
    while len(arc) > 1:
        arc = tuple((x+t*(u-x), y+t*(v-y)) for (x, y), (u, v) in zip(arc, arc[1:]))
        left.append(arc[0])
        right.append(arc[-1])
    return tuple(left), tuple(reversed(right))


def _cut(arc: Arc, y: float, *, lower: bool) -> float:
    if y <= arc[0][1]:
        return 0.
    if y >= arc[-1][1]:
        return 1.
    if len(arc) == 2:
        return (y-arc[0][1])/(arc[1][1]-arc[0][1])
    lo, hi = 0., 1.
    for _ in range(48):
        mid = (lo+hi)/2
        if _split(arc, mid)[0][-1][1] < y:
            lo = mid
        else:
            hi = mid
    return lo if lower else hi


def _extent(arc: Arc, top: float, bottom: float, left: bool) -> float:
    arc = _slice(arc, top, bottom)
    # Subdivide only near a possible interior extremum. Retain the outer
    # control bound so even a tangent extremum cannot encroach on the text.
    pending = [(arc, 0)]
    best = -float('inf')
    while pending:
        part, depth = pending.pop()
        xs = [x if left else -x for x, _ in part]
        best = max(best, xs[0], xs[-1])
        if max(xs) <= best+1e-8 or depth == 24:
            best = max(best, max(xs))
        else:
            pending.extend((half, depth+1) for half in _split(part, .5))
    return best if left else -best


def _miter_limits(side: tuple[Arc, ...], left: bool, half: float, top: float, bottom: float,
                  default: float, joins: Mapping[Point, float] | None) -> list[float]:
    """Bound inward miter tips at concave vertices, using the verified PDF miter limit."""
    tips = []
    sign = 1 if left else -1
    for a, b in zip(side, side[1:]):
        if a[-1] != b[0]:
            continue
        x, y = a[-1]
        # A vertex joining separate strokes has caps, not a miter.
        limit = default if joins is None else joins.get((x, y), 0.)
        if not limit or y+limit*half < top or y-limit*half > bottom:
            continue
        p = next(point for point in reversed(a[:-1]) if point != (x, y))
        q = next(point for point in b[1:] if point != (x, y))
        dx, dy = x-p[0], y-p[1]
        ux, uy = q[0]-x, q[1]-y
        if sign*(dx*uy-dy*ux) <= 0:
            continue
        first, second = hypot(dx, dy), hypot(ux, uy)
        nx, ny = dy/first+uy/second, -dx/first-ux/second
        norm = nx*nx+ny*ny
        if norm < 4/(limit*limit):
            continue
        scale = sign*2*half/norm
        tip_y = y+scale*ny
        if min(tip_y, y-half) <= bottom and max(tip_y, y+half) >= top:
            tips.append(x+scale*nx)
    return tips


@dataclass(frozen=True)
class Contour:
    bands: Shape
    sides: tuple[tuple[Arc, ...], tuple[Arc, ...]]
    half: float
    miter: bool = True
    limit: float = 10.
    joins: Mapping[Point, float] | None = None
    caps: tuple[Arc, ...] = ()
    exclusions: Shape = ()

    def interval(self, top: float, bottom: float) -> tuple[float, float]:
        if not self.bands[0][1] <= top <= bottom <= self.bands[-1][3]:
            raise ValueError('Line outside PDF contour')
        t, b = top-self.half, bottom+self.half
        edges = []
        for i, side in enumerate(self.sides):
            checkpoint()
            values = [_extent(arc, t, b, i == 0) for arc in side
                      if min(arc[0][1], arc[-1][1]) <= b and max(arc[0][1], arc[-1][1]) >= t]
            if not values:
                raise ValueError('Missing PDF contour edge')
            edge = max(values)+self.half if i == 0 else min(values)-self.half
            if self.miter:
                joined = list(side)
                for cap in self.caps:
                    for n, arc in enumerate(joined):
                        if arc[0] in cap:
                            joined.insert(n, cap if cap[-1] == arc[0] else cap[::-1])
                            break
                        if arc[-1] in cap:
                            joined.insert(n+1, cap if cap[0] == arc[-1] else cap[::-1])
                            break
                tips = _miter_limits(tuple(joined), i == 0, self.half, top, bottom, self.limit, self.joins)
                edge = max([edge, *tips]) if i == 0 else min([edge, *tips])
            edges.append(edge)
        for x, t0, r, b0 in self.exclusions:
            if top <= b0 and bottom >= t0:
                if x == -float('inf'):
                    edges[0] = max(edges[0], r)
                elif r == float('inf'):
                    edges[1] = min(edges[1], x)
                else:
                    raise ValueError('PDF text crosses a branch tip')
        return edges[0], edges[1]


@dataclass(frozen=True)
class Polygon:
    bands: Shape
    planes: tuple[tuple[float, float, float], ...]

    def interval(self, top: float, bottom: float) -> tuple[float, float]:
        if not self.bands[0][1] <= top <= bottom <= self.bands[0][3]:
            raise ValueError('Line outside PDF polygon')
        left, _, right, _ = self.bands[0]
        for nx, ny, offset in self.planes:
            # The limiting corner of a horizontal text box depends on the
            # inward normal. Test the entire height, not just the baseline.
            y = top if ny >= 0 else bottom
            if nx > 0:
                left = max(left, (offset-ny*y)/nx)
            elif nx < 0:
                right = min(right, (offset-ny*y)/nx)
            elif ny*y < offset:
                return right, left
        return left, right


def _polygon(items: list[Any], width: float) -> Polygon | None:
    vertices = [tuple(part[1]) for part in items]
    if len(set(vertices)) != len(vertices):
        raise ValueError('Repeated PDF polygon vertex')
    planes = []
    for _, (x, y), (u, v) in items:
        checkpoint()
        nx, ny = y-v, u-x
        distances = [nx*(a-x)+ny*(b-y) for a, b in vertices if (a, b) not in ((x, y), (u, v))]
        if max(distances) < 0:
            nx, ny = -nx, -ny
        elif min(distances) <= 0:
            return None
        planes.append((nx, ny, nx*x+ny*y+width*hypot(nx, ny)/2))
    xs, ys = zip(*vertices)
    bounds = (min(xs), min(ys)+width/2, max(xs), max(ys)-width/2)
    if bounds[1] >= bounds[3]:
        raise ValueError('Empty PDF polygon')
    return Polygon((bounds,), tuple(planes))


@dataclass(frozen=True)
class Region:
    bands: Shape
    contours: tuple[Contour | Polygon, ...]


def line_interval(shape: Shape | Region, top: float, bottom: float) -> tuple[float, float]:
    """Intersect all bands crossed by the full height of a line."""
    if isinstance(shape, Region):
        left, right = line_interval(shape.bands, top, bottom)
        for contour in shape.contours:
            x, r = contour.interval(top, bottom)
            left, right = max(left, x), min(right, r)
        if left >= right:
            raise ValueError('No common width across PDF contours')
        return left, right
    if not shape[0][1] <= top < bottom <= shape[-1][3]:
        raise ValueError('Font coordinate change exceeds text frame')
    left, right = shape[0][0], shape[0][2]
    if len(shape) > 1:
        bands = [b for b in shape if b[1] < bottom and b[3] > top]
        left, right = max(b[0] for b in bands), min(b[2] for b in bands)
        if left >= right:
            raise ValueError('No common width across PDF frame bands')
    return left, right


def _columns(traces: list[Any]) -> dict[int, float]:
    """Infer a gutter only between consecutive, independently supported rows."""
    rows = sorted((t['chars'][0][2][1], t['chars'][0][2][0], t['bbox'][2], t['size'], t['seqno'])
                  for t in traces)
    # Each right-hand line can support just one pair for a given column.
    anchors = []
    for y, x, end, size, _ in rows:
        checkpoint()
        candidates = [(abs(v-y) > .25, u, abs(v-y), v) for v, u, _, _, _ in rows
                      if u > x and (abs(v-y) <= .25 or u >= end) and abs(v-y) <= 1.5*size]
        if not candidates:
            continue
        _, right, _, baseline = min(candidates)
        if right-end >= size:
            anchors.append((y, x, size, right, baseline))

    edges: dict[int, float] = {}
    for y, x, size, right, baseline in anchors:
        checkpoint()
        for v, u, other_size, other_right, other_baseline in anchors:
            em = min(size, other_size)
            if not (em/2 <= v-y <= 12*em and other_baseline-baseline >= em/2
                    and abs(u-x) <= em and abs(other_right-right) <= em):
                continue
            edge = min(right, other_right)-em/2
            # A spanning title or a different text region interrupts the gutter.
            region = [(a, b, c, k) for a, b, c, _, k in rows if y <= a <= v and b < edge]
            if any(c > edge for _, _, c, _ in region):
                break
            for _, start, _, key in region:
                if abs(start-x) <= em and abs(start-u) <= em:
                    edges[key] = min(edges.get(key, edge), edge)
            break
    return edges


def outline_bands(items: list[Any], width: float) -> Shape:
    """Inset a closed orthogonal outline by half its solid miter stroke."""
    half = width/2
    if len(items) == 1 and items[0][0] == 're':
        x, y, r, b = items[0][1]
        if r-x <= width or b-y <= width:
            raise ValueError('Empty PDF outline')
        return ((x+half, y+half, r-half, b-half),)
    if not 4 <= len(items) <= 256 or any(i[0] != 'l' for i in items):
        raise ValueError('Expected simple closed PDF outline')
    vertical = []
    for i, (_, start, end) in enumerate(items):
        checkpoint()
        x, y = start
        r, b = end
        previous = items[i-1]
        if (tuple(previous[2]) != tuple(start) or (x == r) == (y == b)
                or (previous[1][0] == x) == (x == r)):
            raise ValueError('Disconnected or non-orthogonal PDF outline')
        if x == r:
            vertical.append((x, min(y, b), max(y, b)))
    levels = sorted({point[1] for _, point, _ in items})
    raw: list[Frame] = []
    for top, bottom in zip(levels, levels[1:]):
        checkpoint()
        edges = sorted(x for x, t, b in vertical if t <= top and bottom <= b)
        if len(edges) != 2 or edges[1]-edges[0] <= width:
            raise ValueError('Branched or narrow PDF outline')
        raw.append((edges[0]+half, top, edges[1]-half, bottom))
    # Every horizontal edge must be a cap or a step on exactly one side.
    expected = [(raw[0][0]-half, levels[0], raw[0][2]+half),
                (raw[-1][0]-half, levels[-1], raw[-1][2]+half)]
    for upper, lower in zip(raw, raw[1:]):
        if max(upper[0], lower[0]) >= min(upper[2], lower[2]):
            raise ValueError('Disconnected PDF outline')
        for side, delta in ((0, -half), (2, half)):
            a, c = sorted((upper[side], lower[side]))
            if a != c:
                expected.append((a+delta, lower[1], c+delta))
    actual = [(min(a, c), t, max(a, c)) for _, (a, t), (c, b) in items if t == b]
    if sorted(actual) != sorted(expected) or levels[-1]-levels[0] <= width:
        raise ValueError('Invalid PDF outline edges')
    cuts = sorted({y+d for y in levels for d in (-half, half)
                   if levels[0]+half <= y+d <= levels[-1]-half})
    result = []
    for t, b in zip(cuts, cuts[1:]):
        checkpoint()
        left, right = line_interval(tuple(raw), max(levels[0], t-half), min(levels[-1], b+half))
        result.append((left, t, right, b))
    return tuple(result)


def _backgrounds(drawings: list[Any]) -> list[tuple[Shape, frozenset[int]]]:
    """Collect unbranched stacks of consecutive opaque fills in either paint order."""
    boxes: list[Frame] = [tuple(d['rect']) for d in drawings]
    links: list[set[int]] = [set() for _ in boxes]
    for i, (x, _, r, b) in enumerate(boxes):
        checkpoint()
        for j, (u, t, v, _) in enumerate(boxes):
            if t == b and max(x, u) < min(r, v):
                links[i].add(j)
                links[j].add(i)
    result = []
    remaining = set(range(len(boxes)))
    while remaining:
        checkpoint()
        pending = [remaining.pop()]
        group = []
        while pending:
            i = pending.pop()
            group.append(i)
            unseen = links[i] & remaining
            pending.extend(unseen)
            remaining.difference_update(unseen)
        if len(group) < 2:
            continue
        group.sort(key=lambda i: boxes[i][1])
        bands = tuple(boxes[i] for i in group)
        if any(a[3] != b[1] for a, b in zip(bands, bands[1:])):
            continue
        if len({(box[0], box[2]) for box in bands}) == 1:
            continue
        seq = [drawings[i]['seqno'] for i in group]
        if abs(seq[-1]-seq[0]) != len(seq)-1 or any(abs(u-v) != 1 for u, v in zip(seq, seq[1:])):
            continue
        color = drawings[group[0]]['fill']
        if color is None or any(drawings[i]['fill'] != color or drawings[i]['fill_opacity'] != 1 for i in group):
            continue
        result.append((bands, frozenset(seq)))
    return result


def _fit_background(line: Any, stacks: list[tuple[Shape, frozenset[int]]]) -> tuple[Shape, frozenset[int]]:
    x, top, end, bottom = line['bbox']
    matches = []
    for shape, ids in stacks:
        if max(ids) >= line['seqno'] or shape[0][1] > top or shape[-1][3] < bottom:
            continue
        if any(min(r-a, b-t) < line['size'] for a, t, r, b in shape):
            continue
        if all(a <= x and end <= r for a, t, r, b in shape if t < bottom and b > top):
            matches.append((shape, ids))
    return matches[0] if len(matches) == 1 else ((), frozenset())


def _side_boxes(points: list[tuple[float, float]]) -> list[Frame]:
    """Bound each monotone Bézier arc by its control hull, without changing the PDF."""
    if points[0][1] > points[-1][1]:
        points = points[::-1]
    if points[0][1] == points[-1][1] or any(a[1] > b[1] for a, b in zip(points, points[1:])):
        raise ValueError('Non-monotone PDF frame side')
    pending = [points]
    boxes = []
    while pending:
        checkpoint()
        arc = pending.pop()
        xs = [p[0] for p in arc]
        if max(xs)-min(xs) <= .25:
            boxes.append((min(xs), arc[0][1], max(xs), arc[-1][1]))
            continue
        if len(boxes)+len(pending) >= 255:
            raise ValueError('Excessive PDF frame subdivision')
        left, right = [arc[0]], [arc[-1]]
        while len(arc) > 1:
            arc = [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in zip(arc, arc[1:])]
            left.append(arc[0])
            right.append(arc[-1])
        pending.extend((right[::-1], left))
    return boxes


def _slice(arc: Arc, top: float, bottom: float) -> Arc:
    if arc[0][1] > arc[-1][1]:
        arc = arc[::-1]
    lo = _cut(arc, top, lower=True)
    hi = _cut(arc, bottom, lower=False)
    part = _split(arc, hi)[0]
    return _split(part, lo/hi)[1] if hi else part


def _separate(a: Arc, b: Arc, top: float, bottom: float, depth: int = 0) -> None:
    """Prove disjoint sides with a separating line between their control hulls."""
    checkpoint()
    left, right = _slice(a, top, bottom), _slice(b, top, bottom)
    start = (left[0][0]+right[0][0])/2
    end = (left[-1][0]+right[-1][0])/2
    slope = (end-start)/(bottom-top)
    if (left[0][0] <= right[0][0] and left[-1][0] <= right[-1][0]
            and all(x < start+slope*(y-top) for x, y in left[1:-1])
            and all(x > start+slope*(y-top) for x, y in right[1:-1])):
        return
    mid = (top+bottom)/2
    if depth >= 10 or _extent(a, mid, mid, True) >= _extent(b, mid, mid, False):
        raise ValueError('Crossed or ambiguous PDF frame sides')
    _separate(a, b, top, mid, depth+1)
    _separate(a, b, mid, bottom, depth+1)


def _mixed_contour(items: list[Any], width: float, miter: bool) -> Contour:
    vertices = [tuple(i[1]) for i in items]
    if len(set(vertices)) != len(vertices):
        raise ValueError('Repeated PDF frame vertex')
    top, bottom = min(y for _, y in vertices), max(y for _, y in vertices)
    if bottom-top <= width:
        raise ValueError('Insufficient PDF contour height')
    chains: list[list[Arc]] = [[], []]
    for part in items:
        arc = tuple((p[0], p[1]) for p in part[1:])
        if arc[0][1] == arc[-1][1]:
            if part[0] != 'l' or arc[0][1] not in (top, bottom):
                raise ValueError('Ambiguous horizontal PDF frame edge')
            continue
        side = int(arc[0][1] > arc[-1][1])
        if side:
            arc = arc[::-1]
        if any(p[1] > q[1] for p, q in zip(arc, arc[1:])):
            raise ValueError('Non-monotone PDF frame arc')
        chains[side].append(arc)
    for chain in chains:
        chain.sort(key=lambda c: c[0][1])
        if (not chain or chain[0][0][1] != top or chain[-1][-1][1] != bottom
                or any(a[-1] != b[0] for a, b in zip(chain, chain[1:]))):
            raise ValueError('Branched PDF contour')
    levels = sorted({y for _, y in vertices})
    for t, b in zip(levels, levels[1:]):
        a, c = (next(arc for arc in chain if arc[0][1] <= t and arc[-1][1] >= b) for chain in chains)
        mid = (t+b)/2
        if t == top and _extent(a, mid, mid, True) > _extent(c, mid, mid, False):
            chains.reverse()
            a, c = c, a
        if _extent(a, mid, mid, True) >= _extent(c, mid, mid, False):
            raise ValueError('Crossed PDF contour')
        for y in (t, b):
            if top < y < bottom and _extent(a, y, y, True) >= _extent(c, y, y, False):
                raise ValueError('Touching PDF contour sides')
        _separate(a, c, t, b)
    half = width/2
    xs = [x for chain in chains for arc in chain for x, _ in arc]
    return Contour(((min(xs), top+half, max(xs), bottom-half),),
                   (tuple(chains[0]), tuple(chains[1])), half, miter)


@dataclass(frozen=True)
class Branches:
    strips: tuple[Shape, ...]
    half: float

    def select(self, x: float, y: float) -> Shape:
        """Keep the original horizontal anchor across splits and merges."""
        rows = [next((box for box in row if box[0] <= x < box[2]), None) for row in self.strips]
        current = next((i for i, box in enumerate(rows) if box and box[1] <= y < box[3]), None)
        if current is None:
            return ()
        first = last = current
        while first and rows[first-1]:
            first -= 1
        while last+1 < len(rows) and rows[last+1]:
            last += 1
        selected = tuple(box for box in rows[first:last+1] if box)
        top, bottom = selected[0][1]+self.half, selected[-1][3]-self.half
        if not top <= y < bottom:
            raise ValueError('Text touches PDF branch boundary')
        cuts = sorted({top, bottom} | {box[1]+d for box in selected for d in (-self.half, self.half)
                                      if top < box[1]+d < bottom})
        result = []
        for t, b in zip(cuts, cuts[1:]):
            checkpoint()
            left, right = line_interval(selected, max(t-self.half, selected[0][1]),
                                        min(b+self.half, selected[-1][3]))
            result.append((left, t, right, b))
        return tuple(result)


def _branches(items: list[Any], width: float) -> Branches | None:
    if not 8 <= len(items) <= 256 or any(i[0] != 'l' for i in items):
        return None
    vertical = []
    levels = set()
    for i, (_, start, end) in enumerate(items):
        x, y = start
        r, b = end
        previous = items[i-1]
        if (tuple(previous[2]) != tuple(start) or (x == r) == (y == b)
                or (previous[1][0] == x) == (x == r)):
            return None
        levels.add(y)
        if x == r:
            vertical.append((x, min(y, b), max(y, b)))
    cuts = sorted(levels)
    strips: list[Shape] = []
    for t, b in zip(cuts, cuts[1:]):
        checkpoint()
        edges = sorted(x for x, y, z in vertical if y <= t and b <= z)
        if not edges or len(edges) % 2:
            raise ValueError('Invalid PDF outline section')
        strips.append(tuple((a+width/2, t, r-width/2, b) for a, r in zip(edges[::2], edges[1::2])))
    if all(len(row) == 1 for row in strips):
        return None
    for i, (_, a, b) in enumerate(items):
        checkpoint()
        for j in range(i+2, len(items)):
            if not i and j == len(items)-1:
                continue
            _, c, d = items[j]
            if all(max(min(a[k], b[k]), min(c[k], d[k])) <= min(max(a[k], b[k]), max(c[k], d[k]))
                   for k in (0, 1)):
                raise ValueError('Self-intersecting PDF branches')
    if any(box[0] >= box[2] for row in strips for box in row):
        raise ValueError('Narrow PDF branch')
    return Branches(tuple(strips), width/2)


@dataclass(frozen=True)
class CurvedBranches:
    rows: tuple[tuple[tuple[Arc, Arc], ...], ...]
    caps: tuple[Arc, ...]
    half: float
    miter: bool
    forks: tuple[tuple[Arc, Arc, int], ...]
    limit: float = 10.
    joins: Mapping[Point, float] | None = None

    def select(self, x: float, y: float) -> Contour | Shape:
        selected: list[tuple[Arc, Arc] | None] = []
        current = None
        for row in self.rows:
            checkpoint()
            top, bottom = row[0][0][0][1], row[0][0][-1][1]
            pair = next(((a, b) for a, b in row if _extent(a, top, bottom, True)+self.half <= x
                         < _extent(b, top, bottom, False)-self.half), None)
            if top <= y < bottom:
                current = len(selected)
                if pair is None and any(_extent(a, y, y, True) <= x < _extent(b, y, y, False) for a, b in row):
                    raise ValueError('Ambiguous PDF branch anchor')
            selected.append(pair)
        if current is None or selected[current] is None:
            return ()
        first = last = current
        while first and selected[first-1]:
            first -= 1
        while last+1 < len(selected) and selected[last+1]:
            last += 1
        pairs = [p for p in selected[first:last+1] if p]
        top = pairs[0][0][0][1]+self.half
        bottom = pairs[-1][0][-1][1]-self.half
        if not top <= y < bottom:
            raise ValueError('Text touches curved PDF branch boundary')
        left, right = zip(*pairs)
        xs = [p[0] for pair in pairs for arc in pair for p in arc]
        exclusions = []
        if self.miter:
            for a, c, pos in self.forks:
                vertex = a[pos]
                limit = self.limit if self.joins is None else self.joins.get(vertex, 0.)
                if not limit:
                    continue
                vectors = []
                for arc in (a, c):
                    direction = arc if pos == 0 else arc[::-1]
                    p = next(p for p in direction if p != vertex)
                    dx, dy = p[0]-vertex[0], p[1]-vertex[1]
                    length = hypot(dx, dy)
                    vectors.append((dx/length, dy/length))
                (u, v), (r, z) = vectors
                sine = hypot(u-r, v-z)/2
                norm = hypot(u+r, v+z)
                if sine < 1/limit or not norm:
                    continue
                scale = self.half/(sine*norm)
                px, py = vertex
                tx, ty = px-scale*(u+r), py-scale*(v+z)
                lo, hi = min(px-self.half, tx), max(px+self.half, tx)
                if x < lo:
                    hi = float('inf')
                elif x > hi:
                    lo = -float('inf')
                exclusions.append((lo, min(py-self.half, ty), hi, max(py+self.half, ty)))
        return Contour(((min(xs), top, max(xs), bottom),), (left, right), self.half, self.miter,
                       self.limit, self.joins, self.caps, tuple(exclusions))


def _curved_branches(items: list[Any], width: float, miter: bool) -> CurvedBranches | None:
    vertices = [tuple(i[1]) for i in items]
    levels = sorted({p[1] for p in vertices})
    spans = list(zip(levels, levels[1:]))
    if not any(sum(min(i[1][1], i[-1][1]) <= t and max(i[1][1], i[-1][1]) >= b
                   for i in items) > 2 for t, b in spans):
        return None
    if len(set(vertices)) != len(vertices):
        raise ValueError('Repeated PDF branch vertex')
    arcs: list[Arc] = []
    caps = []
    for item in items:
        arc = tuple((p[0], p[1]) for p in item[1:])
        if arc[0][1] == arc[-1][1]:
            if item[0] != 'l':
                raise ValueError('Unsupported horizontal PDF arc')
            caps.append(arc)
            continue
        if arc[0][1] > arc[-1][1]:
            arc = arc[::-1]
        if any(a[1] > b[1] for a, b in zip(arc, arc[1:])):
            raise ValueError('Non-monotone PDF branch')
        arcs.append(arc)
    for cap in caps:
        y = cap[0][1]
        x, r = sorted(p[0] for p in cap)
        for arc in arcs:
            if arc[0][1] <= y <= arc[-1][1] and not set(cap).intersection((arc[0], arc[-1])):
                if _extent(arc, y, y, True) >= x and _extent(arc, y, y, False) <= r:
                    raise ValueError('Crossed PDF branch cap')
        if any(c != cap and c[0][1] == y and min(p[0] for p in c) <= r and max(p[0] for p in c) >= x
               for c in caps):
            raise ValueError('Overlapping PDF branch caps')
    forks = []
    rows = []
    for t, b in spans:
        checkpoint()
        active = [a for a in arcs if a[0][1] <= t and a[-1][1] >= b]
        if not active or len(active) % 2:
            raise ValueError('Incomplete PDF branch')
        mid = (t+b)/2
        active.sort(key=lambda a: _extent(a, mid, mid, True))
        for index, (a, c) in enumerate(zip(active, active[1:])):
            if _extent(a, mid, mid, True) >= _extent(c, mid, mid, False):
                raise ValueError('Coincident PDF branch sides')
            for pos, y in ((0, t), (-1, b)):
                # Equality is legal only at an actual common endpoint.
                if a[pos] == c[pos] and a[pos][1] == y:
                    if index % 2:
                        forks.append((a, c, pos))
                elif _extent(a, y, y, True) >= _extent(c, y, y, False):
                    raise ValueError('Touching PDF branch sides')
            _separate(a, c, t, b)
        parts = []
        for arc in active:
            piece = _slice(arc, t, b)
            parts.append(((piece[0][0], t), *piece[1:-1], (piece[-1][0], b)))
        rows.append(tuple(zip(parts[::2], parts[1::2])))
    return CurvedBranches(tuple(rows), tuple(caps), width/2, miter, tuple(forks))


def frame_outline(items: list[Any], width: float, *, miter: bool = True) -> Shape | Contour | Polygon | Branches | CurvedBranches:
    """Measure convex polygons or monotone sides joined by horizontal caps."""
    if not any(i[0] == 'c' or (i[0] == 'l' and i[1][0] != i[2][0] and i[1][1] != i[2][1]) for i in items):
        return _branches(items, width) or outline_bands(items, width)
    if not 4 <= len(items) <= 16 or any(i[0] not in ('l', 'c') or tuple(i[1]) != tuple(items[k-1][-1])
                                       for k, i in enumerate(items)):
        raise ValueError('Disconnected PDF frame')
    if branches := _curved_branches(items, width, miter):
        return branches
    caps = [k for k, i in enumerate(items) if i[0] == 'l' and i[1][1] == i[-1][1]]
    if len(caps) < 2 and all(part[0] == 'l' for part in items):
        convex = _polygon(items, width)
        if convex is not None:
            return convex
    if len(caps) != 2:
        return _mixed_contour(items, width, miter)
    start = min(caps, key=lambda k: items[k][1][1])
    path = items[start:]+items[:start]
    split = (sum(caps)-2*start) % len(path)
    top, bottom = path[0][1][1], path[split][1][1]
    if (path[0][1][0]-path[0][-1][0])*(path[split][1][0]-path[split][-1][0]) >= 0:
        raise ValueError('Crossed PDF frame caps')
    sides = [path[1:split], path[split+1:]]
    if path[0][1][0] < path[0][-1][0]:
        sides.reverse()
    bounds = []
    for side in sides:
        boxes = []
        for part in side:
            boxes.extend(_side_boxes([tuple(p) for p in part[1:]]))
            if len(boxes) > 512:
                raise ValueError('Excessive PDF side complexity')
        boxes.sort(key=lambda b: b[1])
        if (not boxes or boxes[0][1] != top or boxes[-1][-1] != bottom
                or any(a[3] != b[1] for a, b in zip(boxes, boxes[1:]))):
            raise ValueError('Non-monotone PDF frame boundary')
        bounds.append(boxes)
    # Reserve the stroke on both axes. The hull bounds also cover extrema
    # between the endpoints of each short arc.
    half = width/2
    cuts = sorted({top+half, bottom-half} | {b[1] for side in bounds for b in side if top+half < b[1] < bottom-half})
    if bottom-top <= width or len(cuts) > 513:
        raise ValueError('Invalid PDF frame height or complexity')
    result = []
    for t, b in zip(cuts, cuts[1:]):
        checkpoint()
        left = max(r for _, y, r, v in bounds[0] if v >= t-half and y <= b+half)+half
        right = min(a for a, y, _, v in bounds[1] if v >= t-half and y <= b+half)-half
        if left >= right:
            raise ValueError('Crossing or narrow PDF frame sides')
        result.append((left, t, right, b))

    def arcs(side: list[Any]) -> tuple[Arc, ...]:
        chain = tuple(tuple((p[0], p[1]) for p in part[1:]) for part in side)
        if chain[0][0][1] > chain[-1][-1][1]:
            return tuple(arc[::-1] for arc in reversed(chain))
        return chain

    return Contour(tuple(result), (arcs(sides[0]), arcs(sides[1])), half, miter)


def _intersect(first: Shape, second: Shape) -> Shape:
    if not second:
        return first
    if not first:
        return second
    result = []
    for x, y, r, b in first:
        checkpoint()
        for a, t, u, v in second:
            if max(y, t) < min(b, v):
                if max(x, a) >= min(r, u):
                    raise ValueError('Explicit PDF frame conflicts with background')
                result.append((max(x, a), max(y, t), min(r, u), min(b, v)))
    if not result:
        raise ValueError('PDF frame outside background')
    return tuple(result)


def _corners(lines: list[Any]) -> list[Any]:
    """Remove redundant vertices only in the geometry used to measure the frame."""
    corners = []
    for i, (_, start, end) in enumerate(lines):
        prev = lines[i-1][1]
        axis = int(start[0] == end[0])
        if prev[1-axis] == start[1-axis]:
            if (start[axis]-prev[axis])*(end[axis]-start[axis]) <= 0:
                raise ValueError('Backtracking PDF outline')
        else:
            corners.append(start)
    return [('l', a, b) for a, b in zip(corners, corners[1:]+corners[:1])]


def _touches_other(lines: list[Any], ids: set[int], edges: dict[int, Arc]) -> bool:
    # Hull overlap is conservatively ambiguous for unrelated curves.
    for seq, arc in edges.items():
        if seq in ids:
            continue
        checkpoint()
        for line in lines:
            if all(max(min(p[k] for p in arc), min(p[k] for p in line[1:]))
                   <= min(max(p[k] for p in arc), max(p[k] for p in line[1:])) for k in (0, 1)):
                return True
    return False


def _outlines(
    paths: list[Any], operations: list[tuple[Any, ...]] | None = None,
) -> list[tuple[Shape | Contour | Polygon | Branches | CurvedBranches, frozenset[int]]]:
    """Recover cycles from exact endpoints, keeping every paint independent."""
    def limit(seq: int) -> float:
        return 10. if operations is None else float(operations[seq][8])

    outlines: list[tuple[Shape | Contour | Polygon | Branches | CurvedBranches, frozenset[int]]] = []
    adjacency: dict[tuple[float, float], list[int]] = {}
    segments: dict[int, tuple[tuple[float, float], tuple[float, float], Any]] = {}
    by_seq = {drawing['seqno']: drawing for drawing in paths if drawing['type'] == 's'}
    edges: dict[int, Arc] = {}
    for drawing in paths:
        checkpoint()
        if drawing['type'] != 's':
            continue
        items, seq = drawing['items'], drawing['seqno']
        if items[0][0] == 're' or tuple(items[0][1]) == tuple(items[-1][-1]):
            contour = frame_outline(items, drawing['width'], miter=drawing['lineJoin'] == 0)
            if isinstance(contour, (Contour, CurvedBranches)):
                contour = replace(contour, limit=limit(seq))
            outlines.append((contour, frozenset([seq])))
            continue
        for part in items:
            edge = len(segments)
            if edge >= 256:
                raise ValueError('Too many PDF frame edges')
            if part[0] not in ('l', 'c'):
                raise ValueError('Unsupported PDF frame segment')
            edges[edge] = tuple((p[0], p[1]) for p in part[1:])
            a, b = edges[edge][0], edges[edge][-1]
            adjacency.setdefault(a, []).append(edge)
            adjacency.setdefault(b, []).append(edge)
            segments[edge] = (a, b, drawing)

    remaining = set(segments)
    while remaining:
        checkpoint()
        first = min(remaining)
        start, _, style = segments[first]
        point = start
        current = first
        lines = []
        ids: set[int] = set()
        while current in remaining:
            remaining.remove(current)
            ids.add(current)
            a, b, drawing = segments[current]
            if any(drawing[k] != style[k] for k in ('color', 'width', 'lineJoin', 'lineCap', 'dashes')):
                break
            target = b if point == a else a
            if len(adjacency[point]) != 2 or len(adjacency[target]) != 2:
                break
            arc = edges[current]
            lines.append(('c' if len(arc) == 4 else 'l', *(arc if point == a else arc[::-1])))
            if target == start:
                paints = frozenset(segments[i][2]['seqno'] for i in ids)
                if (len(lines) >= 4 and max(paints)-min(paints)+1 == len(paints)
                        and not _touches_other(lines, ids, edges)):
                    if all(i[0] == 'l' and (i[1][0] == i[2][0] or i[1][1] == i[2][1]) for i in lines):
                        lines = _corners(lines)
                    contour = frame_outline(lines, style['width'], miter=style['lineJoin'] == 0)
                    if isinstance(contour, (Contour, CurvedBranches)):
                        joins = {tuple(part[1]): limit(seq) for seq in paints
                                 for part in by_seq[seq]['items'][1:]}
                        contour = replace(contour, joins=joins)
                    outlines.append((contour, paints))
                break
            u, v = adjacency[target]
            current = v if u == current else u
            point = target
    return outlines


def line_frames(
    page: Any, changed: set[int], supplied: list[Shape], operations: list[tuple[Any, ...]],
) -> tuple[dict[int, Region], dict[int, frozenset[int]]]:
    if not changed:
        return {}, {}
    traces = page.get_texttrace()
    columns = _columns(traces)
    paths = page.get_drawings()
    outlines = _outlines(paths, operations)
    drawings = [d for d in paths if d['type'] == 'f']
    stacks = _backgrounds(drawings)
    backgrounds: dict[int, frozenset[int]] = {}
    rectangles = [tuple(d['rect']) for d in drawings]
    result: dict[int, Region] = {}
    for line in traces:
        checkpoint()
        index = line['seqno']
        if index not in changed:
            continue
        x, y = line['chars'][0][2]
        end = line['bbox'][2]
        size = line['size']
        left, top, right, bottom = page.rect
        shape: Shape = ()
        for candidate in supplied:
            if any(x0 <= x < r and t <= y < b for x0, t, r, b in candidate):
                start, edge = line_interval(candidate, line['bbox'][1], line['bbox'][3])
                if x < start or end > edge:
                    raise ValueError('Original text already exceeds its explicit frame')
                shape = candidate
                break
        else:
            right = columns.get(index, right)
        background, ids = _fit_background(line, stacks)
        shape = _intersect(shape, background)
        contours = []
        for outline, strokes in outlines:
            bands = outline.select(x, y) if isinstance(outline, (Branches, CurvedBranches)) else outline
            if isinstance(bands, (Contour, Polygon)):
                if bands.bands[0][1] <= y <= bands.bands[-1][3]:
                    a, r = bands.interval(y, y)
                    if a <= x < r:
                        start, edge = bands.interval(line['bbox'][1], line['bbox'][3])
                        if x < start or end > edge:
                            raise ValueError('Original text crosses PDF contour')
                        contours.append(bands)
                        top, bottom = max(top, bands.bands[0][1]), min(bottom, bands.bands[-1][3])
                        ids = ids | strokes
                continue
            if any(a <= x < r and t <= y < b for a, t, r, b in bands):
                start, edge = line_interval(bands, line['bbox'][1], line['bbox'][3])
                if x < start or end > edge:
                    raise ValueError('Original text crosses PDF outline')
                shape = _intersect(shape, bands)
                ids = ids | strokes
        backgrounds[index] = ids
        for drawing in drawings:
            if drawing['seqno'] in ids:
                continue
            x0, t, r, b = drawing['rect']
            if x0 <= x and end <= r and t <= line['bbox'][1] and line['bbox'][3] <= b:
                left, top = max(left, x0), max(top, t)
                right, bottom = min(right, r), min(bottom, b)
            elif b-t >= 2*size and r-x0 <= size/2 and t <= y <= b and x0 >= end:
                right = min(right, x0)
            elif x0 <= x and end <= r and b-t <= size/2 and t > y and any(
                abs(u-x0) <= 1 and abs(v-t) <= 1 and z <= y and u-h <= size/2 for h, z, u, v in rectangles
            ):
                bottom = min(bottom, t)
        if shape:
            clipped = tuple((max(left, a), max(top, t), min(right, r), min(bottom, b))
                            for a, t, r, b in shape if t < bottom and b > top)
            if not clipped or any(a >= r for a, _, r, _ in clipped):
                raise ValueError('Empty PDF frame after clipping')
            if any(max(a[0], b[0]) >= min(a[2], b[2]) for a, b in zip(clipped, clipped[1:])):
                raise ValueError('Disconnected PDF frame after clipping')
            result[index] = Region(clipped, tuple(contours))
        else:
            result[index] = Region(((left, top, right, bottom),), tuple(contours))
    return result, backgrounds
