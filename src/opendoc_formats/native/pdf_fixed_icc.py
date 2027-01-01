"""Bounded ICC matrix/TRC profile inventory for fixed PDF paints."""

from __future__ import annotations

import struct
from dataclasses import dataclass

from opendoc_formats.native.pdf_fixed_revisions import RevisionError
from opendoc_formats.support.cancellation import checkpoint


@dataclass(frozen=True)
class Profile:
    channels: int
    data: bytes


@dataclass(frozen=True)
class Ink:
    profile: Profile
    components: tuple[float, ...]


def _require(ok: object) -> None:
    if not ok:
        raise RevisionError('PDF ICC: inconsistent or unsupported matrix/TRC profile')


def profile(data: bytes, channels: int) -> Profile:
    """Check the directory and required tone curves. Identical payload ranges may be shared."""
    _require(type(channels) is int and channels in (1, 3) and 132 <= len(data) <= 1048576
             and len(data)%4 == 0 and int.from_bytes(data[:4]) == len(data)
             and data[8] in (2, 4) and data[12:16] in (b'mntr', b'scnr')
             and data[16:20] == (b'GRAY' if channels == 1 else b'RGB ')
             and data[20:24] == b'XYZ ' and data[36:40] == b'acsp')
    count = int.from_bytes(data[128:132])
    start = 132+12*count
    _require(0 < count <= 256 and start <= len(data))
    tags: dict[bytes, tuple[int, int]] = {}
    for i in range(count):
        checkpoint()
        tag, offset, size = struct.unpack_from('>4sII', data, 132+12*i)
        _require(tag not in tags and offset%4 == 0 and start <= offset and size >= 8
                 and offset+size <= len(data) and data[offset+4:offset+8] == bytes(4)
                 and tag[:3] not in (b'A2B', b'B2A', b'D2B', b'B2D'))
        tags[tag] = offset, size
    for offset, size in sorted(set(tags.values())):
        _require(offset >= start)
        start = offset+size
    for key in ([b'wtpt'] if channels == 1 else [b'wtpt', b'rXYZ', b'gXYZ', b'bXYZ']):
        offset, size = tags.get(key, (0, 0))
        _require(size == 20 and data[offset:offset+4] == b'XYZ ')
    for key in ([b'kTRC'] if channels == 1 else [b'rTRC', b'gTRC', b'bTRC']):
        offset, size = tags.get(key, (0, 0))
        _require(size >= 12)
        kind = data[offset:offset+4]
        if kind == b'curv':
            _require(size == 12+2*int.from_bytes(data[offset+8:offset+12]))
        else:
            function = int.from_bytes(data[offset+8:offset+10])
            _require(kind == b'para' and function <= 4 and size == 12+4*(1, 3, 4, 5, 7)[function])
    return Profile(channels, data)
