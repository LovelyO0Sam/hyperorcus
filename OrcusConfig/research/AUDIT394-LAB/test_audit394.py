"""AUDIT394 hw_stop_a/hw_stop_b exact differentials.

stop_a: magic/mode gates (no magic or mode0 -> rc1,
no writes); else TIMER stop, quiesce (stub rc):
quiesce rc0 -> rc0 immediately (timeout retains
state); quiesce rc1 -> TIMER/SPIM teardown zero
sequence, rc1. Write order exact.

stop_b: magic/mode gates (no magic or mode0 -> rc0,
no writes); else TIMER2 stop, SPI END IPR restore
from HW+0x69 top bits, HW+0x68=0, SPIM descriptor
zero, event clears, INTENCLR, stop_b2 tail rc1.
Write order exact (stop_b2 real, included).
No firmware change.
"""
import os
import random
import struct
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
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000
TIMER2 = SPIM - 0x3000
IPR = 0xE000E5A5
MAGIC = 0x57313637


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(394)
    writes = []
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (TIMER, SPIM, TIMER2, 0xE000E000):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass

        def hook(uc, access, addr, size, value, data):
            writes.append((addr, value & ((1 << (8 * size)) - 1)))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, hook)

        def watched():
            return [(a, v) for a, v in writes
                    if TIMER <= a < TIMER + 0x600
                    or SPIM <= a < SPIM + 0x800
                    or TIMER2 <= a < TIMER2 + 0x100
                    or a in (IPR, HW + 0x68)]

        def setup(magic, mode, hw69=0):
            m.uc.mem_write(HW, bytes(256))
            m.put32(HW + 0x30, magic)
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(HW + 0x69, bytes([hw69]))
            for base, n in ((TIMER, 0x600), (SPIM, 0x800),
                            (TIMER2, 0x100)):
                m.uc.mem_write(base, b'\xA5' * n)
            writes.clear()

        for trial in range(5000):
            magic = rng.choice([MAGIC, MAGIC, 0, 0xDEADBEEF])
            mode = rng.choice([0, 1, 2, 3])
            qrc = rng.choice([0, 1])
            setup(magic, mode)
            m.stub(b.symbols['quiesce'] & ~1, qrc)
            rc = m.run(b.symbols['hw_stop_a'])
            want = []
            if magic == MAGIC and mode:
                want = [(TIMER + 4, 1)]
                if qrc:
                    want += [(TIMER + 0x200, 0),
                             (TIMER + 0x308, 0xFFFFFFFF),
                             (TIMER + 0x0C, 1),
                             (TIMER + 0xD4, 0),
                             (SPIM + 0x188, 0),
                             (TIMER + 0xC0, 0),
                             (TIMER + 0xC4, 0),
                             (TIMER + 0x508, 0),
                             (TIMER + 0x510, 0)]
                    for off in (0x140, 0x1C0, 0x540):
                        want += [(TIMER + off + 4 * i, 0)
                                 for i in range(6)]
            want_rc = 0 if (magic == MAGIC and mode and not qrc) else 1
            assert rc == want_rc, (trial, magic, mode, qrc)
            assert watched() == want, (trial, magic, mode,
                                       qrc, watched())
        print('PASS 5000 hw_stop_a invocations exact vs model')

        for trial in range(5000):
            magic = rng.choice([MAGIC, MAGIC, 0, 0xDEADBEEF])
            mode = rng.choice([0, 1, 2, 3])
            hw69 = rng.randrange(256)
            setup(magic, mode, hw69)
            rc = m.run(b.symbols['hw_stop_b'])
            want = []
            want_rc = 0
            if magic == MAGIC and mode:
                want_rc = 1
                want = [(TIMER2 + 4, 1), (IPR, hw69 & 0xE0),
                        (HW + 0x68, 0), (SPIM + 0x8C, 0),
                        (SPIM + 0x90, 0), (SPIM + 4, 1),
                        (SPIM + 0x100, 0),
                        (SPIM + 0x104, 0), (SPIM + 0x108, 0),
                        (SPIM + 0x500, 0),
                        (SPIM + 0x610, 0xFFFFFFFF),
                        (SPIM + 0x740, 0), (SPIM + 0x708, 0),
                        (SPIM + 0x304, 4), (SPIM + 0x500, 7),
                        (SPIM + 0x100, 0), (SPIM + 0x104, 0),
                        (SPIM + 0x108, 0)]
            assert rc == want_rc, (trial, magic, mode, rc)
            assert watched() == want, (trial, magic, mode,
                                       watched())
        print('PASS 5000 hw_stop_b invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
