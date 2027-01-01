"""Word character spacing is a signed twip value on rPr, independent of pPr."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
KEY = 'docx_run_spacing_twips'
UNKNOWN = 'docx_run_spacing_unsupported'


KERN = 'docx_kerning_half_points'
SCALE = 'docx_character_scale_percent'
FIELDS = (
    ('spacing', KEY, UNKNOWN, -(2**31), 2**31-1),
    ('w', SCALE, 'docx_character_scale_unsupported', 1, 600),
    ('kern', KERN, 'docx_kerning_unsupported', 0, 65535),
)


def has_spacing(properties: Mapping[str, Any]) -> bool:
    return any(key in properties or unknown in properties for _, key, unknown, _, _ in FIELDS)


def read_spacing(owner: Any) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for tag, key, unknown, minimum, maximum in FIELDS:
        nodes = owner.findall(W+tag) if owner is not None else []
        if not nodes:
            continue
        raw = nodes[0].get(W+'val', '')
        if (len(nodes) == 1 and not len(nodes[0]) and set(nodes[0].attrib) == {W+'val'}
                and re.fullmatch(r'[+-]?[0-9]{1,10}', raw) and minimum <= int(raw) <= maximum):
            result[key] = int(raw)
        else:
            result[unknown] = True
    return result


def spacing_value(properties: Mapping[str, Any]) -> int | None:
    for tag, key, unknown, minimum, maximum in FIELDS:
        if properties.get(unknown) and key not in properties:
            raise ValueError(f'Unverified Word w:{tag} requires an explicit value or None')
        value = properties.get(key)
        if value is not None and (type(value) is not int or not minimum <= value <= maximum):
            raise ValueError(f'Word w:{tag} requires an integer from {minimum} to {maximum}')
    return properties.get(KEY)


def write_spacing(owner: Any, properties: Mapping[str, Any]) -> None:
    if not has_spacing(properties):
        return
    from docx.oxml import OxmlElement

    spacing_value(properties)
    following = ('w:w', 'w:kern', 'w:position', 'w:sz', 'w:szCs', 'w:highlight',
                 'w:u', 'w:effect', 'w:bdr', 'w:shd', 'w:fitText', 'w:vertAlign',
                 'w:rtl', 'w:cs', 'w:em', 'w:lang', 'w:eastAsianLayout', 'w:specVanish', 'w:oMath')
    for index, (tag, key, _, _, _) in enumerate(FIELDS):
        if key not in properties:
            continue
        for old in owner.findall(W+tag):
            owner.remove(old)
        if properties[key] is not None:
            node = OxmlElement('w:'+tag)
            node.set(W+'val', str(properties[key]))
            owner.insert_element_before(node, *following[index:])
