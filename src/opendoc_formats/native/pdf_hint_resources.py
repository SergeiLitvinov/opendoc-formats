"""Trace resource selections in linearized base-page content without rendering it."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from opendoc_formats.errors import InvalidDocumentError, ResourceLimitError, UnsupportedDocumentError
from opendoc_formats.native.pdf_hint_content import glyph_map, inline_image
from opendoc_formats.native.pdf_hint_semantics import catalog_groups, loading_order
from opendoc_formats.native.pdf_syntax import Name, Parser, Reference, SyntaxBudget
from opendoc_formats.support.cancellation import checkpoint

_OPERATORS = {b'Do': 'XObject', b'Tf': 'Font', b'gs': 'ExtGState', b'sh': 'Shading',
              b'CS': 'ColorSpace', b'cs': 'ColorSpace', b'SCN': 'Pattern', b'scn': 'Pattern',
              b'DP': 'Properties', b'BDC': 'Properties'}
_DEFAULT = {'DeviceGray': 'DefaultGray', 'DeviceRGB': 'DefaultRGB', 'DeviceCMYK': 'DefaultCMYK'}
_DEPENDENCIES = (
    'FontDescriptor', 'FontFile', 'FontFile2', 'FontFile3', 'Encoding', 'Widths', 'DescendantFonts',
    'CIDToGIDMap', 'W', 'W2', 'UseCMap', 'ColorSpace', 'Alternate', 'Mask', 'SMask', 'G', 'Group',
    'CS', 'Function', 'Functions', 'Shading', 'ExtGState', 'Font', 'TR', 'TR2', 'BG', 'BG2', 'UCR', 'UCR2',
    'HT', 'TransferFunction', 'MixingHints', 'Process', 'Colorants', 'DecodeParms', 'JBIG2Globals', 'OC',
)


class _Trace:
    def __init__(self, values: dict[int, Any], groups: dict[int, int], read: Callable[[int], bytearray],
                 budget: SyntaxBudget, reserve: Callable[[int], None], programs: dict[int, tuple[int, int]],
                 remaining: Callable[[], int], charge: Callable[[int], None]) -> None:
        self.programs, self.remaining, self.charge = programs, remaining, charge
        self.glyphs: list[dict[str, Any]] = []
        self.images: list[dict[str, Any]] = []
        self.interactions: list[dict[str, Any]] = []
        self.appearances: list[dict[str, Any]] = []
        self.encodings: dict[int, dict[int, str]] = {}
        self.drawn: set[tuple[int, int, int]] = set()
        self.values, self.groups, self.read = values, groups, read
        self.budget, self.reserve = budget, reserve
        self.used: set[int] = set()
        self.command: tuple[int, int, str] | None = None
        self.first_use: dict[int, tuple[int, int, str]] = {}
        self.annotation_groups: set[int] = set()
        self.content_size = 0
        self.objects: set[int] = set()
        self.targets: set[int] = set()
        self.issues: set[str] = set()
        self.active: set[int] = set()
        self.parents: list[int] = []
        self.dependencies: set[tuple[int, int]] = set()
        self.font: Any = None
        self.done: set[tuple[int, int, int]] = set()
        self.selections: list[dict[str, Any]] = []

    def step(self, depth: int) -> None:
        checkpoint()
        if depth > min(self.budget.depth, 96):
            raise ResourceLimitError('pdf:hints: max_pdf_depth exceeded by resource dependencies')
        self.reserve(1)

    def resolve(self, value: Any) -> Any:
        if not isinstance(value, Reference):
            return value
        if value.generation or value.object not in self.values:
            self.issues.add('unresolved-reference')
            return None
        if self.parents and self.parents[-1] != value.object:
            self.dependencies.add((self.parents[-1], value.object))
        self.objects.add(value.object)
        if value.object in self.groups:
            group = self.groups[value.object]
            self.used.add(group)
            if self.command is not None:
                self.first_use.setdefault(group, self.command)
        return self.values[value.object]

    def select(self, scope: Any, category: str, name: str, depth: int) -> Any:
        self.step(depth)
        resources = self.resolve(scope)
        names = self.resolve(resources.get(category)) if isinstance(resources, dict) else None
        if category == 'ColorSpace':
            if name == 'Pattern':
                return
            if name in _DEFAULT:
                name = _DEFAULT[name]
                if not isinstance(names, dict) or name not in names:
                    return
        if not isinstance(names, dict) or name not in names:
            self.issues.add('missing-resource')
            return
        value = names[name]
        self.selections.append({'category': category, 'name': name,
                                'object': value.object if isinstance(value, Reference) else None})
        self.visit(value, scope, depth+1)
        return self.resolve(value)

    def visit(self, value: Any, scope: Any, depth: int) -> None:
        self.step(depth)
        number = value.object if isinstance(value, Reference) else None
        value = self.resolve(value)
        if number is not None:
            if value is not None:
                self.targets.add(number)
            if number in self.active:
                self.issues.add('resource-cycle')
                return
            key = number, id(scope), id(self.font) if isinstance(value, dict) and value.get('Subtype') == Name('Form') else 0
            if key in self.done:
                return
            self.parents.append(number)
            self.active.add(number)
            self.done.add(key)
        try:
            if isinstance(value, list):
                for item in value:
                    self.visit(item, scope, depth+1)
            if not isinstance(value, dict):
                return
            subtype = value.get('Subtype')
            if subtype == Name('Form') or value.get('PatternType') == 1:
                if number is None:
                    self.issues.add('missing-stream')
                else:
                    self.program(self.read(number), value.get('Resources', scope), depth+1, self.font)
            for field in _DEPENDENCIES:
                child = value.get(field)
                if field == 'ColorSpace' and isinstance(child, Name) and subtype == Name('Image'):
                    self.select(scope, 'ColorSpace', child.value, depth+1)
                elif isinstance(child, (Reference, list, dict)):
                    self.visit(child, scope, depth+1)
        finally:
            if number is not None:
                self.active.remove(number)
                self.parents.pop()

    def text(self, font: Any, operand: Any, scope: Any, depth: int) -> None:
        if not isinstance(font, dict) or font.get('Subtype') != Name('Type3'):
            return
        if id(font) not in self.encodings:
            self.encodings[id(font)] = glyph_map(font.get('Encoding'), self.resolve)
        codes = self.encodings[id(font)]
        procs = self.resolve(font.get('CharProcs'))
        local = font.get('Resources', scope)
        for part in operand if isinstance(operand, list) else [operand]:
            checkpoint()
            if isinstance(part, (int, float)):
                continue
            if not isinstance(part, bytes):
                self.issues.add('invalid-text')
                continue
            for code in part:
                checkpoint()
                key = id(font), id(local), code
                name = codes.get(code)
                proc = procs.get(name) if isinstance(procs, dict) and name is not None else None
                if not isinstance(proc, Reference) or proc.generation or proc.object not in self.programs:
                    self.issues.add('unresolved-glyph')
                    continue
                if proc.object in self.active:
                    self.issues.add('resource-cycle')
                    continue
                if key in self.drawn:
                    continue
                self.step(depth)
                self.drawn.add(key)
                self.resolve(proc)
                self.targets.add(proc.object)
                self.glyphs.append({'code': code, 'name': name, 'object': proc.object})
                self.parents.append(proc.object)
                self.active.add(proc.object)
                try:
                    self.program(self.read(proc.object), local, depth+1, font)
                finally:
                    self.active.remove(proc.object)
                    self.parents.pop()

    def appearance(self, item: Any, annotation: dict[str, Any], scope: Any, mode: str) -> None:
        if 'AP' not in annotation:
            self.issues.add('no-appearance')
            return
        ap = self.resolve(annotation['AP'])
        if not isinstance(ap, dict):
            self.issues.add('unresolved-appearance')
            return
        target = ap.get(mode)
        if target is None:
            target = ap.get('N')
        state = self.resolve(annotation.get('AS'))
        if not isinstance(target, Reference) or target.object not in self.programs:
            states = self.resolve(target)
            target = states.get(state.value) if isinstance(states, dict) and isinstance(state, Name) else None
        if not isinstance(target, Reference) or target.generation or target.object not in self.programs:
            self.issues.add('unresolved-appearance')
            return
        attrs = self.resolve(target)
        self.targets.add(target.object)
        self.appearances.append({'annotation': item.object if isinstance(item, Reference) else None,
                                 'state': state.value if isinstance(state, Name) else None, 'object': target.object})
        try:
            if attrs.get('Subtype') == Name('Form'):
                self.visit(target, scope, 1)
            else:
                self.program(self.read(target.object), attrs.get('Resources', scope), 1)
        except (InvalidDocumentError, UnsupportedDocumentError):
            self.issues.add('unreadable-appearance')

    def annotations(self, node: dict[str, Any], scope: Any) -> None:
        annotations = self.resolve(node.get('Annots', []))
        if not isinstance(annotations, list):
            self.issues.add('invalid-annotations')
            return
        for index, item in enumerate(annotations):
            self.step(1)
            annotation = self.resolve(item)
            if not isinstance(annotation, dict):
                self.issues.add('invalid-annotation')
                continue
            flags = self.resolve(annotation.get('F', 0))
            if type(flags) is not int:
                self.issues.add('invalid-annotation-flags')
                continue
            if flags & 2:
                continue
            if not flags & 32:
                self.appearance(item, annotation, scope, 'N')
            # Keep conditional dependencies separate from the default screen projection.
            hover = bool(flags & 32) == bool(flags & 256)
            for mode, name, enabled in (('R', 'rollover', hover), ('D', 'down', hover),
                                        ('N', 'print', bool(flags & 4))):
                if not enabled:
                    continue
                self.step(1)
                trace = _Trace(self.values, self.groups, self.read, self.budget, self.reserve,
                               self.programs, self.remaining, self.charge)
                ap = trace.resolve(annotation.get('AP'))
                fallback = mode != 'N' and isinstance(ap, dict) and ap.get(mode) is None
                trace.appearance(item, annotation, scope, mode)
                self.dependencies.update(trace.dependencies)
                self.interactions.append({'index': index, 'mode': name, 'fallback': fallback,
                                          'appearances': trace.appearances, 'used_groups': sorted(trace.used),
                                          'objects': sorted(trace.objects), 'issues': sorted(trace.issues),
                                          'selections': trace.selections, 'glyphs': trace.glyphs,
                                          'inline_images': trace.images})

    def program(self, raw: bytearray, scope: Any, depth: int, font: Any = None) -> None:
        self.step(depth)
        parser = Parser(bytes(raw), 0, len(raw), self.budget, stop=len(raw), content_strings=True)
        saved: list[Any] = []
        operands: list[Any] = []
        while parser.peek().kind != 'eof':
            token = parser.peek()
            if not operands:
                start = token.start
            if token.kind != 'keyword' or token.value in (b'true', b'false', b'null'):
                operands.append(parser.value())
                continue
            op = parser.take().value
            if depth == 0:
                # Nested forms, patterns and glyphs inherit the invoking page command.
                self.command = start, token.end, op.decode('latin1')[:32]
            if op == b'BI':
                self.step(depth)
                try:
                    self.images.append(inline_image(parser, lambda name: self.select(scope, 'ColorSpace', name, depth+1),
                                                    self.resolve, self.remaining(), self.charge))
                except (InvalidDocumentError, UnsupportedDocumentError):
                    self.issues.add('inline-image')
                    return
            elif op == b'q':
                if len(saved) >= self.budget.depth:
                    raise ResourceLimitError('pdf:hints: max_pdf_depth exceeded by graphics stack')
                saved.append(font)
            elif op == b'Q':
                if not saved:
                    self.issues.add('graphics-stack')
                font = saved.pop() if saved else None
            elif op in (b'Tj', b'TJ', b"'", b'"') and operands:
                self.text(font, operands[-1], scope, depth+1)
            category = _OPERATORS.get(op)
            if category:
                arg = operands[0 if op == b'Tf' else -1] if operands else None
                valid = (len(operands) == 2 if op in (b'Tf', b'BDC', b'DP')
                         else bool(operands) if category == 'Pattern' else len(operands) == 1)
                if op == b'Tf' and valid:
                    valid = type(operands[1]) in (int, float)
                if not valid:
                    self.issues.add('invalid-operands')
                elif isinstance(arg, Name):
                    previous = self.font
                    self.font = font
                    try:
                        selected = self.select(scope, category, arg.value, depth+1)
                    finally:
                        self.font = previous
                    if op == b'Tf':
                        font = selected
                    elif op == b'gs' and isinstance(selected, dict) and 'Font' in selected:
                        spec = self.resolve(selected['Font'])
                        font = self.resolve(spec[0]) if isinstance(spec, list) and spec else None
                elif category not in ('Pattern', 'Properties'):
                    self.issues.add('invalid-operands')
            elif op in (b'g', b'G', b'rg', b'RG', b'k', b'K'):
                device = {b'g': 'DeviceGray', b'rg': 'DeviceRGB', b'k': 'DeviceCMYK'}[op.lower()]
                self.select(scope, 'ColorSpace', device, depth+1)
            operands.clear()
        if operands:
            self.issues.add('trailing-operands')

    def page(self, node: dict[str, Any], limit: int) -> None:
        scope = node.get('Resources')
        ancestor: Any = node
        seen: set[int] = set()
        while scope is None and isinstance(ancestor.get('Parent'), Reference):
            self.step(len(seen))
            parent = ancestor['Parent']
            if parent.object in seen or parent.generation:
                self.issues.add('invalid-parent')
                break
            seen.add(parent.object)
            ancestor = self.values.get(parent.object)
            if not isinstance(ancestor, dict):
                self.issues.add('invalid-parent')
                break
            scope = ancestor.get('Resources')
        try:
            self.annotations(node, scope)
        except (InvalidDocumentError, UnsupportedDocumentError):
            self.issues.add('unreadable-appearance')
        self.annotation_groups = self.used.copy()
        # A form observed in an appearance may also be invoked by page content.
        self.done.clear()
        self.drawn.clear()
        self.encodings.clear()
        content = node.get('Contents')
        if isinstance(content, Reference) and isinstance(self.values.get(content.object), list):
            content = self.resolve(content)
        if content is None:
            return
        raw = bytearray()
        for ref in content if isinstance(content, list) else [content]:
            self.step(0)
            if not isinstance(ref, Reference) or ref.generation:
                self.issues.add('invalid-content')
                return
            part = self.read(ref.object)
            if len(raw)+len(part) > limit:
                raise ResourceLimitError('pdf:hints: max_part_bytes exceeded by combined Contents')
            raw.extend(part)
        self.content_size = len(raw)
        self.program(raw, scope, 0)

    def fractions(self, links: list[dict[str, int]], denominator: int, conditional: set[int]) -> list[dict[str, Any]]:
        results = []
        for link in links:
            checkpoint()
            group, numerator = link['group'], link['numerator']
            row: dict[str, Any] = {**link, 'denominator': denominator, 'status': 'unconfirmed'}
            if denominator:
                row['declared'] = ('content' if numerator < denominator else
                                   'before-trailing-objects' if numerator == denominator else 'after-trailing-objects')
                if group in self.first_use:
                    start, end, op = self.first_use[group]
                    low = start*denominator//self.content_size
                    high = (end-1)*denominator//self.content_size
                    row.update(source='content', start=start, end=end, operator=op,
                               first_fraction=low, last_fraction=high,
                               status='matched' if numerator == low else
                               'overlap' if low < numerator <= high else 'different')
                elif group in self.annotation_groups or group in conditional:
                    row.update(source='appearance', status='non-content' if numerator >= denominator else 'unconfirmed')
            results.append(row)
        return results


def compare_resources(report: dict[str, Any], values: dict[int, Any], read: Callable[[int], bytearray],
                      budget: SyntaxBudget, reserve: Callable[[int], None], limit: int, encrypted: bool,
                      programs: dict[int, tuple[int, int]], remaining: Callable[[], int],
                      charge: Callable[[int], None], denominator: int, pair: dict[str, Any],
                      containers: dict[int, dict[str, Any]]) -> None:
    """Compare only observable content uses. Unseen declarations may serve annotations."""
    groups: dict[int, int] = {}
    for index, group in enumerate(report['groups']):
        checkpoint()
        if group['errors']:
            continue
        for number in range(group['first_object'], group['first_object']+group['object_count']):
            checkpoint()
            groups[number] = index
        for container in group.get('object_streams', []):
            for member in container['members']:
                checkpoint()
                if member['status'] == 'matched-declared-member':
                    groups[member['object']] = index
    catalog_groups(report, pair, values, groups, containers, reserve, programs)
    consumers: dict[int, list[dict[str, Any]]] = {}
    for i, page in enumerate(report['pages']):
        checkpoint()
        trace = _Trace(values, groups, read, budget, reserve, programs, remaining, charge)
        node = values.get(page['first_object'])
        if encrypted:
            trace.issues.add('encrypted')
        elif (page['errors'] and not (page['errors'] == ['content-range'] and 'trailing_objects' in page)
              or not isinstance(node, dict)):
            trace.issues.add('unconfirmed-page')
        elif page['content_status'] == 'unconfirmed':
            trace.issues.add('unconfirmed-page')
            trace.page({**node, 'Contents': None}, limit)
        else:
            try:
                trace.page(node, limit)
            except (InvalidDocumentError, UnsupportedDocumentError):
                trace.issues.add('unreadable-content')
        declared = {link['group'] for link in page['shared']}
        # F.4 prohibits shared references on the first page itself.
        missing = trace.used-declared if i else set()
        conditional: set[int] = set()
        for projection in trace.interactions:
            checkpoint()
            observed = set(projection['used_groups'])
            absent = observed-declared if i else set()
            projection['missing_groups'] = sorted(absent)
            projection['status'] = 'mismatch' if absent else 'partial' if projection['issues'] else 'matched'
            conditional.update(observed)
        fractions = trace.fractions(page['shared'], denominator, conditional)
        order = loading_order(page, fractions, groups, pair['selected'], values, trace.dependencies, reserve)
        if 'shared_id_excess' in page:
            order['status'] = 'unconfirmed'
        if order['status'] == 'conflict' and report['status'] == 'matched':
            report['status'] = 'partial'
        unseen = declared-trace.used-conditional
        status = 'mismatch' if missing else 'partial' if unseen or trace.issues else 'matched'
        page['resource_usage'] = {'status': status, 'interactions': trace.interactions,
                                  'fractions': fractions, 'loading_order': order,
                                  'decoded_content_bytes': trace.content_size,
                                  'conditional_groups': sorted(conditional-trace.used), 'used_groups': sorted(trace.used),
                                  'missing_groups': sorted(missing), 'unobserved_groups': sorted(unseen),
                                  'objects': sorted(trace.objects), 'selections': trace.selections,
                                  'appearances': trace.appearances, 'glyphs': trace.glyphs, 'inline_images': trace.images,
                                  'issues': sorted(trace.issues)}
        for number in sorted(trace.targets):
            checkpoint()
            if number not in groups:
                consumers.setdefault(number, []).append(page)
        if missing:
            page['errors'].append('missing-resource-group')
            report['status'] = 'mismatch'
        elif (status == 'partial' or any(r['status'] != 'matched' for r in trace.interactions)) and (
                report['status'] == 'matched'):
            report['status'] = 'partial'

    # A missing table entry cannot be assigned a synthetic group identifier.
    for number, pages in consumers.items():
        checkpoint()
        if len(pages) < 2:
            continue
        for page in pages:
            checkpoint()
            usage = page['resource_usage']
            usage.setdefault('ungrouped_shared_objects', []).append(number)
            if usage['status'] == 'matched':
                usage['status'] = 'partial'
            if report['status'] == 'matched':
                report['status'] = 'partial'
