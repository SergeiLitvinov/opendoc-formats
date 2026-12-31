"""Physical top-level object boundaries for a strict, append-only PDF revision chain."""

from __future__ import annotations

import hashlib
import re
import struct
from collections.abc import Callable
from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_hint_records import decode_records, verify_records
from opendoc_formats.native.pdf_hint_resources import compare_resources
from opendoc_formats.native.pdf_stream_decode import decode
from opendoc_formats.native.pdf_syntax import SPACE, Name, Parser, Reference, SyntaxBudget, finish_stream
from opendoc_formats.native.pdf_xref_state import resolve_xrefs
from opendoc_formats.support.cancellation import checkpoint

_NONSPACE = re.compile(rb'[^\x00\t\n\x0c\r ]')
Witness = tuple[int, int, int, int, int, int | None]
_FOOTER = re.compile(rb'[\x00\t\n\x0c\r ]+(?:%(?!%EOF)[^\r\n]*[\r\n][\x00\t\n\x0c\r ]*)*startxref[\x00\t\n\x0c\r ]+([0-9]{1,128})'
                     rb'[\x00\t\n\x0c\r ]+%%EOF(?:[ \t]*(?:\r\n?|\n)|\Z)')


def footer_matches(data: bytes, section: dict[str, Any], part_limit: int) -> bool:
    """Only a provisional context for decoding. Physical ownership still requires the scan."""
    end = section['end']
    footer = _FOOTER.match(data, end, min(len(data), end+part_limit))
    return bool(footer and int(footer[1]) == section['offset'])


def linearized_length(data: bytes, budget: SyntaxBudget, part_limit: int) -> int:
    """Read only the declared length. The inventory must still prove the revision."""
    parser = Parser(data, 0, part_limit, budget, stop=min(1024, len(data)))
    if (not data.startswith(b'%PDF-') or parser.take('integer').value <= 0
            or parser.take('integer').value != 0 or parser.take('keyword').value != b'obj'):
        raise InvalidDocumentError('missing linearization object')
    header = parser.value()
    if (not isinstance(header, dict) or type(header.get('Linearized')) not in (int, float)
            or header['Linearized'] != 1 or parser.take('keyword').value != b'endobj'
            or type(header.get('L')) is not int or not parser.pos < header['L'] <= len(data)):
        raise InvalidDocumentError('invalid linearization header or base length')
    return int(header['L'])


def linear_pair(data: bytes, sections: list[dict[str, Any]], budget: SyntaxBudget,
                part_limit: int) -> dict[str, Any] | None:
    """Identify a first-page/main pair before selecting historical member references."""
    if len(sections) < 2:
        return None
    # Inspection order can change when a later table points at an old xref
    # stream. Only the primary Prev chain determines the base pair.
    by_offset = {s['offset']: s for s in sections}
    chain = []
    seen_offsets: set[int] = set()
    current = sections[0]
    while True:
        checkpoint()
        if current['offset'] in seen_offsets:
            return None
        seen_offsets.add(current['offset'])
        chain.append(current)
        if current['prev'] is None:
            break
        if current['prev'] not in by_offset:
            return None
        current = by_offset[current['prev']]
    if len(chain) < 2:
        return None
    front, main = chain[-2:]
    extra = by_offset.get(front['xref_stream'])
    if extra is not None:
        if (front['kind'] != 'table' or main['kind'] != 'table' or extra['kind'] != 'stream'
                or extra['prev'] is not None or extra['xref_stream'] is not None
                or front['xref_stream'] != extra['offset'] or not extra['entries']
                or extra['encrypted_declared'] or extra['size'] != main['size']):
            return None
        if extra['offset'] in seen_offsets:
            return None
    first, last = front['offset'], main['offset']
    if (first >= last or front['prev'] != last or main['prev'] is not None
            or main['xref_stream'] is not None
            or (extra is None and front['xref_stream'] is not None)
            or not data.startswith(b'%PDF-')):
        return None
    parser = Parser(data, 0, part_limit, budget, stop=first)
    try:
        number = parser.take('integer')
        if (number.start >= 1024 or number.value <= 0 or parser.take('integer').value != 0
                or parser.take('keyword').value != b'obj'):
            return None
        values = parser.value()
        if (not isinstance(values, dict) or type(values.get('Linearized')) not in (int, float)
                or values['Linearized'] != 1 or parser.take('keyword').value != b'endobj'):
            return None
        end = parser.pos
        if end > 1024 or first > part_limit or data[end:first].strip(SPACE):
            return None
    except InvalidDocumentError:
        return None
    if any(type(values.get(k)) is not int or values[k] <= 0 for k in ('L', 'E', 'T', 'O', 'N')):
        return None
    footer = _FOOTER.match(data, main['end'], min(len(data), main['end']+part_limit))
    if not footer or int(footer[1]) != first or values['L'] != footer.end():
        return None
    resume = front['end']
    marker = _FOOTER.match(data, resume, min(last, resume+part_limit))
    if front['kind'] == 'table' or marker:
        if not marker or int(marker[1]) != 0:
            return None
        resume = marker.end()
    if main['kind'] == 'table':
        if not main['entries'] or main['entries'][0]['object'] != 0:
            return None
        target = main['entries'][0]['entry_start']
    else:
        target = last
    t = values['T']
    if (not resume < values['E'] <= last or not resume <= t <= target or target-t > 2
            or data[t:target].strip(SPACE)):
        return None
    hints = values.get('H')
    if (not isinstance(hints, list) or len(hints) not in (2, 4) or any(type(v) is not int or v <= 0 for v in hints)
            or hints[1] > part_limit or not resume <= hints[0] < hints[0]+hints[1] <= last):
        return None
    if hints[0]+hints[1] > values['E'] and (hints[0] < values['E'] or
                                           _NONSPACE.search(data, values['E'], hints[0])):
        return None
    lower = max(values['E'], hints[0]+hints[1])
    if len(hints) == 4 and (hints[3] > part_limit or not lower <= hints[2] < hints[2]+hints[3] <= last):
        return None
    # The first-page index must actually address the header, hint stream and page.
    selected: dict[int, int] = {}
    seen: set[int] = set()
    extra_indexed = False
    for entry in front['entries']:
        checkpoint()
        obj = entry['object']
        if obj in seen:
            return None
        seen.add(obj)
        if entry['in_use'] and entry.get('generation') == 0 and 'offset_or_next_free' in entry:
            selected[obj] = entry['offset_or_next_free']
            if extra and selected[obj] == extra['offset']:
                if extra_indexed or not entry['object_header_matches']:
                    return None
                extra_indexed = True
    page = selected.get(values['O'])
    if (selected.get(number.value) != number.start or hints[0] not in selected.values()
            or page is None or not resume <= page < values['E']):
        return None
    compressed: set[int] = set()
    if extra:
        if not extra_indexed or extra['offset'] != hints[0]+hints[1] or extra['end'] > page:
            return None
        for entry in extra['entries']:
            checkpoint()
            if (entry.get('entry_type') != 2 or not entry['object'] or entry['object'] in seen
                    or entry['object'] in compressed):
                return None
            compressed.add(entry['object'])
    for entry in main['entries']:
        checkpoint()
        obj = entry['object']
        if obj in seen:
            return None
        seen.add(obj)
        if obj in compressed:
            if entry['in_use']:
                return None
            compressed.remove(obj)
        if entry['in_use'] and entry.get('generation') == 0 and 'offset_or_next_free' in entry:
            selected[obj] = entry['offset_or_next_free']
    if compressed:
        return None
    return {'first': first, 'main': last, 'page_offset': page, 'resume': resume, 'header': number.start, 'header_end': end,
            'front_end': front['end'], 'supplement': extra['offset'] if extra else None,
            'pages': values['N'], 'page_index': values.get('P', 0), 'selected': selected,
            'first_kind': front['kind'], 'main_kind': main['kind'],
            'header_number': number.value, 'page': values['O'], 'page_end': values['E'], 'hints': hints}


class RevisionInventory:
    """Scan from trusted boundaries. Never resume by searching for an object header."""

    def __init__(self, data: bytes, sections: list[dict[str, Any]], budget: SyntaxBudget,
                 part_limit: int, item_limit: int, byte_limit: int,
                 indexes: dict[int, dict[int, dict[str, Any]]],
                 scalars: dict[tuple[int, int, int], dict[str, Any]],
                 linear: dict[str, Any] | None,
                 compressed: dict[int, list[tuple[dict[str, Any], Any]]], *,
                 declared_links: list[dict[str, Any]],
                 compressed_length: Callable[[Reference, int, set[Witness]], int | None]) -> None:
        self.compressed_length = compressed_length
        self.sections = sections
        self.stream_ends: dict[int, int] = {}
        self.xref_roles: dict[int, str] = {}
        self.values: dict[int, Any] = {}
        self.programs: dict[int, tuple[int, int]] = {}
        self.containers: dict[int, dict[str, Any]] = {}
        self.objects: dict[int, tuple[int, int, int, int]] = {}
        self.revisions: dict[int, dict[str, Any]] = {}
        self.items = self.bytes = 0
        self.stop_reason = ''
        self.hint_report: dict[str, Any] | None = None
        self.hint_parts: dict[int, tuple[dict[str, Any], dict[str, int], int]] = {}
        self.indexes, self.scalars = indexes, scalars
        self.data, self.budget = data, budget
        self.part_limit, self.item_limit, self.byte_limit = part_limit, item_limit, byte_limit
        self.aliases: dict[int, int] = {}
        self.length_sources = {s['offset']: s['length_source'] for s in sections if 'length_source' in s}
        self.by_offset = {s['offset']: s for s in sections}
        if not data.startswith(b'%PDF-'):
            self.stop_reason = 'nonstandard-header'
            return
        self.linear = linear
        self.linear_front_end = linear['front_end'] if linear else 0
        self.streams: set[int] = set()
        self.page_found = False
        self.page_boundary = False
        by_offset = self.by_offset
        chain = []
        primaries: set[int] = set()
        section = sections[0] if sections else None
        while section is not None:
            checkpoint()
            if section['offset'] in primaries:
                self.stop_reason = 'cyclic-primary-chain'
                return
            primaries.add(section['offset'])
            chain.append(section)
            section = by_offset.get(section['prev'])
        if linear:
            chain.pop()
            self.aliases[linear['main']] = linear['first']
        cursor = 0
        previous = None
        while chain:
            checkpoint()
            section = chain.pop()
            inner = None
            if (chain and section['kind'] == 'table' and section['entries']
                    and section['xref_stream'] is None and chain[-1]['kind'] == 'table'
                    and not chain[-1]['entries'] and chain[-1]['xref_stream'] is not None
                    and chain[-1]['size'] == section['size'] and chain[-1]['prev'] == section['offset']):
                outer = chain[-1]
                stream = by_offset[outer['xref_stream']]
                # The supplemental stream precedes both tables or sits between them.
                left = section['end']
                right = outer['offset']
                placement = cursor <= stream['offset'] and stream['end'] <= section['offset']
                if left < stream['offset'] < right:
                    placement = (stream['end'] < right <= stream['end']+part_limit
                                 and not _NONSPACE.search(data, stream['end'], right))
                    right = stream['offset']
                if (placement and left < right <= left+part_limit and not _NONSPACE.search(data, left, right)
                        and section['offset'] >= cursor and section['prev'] == previous
                        and stream['prev'] in (None, section['offset'])
                        and (len(stream['entries']) <= 1 if previous is not None else
                             stream['prev'] is None and stream['offset'] < section['offset']
                             and stream['size'] == section['size'] and not linear)
                        and stream['xref_stream'] is None and not section['hybrid_supplement']
                        and not outer['hybrid_supplement'] and stream['hybrid_supplement']):
                    inner = section
                    section = chain.pop()
                    self.aliases[inner['offset']] = section['offset']
            primary = section['offset']
            pair = linear if linear and linear['first'] == primary else None
            tail = by_offset[pair['main']] if pair else section
            supplement = section['xref_stream']
            delayed = False
            if supplement is not None:
                # A classic table may index the stream as an ordinary object.
                # Only the empty follow-up table activates its xref entries.
                if (previous is not None and supplement < cursor and primary == cursor
                        and not inner and not pair and not section['entries']
                        and section['prev'] == previous and by_offset[previous]['kind'] == 'table'
                        and by_offset[previous]['xref_stream'] is None
                        and by_offset[supplement]['prev'] is None
                        and supplement in self.streams and supplement in self.objects):
                    number, generation, end, owner = self.objects[supplement]
                    if generation == 0 and owner == previous and end == by_offset[supplement]['end']:
                        matches = 0
                        for entry in by_offset[previous]['entries']:
                            checkpoint()
                            budget.tokens += 1
                            if budget.tokens > budget.maximum:
                                raise ResourceLimitError('pdf:revision inventory: max_pdf_tokens exceeded')
                            if entry['object'] == number:
                                if (not entry['in_use'] or entry['generation'] != generation
                                        or entry['offset_or_next_free'] != supplement):
                                    matches = 0
                                    break
                                matches += 1
                        delayed = matches == 1
                if (supplement in primaries or supplement in self.aliases
                        or (pair and pair['supplement'] != supplement)
                        or (not pair and not delayed and
                            (not cursor <= supplement < primary or by_offset[supplement]['end'] > primary))):
                    self.stop_reason = 'ambiguous-hybrid-supplement'
                    return
                self.aliases[supplement] = primary
            if (not pair and not inner and section['prev'] != previous) or primary < cursor:
                self.stop_reason = 'non-append-chain'
                return
            footer = _FOOTER.match(data, tail['end'], min(len(data), tail['end']+part_limit))
            if not footer or int(footer[1]) != primary:
                self.stop_reason = 'unconfirmed-footer'
                return
            self._charge(footer.end()-tail['end'])
            if section is sections[0] and data[footer.end():].strip(SPACE):
                self.stop_reason = 'unexpected-terminal-data'
                return
            if section['kind'] == 'stream' and not data[primary:primary+1].isdigit():
                self.stop_reason = 'nonstandard-xref-header'
                return
            try:
                self._scan(cursor, primary, inner)
            except InvalidDocumentError:
                self.stop_reason = 'unconfirmed-object-boundary'
                return
            if self.stop_reason:
                return
            revision = {'primary_xref': primary, 'start': cursor, 'end': footer.end()}
            if supplement is not None:
                record = self.objects.get(supplement)
                if (not record or record[2:] != (by_offset[supplement]['end'], previous if delayed else primary)
                        or supplement not in self.streams):
                    self.stop_reason = 'unconfirmed-hybrid-supplement'
                    return
                revision.update(layout='hybrid', supplement_xref=supplement)
                if delayed:
                    revision['supplement_storage_xref'] = previous
            if inner:
                stream = by_offset[supplement]
                rows = stream['entries']
                if (self.objects[supplement][1] != 0
                        or ('excluded_record' in stream and stream['end'] >= primary)):
                    self.stop_reason = 'unconfirmed-supplement-record'
                    return
                if previous is None:
                    if not self._base_records(inner, stream, primary, declared_links):
                        self.stop_reason = 'unconfirmed-base-supplement'
                        return
                elif rows and (rows[0].get('entry_type') != 1 or rows[0]['offset_or_next_free'] != supplement
                             or rows[0]['generation'] != 0 or rows[0]['object'] != self.objects[supplement][0]):
                    self.stop_reason = 'conflicting-supplement-record'
                    return
                verified = 0
                for entry in inner['entries']:
                    checkpoint()
                    if not entry['in_use']:
                        continue
                    at = entry['offset_or_next_free']
                    record = self.objects.get(at)
                    if (not record or record[:2] != (entry['object'], entry['generation'])
                            or record[3] != primary or at == supplement):
                        self.stop_reason = 'unconfirmed-update-entry'
                        return
                    verified += 1
                revision.update(inner_xref=inner['offset'], verified_entries=verified+len(rows),
                                free_entries=len(inner['entries'])-verified,
                                excluded_entries=int('excluded_record' in stream))
            if pair:
                if not self.page_found or not self.page_boundary:
                    self.stop_reason = 'unconfirmed-linearized-boundaries'
                    return
                try:
                    trailer = Parser(data, section['dictionary_start'], part_limit, budget,
                                     stop=section['dictionary_end']).value()
                    self._charge(section['dictionary_end']-section['dictionary_start'])
                    self._members(pair, compressed)
                    self.hint_report = self._hints({**pair, 'root': trailer.get('Root'), 'info': trailer.get('Info'),
                                                    'encrypted': section['encrypted_declared'] or tail['encrypted_declared']})
                except (InvalidDocumentError, UnsupportedDocumentError) as error:
                    self.stop_reason = 'unconfirmed-hint-stream'
                    self.hint_report = {'status': 'unconfirmed', 'error': str(error)}
                    return
                revision.update(layout='linearized', main_xref=pair['main'], first_page_end=pair['page_end'])
            # Primary streams delimit the scan instead of appearing inside it.
            # Admit their exact decoded section only after the footer and layout checks.
            for part in ([section, tail] if pair else [section]):
                if part['kind'] == 'stream':
                    at = part['offset']
                    self.objects[at] = part['stream_object'], part['stream_generation'], part['end'], primary
                    self.stream_ends[at] = part['encoded_end']
                    self.xref_roles[at] = ('primary' if not pair else
                                           'linearized-first' if at == primary else 'linearized-main')
            if supplement is not None:
                self.xref_roles[supplement] = 'hybrid-supplement'
            self.revisions[primary] = revision
            cursor = footer.end()
            previous = primary

    def _members(self, pair: dict[str, Any], compressed: dict[int, list[tuple[dict[str, Any], Any]]]) -> None:
        """Bind base xref slots to their scanned ObjStm, preserving failed declarations."""
        for offset, info in self.containers.items():
            checkpoint()
            container = self.objects[offset][0]
            rows = []
            indexes: set[int] = set()
            mismatch = False
            for link, value in compressed.get(container, []):
                checkpoint()
                index, number = link['index'], link['object']
                matched = (link['status'] == 'matched-declared-member'
                           and link['container_offset'] == offset and link['container_end'] == info['end']
                           and index not in indexes and info['count'] in (None, link['container_count'])
                           and pair['selected'].get(container) == offset)
                row = {'object': number, 'index': index, 'status': link['status']}
                if matched:
                    info['count'] = link['container_count']
                    indexes.add(index)
                    row['decoded_range'] = link['decoded_range']
                    if value is not None:
                        self.values[number] = value
                else:
                    if row['status'] == 'matched-declared-member':
                        row['status'] = 'container-or-slot-mismatch'
                    mismatch = True
                rows.append(row)
            count = info['count']
            status = 'mismatch' if mismatch else 'matched' if len(indexes) == count else 'unconfirmed'
            info.update(members=rows, status=status)

    def _program(self, number: int) -> bytearray:
        if number not in self.programs:
            raise InvalidDocumentError('missing physical content stream')
        begin, end = self.programs[number]
        attrs = self.values[number]
        raw, _ = decode(memoryview(self.data)[begin:end], attrs.get('Filter'), attrs.get('DecodeParms'),
                        source_start=begin, part_limit=self.part_limit, byte_limit=self.byte_limit-self.bytes,
                        location=f'pdf:hint content={number}: ', budget=self.budget, charge_output=self._charge)
        return raw

    def _hints(self, pair: dict[str, Any]) -> dict[str, Any]:
        """Decode each part independently; table offsets address the combined decoded bytes."""
        hints = pair['hints']
        table_keys = set('STOAVEICLRB')
        offsets: dict[str, int] = {}
        combined = bytearray()
        parts = []
        for pos in range(0, len(hints), 2):
            checkpoint()
            start, size = hints[pos:pos+2]
            part = self.hint_parts.get(start)
            if part is None:
                raise InvalidDocumentError(f'pdf:byte={start}: missing top-level hint stream')
            attrs, extent, end = part
            if isinstance(attrs.get('Length'), Reference):
                ref = attrs['Length']
                address = pair['selected'].get(ref.object)
                scalar = self.objects.get(address)
                if (not scalar or scalar[:2] != (ref.object, ref.generation) or address < end
                        or self.data[end:address].strip(SPACE)):
                    raise InvalidDocumentError('hint Length must immediately follow the stream')
                end = scalar[2]
            if end > start+size or self.data[end:start+size].strip(SPACE):
                raise InvalidDocumentError(f'pdf:byte={start}: hint object length mismatch')
            if pos and _NONSPACE.search(self.data, start+size, pair['main']):
                raise InvalidDocumentError('overflow hint stream must be the last object before the main xref')
            positions = {key: attrs[key] for key in sorted(table_keys.intersection(attrs))}
            if pos and positions:
                raise InvalidDocumentError('overflow stream declares hint table offsets')
            if not pos:
                offsets = positions
            begin, stop = extent['encoded_start'], extent['encoded_end']
            output, info = decode(memoryview(self.data)[begin:stop], attrs.get('Filter'), attrs.get('DecodeParms'),
                                  source_start=begin, part_limit=self.part_limit,
                                  byte_limit=self.byte_limit-self.bytes, location=f'pdf:hint={start}: ',
                                  budget=self.budget, charge_output=self._charge)
            if not output:
                raise InvalidDocumentError('empty hint stream')
            if len(combined)+len(output) > self.part_limit:
                raise ResourceLimitError('pdf:hints: max_part_bytes exceeded by combined hint data')
            parts.append({'role': 'overflow' if pos else 'primary', 'object': self.objects[start][0],
                          'offset': start, 'length': size, **extent, 'filter_chain': info['filter_chain'],
                          'decoded_start': len(combined), 'decoded_end': len(combined)+len(output),
                          'decoded_sha256': hashlib.sha256(output).hexdigest()})
            combined.extend(output)
        if ('S' not in offsets or any(type(v) is not int or not 0 < v < len(combined) for v in offsets.values())
                or len(set(offsets.values())) != len(offsets)):
            raise InvalidDocumentError('missing, duplicate or out-of-range hint table offset')
        starts = [('page', 0), *sorted(offsets.items(), key=lambda item: item[1])]
        tables = []
        for index, (name, start) in enumerate(starts):
            checkpoint()
            end = starts[index+1][1] if index+1 < len(starts) else len(combined)
            if (name == 'page' and end-start < 36) or (name == 'S' and end-start < 24):
                raise InvalidDocumentError('truncated page or shared object hint table header')
            tables.append({'key': name, 'start': start, 'end': end,
                           'sha256': hashlib.sha256(memoryview(combined)[start:end]).hexdigest()})
        page = struct.unpack_from('>IIHIHIHIHHHHH', combined)
        shared = struct.unpack_from('>IIIIHIH', combined, offsets['S'])
        if shared[2] > shared[3]:
            raise InvalidDocumentError('first-page shared count exceeds total')
        page_header = dict(zip(('min_objects', 'first_object_offset', 'object_count_bits', 'min_page_bytes',
                                'page_length_bits', 'min_content_offset', 'content_offset_bits', 'min_content_bytes',
                                'content_length_bits', 'shared_count_bits', 'shared_id_bits', 'numerator_bits',
                                'denominator'), page, strict=True))
        shared_header = dict(zip(('first_object', 'first_offset', 'first_page_entries', 'total_entries',
                                  'group_count_bits', 'min_group_bytes', 'group_length_bits'), shared, strict=True))
        def reserve(amount: int) -> None:
            self.items += amount
            if self.items > self.item_limit:
                raise ResourceLimitError('pdf:hints: max_items exceeded by hint records')

        try:
            records = decode_records(combined, tables, pair['pages'], page_header, shared_header, reserve)
            verify_records(records, pair, page_header, shared_header, self.objects, self.values, self.streams,
                           self.containers, reserve)
            compare_resources(records, self.values, self._program, self.budget, reserve, self.part_limit, pair['encrypted'],
                              self.programs, lambda: min(self.part_limit, self.byte_limit-self.bytes), self._charge,
                              page_header['denominator'], pair, self.containers)
        except InvalidDocumentError as error:
            records = {'status': 'invalid', 'error': str(error)}
        return {'status': 'decoded-ranges', 'records': records,
                'first_xref_kind': pair['first_kind'], 'main_xref_kind': pair['main_kind'],
                'declared_pages': pair['pages'], 'page_header': page_header, 'shared_header': shared_header,
                'parts': parts, 'tables': tables, 'decoded_bytes': len(combined),
                'decoded_sha256': hashlib.sha256(combined).hexdigest()}

    def _charge(self, amount: int) -> None:
        self.bytes += amount
        if self.bytes > self.byte_limit:
            raise ResourceLimitError('pdf:revision inventory: max_total_bytes exceeded')

    def _length_scalar(self, ref: Reference, address: int, pending_bytes: int) -> dict[str, Any] | None:
        """Bound a forward length before walking a stream reached only via other targets."""
        if not 0 <= address < len(self.data):
            return None
        if self.items >= self.item_limit:
            raise ResourceLimitError('pdf:revision inventory: max_items exceeded by stream length')
        self.items += 1
        remaining = self.byte_limit-self.bytes-pending_bytes
        if remaining <= 0:
            raise ResourceLimitError('pdf:revision inventory: max_total_bytes exceeded by stream length')
        parser = Parser(self.data, address, min(remaining, self.part_limit), self.budget,
                        window_quota='max_total_bytes' if remaining < self.part_limit else 'max_part_bytes')
        try:
            first = parser.take('integer')
            if (first.start != address or first.value != ref.object or parser.take('integer').value != ref.generation
                    or parser.take('keyword').value != b'obj'):
                return None
            value = parser.take('integer').value
            if value < 0 or parser.take('keyword').value != b'endobj':
                return None
        finally:
            self._charge(parser.pos-address+int(parser.pos < len(self.data)))
        return {'offset': address, 'end': parser.pos, 'value': value}

    def _base_records(self, inner: dict[str, Any], stream: dict[str, Any], primary: int,
                      links: list[dict[str, Any]]) -> bool:
        """A dense base table reserves free slots for the supplement's physical and compressed objects."""
        table = inner['entries']
        if len(table) != inner['size'] or 'excluded_record' in stream:
            return False
        for number, slot in enumerate(table):
            checkpoint()
            if slot['object'] != number:
                return False
        extra = stream['offset']
        compressed = matched = 0
        self_indexed = False
        for row in stream['entries']:
            checkpoint()
            number = row['object']
            if not 0 < number < len(table) or table[number]['in_use'] or table[number]['generation'] != 65535:
                return False
            if row['entry_type'] == 2:
                compressed += 1
                continue
            if row['entry_type'] != 1 or row['generation'] != 0:
                return False
            at = row['offset_or_next_free']
            record = self.objects.get(at)
            if not record or record[:2] != (number, 0) or record[3] != primary:
                return False
            self_indexed |= at == extra
        for link in links:
            checkpoint()
            if link['xref_offset'] != extra:
                continue
            if link.get('primary_xref') != primary or link['status'] != 'matched-declared-member':
                return False
            provider = self.objects.get(link['container_offset'])
            if not provider or provider[:2] != (link['object_stream'], 0) or provider[3] != primary:
                return False
            matched += 1
        return self_indexed and matched == compressed

    def _scan(self, start: int, primary: int, inner: dict[str, Any] | None = None) -> None:
        cursor = start
        pending: set[Witness] = set()
        # A primary stream is the scan boundary, not a body visited by the loop.
        witness = self.length_sources.get(primary)
        if witness and witness.get('primary_xref') == primary:
            pending.add((witness['object'], witness['generation'], witness['offset'], witness['end'],
                         witness['selected_xref'], None))
        seen: set[int] = set()
        pair = self.linear if self.linear and primary == self.linear['first'] else None
        boundary = inner['offset'] if inner else primary
        if pair:
            self._charge(primary+pair['resume']-self.linear_front_end)
            cursor = pair['resume']
            boundary = pair['main']
            seen.add(pair['header_number'])
            self.objects[pair['header']] = pair['header_number'], 0, pair['header_end'], primary
            self.items += 1
            if self.items > self.item_limit:
                raise ResourceLimitError('pdf:revision inventory: max_items exceeded')
        for at in ([primary, boundary] if pair else [primary]):
            part = self.by_offset[at]
            if part['kind'] == 'stream':
                if part['stream_object'] in seen:
                    self.stop_reason = 'duplicate-object-in-revision'
                    return
                seen.add(part['stream_object'])
        while cursor < boundary or (inner is not None and boundary != primary):
            checkpoint()
            if inner and cursor == boundary and boundary != primary:
                cursor = inner['end']
                boundary = primary
                continue
            remaining = self.byte_limit-self.bytes
            parser = Parser(self.data, cursor, min(remaining, self.part_limit), self.budget, stop=boundary,
                            window_quota='max_total_bytes' if remaining < self.part_limit else 'max_part_bytes')
            complete = False
            try:
                first = parser.take()
                if first.kind == 'eof':
                    # A comment running into the xref would hide it from a sequential reader.
                    gap = self.data[cursor:boundary]
                    if b'%' in gap[max(gap.rfind(b'\n'), gap.rfind(b'\r'))+1:]:
                        self.stop_reason = 'xref-in-comment'
                    if inner and boundary != primary and not self.stop_reason:
                        self._charge(boundary-cursor)
                        cursor = boundary
                        complete = True
                        continue
                    break
                if first.kind != 'integer' or first.value <= 0:
                    self.stop_reason = 'unexpected-top-level-token'
                    return
                if first.value in seen:
                    self.stop_reason = 'duplicate-object-in-revision'
                    return
                seen.add(first.value)
                generation = parser.take('integer').value
                if not 0 <= generation <= 65535 or parser.take('keyword').value != b'obj':
                    self.stop_reason = 'invalid-object-header'
                    return
                value = parser.value()
                if isinstance(value, dict) and 'Linearized' in value:
                    self.stop_reason = 'linearized-layout'
                    return
                closing = parser.take('keyword').value
                if closing == b'stream' and isinstance(value, dict):
                    length = value.get('Length')
                    if isinstance(length, Reference) and pair and first.start in pair['hints'][::2]:
                        address = pair['selected'].get(length.object)
                        slot = 0 if first.start == pair['hints'][0] else 2
                        limit = first.start+pair['hints'][slot+1]
                        if address is None or not parser.pos < address < limit or length.generation != 0:
                            self.stop_reason = 'unconfirmed-hint-length'
                            return
                        length_parser = Parser(self.data, address, self.part_limit, self.budget, stop=limit)
                        if (length_parser.take('integer').value != length.object or length_parser.take('integer').value != 0
                                or length_parser.take('keyword').value != b'obj'):
                            self.stop_reason = 'unconfirmed-hint-length'
                            return
                        length = length_parser.take('integer').value
                        if length_parser.take('keyword').value != b'endobj':
                            self.stop_reason = 'unconfirmed-hint-length'
                            return
                        self._charge(length_parser.pos-address)
                    if isinstance(length, Reference):
                        witness = self.length_sources.get(first.start)
                        if witness and witness.get('table') == primary:
                            pending.add((length.object, length.generation, witness['offset'], witness['end'],
                                         witness.get('selected_xref', primary), None))
                            length = witness['value']
                    if isinstance(length, Reference):
                        if primary not in self.indexes:
                            selected = resolve_xrefs(self.sections, primary, self.item_limit-self.items,
                                                     budget=self.budget)['effective_xref_entries']
                            self.items += len(selected)
                            self.indexes[primary] = {r['object']: r for r in selected}
                        entry = self.indexes[primary].get(length.object)
                        if (entry and entry['state'] == 'uncompressed' and entry['generation'] == length.generation):
                            scalar = self.scalars.get((length.object, length.generation, entry['offset']))
                            if scalar is None:
                                scalar = self._length_scalar(length, entry['offset'], parser.pos-cursor)
                                if self.byte_limit-self.bytes < self.part_limit:
                                    parser.end = min(parser.end, cursor+self.byte_limit-self.bytes)
                                    parser.window_quota = 'max_total_bytes'
                            if scalar:
                                pending.add((length.object, length.generation, entry['offset'], scalar['end'],
                                             entry['xref_offset'], None))
                                length = scalar['value']
                        elif (entry and entry['state'] == 'compressed' and length.generation == 0
                              and value.get('Type') not in (Name('ObjStm'), Name('XRef'))):
                            length = self.compressed_length(length, primary, pending)
                    if type(length) is not int or length < 0 or 'F' in value:
                        self.stop_reason = 'unconfirmed-stream-extent'
                        return
                    extent = finish_stream(parser, length)
                    self.stream_ends[first.start] = extent['encoded_end']
                    if pair and first.start in pair['hints'][::2]:
                        if (generation != 0 or pair['selected'].get(first.value) != first.start
                                or value.get('Type') in (Name('XRef'), Name('ObjStm'))):
                            self.stop_reason = 'unconfirmed-hint-object'
                            return
                        self.hint_parts[first.start] = value, extent, parser.pos
                    self.streams.add(first.start)
                elif closing != b'endobj':
                    self.stop_reason = 'missing-endobj'
                    return
                if parser.pos >= boundary or self.data[parser.pos] not in SPACE+b'%':
                    self.stop_reason = 'missing-object-separator'
                    return
                if self.items >= self.item_limit:
                    raise ResourceLimitError('pdf:revision inventory: max_items exceeded')
                self.items += 1
                if pair and parser.pos <= pair['page_end']:
                    self.page_boundary = (pair['page_end']-parser.pos <= 2
                                          and not self.data[parser.pos:pair['page_end']].strip(SPACE))
                if (pair and isinstance(value, dict) and value.get('Type') == Name('Page')
                        and first.start == pair['page_offset'] and first.value == pair['page']
                        and generation == 0 and closing == b'endobj' and parser.pos <= pair['page_end']):
                    self.page_found = True
                if pair and generation == 0 and pair['selected'].get(first.value) == first.start:
                    self.values[first.value] = value
                    if (closing == b'stream' and first.start not in pair['hints'][::2]
                            and value.get('Type') not in (Name('ObjStm'), Name('XRef'))):
                        self.programs[first.value] = extent['encoded_start'], extent['encoded_end']
                    if closing == b'stream' and value.get('Type') == Name('ObjStm'):
                        count = value.get('N')
                        self.containers[first.start] = {'object': first.value, 'start': first.start, 'end': parser.pos,
                                                        'count': count if type(count) is int else None}
                self.objects[first.start] = first.value, generation, parser.pos, primary
                complete = True
            finally:
                self._charge(parser.pos-cursor+int(not complete and parser.pos < boundary))
            cursor = parser.pos
        # An integer is only a provisional extent until its own top-level
        # boundary has been reached, including forward references.
        for number, gen, offset, end, declared, encoded_end in pending:
            checkpoint()
            declared = self.aliases.get(declared, declared)
            record = self.objects.get(offset)
            if (not record or record[:3] != (number, gen, end) or record[3] > declared
                    or (encoded_end is not None and self.stream_ends.get(offset) != encoded_end)
                    or (declared != primary and declared not in self.revisions)):
                self.stop_reason = 'unconfirmed-length-owner'
                return

    def owner(self, offset: int, end: int, number: int, generation: int, declared: int,
              primary: int) -> int | None:
        record = self.objects.get(offset)
        if record is None or record[:3] != (number, generation, end):
            return None
        declared = self.aliases.get(declared, declared)
        owner = record[3]
        if (primary not in self.revisions or declared not in self.revisions
                or owner not in self.revisions or not owner <= declared <= primary):
            return None
        return owner
