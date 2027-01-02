"""AUDIT305 slew208 commit invariant model.

Crafted accepted wired reference: CC5 commit is
1997 in deadzone, 1991 earlier, 2003 later; lift and
invalid stamps commit neutral 1997. No firmware change.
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
GRTC = 0x5F99C770
CC5 = 0x5F9A3548


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F99C000, 0x1000)
        m.uc.mem_map(0x5F9A3000, 0x1000)

        def run(err=20, lift=0, stamp=100, valid=1,
                transport=0, phase=20):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 56, struct.pack('<II', stamp, 200))
            m.uc.mem_write(HW + 38, bytes([valid]))
            m.uc.mem_write(HW + 106, bytes([lift]))
            m.uc.mem_write(HW + 125, bytes([phase]))
            end = 1000000 - 6  # GRTC - ((200-100)+8)>>4
            m.uc.mem_write(HW + 20, struct.pack('<I', end - 100))
            m.uc.mem_write(HW + 24, struct.pack('<I', end - err))
            m.uc.mem_write(0x2300E707, bytes([transport]))
            m.uc.mem_write(0x2300E70C, bytes([transport]))
            m.uc.mem_write(GRTC, struct.pack('<II', 1000000, 0))
            m.uc.mem_write(CC5, struct.pack('<I', 0))
            m.uc.mem_write(TIMER + 0x554, struct.pack('<I', 200))
            m.setreg('r4', HW)
            m.run(b.symbols['slew208'])
            return m.u32(CC5), m.u32(HW + 96)

        # err-phase mod125: 0 deadzone, +30 later, -10 earlier
        assert run(err=20)[0] == 1997
        assert run(err=22)[0] == 1997
        assert run(err=50)[0] == 1991   # diff 30 <=62 earlier
        assert run(err=110)[0] == 2003  # diff 90 >62 later
        print('PASS deadzone/earlier/later CC5 commits')
        cc, close = run(err=50)
        assert close == 1
        print('PASS accepted reference bumps close counter')
        assert run(lift=1)[0] == 1997
        assert run(stamp=10)[0] == 1997
        assert run(stamp=600)[0] == 1997
        assert run(valid=0)[0] == 1997
        print('PASS lift/invalid stamp/no-ref commit neutral')
        for err in range(0, 260, 7):
            assert run(err=err)[0] in (1991, 1997, 2003), err
        print('PASS CC5 always in {1991,1997,2003} err sweep')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
