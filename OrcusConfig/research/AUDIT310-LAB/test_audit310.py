"""AUDIT310 primask save/restore census.

Every mrs primask must pair with cpsid and msr
primask of the same register in the same allocation.
This is the census that would have caught the W292
delivery msr-without-mrs. No firmware change.
"""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    bad = []
    for a in b.allocations:
        lo = int(a['address'], 16)
        hi = lo + a['bytes']
        mrs, msr, cpsid = [], [], 0
        for i in md.disasm(im.get(lo, hi - lo), lo):
            if i.mnemonic == 'mrs' and 'primask' in i.op_str:
                mrs.append(i.op_str.split(',')[0].strip())
            if i.mnemonic == 'msr' and i.op_str.startswith('primask'):
                msr.append(i.op_str.split(',')[1].strip())
            if i.mnemonic == 'cpsid':
                cpsid += 1
        if mrs or msr:
            if not mrs or not msr or set(msr) != set(mrs) \
                    or cpsid < len(mrs):
                bad.append((a['name'], mrs, msr, cpsid))
    assert not bad, bad
    print('PASS primask mrs/cpsid/msr same-register pairing')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
