"""AUDIT387 hw_arm_a2 exact Unicorn differential.

Busy-claim + SPIM init: random busy byte and sentinel
peripheral windows; compare rc, write sequence and
HW fault byte against a model:

- busy (0x2300e1ec nonzero): clear 0x2300df78 word,
  rc 0, no peripheral writes
- free: claim busy=1, GPIO CS raise, SPIM stop,
  event clears, SPIM+0x500 0->7, +0x610=0xffffffff,
  event re-clear, HW+3=0x11, rc 1
Write order recorded via hook (stack excluded).
No firmware change.
"""
import os
import random
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from pair import Arm, S
from unicorn import UC_HOOK_MEM_WRITE

HW = 0x23024000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
BUSY = 0x2300E1EC
DF78 = 0x2300DF78


def expected(busy):
    if busy:
        return 0, [(DF78, 0)]
    w = [(BUSY, 1), (GPIO + 4, 0x80), (SPIM + 4, 1),
         (SPIM + 0x100, 0), (SPIM + 0x104, 0),
         (SPIM + 0x108, 0), (SPIM + 0x500, 0),
         (SPIM + 0x610, 0xFFFFFFFF), (SPIM + 0x500, 7),
         (SPIM + 0x100, 0), (SPIM + 0x104, 0),
         (SPIM + 0x108, 0), (HW + 3, 0x11)]
    return 1, w


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(387)
    writes = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(SPIM, 0x1000)
        m.uc.mem_map(GPIO, 0x1000)

        def hook(uc, access, addr, size, value, data):
            writes.append((addr, value & ((1 << (8 * size)) - 1)))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, hook)

        for trial in range(5000):
            busy = rng.choice([0, 0, 1, 255])
            want_rc, want_w = expected(busy)
            m.uc.mem_write(SPIM, b'\xA5' * 0x800)
            m.uc.mem_write(GPIO, b'\xA5' * 0x100)
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(BUSY, bytes([busy]))
            m.put32(DF78, 0xA5A5A5A5)
            writes.clear()
            rc = m.run(b.symbols['hw_arm_a2'])
            watched = [(a, v) for a, v in writes
                       if SPIM <= a < SPIM + 0x800
                       or GPIO <= a < GPIO + 0x100
                       or a in (BUSY, DF78, HW + 3)]
            assert rc == want_rc, (trial, busy, rc)
            assert watched == want_w, (trial, busy, watched)
    print('PASS 5000 hw_arm_a2 invocations exact vs model '
          '(busy claim + SPIM init write order)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
