"""Compare a closed subset of PDF paint operations, without executing source content."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any

from opendoc_formats.native.pdf_fixed_icc import Ink, Profile
from opendoc_formats.native.pdf_structure import Span, properties
from opendoc_formats.native.pdf_syntax import Name, Parser, SyntaxBudget, string_bytes
from opendoc_formats.pdf_graphics import finite_number

if TYPE_CHECKING:
    from opendoc_formats.native.pdf_fixed_simple import SimpleFont

FONTS = {
    'Helvetica': 'helv', 'Helvetica-Bold': 'hebo', 'Helvetica-Oblique': 'heit', 'Helvetica-BoldOblique': 'hebi',
    'Courier': 'cour', 'Courier-Bold': 'cobo', 'Courier-Oblique': 'coit', 'Courier-BoldOblique': 'cobi',
    'Times-Roman': 'tiro', 'Times-Bold': 'tibo', 'Times-Italic': 'tiit', 'Times-BoldItalic': 'tibi',
}


def _check(ok: object) -> None:
    if not ok:
        raise ValueError('Unsupported PDF fixed paint program')


@dataclass(frozen=True)
class TextSpacing:
    word: float
    char: float


@dataclass(frozen=True)
class Embedded:
    program: bytes
    signature: bytes
    unicode_map: bytes = field(default=b'', compare=False)
    encoding: bytes = field(default=b'', compare=False)
    mapped: frozenset[int] | None = field(default=None, compare=False)
    codes: dict[int, int] = field(default_factory=dict, compare=False)
    gid_map: bytes | None = None
    cid_widths: tuple[int | float | tuple[float, ...], ...] = field(default=(), compare=False)
    simple: SimpleFont | None = None

    def character_codes(self, parts: tuple[Any, ...]) -> list[int]:
        if self.simple:
            return [code for part in parts if isinstance(part, bytes) for code in part]
        return [int.from_bytes(part[i:i+2], 'big') for part in parts
                if isinstance(part, bytes) for i in range(0, len(part), 2)]

    def glyph(self, code: int) -> int:
        cid = self.codes.get(code, code)
        if not self.gid_map:
            return cid
        return int.from_bytes(self.gid_map[2*cid:2*cid+2], 'big')


def _array(parser: Parser, data: bytes, *, wide: bool, edges: bool) -> tuple[bytes | float, ...]:
    # Keep internal adjustments in order, even when their sum is zero.
    parts: list[bytes | float] = []
    chunk = bytearray()
    while (part := parser.take()).kind != ']':
        if part.kind == 'string':
            raw = string_bytes(data[part.start:part.end])
            _check(not wide or len(raw) % 2 == 0)
            chunk.extend(raw)
        else:
            _check(part.kind in ('integer', 'real'))
            shift = finite_number(part.value)
            if shift:
                _check((chunk or edges) and len(parts) < 8190)
                if chunk:
                    parts.append(bytes(chunk))
                parts.append(shift)
                chunk.clear()
    if chunk:
        parts.append(bytes(chunk))
    else:
        _check(edges and any(isinstance(item, bytes) for item in parts))
    return tuple(parts)


def _dash_array(parser: Parser) -> tuple[float, ...]:
    values: list[float] = []
    while (part := parser.take()).kind != ']':
        _check(part.kind in ('integer', 'real') and len(values) < 256)
        length = finite_number(part.value)
        _check(0 <= length <= 14400)
        values.append(length)
    _check(not values or sum(values) >= .01)
    return tuple(values)


def paints(data: bytes, fonts: dict[str, str | Embedded], budget: SyntaxBudget, *,
           spaces: dict[str, Profile] | None = None,
           spans: list[Span] | None = None, named: dict[str, Any] | None = None,
           edges: bool = False, single_show: bool = False) -> list[tuple[Any, ...]]:
    """Reduce only explicit, text, opaque rectangle fills and RGB outlines and axis-aligned segments."""
    parser = Parser(data, 0, len(data), budget, stop=len(data), content_strings=True)
    args: list[Any] = []
    stack: list[tuple[Any, ...]] = []
    result: list[tuple[Any, ...]] = []
    color: tuple[float, ...] | Ink = (0., 0., 0.)
    rect = None
    clip = None
    clip_start = -1
    relative = None
    stroke = (0., 0., 0.)
    cap = join = 0
    miter_limit = 10.
    leading = 0.
    scale = 1.
    word_space = char_space = 0.
    previous_show = False
    changed_spacing = False
    width = 1.
    dash: tuple[tuple[float, ...], float] = ((), 0.)
    points: list[tuple[float, float]] = []
    curves: list[tuple[int, tuple[float, ...]]] = []
    closed = False
    marked: list[Span] = []
    multiline = spans is not None or (edges and not single_show)
    continued = False
    in_text = shown = False
    position = font = None
    while (token := parser.peek()).kind != 'eof':
        if token.kind == '<<' and spans is not None:
            _check(len(args) == 1 and isinstance(args[0], Name))
            args.append(parser.value())
            continue
        parser.take()
        if token.kind != 'keyword':
            _check(len(args) < 6)
            if token.kind in ('integer', 'real'):
                args.append(finite_number(token.value))
            elif token.kind == 'name':
                args.append(token.value)
            elif token.kind == 'string':
                args.append(string_bytes(data[token.start:token.end]))
            elif token.kind == '[':
                if in_text:
                    wide = bool(font and isinstance(font[0], Embedded) and not font[0].simple)
                    args.append(_array(parser, data, wide=wide, edges=edges))
                else:
                    args.append(_dash_array(parser))
            else:
                raise ValueError('Unsupported PDF paint operand')
            continue
        op = token.value
        adjacent = previous_show
        previous_show = False
        if multiline and op in (b"'", b'"'):
            _check(in_text and shown and position is not None)
            if position is None:
                raise ValueError('Missing PDF text line origin')
            if op == b'"':
                _check(len(args) == 3 and type(args[0]) is float and type(args[1]) is float)
                word_space, char_space = args[:2]
                args = args[2:]
            position = (position[0], finite_number(position[1] - scale*leading))
            shown = adjacent = False
            op = b'Tj'
        if points:
            _check(op in (b'l', b'c', b'h', b'S', b'w', b'RG', b'G', b'd', b'J', b'j', b'M'))
        numeric = all(type(x) is float for x in args)
        if op in (b'BDC', b'BMC', b'EMC') and spans is not None:
            _check(rect is None and not points)
            if op == b'EMC':
                if not marked or args or marked[-1].start == len(result) or marked[-1].inside_text != in_text:
                    raise ValueError('Unbalanced or empty PDF tag')
                # Postorder lets the writer wrap inner ranges before outer ones.
                spans.append(replace(marked.pop(), end=len(result)))
            else:
                _check(len(marked) < budget.depth and args and isinstance(args[0], Name))
                if op == b'BMC':
                    _check(len(args) == 1)
                    marked.append(Span(args[0].value, -1, len(result), 0, in_text, None, ()))
                else:
                    _check(len(args) == 2)
                    value = args[1]
                    name = None
                    if isinstance(value, Name):
                        name = value.value
                        if named is None or name not in named:
                            raise ValueError('Missing PDF marked content properties')
                        value = named[name]
                    tag = args[0].value
                    if value == {} or (tag == 'Artifact' and value == {'Type': Name('Page')}):
                        kind = 'page' if value else 'empty'
                        marked.append(Span(tag, -1, len(result), 0, in_text, name, (), kind))
                    else:
                        mcid, attrs = properties(value)
                        marked.append(Span(tag, mcid, len(result), 0, in_text, name, attrs))
        elif op in (b'q', b'Q'):
            _check(not args and not in_text and rect is None)
            if clip is not None:
                _check(op == b'Q' and len(result) == clip_start+1 and result[-1][0] == 'text')
                clip = None
            if op == b'q':
                _check(len(stack) < budget.depth)
                stack.append((color, stroke, width, dash, cap, join, miter_limit, leading, word_space, char_space, font))
            else:
                _check(stack)
                color, stroke, width, dash, cap, join, miter_limit, leading, word_space, char_space, font = stack.pop()
        elif op == b'cs':
            _check(len(args) == 1 and isinstance(args[0], Name))
            if not spaces or args[0].value not in spaces:
                raise ValueError('Unresolved PDF ICC color space')
            profile = spaces[args[0].value]
            color = Ink(profile, (0.,)*profile.channels)
        elif op in (b'sc', b'scn'):
            if not isinstance(color, Ink):
                raise ValueError('Missing PDF ICC color space')
            _check(numeric and len(args) == color.profile.channels and all(0 <= x <= 1 for x in args))
            color = Ink(color.profile, tuple(args))
        elif op in (b'rg', b'g'):
            _check(numeric and len(args) == (3 if op == b'rg' else 1) and all(0 <= x <= 1 for x in args))
            _check(op == b'rg' or args == [0.])
            color = tuple(args) if op == b'rg' else (0., 0., 0.)
        elif op == b'BT':
            _check(not args and not in_text and rect is None)
            in_text, shown, continued = True, False, False
            scale = 1.
            position = None
            relative = None
            # BT resets the text matrices. The font remains in graphics state.
            if not multiline:
                font = None
        elif op == b'ET':
            _check(not args and in_text and shown and not (marked and marked[-1].inside_text))
            in_text = False
        elif op == b'Tf':
            _check(in_text and (not shown or multiline) and len(args) == 2 and isinstance(args[0], Name)
                   and type(args[1]) is float and args[0].value in fonts)
            font = fonts[args[0].value], args[1]
        elif op in (b'Tw', b'Tc'):
            _check(multiline and in_text and numeric and len(args) == 1)
            previous_show = bool(adjacent and font and isinstance(font[0], Embedded) and font[0].simple)
            changed_spacing = previous_show
            if op == b'Tw':
                word_space = args[0]
            else:
                char_space = args[0]
        elif op == b'TL':
            _check(multiline and in_text and numeric and len(args) == 1)
            leading = args[0]
        elif op in (b'Tm', b'Td', b'TD', b'T*'):
            if op == b'T*':
                _check(multiline and shown and not args)
                args = [0., -leading]
            _check(in_text and numeric)
            if op == b'Tm':
                _check(len(args) == 6 and args[1:3] == [0, 0] and args[0] == args[3] and 0 < args[0] <= 1000)
                scale = args[0]
                _check(multiline or scale == 1)
            else:
                _check(len(args) == 2)
            if op == b'TD':
                leading = -args[1]
            relative = tuple(args) if shown and op != b'Tm' and scale != 1 else None
            if shown:
                _check(multiline)
                shown = False
                if op != b'Tm':
                    # Td and TD translate the line matrix, not the glyph advance.
                    if position is None:
                        raise ValueError('Missing PDF text line origin')
                    position = (finite_number(position[0] + scale*args[0]), finite_number(position[1] + scale*args[1]))
                else:
                    position = tuple(args[-2:])
            else:
                _check(position is None)
                position = tuple(args[-2:])
        elif op in (b'TJ', b'Tj'):
            if not font:
                raise ValueError('Missing fixed text font')
            merge = multiline and shown and adjacent
            _check(in_text and (not shown or merge) and position and len(args) == 1)
            _check(isinstance(args[0], tuple if op == b'TJ' else bytes))
            parts = args[0] if op == b'TJ' else (args[0],)
            if isinstance(font[0], Embedded) and not font[0].simple:
                _check(all(len(chunk) % 2 == 0 for chunk in parts if isinstance(chunk, bytes)))
            _check(parts and parts[0])
            metrics: tuple[Any, ...] = (word_space, char_space, scale) if scale != 1 else (word_space, char_space)
            simple_tagged = spans is not None and isinstance(font[0], Embedded) and font[0].simple
            if clip is not None or simple_tagged:
                metrics = (word_space, char_space, scale, clip, relative, continued)
            spacing: tuple[Any, ...] = (metrics,) if multiline else ()
            if spans is None and multiline:
                # Match the original text-object boundaries on fixed untagged pages.
                spacing = (metrics, result[-1][6] if merge else continued)
            continued = True
            if merge:
                # Keep changes of word and character spacing at the exact
                # boundary, without estimating the preceding glyph advance.
                previous = result.pop()
                before = previous[4]
                spacing = previous[5:]
                _check(len(before) + len(parts) <= 8190)
                if isinstance(font[0], Embedded) and font[0].simple and changed_spacing:
                    parts = (*before, TextSpacing(word_space, char_space), *parts)
                elif isinstance(before[-1], bytes) and isinstance(parts[0], bytes):
                    _check(len(before[-1]) + len(parts[0]) <= 65536)
                    parts = (*before[:-1], before[-1] + parts[0], *parts[1:])
                else:
                    parts = (*before, *parts)
            result.append(('text', font, position, color, parts, *spacing))
            changed_spacing = False
            previous_show = shown = True
        elif op in (b'RG', b'G'):
            _check(not in_text and numeric and len(args) == (3 if op == b'RG' else 1)
                   and all(0 <= x <= 1 for x in args) and (op == b'RG' or args == [0.]))
            stroke = (args[0], args[1], args[2]) if op == b'RG' else (0., 0., 0.)
        elif op == b'd':
            _check(not in_text and len(args) == 2 and isinstance(args[0], tuple)
                   and type(args[1]) is float and 0 <= args[1] <= 14400 and (args[0] or args[1] == 0))
            dash = (args[0], args[1])
        elif op == b'M':
            _check(not in_text and numeric and len(args) == 1 and 1 <= args[0] <= 14400)
            miter_limit = args[0]
        elif op in (b'J', b'j'):
            _check(not in_text and numeric and len(args) == 1 and args[0] in (0, 1, 2))
            if op == b'J':
                cap = int(args[0])
            else:
                join = int(args[0])
        elif op == b'w':
            _check(not in_text and numeric and len(args) == 1 and 0 < args[0] <= 100)
            width = args[0]
        elif op in (b'm', b'l'):
            _check(not in_text and rect is None and not closed and numeric and len(args) == 2
                   and bool(points) == (op == b'l') and len(points) < 256)
            points.append((args[0], args[1]))
        elif op == b'c':
            _check(not in_text and points and not closed and numeric and len(args) == 6 and len(points) < 256)
            curves.append((len(points), tuple(args[:4])))
            points.append((args[4], args[5]))
        elif op == b'S':
            polyline = not closed and len(points) >= 2 and points[0] != points[-1] and all(
                a != b for a, b in zip(points, points[1:]))
            single = polyline and not curves and len(points) == 2 and (
                points[0][0] == points[1][0] or points[0][1] == points[1][1])
            _check(not args and not in_text and (rect or polyline or (closed and len(points) >= 4)))
            kind = 'polyline' if polyline and not single else 'stroke'
            result.append((kind, rect, tuple(points), stroke, width, dash, cap, join, miter_limit))
            if curves:
                result[-1] += (tuple(curves),)
                curves.clear()
            points.clear()
            rect = None
            closed = False
        elif op == b're':
            _check(not in_text and rect is None and numeric and len(args) == 4)
            rect = tuple(args)
        elif op == b'h':
            _check(not args and (rect or points) and not closed)
            closed = bool(points)
        elif op in (b'f', b'F', b'f*'):
            _check(not args and rect)
            result.append(('rect', rect, color, op == b'f*') if isinstance(color, Ink) else ('rect', rect, color))
            rect = None
        elif op in (b'W', b'W*') and rect is not None:
            from opendoc_formats.native.pdf_fixed_revisions import RevisionError

            if not (spans is not None and stack and not args and clip is None and rect[2] > 0 and rect[3] > 0
                    and parser.take('keyword').value == b'n'):
                raise RevisionError(f'PDF fixed layout: unsupported rectangular clip {op.decode("ascii")} '
                                    f'at Contents byte {token.start} after {len(result)} paints')
            clip = (rect, op == b'W*')
            clip_start = len(result)
            rect = None
        else:
            raise ValueError('Unsupported PDF graphics operator')
        _check(len(result) <= 256)
        args.clear()
    _check(not marked and not stack and not in_text and rect is None and not args and not points)
    return result
