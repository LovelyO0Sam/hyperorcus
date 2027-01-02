"""AUDIT308 literal constant census.

Every PC-relative literal reachable in code allocations
must classify as RAM/MMIO/NVIC/code-pointer/known
constant. Catches wrong-address constants.
No firmware change.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

KNOWN = {0x57313637, 0x015A1400, 0x80000001, 0x7A001601,
         0x001A72E0}


def classify(v):
    if v in KNOWN:
        return 'const'
    if 0x23000000 <= v < 0x23030000:
        return 'ram'
    if 0x5F900000 <= v < 0x5FA00000 or 0x2FC00000 <= v < 0x2FD00000:
        return 'mmio'
    if 0xE000E000 <= v < 0xE000F000:
        return 'nvic'
    if 0x0E060000 <= v < 0x0E090000:
        return 'code'
    return None


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    vals = {}
    for a in b.allocations:
        if a['name'].startswith(('delta_', 'tail', 'registers',
                                 'write_delta')):
            continue
        lo = int(a['address'], 16)
        hi = lo + a['bytes']
        seen, work = set(), [lo]
        while work:
            pc = work.pop()
            if pc in seen or not lo <= pc < hi:
                continue
            ins = list(md.disasm(im.get(pc, hi - pc), pc))
            if not ins:
                continue
            i = ins[0]
            seen.add(pc)
            nxt = pc + i.size
            if i.mnemonic == 'ldr' and '[pc,' in i.op_str:
                off = int(i.op_str.split('#')[1].rstrip(']'), 16)
                lit = ((pc + 4) & ~3) + off
                v = struct.unpack('<I', im.get(lit, 4))[0]
                vals.setdefault(v, []).append(a['name'])
            if i.mnemonic in ('b', 'b.w') and '#' in i.op_str:
                work.append(int(i.op_str.split('#')[1], 16) & ~1)
            elif (i.mnemonic.startswith('b')
                  or i.mnemonic in ('cbz', 'cbnz')) \
                    and '#' in i.op_str:
                work += [int(i.op_str.split('#')[1].split(',')[-1],
                             16) & ~1, nxt]
            elif i.mnemonic == 'bx' or \
                    (i.mnemonic == 'pop' and 'pc' in i.op_str):
                pass
            else:
                work.append(nxt)
    bad = {hex(v): n for v, n in vals.items()
           if classify(v) is None}
    assert not bad, bad
    print(f'PASS {len(vals)} literal constants classified')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
