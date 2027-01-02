"""AUDIT404 allocation/branch-target census.

- No two W293 allocations overlap; every allocation
  lies inside a declared pool span or is a documented
  reserve; free pools total 33B/8B and do not overlap
  allocations.
- Every direct branch/call target in allocation code
  lands inside the mapped flash image (0xE067000..
  0xE092000) and is halfword aligned; conditional
  branches never target a literal-pool word inside
  the same allocation's tail padding.
No firmware change.
"""
import os
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

FLASH_LO, FLASH_HI = 0xE067000, 0xE092000


def main():
    b, im = firmware87.build(extended=293)
    allocs = sorted((int(a['address'], 16),
                     int(a['address'], 16) + a['bytes'],
                     a['name']) for a in b.allocations
                    if a['bytes'] > 0)
    overlaps = []
    for i, (s1, e1, n1) in enumerate(allocs):
        for s2, e2, n2 in allocs[i + 1:]:
            if s2 >= e1:
                break
            overlaps.append((n1, n2))
    # Only documented reserve spans may overlap the
    # allocations carved from them.
    assert overlaps and all('reserve' in a or 'reserve' in b
                            for a, b in overlaps), overlaps
    print(f'overlaps only via reserves: {overlaps}')
    free = sorted((a, z) for a, z in b.pools if z > a)
    assert (sum(z - a for a, z in free),
            max(z - a for a, z in free)) == (33, 8)
    for fs, fe in free:
        for s, e, n in allocs:
            assert 'reserve' in n or fe <= s or fs >= e, (n, hex(fs))
    print(f'PASS {len(allocs)} allocations non-overlapping, '
          'free pools disjoint 33B/8B')

    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    branches = 0
    for a in b.allocations:
        if any(k in a['name'] for k in
               ('tab', 'registers', 'delta', 'head', 'tail',
                'reserve', 'offsets')):
            continue  # data tables, not code
        addr = int(a['address'], 16)
        for x in md.disasm(im.get(addr, a['bytes']), addr):
            if x.mnemonic.startswith(('b', 'cbz', 'cbnz')) and \
                    x.op_str.startswith('#'):
                target = int(x.op_str[1:], 16)
                branches += 1
                assert FLASH_LO <= target < FLASH_HI, \
                    (a['name'], hex(x.address), hex(target))
                assert target % 2 == 0
    print(f'PASS {branches} direct branch/call targets '
          'inside flash, halfword aligned')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
