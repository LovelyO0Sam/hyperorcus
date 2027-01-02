"""AUDIT317 arm_a gate matrix.

Magic/mode/profile-channel gates reject with status
byte set, never reach sync_enter. No firmware change.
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


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x3000)
        m.uc.mem_map(0x5F938000, 0x1000)

        def run(magic=0x57313637, mode=0, chan=1, ready=1,
                busy=0):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', magic))
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(0x2300E1EC, bytes([busy, 0, chan]))
            m.uc.mem_write(0x2300F37D, bytes([ready]))
            m.run(b.symbols['hw_arm_a'])
            return m.reg('r0'), m.uc.mem_read(HW + 3, 1)[0]

        for kw in (dict(magic=0), dict(mode=3), dict(chan=0),
                   dict(chan=2), dict(ready=0)):
            rc, status = run(**kw)
            assert rc == 0 and status == 1, (kw, rc, status)
        print('PASS arm_a magic/mode/channel/ready gates')
        rc, status = run(busy=1)
        assert rc == 0 and status == 0x17, (rc, status)
        print('PASS arm_a busy gate status 0x17')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
