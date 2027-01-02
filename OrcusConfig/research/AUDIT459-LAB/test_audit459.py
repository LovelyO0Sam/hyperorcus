"""AUDIT459 nested hw_advance reachability, offline re-proof.

AUDIT450 censused nested-advance tearing and
noted ISR-side callers only. This re-proves
reachability offline on W293:
- whole-image BL/B.W/B encoding scan: exactly 6
  branches into hw_advance/hw_realign/hw_isr_p3,
  all inside hw_isr/hw_realign/hw_isr_p3; no
  stock or hw_deferred branch enters the path
- no aligned function pointer to hw_advance/
  hw_realign/hw_isr_p3 anywhere in the image;
  hw_isr pointer only in the IRQ421 vector slot,
  hw_deferred only in IRQ418
- patched code sets IPR421=0x20 in hw_arm_b and
  restores the saved byte in hw_stop_b; the only
  NVIC priority literal in allocations is
  0xE000E5A5 (IPR421)
NVIC cannot preempt IRQ421 with itself (pend
tail-chains after exit), so nested advance
needs a higher-priority handler branching into
the path -- none exists in the image. Residual:
stock priorities (incl. IPR418) and runtime
mask state are a hardware-record item, and
arithmetically computed entry has no evidence.
No firmware change; recorded, not hard-fixed.
"""
import os
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free),
            max(n for _, n in free)) == (33, 8)
    targets = {b.symbols[n] & ~1: n for n in
               ('hw_advance', 'hw_realign', 'hw_isr_p3')}
    ranges = [(int(a['address'], 16),
               int(a['address'], 16) + a['bytes'],
               a['name']) for a in b.allocations]

    def owner(a):
        for s, e, n in ranges:
            if s <= a < e:
                return n
        return 'stock/data'

    mem = im.mem
    hits = []
    for a in sorted(mem):
        if a & 1 or not all(a + j in mem for j in range(4)):
            continue
        hw1 = mem[a] | mem[a + 1] << 8
        hw2 = mem[a + 2] | mem[a + 3] << 8
        if hw1 & 0xF800 == 0xF000 and \
                hw2 & 0xD000 in (0xD000, 0x9000):
            s = (hw1 >> 10) & 1
            j1, j2 = (hw2 >> 13) & 1, (hw2 >> 11) & 1
            imm = (s << 24) | ((1 - (j1 ^ s)) << 23) \
                | ((1 - (j2 ^ s)) << 22) \
                | ((hw1 & 0x3FF) << 12) | ((hw2 & 0x7FF) << 1)
            if s:
                imm -= 1 << 25
            t = (a + 4 + imm) & ~1
            if t in targets:
                hits.append((owner(a), targets[t]))
        if hw1 & 0xF800 == 0xE000:
            imm = (hw1 & 0x7FF) << 1
            if imm & 0x800:
                imm -= 0x1000
            t = (a + 4 + imm) & ~1
            if t in targets:
                hits.append((owner(a), targets[t]))
    assert sorted(hits) == sorted([
        ('hw_realign', 'hw_advance'),
        ('hw_isr_p3', 'hw_advance'),
        ('hw_isr', 'hw_realign'), ('hw_isr', 'hw_realign'),
        ('hw_isr', 'hw_isr_p3'), ('hw_isr', 'hw_advance'),
    ]), hits
    print('PASS whole-image branch census: 6 entries, '
          'ISR path only')

    def ptrs(name):
        want = (b.symbols[name] & ~1) | 1
        out = []
        for a in sorted(mem):
            if a % 4 or not all(a + j in mem
                                for j in range(4)):
                continue
            v = struct.unpack(
                '<I', bytes(mem[a + j] for j in range(4)))[0]
            if v == want:
                out.append(a)
        return out

    for name in ('hw_advance', 'hw_realign', 'hw_isr_p3'):
        assert ptrs(name) == [], name
    assert ptrs('hw_isr') == [im.base + (16 + 421) * 4]
    assert ptrs('hw_deferred') == [im.base + (16 + 418) * 4]
    print('PASS pointer census: hw_isr=IRQ421, '
          'hw_deferred=IRQ418, no advance pointers')

    ipr = set()
    for al in b.allocations:
        a0, n0 = int(al['address'], 16), al['bytes']
        data = im.get(a0, n0)
        for off in range(0, len(data) - 3, 2):
            v = struct.unpack_from('<I', data, off)[0]
            if 0xE000E400 <= v < 0xE000E800:
                ipr.add((al['name'], v))
    assert ipr == {('hw_arm_b', 0xE000E5A5),
                   ('hw_stop_b', 0xE000E5A5)}, ipr
    print('PASS NVIC priority literal census: IPR421 '
          'only (hw_arm_b sets 0x20, hw_stop_b restores)')
    print('pools 33B/8B unchanged; stock priorities/'
          'mask state remain a hardware-record item')


if __name__ == '__main__':
    main()
