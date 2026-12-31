"""Bounded PDF object syntax for source dictionaries, never execution or repair."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NoReturn

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError
from opendoc_formats.support.cancellation import checkpoint

SPACE = b'\x00\t\n\x0c\r '
DELIMITERS = SPACE+b'()<>[]{}/%'
SKIP = re.compile(rb'[\x00\t\n\x0c\r ]+|%[^\r\n]*')
NUMBER = re.compile(rb'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)\Z')
_OPAQUE_STRING = object()


@dataclass(frozen=True)
class Name:
    value: str


@dataclass(frozen=True)
class Reference:
    object: int
    generation: int


@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    start: int
    end: int


@dataclass
class SyntaxBudget:
    maximum: int
    depth: int
    tokens: int = 0


_ESCAPE = re.compile(rb'\\(?:\r\n|[0-7]{1,3}|[\s\S])|\r\n?')
_ESCAPED_BYTES = {b'n': b'\n', b'r': b'\r', b't': b'\t', b'b': b'\b', b'f': b'\f'}


def _unescape(match: re.Match[bytes]) -> bytes:
    checkpoint()
    raw = match[0]
    if raw.startswith(b'\r'):
        return b'\n'
    escaped = raw[1:]
    if escaped in {b'\r', b'\n', b'\r\n'}:
        return b''
    if b'0' <= escaped[:1] <= b'7':
        return bytes([int(escaped, 8) & 255])
    return _ESCAPED_BYTES.get(escaped, escaped)


def string_bytes(raw: bytes) -> bytes:
    if raw.startswith(b'('):
        payload = _ESCAPE.sub(_unescape, raw[1:-1])
    else:
        digits = raw[1:-1].translate(None, SPACE)
        payload = bytes.fromhex((digits+b'0'*(len(digits) % 2)).decode('ascii'))
    return payload


class Parser:
    def __init__(self, data: bytes | bytearray, start: int, window: int, budget: SyntaxBudget, *,
                 stop: int | None = None, window_quota: str = 'max_part_bytes',
                 content_strings: bool = False,
                 reference_observer: Callable[[Reference, int, int], None] | None = None) -> None:
        self.data, self.pos, self.end = data, start, min(len(data), start+window)
        self.stop = stop
        if stop is not None:
            self.end = min(self.end, stop)
        self.budget = budget
        self.window_quota = window_quota
        self.content_strings = content_strings
        self.reference_observer = reference_observer
        self.buffer: list[Token] = []

    def error(self, message: str) -> NoReturn:
        raise InvalidDocumentError(f'pdf:byte={self.pos}: {message}')

    def bounded(self) -> None:
        if self.pos >= self.end:
            if self.end == self.stop:
                self.error('unexpected end of bounded object')
            if self.end < len(self.data):
                raise ResourceLimitError(f'pdf:byte={self.pos}: {self.window_quota} exceeded')
            self.error('unexpected end of source syntax')

    def skip(self) -> None:
        while True:
            checkpoint()
            match = SKIP.match(self.data, self.pos, self.end)
            if match is None:
                return
            self.pos = match.end()

    def _token(self) -> Token:
        checkpoint()
        self.budget.tokens += 1
        if self.budget.tokens > self.budget.maximum:
            raise ResourceLimitError(f'pdf:byte={self.pos}: max_pdf_tokens exceeded')
        self.skip()
        if self.pos == self.end == self.stop:
            return Token('eof', None, self.pos, self.pos)
        self.bounded()
        start, value = self.pos, self.data[self.pos]
        pair = self.data[self.pos:min(self.end, self.pos+2)]
        if value in b'<>' and self.pos+1 == self.end and self.end != self.stop and self.end < len(self.data):
            raise ResourceLimitError(f'pdf:byte={self.pos}: {self.window_quota} exceeded reading delimiter')
        if pair in (b'<<', b'>>'):
            self.pos += 2
            return Token(pair.decode(), None, start, self.pos)
        if value in b'[]':
            self.pos += 1
            return Token(chr(value), None, start, self.pos)
        if value == 40:
            self.pos += 1
            depth = 1
            while depth:
                self.bounded()
                if (self.pos-start) % 4096 == 0:
                    checkpoint()
                char = self.data[self.pos]
                self.pos += 1
                if char == 92:
                    self.bounded()
                    if self.data[self.pos:min(self.end, self.pos+2)] == b'\r\n':
                        self.pos += 2
                    else:
                        self.pos += 1
                elif char == 40:
                    depth += 1
                    if depth > self.budget.depth:
                        raise ResourceLimitError(f'pdf:byte={self.pos}: max_pdf_depth exceeded')
                elif char == 41:
                    depth -= 1
            return Token('string', None, start, self.pos)
        if value == 60:
            self.pos += 1
            while True:
                self.bounded()
                if (self.pos-start) % 4096 == 0:
                    checkpoint()
                char = self.data[self.pos]
                self.pos += 1
                if char == 62:
                    break
                if char not in SPACE+b'0123456789abcdefABCDEF':
                    self.error('invalid hexadecimal string')
            return Token('string', None, start, self.pos)
        name = value == 47
        if name:
            self.pos += 1
        word_start = self.pos
        while self.pos < self.end and self.data[self.pos] not in DELIMITERS:
            if (self.pos-start) % 4096 == 0:
                checkpoint()
            self.pos += 1
        if self.pos == self.end and self.end < len(self.data) and self.end != self.stop:
            raise ResourceLimitError(f'pdf:byte={self.pos}: {self.window_quota} exceeded')
        word = bytes(self.data[word_start:self.pos])
        if name:
            if re.search(rb'#(?![0-9a-fA-F]{2})', word):
                self.error('invalid PDF name escape')
            decoded = re.sub(rb'#([0-9a-fA-F]{2})', lambda m: bytes([int(m[1], 16)]), word)
            return Token('name', Name(decoded.decode('latin1')), start, self.pos)
        if not word:
            self.error('unexpected delimiter')
        if NUMBER.fullmatch(word):
            if len(word) > 128:
                raise ResourceLimitError(f'pdf:byte={start}: numeric token exceeds bounded profile')
            return Token('real' if b'.' in word else 'integer',
                         float(word) if b'.' in word else int(word), start, self.pos)
        return Token('keyword', word, start, self.pos)

    def peek(self, index: int = 0) -> Token:
        while len(self.buffer) <= index:
            self.buffer.append(self._token())
        return self.buffer[index]

    def take(self, kind: str | None = None) -> Token:
        token = self.buffer.pop(0) if self.buffer else self._token()
        if kind is not None and token.kind != kind:
            self.error('expected '+kind)
        return token

    def value(self, depth: int = 0, *, allow_duplicate_keys: bool = False) -> Any:
        if depth > self.budget.depth:
            raise ResourceLimitError(f'pdf:byte={self.pos}: max_pdf_depth exceeded')
        token = self.take()
        if token.kind == '<<':
            result = {}
            while self.peek().kind != '>>':
                key = self.take('name').value.value
                if key in result and not allow_duplicate_keys:
                    self.error('duplicate dictionary key /'+key)
                result[key] = self.value(depth+1)
            self.take('>>')
            return result
        if token.kind == '[':
            array = []
            while self.peek().kind != ']':
                array.append(self.value(depth+1))
            self.take(']')
            return array
        if token.kind == 'integer':
            if self.peek().kind == 'integer' and self.peek(1).value == b'R':
                generation = self.take().value
                end = self.take().end
                if token.value < 0 or not 0 <= generation <= 65535:
                    self.error('invalid indirect reference')
                reference = Reference(token.value, generation)
                if self.reference_observer is not None:
                    self.reference_observer(reference, token.start, end)
                return reference
            return token.value
        if token.kind == 'string':
            if self.content_strings:
                return string_bytes(bytes(self.data[token.start:token.end]))
            return _OPAQUE_STRING
        if token.kind in {'real', 'name'}:
            return token.value
        if token.kind == 'keyword' and token.value in {b'true', b'false', b'null'}:
            return {b'true': True, b'false': False, b'null': None}[token.value]
        self.error('unsupported object syntax in source dictionary')


def finish_stream(parser: Parser, length: int) -> dict[str, int]:
    """Advance from the stream keyword to endobj using the declared byte length."""
    data = parser.data
    if data[parser.pos:parser.pos+1] not in (b'\r', b'\n'):
        parser.error('missing stream line ending')
    start = parser.pos+(2 if data[parser.pos:parser.pos+2] == b'\r\n' else 1)
    end = start+length
    if end > len(data):
        parser.error('stream Length outside source')
    if end > parser.end:
        raise ResourceLimitError(f'pdf:byte={parser.pos}: {parser.window_quota} exceeded by stream Length')
    parser.pos = end
    if parser.take().value != b'endstream' or parser.take().value != b'endobj':
        parser.error('stream Length does not end before endstream/endobj')
    return {'encoded_start': start, 'encoded_end': end}
