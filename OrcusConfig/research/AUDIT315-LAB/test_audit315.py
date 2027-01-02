"""AUDIT315 hw_advance DMA/publish invariants.

All phases x lift: DMA descriptor inside 32B buffer,
length 1..7, phase byte bounded. No firmware change.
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
SPIM = 0x5F9A5000
BXLR = struct.pack('<H', 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x3000)
        m.uc.mem_map(0x5F938000, 0x1000)
        for sym in ('deadline290', 'slew208'):
            m.uc.mem_write(b.symbols[sym] & ~1, BXLR)
        kick = b.symbols['hw_isr_kick'] & ~1
        m.uc.hook_add(UC_HOOK_CODE,
                      lambda uc, a, sz, d:
                      uc.reg_write(UC_ARM_REG_PC, m.stop)
                      if a == kick else None)
        for phase in range(8):
            for lift in (0, 1):
                m.uc.mem_write(HW, bytes(256))
                m.uc.mem_write(HW + 106, bytes([lift]))
                m.uc.mem_write(HW + 16, struct.pack('<I', 1234))
                m.setreg('r1', SPIM)
                m.setreg('r3', phase)
                m.setreg('r4', HW)
                # advance exits via kick bx lr; stack pop in
                # kick stubbed out, lr is harness stop.
                m.run(b.symbols['hw_advance'])
                ptr = m.u32(SPIM + 0x73C)
                length = m.u32(SPIM + 0x740)
                assert 0x2FC0E800 <= ptr, (phase, hex(ptr))
                assert ptr + length <= 0x2FC0E800 + 32, \
                    (phase, hex(ptr), length)
                assert 1 <= length <= 7, (phase, length)
                assert m.uc.mem_read(HW + 1, 1)[0] <= 6
        print('PASS advance DMA descriptor all phases x lift')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
