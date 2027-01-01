"""Verify physical ownership before projecting a fixed PDF revision chain."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

from opendoc_formats.anatomy import AnatomyLimits
from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_flate import inflate
from opendoc_formats.native.pdf_object_streams import member_ranges
from opendoc_formats.native.pdf_revision_inventory import linear_pair
from opendoc_formats.native.pdf_revisions import inspect_pdf_source
from opendoc_formats.native.pdf_syntax import SPACE, Name, Parser, Reference, SyntaxBudget, finish_stream
from opendoc_formats.support.cancellation import checkpoint

_END = re.compile(rb'[\x00\t\n\f\r ]*startxref[\x00\t\n\f\r ]+(\d+)[\x00\t\n\f\r ]+%%EOF(?=[\x00\t\n\f\r ]|$)')


class RevisionError(ValueError):
    """Fixed-layout ownership could not be established."""


def _check(ok: object, reason: str) -> None:
    if not ok:
        raise RevisionError('PDF xref: '+reason)


_STREAM = {'Type', 'Index', 'W', 'Length', 'Filter', 'DecodeParms'}


@dataclass
class Container:
    fields: dict[str, Any]
    stream: int
    boundary: int
    parameters: tuple[int, int, int] | None = None


@dataclass
class Sources:
    """Share the remaining quotas across xref, all ObjStm versions and page streams."""

    remaining: int
    members: int
    embedded_limit: int
    containers: dict[int, list[tuple[int, Any]]] = field(default_factory=dict)
    streams: dict[int, Container] = field(default_factory=dict)
    integers: dict[int, int] = field(default_factory=dict)
    boundary: int = 0

    def discard(self, number: int) -> None:
        self.containers.pop(number, None)
        self.streams.pop(number, None)
        self.integers.pop(number, None)

    def defer(self, cursor: Parser, key: Reference, fields: dict[str, Any]) -> None:
        _check(key.generation == 0 and set(fields)-{'Filter'} == {'Type', 'Length', 'N', 'First'}
               and fields.get('Filter') in (None, Name('FlateDecode')), 'unsupported ObjStm dictionary')
        _check(cursor.pos < self.boundary, 'ObjStm crosses a physical object boundary')
        self.streams[key.object] = Container(fields, cursor.pos, self.boundary)
        # The next xref address is provisional until finish_stream verifies
        # the declared length and both closing tokens in this revision.
        cursor.pos = self.boundary

    def resolve(self, data: bytes, known: dict[int, tuple[int, int]], slots: dict[int, tuple[int, int]],
                budget: SyntaxBudget) -> None:
        visiting: set[int] = set()
        verified: set[int] = set()

        def integer(value: Any, name: str) -> int:
            if isinstance(value, Reference):
                number = value.object
                if number in slots:
                    owner, index = slots[number]
                    _check(value.generation == 0, f'wrong compressed ObjStm /{name} generation')
                    verify(owner)
                    members = self.containers[owner]
                    _check(index < len(members) and members[index][0] == number, f'wrong ObjStm /{name} provider slot')
                    value = members[index][1]
                else:
                    current = known.get(number)
                    _check(current is not None and current[1] == value.generation, f'unresolved ObjStm /{name} reference')
                    value = self.integers.get(number)
            _check(type(value) is int and value >= 0, f'expected nonnegative ObjStm /{name} integer')
            return int(value)

        def verify(owner: int) -> None:
            checkpoint()
            if owner in verified:
                return
            _check(owner in self.streams, f'object does not match ObjStm {owner}')
            _check(owner not in visiting, 'cyclic ObjStm parameter dependency')
            _check(len(visiting) < budget.depth, 'ObjStm parameter depth exceeded')
            visiting.add(owner)
            stream = self.streams[owner]
            count, first, length = (integer(stream.fields[k], k) for k in ('N', 'First', 'Length'))
            if stream.parameters != (count, first, length):
                _check(0 < count <= self.members, 'ObjStm member limit exceeded')
                self.members -= count
                parser = Parser(data, stream.stream, len(data), budget, stop=stream.boundary)
                try:
                    extent = finish_stream(parser, length)
                    separator = Parser(data, parser.pos, len(data), budget)
                    separator.skip()
                    _check(separator.pos == stream.boundary and data[parser.pos] in SPACE, 'unclaimed bytes after ObjStm')
                    raw = memoryview(data)[extent['encoded_start']:extent['encoded_end']]
                    maximum = min(self.remaining, self.embedded_limit)
                    if stream.fields.get('Filter'):
                        decoded = bytes(inflate(raw, maximum, 'PDF ObjStm: '))
                    else:
                        _check(len(raw) <= maximum, 'ObjStm decoded byte limit exceeded')
                        decoded = bytes(raw)
                except (InvalidDocumentError, ResourceLimitError) as error:
                    raise RevisionError(f'PDF xref: ObjStm {owner} /Length or payload: {error}') from error
                self.remaining -= len(decoded)
                self.containers[owner] = unpack(decoded, owner, count, first, budget)
                stream.parameters = count, first, length
            visiting.remove(owner)
            verified.add(owner)

        for owner in self.streams:
            verify(owner)


def unpack(decoded: bytes, owner: int, count: int, first: int, budget: SyntaxBudget) -> list[tuple[int, Any]]:
    """Keep the original slot order and reject unaccounted syntax between members."""
    members = []
    _check(0 < first < len(decoded) and decoded[first-1] in SPACE and b'%' not in decoded[:first],
           'invalid ObjStm header boundary')
    try:
        for _, number, begin, end in member_ranges(decoded, count, first, len(decoded), budget):
            _check(owner != number, 'ObjStm contains itself')
            parser = Parser(decoded, begin, len(decoded), budget, stop=end, content_strings=True)
            token = parser.peek()
            value = parser.value()
            # Integer lookahead may already have skipped a trailing comment.
            last = token.end if type(value) is int else parser.pos
            _check((isinstance(value, (dict, list)) or type(value) is int)
                   and not decoded[last:end].strip(SPACE)
                   and (type(value) is not int or last < end or end == len(decoded) or decoded[end] in SPACE+b'<['),
                   'unsupported ObjStm member or trailing syntax')
            members.append((number, value))
    except InvalidDocumentError as error:
        raise RevisionError(f'PDF xref: ObjStm {owner}: {error}') from error
    return members


def _hint(cursor: Parser, number: int, length: int, boundary: int) -> None:
    """Consume only the declared physical hint object. Never use hints to select page data."""
    end = cursor.pos+length
    _check(end <= boundary and cursor.take('integer').value == number
           and cursor.take('integer').value == 0 and cursor.take().value == b'obj', 'invalid hint owner')
    fields = cursor.value()
    _check(isinstance(fields, dict) and set(fields) <= {'Length', 'Filter', 'S', 'T', 'O', 'C', 'V', 'I', 'L'}
           and fields.get('Filter') in (None, Name('FlateDecode'), Name('ASCIIHexDecode'))
           and type(fields.get('Length')) is int and fields['Length'] >= 0
           and all(type(v) is int and v >= 0 for k, v in fields.items() if k != 'Filter')
           and cursor.take().value == b'stream', 'unsupported linearization hint dictionary')
    finish_stream(cursor, fields['Length'])
    _check(cursor.pos <= end and not cursor.data[cursor.pos:end].strip(SPACE), 'incorrect hint length')


def projection(data: bytes, limits: AnatomyLimits, budget: SyntaxBudget, trailer: dict[str, Any],
               sources: Sources, objects: dict[Reference, Any]) -> Iterator[tuple[Parser, int, Reference, bool]]:
    """Yield every physical body once. The caller must consume through endobj."""
    try:
        items, meta = inspect_pdf_source(data, limits, False, budget=budget, decode_streams=True, resolve_records=True)
    except (InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError) as error:
        raise RevisionError(f'PDF xref: {error}') from error
    sections = {s['offset']: s for s in (dict(item.details) for item in items)}
    containers = sources.containers
    sources.remaining -= meta['xref_decode_work_bytes']
    sources.members -= len(meta['effective_xref_entries'])+sum(1+len(s['entries']) for s in sections.values())
    active = {}
    compressed = {}
    for entry in meta['effective_xref_entries']:
        _check(entry['entry_type'] in (0, 1, 2), 'unknown active record')
        if entry['entry_type'] == 1:
            active[entry['object']] = entry['offset'], entry['generation']
        elif entry['entry_type'] == 2:
            compressed[entry['object']] = (entry['object_stream'], entry['index'])
    tables = [s for s in sections.values() if not s['hybrid_supplement']]
    _check(tables and tables[0]['offset'] == meta['startxref'], 'missing primary section')
    pair = linear_pair(data, list(sections.values()), budget, limits.max_part_bytes)
    if pair:
        _check([t['offset'] for t in tables[-2:]] == [pair['first'], pair['main']], 'ambiguous linearized pair')
        main = tables.pop()
    else:
        _check(all(t['prev'] is None or t['prev'] < t['offset'] for t in tables),
               'unverified linearized pair or nonchronological Prev chain')
    previous = None
    start = 0
    known: dict[int, tuple[int, int]] = {}
    free: dict[int, int] = {}
    slots: dict[int, tuple[int, int]] = {}
    specials: set[int] = set()
    inherited_stream: dict[str, Any] = {}
    for table in reversed(tables):
        checkpoint()
        base = pair if pair and table['offset'] == pair['first'] else None
        stop = base['main'] if base else table['offset']
        _check((base or table['prev'] == previous) and start < stop, 'nonchronological Prev chain')
        group = [table]
        reserved: dict[int, int] = {}
        hints: dict[int, int] = {}
        if base:
            group.append(main)
            start = base['resume']
            reserved[base['header_number']] = base['header']
            hints = dict(zip(base['hints'][::2], base['hints'][1::2], strict=True))
            tail = Parser(data, main['dictionary_start'], len(data), budget).value()
            _check(set(tail) <= {'Size', 'ID', 'Root', 'Info'} | (_STREAM if main['kind'] == 'stream' else set())
                   and tail['Size'] <= table['size'], 'unsupported linearized main trailer')
            for section in group:
                if section['kind'] == 'stream':
                    _check(section['stream_generation'] == 0 and section['stream_object'] not in reserved,
                           'invalid linearized stream owner')
                    reserved[section['stream_object']] = section['offset']
            if main['kind'] == 'stream':
                _check(type(tail.get('Length')) is int, 'indirect linearized main stream length')
        fields = Parser(data, table['dictionary_start'], len(data), budget).value()
        if base:
            for name in ('Root', 'Info'):
                if name in tail:
                    _check(isinstance(tail[name], Reference) and tail[name] == fields.get(name),
                           f'conflicting linearized /{name} reference')
        primary_stream = table['kind'] == 'stream'
        allowed = _STREAM if primary_stream else {'XRefStm'}
        # A classic incremental save can copy the first-page stream keys
        # verbatim into its trailer. Never interpret these as a second index.
        copied = {k: v for k, v in fields.items() if k in _STREAM}
        if not primary_stream and copied:
            _check(pair and pair['first_kind'] == 'stream' and pair['main_kind'] == 'table'
                   and copied.keys() == {'Type', 'W', 'Index', 'Length'}
                   and type(copied['Length']) is int
                   and all(isinstance(copied[k], list) and all(type(v) is int for v in copied[k])
                           for k in ('Index', 'W'))
                   and copied == inherited_stream and 'XRefStm' not in fields,
                   'unverified xref stream keys in classic trailer')
            allowed = _STREAM
        inherited_stream = copied
        _check(set(fields) <= {'Size', 'Root', 'Info', 'ID', 'Prev'} | allowed, 'unsupported trailer key')
        if primary_stream:
            _check(table['stream_generation'] == 0 and type(fields.get('Length')) is int,
                   'unverified primary xref stream')
        _check(fields['Size'] >= trailer.get('Size', 0), 'decreasing Size')
        trailer.update({k: v for k, v in fields.items() if k not in allowed})
        _check(isinstance(trailer.get('Root'), Reference), 'missing catalog reference')
        supplement = sections.get(table['xref_stream'])
        records: dict[int, tuple[int, int, int]] = {}
        if supplement:
            at = supplement['offset']
            _check(start <= at < supplement['end'] <= stop and supplement['kind'] == 'stream',
                   'XRefStm outside its owning revision')
            extra = Parser(data, supplement['dictionary_start'], len(data), budget).value()
            _check(set(extra) <= _STREAM | {'Size', 'Prev'}
                   and type(extra['Length']) is int and extra['Type'] == Name('XRef')
                   and extra.get('Prev', previous) == previous
                   and extra['Size'] == (main['size'] if base else fields['Size'])
                   and supplement['stream_generation'] == 0, 'unverified hybrid dictionary')
        if supplement:
            # linear_pair proves each supplemental slot has exactly one free
            # placeholder in the main section. Its type-2 entry has precedence.
            group.insert(1, supplement)
        for section in group:
            for record in section['entries']:
                checkpoint()
                number = record['object']
                kind = record.get('entry_type', int(bool(record['in_use'])))
                _check(kind in (0, 1, 2), 'unsupported hybrid object type')
                if base and section is main and kind == 0 and number in records and records[number][0] == 2:
                    continue
                identity = ((kind, record['object_stream'], record['object_stream_index']) if kind == 2
                            else (kind, record['offset_or_next_free'], record['generation']))
                _check(records.setdefault(number, identity) == identity, 'conflicting hybrid records')
        bodies = []
        for number, address in reserved.items():
            _check(records.get(number) == (1, address, 0), 'missing linearization object record')
        for number, (kind, offset, generation) in records.items():
            if number in reserved:
                specials.add(number)
                known[number] = offset, generation
                continue
            if not kind:
                _check(number not in specials, 'freed xref stream')
                if number in known or number in slots:
                    prior = known.get(number, (0, 0))[1]
                    _check(generation == prior+1, 'free record must increment generation')
                elif number in free:
                    _check(generation == free[number], 'changed free generation')
                free[number] = generation
                known.pop(number, None)
                slots.pop(number, None)
                sources.discard(number)
                continue
            expected = free.pop(number, known.get(number, (0, 0))[1])
            _check(expected < 65535, 'reuse of permanently free object')
            if kind == 2:
                # The last two fields of a type-2 entry are a container and a slot.
                _check(number > 0 and number not in specials and expected == 0, 'invalid compressed object generation')
                known.pop(number, None)
                sources.discard(number)
                slots[number] = offset, generation
                continue
            if primary_stream and number == table['stream_object']:
                _check(offset == stop and generation == expected == 0 and number not in known and number not in slots,
                       'invalid primary xref stream owner')
                specials.add(number)
                known[number] = stop, generation
                continue
            _check(number > 0 and generation == expected and offset < stop, 'invalid object generation or offset')
            if offset < start:
                _check(known.get(number) == (offset, generation), 'unverified inherited offset')
                continue
            _check(number not in specials, 'reuse of xref stream object')
            if supplement and offset == supplement['offset']:
                _check(number not in known and number not in slots, 'xref stream replaces a document object')
            slots.pop(number, None)
            sources.discard(number)
            known[number] = offset, generation
            bodies.append((offset, number, generation))
        cursor = Parser(data, start, len(data), budget, stop=stop, content_strings=True)
        bodies.sort()
        if base:
            _check(base['page_end'] in {at for at, _, _ in bodies} | {stop}, 'invalid first-page boundary')
        for position, (offset, number, generation) in enumerate(bodies):
            checkpoint()
            cursor.skip()
            _check(cursor.pos == offset, 'gap or overlap before object')
            if supplement and offset == supplement['offset']:
                _check(number == supplement['stream_object'], 'wrong XRefStm owner')
                specials.add(number)
                cursor.pos = supplement['end']
                continue
            sources.boundary = bodies[position+1][0] if position+1 < len(bodies) else stop
            if offset in hints:
                _check(generation == 0, 'invalid hint generation')
                _hint(cursor, number, hints.pop(offset), sources.boundary)
                specials.add(number)
                continue
            yield cursor, offset, Reference(number, generation), active.get(number) == (offset, generation)
        _check(not hints, 'missing linearization hint object')
        if supplement:
            _check(known.get(supplement['stream_object']) == (supplement['offset'], 0), 'missing XRefStm record')
        if primary_stream and not base:
            _check(known.get(table['stream_object']) == (stop, 0), 'missing primary xref stream record')
        budget.tokens += len(slots)+len(sources.streams)
        if budget.tokens > budget.maximum:
            raise ResourceLimitError('PDF xref: compressed ownership budget exceeded')
        sources.resolve(data, known, slots, budget)
        for member, (owner, index) in slots.items():
            checkpoint()
            values = containers.get(owner, [])
            _check(index < len(values) and values[index][0] == member,
                   f'object {member} does not match ObjStm {owner} slot {index}')
        # Inspect the separator without clipping comments at the xref offset.
        boundary = Parser(data, cursor.pos, len(data), budget)
        boundary.skip()
        _check(boundary.pos == stop and data[stop-1] in SPACE, 'unclaimed bytes before xref')
        end = _END.match(data, main['end'] if base else table['end'])
        if end is None or int(end[1]) != table['offset']:
            raise RevisionError('PDF xref: missing or mismatched revision startxref')
        start = end.end()
        while start < len(data) and data[start] in b' \t\x00\f':
            start += 1
        _check(start == len(data) or data[start] in b'\r\n', 'invalid EOF line')
        previous = table['offset']
    _check(known == active and slots == compressed, 'active projection disagrees with physical records')
    for member, (owner, index) in slots.items():
        objects[Reference(member, 0)] = containers[owner][index][1]

    def validate(value: Any) -> None:
        checkpoint()
        if isinstance(value, Reference):
            current = known.get(value.object)
            valid = (value.generation == 0 if value.object in slots else
                     current is not None and current[1] == value.generation
                     and value.object not in specials and value.object not in containers)
            _check(valid, f'unresolved active reference {value.object} {value.generation} R')
        elif isinstance(value, (dict, list)):
            for child in value.values() if isinstance(value, dict) else value:
                validate(child)

    validate(trailer)
    validate(objects)
