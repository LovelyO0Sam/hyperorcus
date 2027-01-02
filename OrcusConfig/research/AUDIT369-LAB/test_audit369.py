"""AUDIT369 hw_wrap exact Unicorn differential.

AUDIT328 modelled hw_wrap invariants; AUDIT364/368
stubbed it. This test compares full HW, sentinel
TIMER window and exit r6 (the sticky value the guard
later consumes as its wrapped input) against a model
over random phase byte 0..255, sticky register value
and garbage HW:

- phase 0 fast path: CC base and sticky cleared,
  TIMER+0x540=32, r6 untouched, HW untouched
- phase>=1: publisher for clamped phase
  min(phase,5) disarmed at TIMER+0x1c0+route[p],
  sticky read into r6 and cleared; if sticky set
  and clamped phase != 5, probe endpoint invalidated
  (HW+40, HW+64..67, HW+122, HW+36..39 zeroed) and
  wrap counter HW+100 incremented (u32 wrap)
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

HW = 0x23024000
TIMER = 0x5F9A3000
ROUTE = [0, 4, 16, 12, 20, 0, 0, 0]


def model(hw, sticky, r6_in):
    phase = hw[1]
    w = {}
    if phase == 0:
        w[0x1C0] = 0
        w[0x148] = 0
        w[0x540] = 32  # (TIMER+0x148)+0x3f8
        return r6_in, w
    p = min(phase, 5)
    w[0x1C0 + ROUTE[p]] = 0
    w[0x148] = 0
    if sticky and p != 5:
        hw[40] = 0
        struct.pack_into('<I', hw, 64, 0)
        hw[122] = 0
        struct.pack_into('<I', hw, 36, 0)
        struct.pack_into('<I', hw, 100,
                         (struct.unpack_from('<I', hw, 100)[0]
                          + 1) & 0xFFFFFFFF)
    return sticky, w


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(369)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)
        for trial in range(30000):
            hw = bytearray(rng.randrange(256) for _ in range(256))
            hw[1] = rng.choice([0, 1, 2, 3, 4, 5, 6, 7, 255])
            struct.pack_into('<I', hw, 100,
                             rng.choice([0, 0xFFFFFFFF]))
            sticky = rng.choice([0, 0, 1, 0xFFFFFFFF])
            r6_in = rng.choice([0, 1, 0xDEADBEEF])
            want_hw = bytearray(hw)
            want_r6, writes = model(want_hw, sticky, r6_in)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(TIMER, b'\xA5' * 0x600)
            m.uc.mem_write(TIMER + 0x148,
                           struct.pack('<I', sticky))
            m.setreg('r4', HW)
            m.setreg('r6', r6_in)
            m.run(b.symbols['hw_wrap'])
            assert m.reg('r6') == want_r6, (trial, hw[1])
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw)
            got = bytearray(m.uc.mem_read(TIMER, 0x600))
            want = bytearray(b'\xA5' * 0x600)
            struct.pack_into('<I', want, 0x148, sticky)
            for off, val in writes.items():
                struct.pack_into('<I', want, off, val)
            assert got == want, (trial, hw[1], sticky)
    print('PASS 30000 hw_wrap invocations exact vs model '
          '(incl. exit r6 sticky)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
