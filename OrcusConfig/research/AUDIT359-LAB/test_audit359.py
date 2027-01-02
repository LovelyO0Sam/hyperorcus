"""AUDIT359 cold-boot garbage-RAM randomized scan.

hw_init over random garbage patterns and all selectors:
only selector 2 initializes (208B zeroed except magic +
INIT config), every other selector leaves HW untouched.
arm_a over random mode/magic: rejects unless mode 0 and
magic exact, writing only the status byte.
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
MAGIC = 0x57313637


def main():
    b, im = firmware87.build(extended=293)
    rng = random.Random(359)
    with Arm(im, layout=S.LAYOUT) as m:
        for base, size in ((0x5F900000, 0x100000),
                           (0x2FC0E000, 0x10000),
                           (0xE000E000, 0x10000)):
            try:
                m.uc.mem_map(base, size)
            except Exception:
                pass
        m.stub(0xE0745E4, 0)
        m.stub(b.symbols['legacy_load'] & ~1, 0)
        for _ in range(400):
            garbage = bytes(rng.randrange(256)
                            for _ in range(256))
            sel = rng.choice([2, 2, rng.randrange(256)])
            m.uc.mem_write(HW, garbage)
            m.run(b.symbols['hw_init'], sel)
            got = bytes(m.uc.mem_read(HW, 256))
            if sel == 2:
                nz = {i for i, v in enumerate(got[:208]) if v}
                assert nz == {48, 49, 50, 51, 125, 126, 127}, nz
                assert m.u32(HW + 48) == MAGIC
                assert m.u32(HW + 124) == 0x015A1400
                assert got[208:] == garbage[208:]
            else:
                assert got == garbage, sel
        print('PASS 400 hw_init garbage cases: selector2 only')
        for _ in range(400):
            garbage = bytes(rng.randrange(256)
                            for _ in range(256))
            m.uc.mem_write(HW, garbage)
            mode = rng.choice([0, 0, rng.randrange(256)])
            magic = rng.choice([MAGIC, rng.randrange(1 << 32)])
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(HW + 48, struct.pack('<I', magic))
            m.run(b.symbols['hw_arm_a'])
            if mode or magic != MAGIC:
                assert m.reg('r0') == 0 and m.byte(HW + 3) == 1
                # Only status byte HW+3 may change.
                got = bytearray(m.uc.mem_read(HW, 256))
                want = bytearray(garbage)
                want[0] = mode
                want[48:52] = struct.pack('<I', magic)
                got[3] = want[3]
                assert bytes(got) == bytes(want)
        print('PASS 400 arm_a garbage cases: mode/magic gate, '
              'status-byte-only on reject')


if __name__ == '__main__':
    main()
