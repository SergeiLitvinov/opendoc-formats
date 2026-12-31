"""Bounded structure attribute dictionaries and class references for fixed PDF pages."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from opendoc_formats.native.pdf_syntax import Name, Reference
from opendoc_formats.pdf_graphics import finite_number
from opendoc_formats.support.cancellation import checkpoint


def _check(condition: object) -> None:
    if not condition:
        raise ValueError('Unverified PDF structure attributes')


_LAYOUT_NAMES = {
    'Placement': 'Block Inline Before Start End',
    'WritingMode': 'LrTb RlTb TbRl',
    'TextAlign': 'Start Center End Justify',
    'BlockAlign': 'Before Middle After Justify',
    'InlineAlign': 'Start Center End',
    'TextDecorationType': 'None Underline Overline LineThrough',
    'RubyAlign': 'Start Center End Justify Distribute',
    'RubyPosition': 'Before After Warichu Inline',
    'GlyphOrientationVertical': 'Auto -180 -90 0 90 180 270 360',
}
_LIST = 'None Disc Circle Square Decimal UpperRoman LowerRoman UpperAlpha LowerAlpha'
_BORDER = 'None Hidden Dotted Dashed Solid Double Groove Ridge Inset Outset'


def _enum(value: Any, choices: str) -> None:
    _check(isinstance(value, Name) and value.value in choices.split())


def _positive(value: Any) -> None:
    _check(type(value) is int and 0 < value < 2**31)


def _color(value: Any) -> None:
    _check(isinstance(value, list) and len(value) == 3 and all(0 <= finite_number(v) <= 1 for v in value))


def _layout(key: str, value: Any) -> None:
    if key in _LAYOUT_NAMES:
        _enum(value, _LAYOUT_NAMES[key])
    elif key in ('SpaceBefore', 'SpaceAfter', 'StartIndent', 'EndIndent', 'TextIndent', 'BaselineShift'):
        finite_number(value)
    elif key in ('Width', 'Height', 'LineHeight', 'TextDecorationThickness'):
        if isinstance(value, Name):
            _check(key != 'TextDecorationThickness')
            _enum(value, 'Normal Auto' if key == 'LineHeight' else 'Auto')
        else:
            _check(finite_number(value) >= 0)
    elif key == 'BBox':
        _check(isinstance(value, list) and len(value) == 4)
        left, bottom, right, top = map(finite_number, value)
        _check(left <= right and bottom <= top)
    elif key in ('Color', 'BackgroundColor', 'TextDecorationColor'):
        _color(value)
    elif key in ('Padding', 'TPadding', 'BorderThickness', 'BorderStyle', 'TBorderStyle', 'BorderColor'):
        if key == 'BorderColor' and isinstance(value, list) and len(value) == 3:
            _color(value)
            return
        sides = value if isinstance(value, list) else [value]
        _check(len(sides) == (4 if isinstance(value, list) else 1))
        for side in sides:
            if key.endswith('Style'):
                _enum(side, _BORDER)
            elif key == 'BorderColor':
                _color(side)
            else:
                _check(finite_number(side) >= 0)
    elif key == 'ColumnCount':
        _positive(value)
    elif key in ('ColumnWidths', 'ColumnGap'):
        numbers = value if isinstance(value, list) else [value]
        _check(numbers and all(finite_number(n) >= 0 for n in numbers))
    else:
        raise ValueError('Unsupported layout attribute')


@dataclass(frozen=True)
class Attributes:
    revision: int | None
    direct: Any
    classes: Any


class AttributeReader:
    def __init__(self, objects: dict[Reference, Any], tree: dict[str, Any], maximum: int) -> None:
        self.objects = objects
        self.remaining = maximum
        self.headers: set[bytes] = set()
        self.header_links: set[tuple[int, bytes]] = set()
        self.has_properties = False
        self.has_fields = False
        self.bytes_left = 1024 * 1024
        self.classes: dict[str, Any] = {}
        if 'ClassMap' in tree:
            classes = self.resolve(tree['ClassMap'])
            _check(isinstance(classes, dict) and classes and len(classes) <= maximum)
            for key, raw in classes.items():
                _check(0 < len(key) <= 127 and chr(0) not in key)
                self.classes[key] = self.sequence(raw, None, False)

    def spend(self, count: int) -> None:
        checkpoint()
        self.remaining -= count
        _check(self.remaining >= 0)

    def resolve(self, value: Any) -> Any:
        return self.objects[value] if isinstance(value, Reference) else value

    def _text(self, value: Any) -> None:
        _check(isinstance(value, bytes))
        self.bytes_left -= len(value)
        _check(self.bytes_left >= 0)

    def _properties(self, raw: Any) -> list[dict[str, Any]]:
        values = self.resolve(raw)
        _check(isinstance(values, list) and values)
        self.spend(len(values))
        self.has_properties = True
        result = []
        for ref in values:
            entry = self.resolve(ref)
            _check(isinstance(entry, dict) and {'N', 'V'} <= entry.keys() <= {'N', 'V', 'F', 'H'})
            self.spend(len(entry))
            self._text(entry['N'])
            if 'F' in entry:
                self._text(entry['F'])
            if 'H' in entry:
                _check(type(entry['H']) is bool)
            value = entry['V']
            if isinstance(value, bytes):
                self._text(value)
            elif isinstance(value, Name):
                _check(0 < len(value.value) <= 127 and chr(0) not in value.value)
            elif type(value) is int:
                _check(-(2**31) <= value < 2**31)
            elif type(value) is float:
                finite_number(value)
            else:
                _check(type(value) is bool)
            result.append(dict(entry))
        return result

    def _field(self, value: dict[str, Any]) -> dict[str, Any]:
        _check(set(value) <= {'O', 'Role', 'checked', 'Desc'})
        _enum(value.get('Role'), 'rb cb pb tv')
        if 'checked' in value:
            _check(value['Role'].value in ('rb', 'cb'))
            _enum(value['checked'], 'on off neutral')
        if 'Desc' in value:
            self._text(value['Desc'])
        return dict(value)

    def dictionary(self, value: Any) -> dict[str, Any]:
        _check(isinstance(value, dict) and isinstance(value.get('O'), Name))
        self.spend(len(value))
        owner = value['O'].value
        if owner == 'UserProperties':
            _check(set(value) == {'O', 'P'})
            return {'O': value['O'], 'P': self._properties(value['P'])}
        if owner == 'PrintField':
            self.has_fields = True
            return self._field(value)
        _check(owner in ('Table', 'Layout', 'List'))
        result = {'O': value['O']}
        for key, raw in value.items():
            if key == 'O':
                continue
            item = self.resolve(raw)
            if isinstance(item, list):
                self.spend(len(item))
            if owner == 'Layout':
                _layout(key, item)
            elif owner == 'List' and key == 'ListNumbering':
                _enum(item, _LIST)
            elif owner == 'Table' and key in ('RowSpan', 'ColSpan'):
                _positive(item)
            elif owner == 'Table' and key == 'Scope':
                _enum(item, 'Row Column Both')
            elif owner == 'Table' and key == 'Headers':
                _check(isinstance(item, list) and item)
                for header in item:
                    _check(isinstance(header, bytes) and 0 < len(header) <= 1024)
                    self.bytes_left -= len(header)
                    _check(self.bytes_left >= 0)
                    self.headers.add(header)
            elif owner == 'Table' and key == 'Summary':
                _check(isinstance(item, bytes))
                self.bytes_left -= len(item)
                _check(self.bytes_left >= 0)
            else:
                raise ValueError('Unsupported structure attribute')
            result[key] = item
        return result

    def sequence(self, raw: Any, revision: int | None, classes: bool) -> Any:
        value = self.resolve(raw)
        array = isinstance(value, list)
        entries = value if array else [value]
        self.spend(len(entries))
        _check(entries)
        result: list[Any] = []
        can_number = False
        for item in entries:
            checkpoint()
            if type(item) is int:
                _check(can_number and revision is not None and 0 <= item <= revision)
                result.append(item)
                can_number = False
                continue
            entry = self.resolve(item)
            if classes:
                _check(isinstance(entry, Name) and entry.value in self.classes)
                result.append(entry)
            else:
                result.append(self.dictionary(entry))
            can_number = True
        return result if array else result[0]

    def check_context(self, attrs: Attributes | None, table: int | None, role: str) -> None:
        if attrs is None or not (self.headers or self.has_fields):
            return

        def items(value: Any) -> list[Any]:
            return value if isinstance(value, list) else [value]

        groups = [attrs.direct]
        for alias in items(attrs.classes):
            if isinstance(alias, Name):
                groups.append(self.classes[alias.value])
        for group in groups:
            entries = items(group)
            self.spend(len(entries))
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                if entry['O'] == Name('PrintField'):
                    _check(role == 'Form')
                if 'Headers' in entry:
                    if table is None or role not in ('TH', 'TD'):
                        raise ValueError('Table header outside cell')
                    self.spend(len(entry['Headers']))
                    for header in entry['Headers']:
                        self.header_links.add((table, header))

    def read(self, entry: dict[str, Any]) -> Attributes | None:
        if not any(k in entry for k in ('A', 'C', 'R')):
            return None
        revision = entry.get('R', 0)
        _check(type(revision) is int and 0 <= revision < 2**31)
        direct = self.sequence(entry['A'], revision, False) if 'A' in entry else None
        classes = self.sequence(entry['C'], revision, True) if 'C' in entry else None
        return Attributes(entry.get('R'), direct, classes)
