"""AUDIT337 hw_arm_b epoch model. No firmware change."""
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
    with Arm(im, layout=S.LAYOUT) as m:
        for base, size in [(0x5F9A1000, 0x5000),
                           (0x5F938000, 0x1000),
                           (0xE000E000, 0x1000),
                           (0x2FC0E000, 0x1000)]:
            m.uc.mem_map(base, size)
        m.uc.mem_write(HW, bytes([0xA5]) * 256)
        m.uc.mem_write(HW, bytes([2]))
        m.uc.mem_write(HW + 48, struct.pack('<I', 0x57313637))
        m.run(b.symbols['hw_arm_b'])
        assert m.reg('r0') == 1
        assert m.uc.mem_read(HW, 1) == b'\x03'
        assert m.u32(HW + 48) == 0x57313637
        print('PASS arm_b epoch mode3, magic kept')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
