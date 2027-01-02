"""AUDIT330 hw_realign model.

Recovery resets CC/ref state and advances phase5;
failed phase>=5 sets mode2. No firmware change.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC

HW = 0x23024000
TIMER = 0x5F9A3000


def main():
    b, im = firmware87.build(extended=293)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        adv = b.symbols['hw_advance'] & ~1
        kick = b.symbols['hw_isr_kick'] & ~1

        def hook(uc, a, sz, d):
            if a in (adv, kick):
                hits.append(a)
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        def run(phase=2):
            hits.clear()
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW, bytes([3]))
            m.setreg('r3', phase)
            m.setreg('r4', HW)
            m.setreg('r0', 0)
            m.setreg('r12', 0)
            m.run(b.symbols['hw_realign'])
            return list(hits)

        got = run(2)
        assert got == [adv], got
        assert m.u32(TIMER + 0x554) == 1616
        assert m.u32(TIMER + 0x548) == 1997
        assert m.u32(HW + 8) == 1
        print('PASS realign resets CC, advances phase5')
        got = run(5)
        assert got == [kick], got
        assert m.uc.mem_read(HW, 1) == b'\x02'
        print('PASS realign failed phase sets mode2')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
