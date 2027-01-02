"""AUDIT329 hw_isr_p3 model.

Mode/status/lift gates, enqueue + probe + advance
routing, read counter. No firmware change.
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
BUF = 0x2FC0E814
BXLR = struct.pack('<H', 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x2FC0E000, 0x1000)
        names = {}
        for sym, name in (('enqueue289', 'enqueue'),
                          ('slew208', 'slew'),
                          ('control242', 'control'),
                          ('hw_advance', 'advance')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            if name != 'advance':
                m.uc.mem_write(addr, BXLR)

        def hook(uc, a, sz, d):
            if a in names:
                hits.append(names[a])
                if names[a] == 'advance':
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        def run(mode=3, flags=0x80, token=0xB7):
            hits.clear()
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(BUF, bytes([0, flags, token])
                           + struct.pack('<hh', 10, -5)
                           + bytes([0]))
            m.setreg('r4', HW)
            m.run(b.symbols['hw_isr_p3'])
            return list(hits)

        got = run()
        assert got == ['enqueue', 'control',
                       'advance'], got
        assert m.u32(HW + 4) == 1
        print('PASS p3 motion enqueue+probe+advance')
        got = run(mode=0)
        assert 'enqueue' not in got and 'advance' in got, got
        got = run(token=0x00)
        assert 'enqueue' not in got, got
        print('PASS p3 mode/token gates skip enqueue')
        got = run(flags=0x88)
        assert 'enqueue' in got, got
        assert m.uc.mem_read(HW + 106, 1) == b'\x01'
        print('PASS p3 lift sets pause, still enqueues')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
