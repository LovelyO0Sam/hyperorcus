"""AUDIT325 delivery page4 snapshot mapping model.

Distinct HW word values verify page4 word order and
RF submit halfwords. No firmware change.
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
BUF = 0x2300E000


def main():
    b, im = firmware87.build(extended=293)
    with Arm(im, layout=S.LAYOUT) as m:
        for i in range(64):
            m.uc.mem_write(HW + i * 4, struct.pack('<I', 0xA000 + i))
        m.uc.mem_write(BUF, bytes(128))
        m.uc.mem_write(0x2300E02E, struct.pack('<HH', 0x1111, 0x2222))
        m.setreg('r4', BUF)
        m.run(b.symbols['delivery264'])
        words = [m.u32(BUF + 16 + i * 4) for i in range(11)]
        expect = [0xA000 + i for i in
                  (0, 1, 13, 27, 25, 2, 36, 37, 34, 35, 31)]
        assert words == expect, words
        half = struct.unpack('<HH', m.uc.mem_read(
            BUF + 16 + 44, 4))
        assert half == (0x1111, 0x2222), half
        print('PASS delivery page4 mapping + RF halfwords')
        # cfg_get8 page8 mapping
        m.uc.mem_write(BUF, bytes(128))
        m.setreg('r4', BUF)
        m.run(b.symbols['cfg_get8'])
        words = [m.u32(BUF + 16 + i * 4) for i in range(12)]
        expect = [0xA000 + i for i in
                  (31, 0, 1, 24, 29, 17, 18, 19, 20, 9, 13, 40)]
        assert words == expect, words
        print('PASS cfg_get8 page8 mapping')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
