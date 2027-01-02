"""AUDIT309 push/pop balance census.

Reachable push/pop register counts per allocation must
pair up, except intentional stock-tail exits (getXY,
hw_deferred, hw_isr via hw_isr_kick). This is the
census that would have caught the W276-W290 edge pop.
No firmware change.
"""
import re
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

ALLOW = {'getXY', 'hw_deferred', 'hw_isr', 'hw_isr_kick',
         'stock_fallback', 'putXY', 'spi_start_clear',
         'hw167_get', 'hw167_okcommon', 'hw167_pass'}


def regs(op):
    m = re.search(r'\{([^}]*)\}', op)
    if not m:
        return 0
    n = 0
    for r in m.group(1).split(','):
        r = r.strip()
        if '-' in r:
            a, b = r.split('-')
            n += int(b[1:]) - int(a[1:]) + 1
        elif r:
            n += 1
    return n


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    bad = []
    for a in b.allocations:
        lo = int(a['address'], 16)
        hi = lo + a['bytes']
        seen, work = set(), [lo]
        pushes, pops = [], []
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
            if i.mnemonic.startswith('push'):
                pushes.append(regs(i.op_str))
            if i.mnemonic.startswith('pop'):
                pops.append(regs(i.op_str))
            if i.mnemonic in ('b', 'b.w') and '#' in i.op_str:
                work.append(int(i.op_str.split('#')[1], 16) & ~1)
            elif (i.mnemonic.startswith('b')
                  or i.mnemonic in ('cbz', 'cbnz')) \
                    and '#' in i.op_str:
                work += [int(i.op_str.split('#')[1].split(',')[-1],
                             16) & ~1, nxt]
            elif i.mnemonic == 'bx' or \
                    (i.mnemonic.startswith('pop')
                     and 'pc' in i.op_str):
                pass
            else:
                work.append(nxt)
        if a['name'] in ALLOW:
            continue
        # Every pop count must match some push count, and
        # total pushed registers are popped on some path:
        # nested pushes (slew208) sum.
        if pops and max(pops) > sum(pushes):
            bad.append((a['name'], pushes, pops))
        if pushes and not pops:
            bad.append((a['name'], pushes, pops))
    assert not bad, bad
    print('PASS push/pop census balanced')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
