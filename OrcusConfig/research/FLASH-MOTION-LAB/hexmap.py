"""Read-only Intel HEX loader and baseline inventory for the ORCUS 0.0.1.9 CPURAD image.
No device I/O, no patching, no security-register access.
"""
from __future__ import annotations
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STOCK = ROOT / 'bin/source/firmware/ORCUS/mouse/DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex'
EXPECTED_SHA = 'a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed'


def load_hex(path: Path = STOCK) -> dict[int, bytes]:
    """Return address -> contiguous byte span for every extended segment."""
    segments: dict[int, bytearray] = {}
    higher = 0
    for line in path.read_text(encoding='ascii').splitlines():
        if not line.startswith(':'):
            continue
        b = bytes.fromhex(line[1:])
        count, addr, rtype = b[0], (b[1] << 8) | b[2], b[3]
        data = b[4:4 + count]
        if rtype == 0x04:
            higher = struct.unpack('>H', data)[0] << 16
        elif rtype == 0x02:
            higher = struct.unpack('>H', data)[0] << 4
        elif rtype == 0x00:
            a = higher + addr
            seg = segments.setdefault(a & 0xFFF00000, bytearray())
            # segments are contiguous in this image; tolerate gaps by padding
            base = min(segments.keys())
            if a < base:
                raise ValueError('unexpected lower address')
            off = a - base
            if off + len(data) > len(seg):
                seg.extend(b'\xff' * (off + len(data) - len(seg)))
            seg[off:off + len(data)] = data
        elif rtype == 0x01:
            break
    out = {}
    for base, buf in segments.items():
        out[base] = bytes(buf)
    return out


class Image:
    def __init__(self, path: Path = STOCK):
        self.path = path
        self.sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
        self.spans = load_hex(path)
        self.base = min(self.spans)
        self.blob = self.spans[self.base]
        self.end = self.base + len(self.blob)

    def u32(self, addr: int) -> int:
        return struct.unpack_from('<I', self.blob, addr - self.base)[0]

    def u16(self, addr: int) -> int:
        return struct.unpack_from('<H', self.blob, addr - self.base)[0]

    def u8(self, addr: int) -> int:
        return self.blob[addr - self.base]

    def bytes_at(self, addr: int, size: int) -> bytes:
        return self.blob[addr - self.base: addr - self.base + size]

    def contains(self, addr: int, size: int = 4) -> bool:
        return self.base <= addr and addr + size <= self.end

    def find_u32(self, value: int, step: int = 4) -> list[int]:
        needle = struct.pack('<I', value)
        hits = []
        b = self.blob
        for i in range(0, len(b) - 3, step):
            if b[i:i + 4] == needle:
                hits.append(self.base + i)
        return hits

    def find_bytes(self, needle: bytes) -> list[int]:
        hits = []
        start = 0
        b = self.blob
        while True:
            i = b.find(needle, start)
            if i < 0:
                break
            hits.append(self.base + i)
            start = i + 1
        return hits

    def strings(self, minlen: int = 5) -> dict[str, int]:
        import re
        out = {}
        for m in re.finditer(rb'[ -~]{%d,}' % minlen, self.blob):
            out[m.group().decode('ascii')] = self.base + m.start()
        return out


def inventory(im: Image) -> dict:
    s = im.strings()
    key = [k for k in s if any(t in k.lower() for t in (
        'zephyr', 'ncs', 'ironside', 'ipc', 'sysctrl', 'periphconf', 'dppi', 'gpiote', 'spi', 'grtc'))]
    return {
        'sha256': im.sha256,
        'expected_sha256': EXPECTED_SHA,
        'sha_ok': im.sha256 == EXPECTED_SHA,
        'base': hex(im.base),
        'end': hex(im.end),
        'size': im.end - im.base,
        'vector_sp': hex(im.u32(im.base)),
        'vector_reset': hex(im.u32(im.base + 4)),
        'selected_strings': {k: hex(s[k]) for k in key[:120]},
    }


if __name__ == '__main__':
    im = Image()
    print(json.dumps(inventory(im), indent=2))
