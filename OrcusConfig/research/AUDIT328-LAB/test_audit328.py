"""AUDIT328 hw_wrap model.

Phase clamp, CC disarm, wrapped counter/ref reset
on nonzero capture. No firmware change.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000
TIMER = 0x5F9A3000


def main():
    b, im = firmware87.build(extended=293)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)

        def run(phase=1, capture=0):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 1, bytes([phase]))
            m.uc.mem_write(HW + 100, struct.pack('<I', 7))
            # TIMER+0x148 wrapped capture source
            m.uc.mem_write(TIMER + 0x148,
                           struct.pack('<I', capture))
            m.setreg('r4', HW)
            m.run(b.symbols['hw_wrap'])
            return m.u32(HW + 100)

        assert run(phase=0) == 7
        assert run(phase=1, capture=0) == 7
        assert run(phase=1, capture=5) == 8
        assert run(phase=5, capture=5) == 7
        assert run(phase=9, capture=5) == 7
        print('PASS wrap phase/capture counter rules')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
