"""AUDIT379 motion_hard exact write-sequence differential.

Hard-reset helper (watchdog.py, slim277 table loop):
record every memory write in order via hook and
compare against the transcribed sequence: SPIM stop,
event clears, NVIC disable, GPIO CS, SPIM config
table (11 pairs), 0x304/0x500 tail, event re-clear,
suppress byte HW+32=1, driver/failure bytes cleared,
stock calls 0xe08047e(7) then 0xe0804da(0x2300bb84,1),
return 1. Randomized sentinel initial state and
driver/failure pointer locations. No firmware change.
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
SPIM = 0x5F9A5000
TABLE = [(0x608, 6), (0x554, 6), (0x604, 5), (0x600, 3),
         (0x5C0, 255), (0x52C, 2), (0x5B0, 2), (0x5AC, 1),
         (0x5B8, 0), (0x740, 0), (0x708, 0)]


def expected(r6, r4):
    w = [(SPIM + 4, 1),
         (SPIM + 0x100, 0), (SPIM + 0x104, 0),
         (SPIM + 0x108, 0), (SPIM + 0x500, 0),
         (0xE000E2B4, 32), (0x5F938008, 0x80),
         (SPIM + 0x610, 0xFFFFFFFF)]
    w += [(SPIM + off, val) for off, val in TABLE]
    w += [(SPIM + 0x304, 4), (SPIM + 0x500, 7),
          (SPIM + 0x100, 0), (SPIM + 0x104, 0),
          (SPIM + 0x108, 0), (HW + 32, 1),
          (r6 + 1, 0), (r4, 0)]
    return w


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(379)
    writes = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(SPIM, 0x1000)
        m.uc.mem_map(0x5F938000, 0x1000)
        m.uc.mem_map(0xE000E000, 0x1000)
        m.stub(0xE08047E, 0)
        m.stub(0xE0804DA, 0)

        def hook(uc, access, addr, size, value, data):
            writes.append((addr, value & ((1 << (8 * size)) - 1)))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, hook)

        for trial in range(2000):
            r6 = 0x2300F000 + rng.randrange(0, 0x100, 4)
            r4 = 0x2300F200 + rng.randrange(0, 0x100, 4)
            m.uc.mem_write(SPIM, bytes(
                rng.randrange(256) for _ in range(0x800)))
            m.uc.mem_write(HW + 32, b'\xA5')
            m.uc.mem_write(r6, b'\xA5' * 4)
            m.uc.mem_write(r4, b'\xA5' * 4)
            writes.clear()
            m.calls.clear()
            rc = m.run(b.symbols['motion_hard'],
                       0, 0, 0, 0, r4, 0, r6)
            assert rc == 1
            watched = [(a, v) for a, v in writes
                       if SPIM <= a < SPIM + 0x800
                       or a in (0xE000E2B4, 0x5F938008,
                                HW + 32, r6 + 1, r4)]
            assert watched == expected(r6, r4), \
                (trial, watched)
            assert [(a, r0, r1) for a, r0, r1 in m.calls] == \
                [(0xE08047E, 7, m.calls[0][2]),
                 (0xE0804DA, 0x2300BB84, 1)]
    print('PASS 2000 motion_hard write sequences exact '
          'vs model (order+values+calls+rc)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
