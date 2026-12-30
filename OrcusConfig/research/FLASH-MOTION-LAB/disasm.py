"""Readable Thumb disassembler + data dump helper, stock HEX only."""
from __future__ import annotations
import struct
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from hexmap import Image

MD = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
MD.detail = True


def dis(im: Image, start: int, size: int = 256, base: int | None = None):
    code = im.bytes_at(start, size)
    addr = base if base is not None else start
    for i in MD.disasm(code, addr):
        print(f'{i.address:08x}: {i.bytes.hex():<10} {i.mnemonic:<10} {i.op_str}')


def dump(im: Image, start: int, size: int = 256):
    for off in range(0, size, 16):
        row = im.bytes_at(start + off, min(16, size - off))
        words = [struct.unpack_from('<I', row, j)[0] for j in range(0, len(row) - 3, 4)]
        print(f'{start + off:08x}: {row.hex(" "):<48}  ' + ' '.join(f'{w:08x}' for w in words))


if __name__ == '__main__':
    im = Image()
    a = int(sys.argv[1], 0)
    n = int(sys.argv[2], 0) if len(sys.argv) > 2 else 256
    mode = sys.argv[3] if len(sys.argv) > 3 else 'd'
    (dump if mode == 'd' else dis)(im, a, n)
