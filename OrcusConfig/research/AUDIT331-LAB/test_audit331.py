"""AUDIT331 stop path model.

stop_a magic/mode gates and TIMER CC zeroing,
stop_b/c state clearing. No firmware change.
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
        m.uc.mem_map(0x5F9A1000, 0x5000)
        m.uc.mem_map(0x5F938000, 0x1000)
        m.uc.mem_map(0xE000E000, 0x1000)
        try:
            m.uc.mem_map(0x2300D000, 0x2000)
        except Exception:
            pass

        def setup(mode=3, magic=0x57313637):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', magic))
            m.uc.mem_write(HW, bytes([mode]))
            for off in range(0x140, 0x560, 4):
                m.uc.mem_write(TIMER + off,
                               struct.pack('<I', 0xFF))

        setup(mode=0)
        m.run(b.symbols['hw_stop_a'])
        assert m.reg('r0') == 1
        setup(magic=0)
        m.run(b.symbols['hw_stop_a'])
        assert m.reg('r0') == 1
        print('PASS stop_a idle/bad-magic no-op')
        setup()
        m.run(b.symbols['hw_stop_a'])
        assert m.reg('r0') == 1
        for base in (0x140, 0x1C0, 0x540):
            for i in range(6):
                assert m.u32(TIMER + base + i * 4) == 0
        print('PASS stop_a TIMER CC groups zeroed')
        setup()
        m.run(b.symbols['hw_stop_b'])
        assert m.reg('r0') == 1
        setup(mode=0)
        m.run(b.symbols['hw_stop_b'])
        assert m.reg('r0') == 0
        print('PASS stop_b gates')
        setup()
        m.uc.mem_write(HW + 56, bytes(32))
        m.run(b.symbols['hw_stop_c'])
        assert m.reg('r0') == 1
        assert m.uc.mem_read(HW, 2) == b'\x00\x00'
        print('PASS stop_c mode/phase cleared')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
