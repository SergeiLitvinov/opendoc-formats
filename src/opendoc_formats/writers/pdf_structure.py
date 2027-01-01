"""Emit validated structure elements with fresh page and object references."""

from decimal import Decimal
from typing import Any

from opendoc_formats.native.pdf_structure import Span, Structure
from opendoc_formats.native.pdf_syntax import Name, Parser, SyntaxBudget
from opendoc_formats.support.cancellation import checkpoint


def _name(value: str) -> str:
    # Never interpolate a decoded name as PDF syntax, even after validating its role.
    return ''.join(chr(n) if 33 <= n <= 126 and n not in b'()<>[]{}/%#' else f'#{n:02X}'
                   for n in value.encode('latin1'))


def _attribute(value: Any) -> str:
    if isinstance(value, Name):
        return '/' + _name(value.value)
    if isinstance(value, bytes):
        return f'<{value.hex()}>'
    if type(value) is bool:
        return 'true' if value else 'false'
    if type(value) is int:
        return str(value)
    if type(value) is float:
        return format(Decimal(str(value)), 'f')
    if isinstance(value, list):
        return '[' + ' '.join(map(_attribute, value)) + ']'
    if isinstance(value, dict):
        return '<<' + ' '.join(f'/{_name(k)} {_attribute(v)}' for k, v in value.items()) + '>>'
    raise ValueError('Unsupported PDF attribute value')


def _prefix(span: Span, named: dict[str, str]) -> bytes:
    tag = '/' + _name(span.tag)
    if span.mcid < 0 and not span.strings and not span.property_kind:
        return f'{tag} BMC'.encode('ascii')
    attrs = ''.join(f'/{key} <{value.hex()}>' for key, value in span.strings)
    identifier = f'/MCID {span.mcid}' if span.mcid >= 0 else ''
    props = f'<<{identifier}{attrs}>>'
    if span.property_kind == 'page':
        props = '<</Type /Page>>'
    if span.name is not None:
        named[span.name] = props
        props = '/' + _name(span.name)
    return f'{tag} {props} BDC'.encode('ascii')


def _wrap_text(data: bytes, prefixes: list[bytes], closes: int, continued: bool, more: bool,
               relative: bool = False) -> bytes:
    # Inspect only generated streams. Keep one BT/ET around connected ranges.
    parser = Parser(data, 0, len(data), SyntaxBudget(200_000, 32), stop=len(data))
    begin = parser.take()
    while begin.kind != 'eof' and begin.value != b'BT':
        begin = parser.take()
    body = begin.end
    if continued:
        # A fresh Td was relative to an identity matrix. Reset the matrix explicitly
        # so the next run cannot inherit the advance or origin of its predecessor.
        if data[:body].split() != [b'q', b'BT']:
            raise ValueError('Unexpected generated text prefix')
        parser.take('name')
        size = parser.take()
        if size.kind not in ('integer', 'real') or parser.take().value != b'Tf':
            raise ValueError('Missing generated font')
        x, y, move = parser.take(), parser.take(), parser.take()
        if x.kind not in ('integer', 'real') or y.kind not in ('integer', 'real'):
            raise ValueError('Unexpected generated text position')
        if move.value == b'Td' and relative:
            reset = b''
        elif move.value == b'Td':
            reset = data[body:x.start] + b'1 0 0 1 ' + data[x.start:move.start] + b'Tm'
            body = move.end
        else:
            matrix = (x, y, move, parser.take(), parser.take(), parser.take())
            if any(v.kind not in ('integer', 'real') for v in matrix) or parser.take().value != b'Tm':
                raise ValueError('Unexpected generated text matrix')
            reset = b''
    else:
        reset = b''
    end = parser.take()
    while end.kind != 'eof' and end.value != b'ET':
        end = parser.take()
    if begin.value != b'BT' or end.value != b'ET' or (more and data[end.start:].split() != [b'ET', b'Q']):
        raise ValueError('Missing fixed PDF text object')
    head = b'' if continued else data[:begin.end]
    tail = b'' if more else data[end.start:]
    return (head + b'\n' + b'\n'.join(reversed(prefixes)) + b'\n' + reset +
            data[body:end.start] + b'\nEMC' * closes + b'\n' + tail)


def join_text(page: Any, operations: list[tuple[Any, ...]]) -> None:
    joins = {i for i, op in enumerate(operations) if op[0] == 'text' and len(op) == 7 and op[6]}
    if not joins:
        return
    streams = page.get_contents()
    if len(streams) != len(operations) or 0 in joins:
        raise ValueError('Missing PDF text streams')
    for pos in sorted(joins | {i-1 for i in joins}):
        checkpoint()
        stream = streams[pos]
        data = _wrap_text(page.parent.xref_stream(stream), [], 0, pos in joins, pos+1 in joins)
        page.parent.update_stream(stream, data)


def install(target: Any, tree: Structure, pages: list[Any] | None = None) -> None:
    root = target.get_new_xref()
    reverse = target.get_new_xref()
    refs = [target.get_new_xref() for _ in tree.elements]
    parents = [root] * len(refs)
    owners: dict[int, dict[int, int]] = {}

    def children(indices: tuple[int, ...]) -> str:
        return ' '.join(f'{refs[i]} 0 R' for i in indices)

    for i, element in enumerate(tree.elements):
        checkpoint()
        parts = []
        for kind, number, origin in element.kids:
            checkpoint()
            if kind == 'child':
                parents[number] = refs[i]
                parts.append(f'{refs[number]} 0 R')
                continue
            if origin is None:
                raise ValueError('Missing PDF content page')
            owners.setdefault(origin, {})[number] = refs[i]
            if kind == 'MCID':
                parts.append(str(number))
            else:
                pg = f'/Pg {target.page_xref(origin)} 0 R' if kind == 'MCR' else ''
                parts.append(f'<</Type/MCR/MCID {number}{pg}>>')
        page = ''
        if element.page is not None:
            page = f'/Pg {target.page_xref(element.page)} 0 R'
        kids = ' '.join(parts)
        attrs = ''.join(f'/{k} <{v.hex()}>' for k, v in element.strings)
        if element.attributes is not None:
            values = element.attributes
            for field, value in (('A', values.direct), ('C', values.classes), ('R', values.revision)):
                if value is not None:
                    attrs += f'/{field} {_attribute(value)}'
        target.update_object(refs[i], f'<</Type/StructElem/S/{_name(element.role)}/P {parents[i]} 0 R'
                                      f'{page}/K [{kids}]{attrs}>>')
    ids = sorted((value, refs[i]) for i, element in enumerate(tree.elements)
                 for field, value in element.strings if field == 'ID')
    id_tree = ''
    if ids:
        index_ref = target.get_new_xref()
        names = ' '.join(f'<{value.hex()}> {ref} 0 R' for value, ref in ids)
        target.update_object(index_ref, f'<</Names [{names}]>>')
        id_tree = f'/IDTree {index_ref} 0 R'
    arrays = {}
    for index, (key, spans) in enumerate(zip(tree.keys, tree.spans, strict=True)):
        checkpoint()
        if key is not None:
            target.xref_set_key(target.page_xref(index), 'StructParents', str(key))
            links = owners[index]
            arrays[key] = ' '.join(f'{links[n]} 0 R' if n in links else 'null' for n in range(max(links)+1))
        streams = target[index].get_contents()
        named: dict[str, str] = {}
        inner: dict[int, list[bytes]] = {}
        ends: dict[int, int] = {}
        joins: set[int] = set()
        relative = set()
        if pages is not None:
            for n, op in enumerate(pages[index][2]):
                if op[0] == 'text' and len(op[5]) == 6 and op[5][5]:
                    joins.add(n-1)
                    if op[5][4]:
                        relative.add(n)
        for span in spans:
            checkpoint()
            prefix = _prefix(span, named)
            first, last = streams[span.start], streams[span.end-1]
            if span.inside_text:
                inner.setdefault(span.start, []).append(prefix)
                ends[span.end-1] = ends.get(span.end-1, 0) + 1
                joins.update(range(span.start, span.end-1))
                continue
            target.update_stream(first, prefix + b'\n' + target.xref_stream(first))
            target.update_stream(last, target.xref_stream(last) + b'\nEMC\n')
        for pos in sorted(inner.keys() | ends.keys() | joins | {j+1 for j in joins}):
            checkpoint()
            stream = streams[pos]
            data = _wrap_text(target.xref_stream(stream), inner.get(pos, []), ends.get(pos, 0),
                              pos-1 in joins, pos in joins, pos in relative)
            target.update_stream(stream, data)
        if named:
            resource = target.xref_get_key(target.page_xref(index), 'Resources')
            if resource[0] != 'xref':
                raise ValueError('Missing fixed PDF page resources')
            entries = ' '.join(f'/{_name(name)} {value}' for name, value in sorted(named.items()))
            target.xref_set_key(int(resource[1].split()[0]), 'Properties', f'<<{entries}>>')
    nums = ' '.join(f'{key} [{arrays[key]}]' for key in sorted(arrays))
    target.update_object(reverse, f'<</Nums [{nums}]>>')
    next_key = '' if tree.next_key is None else f'/ParentTreeNextKey {tree.next_key}'
    role_map = ''
    if tree.roles:
        pairs = ' '.join(f'/{_name(key)} /{_name(value)}' for key, value in tree.roles)
        role_map = f'/RoleMap <<{pairs}>>'
    classes = f'/ClassMap {_attribute(tree.classes)}' if tree.classes else ''
    target.update_object(root, f'<</Type/StructTreeRoot/K [{children(tree.roots)}]'
                               f'/ParentTree {reverse} 0 R{next_key}{role_map}{classes}{id_tree}>>')
    catalog = target.pdf_catalog()
    flag = '' if tree.user_properties is None else f'/UserProperties {_attribute(tree.user_properties)}'
    target.xref_set_key(catalog, 'MarkInfo', f'<</Marked true{flag}>>')
    target.xref_set_key(catalog, 'StructTreeRoot', f'{root} 0 R')
    if tree.language is not None:
        target.xref_set_key(catalog, 'Lang', f'<{tree.language.hex()}>')
