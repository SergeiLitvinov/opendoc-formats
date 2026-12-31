"""DOCX source evidence is private format data, not a Model extension envelope."""

from typing import Any, TypeGuard


def matches_profile(state: object, key: str) -> TypeGuard[dict[str, Any]]:
    if not isinstance(state, dict) or type(state.get('version')) is not int or state['version'] != 1:
        return False
    # Accept legacy flat records, but never reinterpret registered extension data.
    if 'format' in state:
        return 'profile' not in state and 'data' not in state and state['format'] == key
    return state.get('profile') == key
