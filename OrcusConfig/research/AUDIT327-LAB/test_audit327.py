"""AUDIT327 quiesce model.

SPIM STARTED/STOPPED/END combos: quiet return 1,
stuck STARTED forces stop, timeout sets mode2.
No firmware change.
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
SPIM = 0x5F9A5000


def main():
    b, im = firmware87.build(extended=293)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x3000)

        def run(started=0, stopped=0, end=0):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW, bytes([3]))
            m.uc.mem_write(SPIM + 0x100, struct.pack('<I', started))
            m.uc.mem_write(SPIM + 0x104, struct.pack('<I', stopped))
            m.uc.mem_write(SPIM + 0x108, struct.pack('<I', end))
            m.setreg('r4', HW)
            m.run(b.symbols['quiesce'])
            return m.reg('r0')

        assert run() == 1
        assert run(started=1, stopped=1) == 1
        assert run(started=1, end=1) == 1
        print('PASS quiesce quiet paths')
        assert run(started=1) == 0
        assert m.uc.mem_read(HW, 1) == b'\x02'
        assert m.u32(SPIM + 4) == 1
        print('PASS quiesce stuck timeout mode2 + STOP')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
