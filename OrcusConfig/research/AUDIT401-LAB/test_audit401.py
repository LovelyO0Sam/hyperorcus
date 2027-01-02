"""AUDIT401 small-stub exact differentials.

block: 0x2300E04C := 0x80, r3 = [r0+9] word-ish load
(ldr.w r3,[r0,#9]), other regs preserved.
clear: 0x2300E04C := 0, r0=91, r1=64 (axis write
setup), r3=0.
boot: r6=r7=0, 0x2300E04C := 0.
pend418: NVIC ISPR 0xE000E234 := 4, r0=4.
abort263/stock_end/deadline256: bx lr no-ops,
registers/memory untouched.
hw_isr_kick: calls stock 0xE075880 then 0xE0753C0,
pops r0-r6,pc from stack.
No firmware change.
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

FLAG = 0x2300E04C
BUF = 0x23024100


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(401)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE000E000, 0x1000)
        m.uc.mem_map(0xE0700000, 0x100000)
        for trial in range(3000):
            data = rng.randbytes(32)
            m.uc.mem_write(BUF, data)
            m.uc.mem_write(FLAG, b'\xEE')
            rc = m.run(b.symbols['block'], BUF)
            assert m.byte(FLAG) == 0x80
            assert m.reg('r3') == struct.unpack(
                '<I', data[9:13])[0], trial
            m.uc.mem_write(FLAG, b'\xEE')
            m.run(b.symbols['clear'])
            assert m.byte(FLAG) == 0
            assert (m.reg('r0'), m.reg('r1'),
                    m.reg('r3')) == (91, 64, 0)
            m.uc.mem_write(FLAG, b'\xEE')
            m.setreg('r6', 0xDEADBEEF)
            m.setreg('r7', 0x12345678)
            m.run(b.symbols['boot'])
            assert m.byte(FLAG) == 0
            assert (m.reg('r6'), m.reg('r7')) == (0, 0)
            m.put32(0xE000E234, 0xA5A5A5A5)
            m.run(b.symbols['pend418'])
            assert m.u32(0xE000E234) == 4 and m.reg('r0') == 4
        print('PASS 3000 block/clear/boot/pend418 exact')
        for name in ('abort263', 'stock_end', 'deadline256'):
            for trial in range(100):
                regs = [rng.randrange(1 << 32) for _ in range(8)]
                for i, v in enumerate(regs):
                    m.setreg(f'r{i}', v)
                m.uc.mem_write(BUF, b'\xA5' * 32)
                rc = m.run(b.symbols[name], regs[0])
                assert rc == regs[0]
                assert [m.reg(f'r{i}') for i in range(8)] == regs
                assert bytes(m.uc.mem_read(BUF, 32)) == \
                    b'\xA5' * 32
        print('PASS abort263/stock_end/deadline256 no-ops')
        seq = []
        for addr, name in ((0xE075880, 'a'), (0xE0753C0, 'b')):
            m.uc.mem_write(addr, bytes.fromhex('7047'))
            m.stub(addr, effect=lambda mach, n=name:
                   seq.append(n) or 0)
        # hw_isr_kick pops r0-r6,pc from the ISR frame.
        frame = list(range(0x10, 0x17)) + [m.stop | 1]
        m.uc.mem_write(S.LAYOUT.stack,
                       struct.pack('<8I', *frame))
        rc = m.run(b.symbols['hw_isr_kick'])
        assert seq == ['a', 'b'], seq
        assert rc == 0x10
        assert [m.reg(f'r{i}') for i in range(7)] == \
            list(range(0x10, 0x17))
        print('PASS hw_isr_kick stock call order')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
