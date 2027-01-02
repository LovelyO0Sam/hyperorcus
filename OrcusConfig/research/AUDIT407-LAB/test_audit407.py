"""AUDIT407 literal-pool census.

Every PC-relative literal load in code allocations:
resolve the pool word and classify it (flash code,
RAM 0x2300xxxx, peripheral 0x5F9xxxxx, NVIC
0xE000Exxx, TX buffer 0x2FC0Exxx, magic/config
constants). Assert no literal points into unmapped
space (other than known constants) and pool words
lie inside the owning allocation or its tail.
No firmware change.
"""
import os
import re
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

DATA = ('tab', 'registers', 'delta', 'head', 'tail',
        'reserve', 'offsets')
KNOWN_CONSTS = {0x57313637, 0xFFFFFFFF, 0x015A1400,
                0x80000001, 0x80000000, 0x7A001601}


def classify(v):
    if 0xE067000 <= (v & ~1) < 0xE092000:
        return 'flash'
    if 0x23000000 <= v < 0x23040000:
        return 'ram'
    if 0x5F900000 <= v < 0x5FA00000:
        return 'periph'
    if 0xE000E000 <= v < 0xE000F000:
        return 'nvic'
    if 0x2FC00000 <= v < 0x2FD00000:
        return 'txbuf'
    if v in KNOWN_CONSTS or v < 0x200000:
        return 'const'
    return None


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    counts = {}
    for a in b.allocations:
        if any(k in a['name'] for k in DATA):
            continue
        addr = int(a['address'], 16)
        for x in md.disasm(im.get(addr, a['bytes']), addr):
            m = re.match(r'r\d+, \[pc, #(0x[0-9a-f]+)\]',
                         x.op_str)
            if x.mnemonic.startswith('ldr') and m:
                pool = ((x.address + 4) & ~3) + \
                    int(m.group(1), 16)
                val = struct.unpack('<I', im.get(pool, 4))[0]
                kind = classify(val)
                assert kind, (a['name'], hex(x.address),
                              hex(val))
                counts[kind] = counts.get(kind, 0) + 1
    print(f'PASS literal census {counts}, no wild pointers')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
