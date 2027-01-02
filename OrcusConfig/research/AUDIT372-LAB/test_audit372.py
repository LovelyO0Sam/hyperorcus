"""AUDIT372 hw_realign exact Unicorn differential.

AUDIT330 checked realign routing cases. This test
compares full HW, sentinel TIMER/SPIM windows, tail
(advance phase5 vs kick) against a model over random
entry phase, r0/r12 diagnostic values and garbage HW:

- TIMER+0xd4=0, HW+122=0, HW+84..87=0
- CC reset TIMER+0x540=32/+0x544=800, HW+80..83=0
  (HW+76 release count deliberately preserved)
- capture/compare TIMER+0x554=1616/+0x548=1997
- HW+36..38 zeroed, fault record HW+28 =
  r12 | r0<<8 | phase<<16, TIMER+4=1, HW+8++ wrap
- phase<5: tail advance with r3=5
- phase>=5: SPIM event regs cleared, SPIM+0x308=
  0xffffffff, mode HW+0=2, tail kick
advance/kick are hook-stop tails. No firmware change.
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
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R3

HW = 0x23024000
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000


def model(hw, phase, r0, r12):
    timer = {0xD4: 0, 0x540: 32, 0x544: 800,
             0x554: 1616, 0x548: 1997, 4: 1}
    spim = {}
    hw[122] = 0
    struct.pack_into('<I', hw, 84, 0)
    struct.pack_into('<I', hw, 80, 0)
    hw[38] = 0
    struct.pack_into('<H', hw, 36, 0)
    struct.pack_into('<I', hw, 28,
                     (r12 | r0 << 8 | phase << 16) & 0xFFFFFFFF)
    struct.pack_into('<I', hw, 8,
                     (struct.unpack_from('<I', hw, 8)[0] + 1)
                     & 0xFFFFFFFF)
    if phase < 5:
        return ('advance', 5), timer, spim
    spim = {0x108: 0, 0x104: 0, 0x100: 0, 0x308: 0xFFFFFFFF}
    hw[0] = 2
    return ('kick', phase), timer, spim


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(372)
    tail = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        names = {b.symbols[s] & ~1: n for s, n in
                 (('hw_advance', 'advance'),
                  ('hw_isr_kick', 'kick'))}

        def hook(uc, a, sz, d):
            if a in names:
                tail.append((names[a],
                             uc.reg_read(UC_ARM_REG_R3)))
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(30000):
            phase = rng.choice([0, 1, 2, 3, 4, 5, 6, 255])
            r0 = rng.choice([0, 2, 7, 0x12345678])
            r12 = rng.choice([0, 2, 7, 0x9ABCDEF0])
            hw = bytearray(rng.randrange(256) for _ in range(256))
            struct.pack_into('<I', hw, 8,
                             rng.choice([0, 0xFFFFFFFF]))
            want_hw = bytearray(hw)
            want_tail, timer, spim = model(want_hw, phase,
                                           r0, r12)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(TIMER, b'\xA5' * 0x800)
            m.uc.mem_write(SPIM, b'\xA5' * 0x800)
            tail.clear()
            m.setreg('r0', r0)
            m.setreg('r3', phase)
            m.setreg('r4', HW)
            m.setreg('r12', r12)
            m.run(b.symbols['hw_realign'])
            assert tail == [want_tail], (trial, phase, tail)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw)
            for base, writes in ((TIMER, timer), (SPIM, spim)):
                got = bytearray(m.uc.mem_read(base, 0x800))
                want = bytearray(b'\xA5' * 0x800)
                for off, val in writes.items():
                    struct.pack_into('<I', want, off, val)
                assert got == want, (trial, phase, hex(base))
    print('PASS 30000 hw_realign invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
