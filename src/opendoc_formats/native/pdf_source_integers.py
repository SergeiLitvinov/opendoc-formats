"""Bounded scalar observations at a container's declared xref contexts, not global object resolution."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_revision_inventory import footer_matches, linear_pair
from opendoc_formats.native.pdf_syntax import Name, Parser, Reference, SyntaxBudget
from opendoc_formats.native.pdf_xref_state import resolve_xrefs
from opendoc_formats.support.cancellation import checkpoint

INTEGER_OPTIONS = ('Predictor', 'Colors', 'BitsPerComponent', 'Columns', 'EarlyChange')
FilterOptions = dict[str, int | Reference | None]
FilterParameters = FilterOptions | list[FilterOptions | Reference | None]
FilterNames = Name | list[Name | Reference]


def reported(value: Any) -> Any:
    """Keep reference identities in JSON, including when a revision retargets a stage."""
    checkpoint()
    if isinstance(value, Name):
        return value.value
    if isinstance(value, Reference):
        return {'object': value.object, 'generation': value.generation}
    if isinstance(value, list):
        return [reported(entry) for entry in value]
    if isinstance(value, dict):
        return {key: reported(entry) for key, entry in value.items()}
    return value


def _validate(value: Any, kind: str, location: str) -> None:
    if kind == 'integer':
        if type(value) is not int or value < 0:
            raise UnsupportedDocumentError(location+'indirect integer body must be a nonnegative direct integer')
        return
    if kind == 'Filter':
        for name in value if isinstance(value, list) else [value]:
            checkpoint()
            if isinstance(value, list) and isinstance(name, Reference):
                continue
            if not isinstance(name, Name):
                raise UnsupportedDocumentError(location+'indirect Filter requires a direct name or array of names/references')
        return
    if not isinstance(value, (dict, list)):
        raise UnsupportedDocumentError(location+'indirect DecodeParms body must be a direct dictionary or array')
    for options in value if isinstance(value, list) else [value]:
        checkpoint()
        if options is None or isinstance(options, Reference):
            continue
        if not isinstance(options, dict):
            raise UnsupportedDocumentError(location+'indirect DecodeParms array requires dictionaries/references/null')
        for key, option in options.items():
            checkpoint()
            if key in INTEGER_OPTIONS and isinstance(option, Reference):
                continue
            if option is not None and (type(option) is not int or option < 0):
                raise UnsupportedDocumentError(location+'unsupported indirect DecodeParms entry /'+key)


ContainerKey = tuple[int, int, int]


class DifferentParametersError(UnsupportedDocumentError):
    """The same physical stream needs separate revision views."""


class PendingContainerError(Exception):
    """Suspend a candidate until its selected physical provider has been inspected."""

    def __init__(self, key: ContainerKey, location: str) -> None:
        super().__init__(location)
        self.key = key


class SourceIntegers:
    def __init__(self, data: bytes, sections: list[dict[str, Any]], part_limit: int, budget: SyntaxBudget) -> None:
        self.data, self.sections, self.part_limit, self.budget = data, sections, part_limit, budget
        self.items = 0
        self.bytes = 0
        self.indexes: dict[int, dict[int, dict[str, Any]]] = {}
        self.scalars: dict[tuple[int, int, int], dict[str, Any]] = {}
        self.views: dict[tuple[ContainerKey, int], str] = {}
        self.members: dict[tuple[str, int], tuple[Any, dict[str, Any]]] = {}
        self.discovery_complete = False
        self.providers: set[ContainerKey] = set()
        self.verify_provider: Callable[[ContainerKey, int, int, int, str], None] | None = None
        self.linear = linear_pair(data, sections, budget, part_limit)
        self.parents: dict[int, set[int]] = {}
        for section in sections:
            checkpoint()
            if section['xref_stream'] is not None:
                self.parents.setdefault(section['xref_stream'], set()).add(section['offset'])
        by_offset = {section['offset']: section for section in sections}
        # Walking Prev newest first leaves the earliest physical use as a candidate.
        first_use: dict[int, int] = {}
        self.primary_contexts: set[int] = set()
        offset = sections[0]['offset'] if sections else None
        while offset is not None and offset not in self.primary_contexts:
            checkpoint()
            self.primary_contexts.add(offset)
            primary_section = by_offset.get(offset)
            first_use[offset] = offset
            if primary_section and (extra := primary_section['xref_stream']) is not None:
                first_use[extra] = offset
            offset = primary_section['prev'] if primary_section is not None else None

        self.conflicts = {at: self.primary_for(first_use[at]) for at, owners in self.parents.items()
                          if at in first_use and (len(owners) > 1 or at in self.primary_contexts)}
        self.provisional: set[int] = set()
        for at, primary in self.conflicts.items():
            checkpoint()
            if self.linear and primary == self.linear['first']:
                self.provisional.add(at)
            elif primary in by_offset and footer_matches(data, by_offset[primary], part_limit):
                self.provisional.add(at)

    def primary_for(self, context: int) -> int:
        return self.linear['first'] if self.linear and context == self.linear['main'] else context

    def view(self, key: ContainerKey, primary: int) -> str:
        return self.views.get((key, primary), f'pdf:source-objstm={key[2]}')

    def selection(self, context: int, *, item_limit: int, location: str,
                  explicit_primary: bool = False) -> tuple[int, dict[int, dict[str, Any]]]:
        checkpoint()
        parents = self.parents.get(context, set())
        if not explicit_primary and (len(parents) > 1 or (parents and context in self.primary_contexts)):
            if context not in self.provisional:
                raise UnsupportedDocumentError(location+'ambiguous hybrid primary for indirect integer')
            primary = self.conflicts[context]
        else:
            primary = self.primary_for(context if explicit_primary or not parents else next(iter(parents)))
        if primary not in self.indexes:
            selection = resolve_xrefs(self.sections, primary, item_limit-self.items, budget=self.budget)
            records = selection['effective_xref_entries']
            self.items += len(records)
            self.indexes[primary] = {record['object']: record for record in records}
        return primary, self.indexes[primary]

    def read(self, reference: Reference, contexts: set[int], *, item_limit: int,
             byte_limit: int, location: str, explicit_primary: bool = False,
             allow_compressed: bool = True) -> tuple[int, list[dict[str, Any]]]:
        return self._read(reference, contexts, item_limit=item_limit, byte_limit=byte_limit, location=location,
                          explicit_primary=explicit_primary, kind='integer', allow_compressed=allow_compressed)

    def read_length(self, reference: Reference, contexts: set[int], *, item_limit: int,
                    byte_limit: int, location: str, explicit_primary: bool = False) -> tuple[int, list[dict[str, Any]]]:
        return self.read(reference, contexts, item_limit=item_limit, byte_limit=byte_limit, location=location,
                         explicit_primary=explicit_primary, allow_compressed=False)

    def read_filter(self, reference: Reference, contexts: set[int], *, item_limit: int,
                  byte_limit: int, location: str, explicit_primary: bool = False) -> tuple[FilterNames, list[dict[str, Any]]]:
        return self._read(reference, contexts, item_limit=item_limit, byte_limit=byte_limit, location=location,
                          explicit_primary=explicit_primary, kind='Filter')

    def read_parameters(self, reference: Reference, contexts: set[int], *, item_limit: int,
                        byte_limit: int, location: str,
                        explicit_primary: bool = False) -> tuple[FilterParameters, list[dict[str, Any]]]:
        return self._read(reference, contexts, item_limit=item_limit, byte_limit=byte_limit, location=location,
                          explicit_primary=explicit_primary, kind='DecodeParms')

    def _read(self, reference: Reference, contexts: set[int], *, item_limit: int, byte_limit: int,
              location: str, explicit_primary: bool, kind: str,
              allow_compressed: bool = True) -> tuple[Any, list[dict[str, Any]]]:
        observations: list[dict[str, Any]] = []
        first_value: Any = None
        for context in sorted(contexts):
            checkpoint()
            if self.items >= item_limit or self.bytes > byte_limit:
                raise ResourceLimitError(location+'max_items/max_total_bytes exceeded by scalar observations')
            # A hybrid supplement's Prev is not the primary chain. Ambiguity is explicit.
            primary, index = self.selection(context, item_limit=item_limit, location=location,
                                             explicit_primary=explicit_primary)
            entry = index.get(reference.object)
            if entry is None or entry['state'] in {'free', 'unknown-null'}:
                raise InvalidDocumentError(location+f'indirect {kind} has no in-use xref record')
            if entry['generation'] != reference.generation:
                raise InvalidDocumentError(location+f'indirect {kind} generation does not match selected xref record')
            if entry['state'] == 'compressed':
                if not allow_compressed:
                    raise UnsupportedDocumentError(location+'compressed indirect Length is forbidden for ObjStm')
                provider = index.get(entry['object_stream'])
                if not provider or provider['state'] != 'uncompressed' or provider['generation'] != 0:
                    raise InvalidDocumentError(location+'invalid compressed parameter container record')
                container = entry['object_stream'], 0, provider['offset']
                if container not in self.providers:
                    if self.discovery_complete:
                        raise InvalidDocumentError(location+'missing ObjStm parameter provider')
                    raise PendingContainerError(container, location)
                view = self.view(container, primary)
                member = self.members.get((view, entry['index']))
                if member is None or member[1]['object'] != reference.object:
                    raise InvalidDocumentError(location+'compressed parameter index/object mismatch')
                if self.verify_provider is not None:
                    self.verify_provider(container, primary, item_limit, byte_limit, location)
                parsed, witness = member
                _validate(parsed, kind, location)
                scalar = {**witness, 'value': reported(parsed), 'container_xref': provider['xref_offset'],
                          'container_record_range': provider['record_range']}
            else:
                offset = entry['offset']
                key = reference.object, reference.generation, offset
                cached = key in self.scalars
                if not cached:
                    if self.items >= item_limit:
                        raise ResourceLimitError(location+'max_items exceeded by indirect integer')
                    if self.bytes >= byte_limit:
                        raise ResourceLimitError(location+'max_total_bytes exceeded by indirect integer')
                    if not 0 <= offset < len(self.data):
                        raise InvalidDocumentError(location+'indirect integer offset outside source')
                    remaining = byte_limit-self.bytes
                    parser = Parser(self.data, offset, min(self.part_limit, remaining), self.budget,
                                    window_quota='max_total_bytes' if remaining < self.part_limit else 'max_part_bytes')
                    self.items += 1
                    try:
                        first = parser.take('integer')
                        if (first.start != offset or first.value != reference.object
                                or parser.take('integer').value != reference.generation or parser.take().value != b'obj'):
                            raise InvalidDocumentError(location+f'indirect {kind} header does not match xref record')
                        value = parser.value()
                        _validate(value, kind, location)
                        if parser.take().value != b'endobj':
                            raise InvalidDocumentError(location+f'indirect {kind} body must end before endobj')
                        raw = memoryview(self.data)[offset:parser.pos]
                        self.scalars[key] = {'object': reference.object, 'generation': reference.generation,
                                             'offset': offset, 'end': parser.pos, 'value': reported(value), 'parsed': value,
                                             'sha256': hashlib.sha256(raw).hexdigest(), 'ownership_proven': False}
                    finally:
                        # Current-context diagnostics may retain a failed scalar
                        # attempt; its consumed bytes and token-delimiter witness
                        # still count as work even though the witness is outside
                        # the scalar's hashed object range.
                        self.bytes += parser.pos-offset+int(parser.pos < len(self.data))
                scalar = self.scalars[key].copy()
                parsed = scalar.pop('parsed')
                if cached:
                    _validate(parsed, kind, location)
            if not observations:
                first_value = parsed
            elif parsed != first_value:
                raise DifferentParametersError(location+f'indirect {kind} differs across candidate xref contexts')
            if self.items >= item_limit:
                raise ResourceLimitError(location+'max_items exceeded by scalar observation')
            self.items += 1
            observations.append({**scalar, 'context_xref': context, 'primary_xref': primary,
                                 'selected_xref': entry['xref_offset'], 'record_range': entry['record_range']})
        if not observations:
            raise UnsupportedDocumentError(location+f'no xref context for indirect {kind}')
        return first_value, observations
