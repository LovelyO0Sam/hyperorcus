"""AUDIT306 recursive branch-target census.

Every bl/b.w from a reachable instruction must land
on an allocation entry, except known intentional tail
entries. Data allocations (delta_*) excluded.
No firmware change.
"""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

ALLOW = {
    ('hw167_get', 'body_reserve276'),
    ('hw167_run_tail', 'hw167_okget'),
    ('hw167_get_cfg', 'hw167_okget'),
    ('hw167_b2', 'hw167_okget'),
    ('hw167_body', 'body_reserve276'),
    ('hw167_body', 'hw167_okget'),
}


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    allocs = [(int(a['address'], 16),
               int(a['address'], 16) + a['bytes'], a['name'])
              for a in b.allocations
              if not a['name'].startswith('delta_')]

    def owner(addr):
        for lo, hi, n in allocs:
            if lo <= addr < hi:
                return lo, hi, n
        return None

    bad = []
    for lo, hi, name in allocs:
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
            if i.mnemonic in ('b', 'b.w') and '#' in i.op_str:
                t = int(i.op_str.split('#')[1], 16) & ~1
                o = owner(t)
                if o and o[2] != name and t != o[0] \
                        and (name, o[2]) not in ALLOW:
                    bad.append((name, hex(pc), hex(t), o[2]))
                work.append(t)
            elif i.mnemonic == 'bl' and '#' in i.op_str:
                t = int(i.op_str.split('#')[1], 16) & ~1
                o = owner(t)
                if o and t != o[0]:
                    bad.append((name, hex(pc), hex(t), o[2]))
                work.append(nxt)
            elif (i.mnemonic.startswith('b')
                  or i.mnemonic in ('cbz', 'cbnz')) \
                    and '#' in i.op_str:
                t = int(i.op_str.split('#')[1].split(',')[-1],
                        16) & ~1
                work += [t, nxt]
            elif i.mnemonic == 'bx' or \
                    (i.mnemonic == 'pop' and 'pc' in i.op_str):
                pass
            else:
                work.append(nxt)
    assert not bad, bad
    print(f'PASS branch census over {len(allocs)} allocations, '
          'only intentional tail entries')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
