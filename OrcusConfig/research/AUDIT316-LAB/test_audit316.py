"""AUDIT316 hw_isr event matrix.

Magic/mode gates, END vs STOPPED vs forced-stop
routing with handler stubs. No firmware change.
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
SPIM = 0x5F9A5000
BXLR = struct.pack('<H', 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x3000)
        m.uc.mem_map(0x5F938000, 0x1000)
        names = {}
        for sym, name in (('hw_wrap', 'wrap'),
                          ('hw_realign', 'recovery'),
                          ('hw_advance', 'advance'),
                          ('hw_isr_p3', 'p3'),
                          ('stamp210', 'stamp'),
                          ('hw_isr_kick', 'kick')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            if name not in ('recovery', 'advance', 'p3', 'kick'):
                m.uc.mem_write(addr, BXLR)

        def hook(uc, a, sz, d):
            if a in names:
                hits.append(names[a])
                if names[a] in ('recovery', 'advance', 'p3',
                                'kick'):
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        def run(magic=0x57313637, mode=3, phase=1, end=0,
                stopped=0, forced=0, length=2):
            hits.clear()
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', magic))
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(HW + 1, bytes([phase]))
            m.uc.mem_write(HW + 33, bytes([forced]))
            m.uc.mem_write(SPIM + 0x108, struct.pack('<I', end))
            m.uc.mem_write(SPIM + 0x104,
                           struct.pack('<I', stopped))
            m.uc.mem_write(SPIM + 0x70C,
                           struct.pack('<I', length))
            m.uc.mem_write(SPIM + 0x744,
                           struct.pack('<I', length))
            m.run(b.symbols['hw_isr'])
            return list(hits)

        assert run(magic=0) == [] or 'kick' not in run(magic=0)
        assert run(mode=2) == ['kick']
        assert run() == ['kick']  # no event
        print('PASS magic/mode/no-event gates')
        got = run(end=1, phase=1)
        assert 'advance' in got and 'wrap' in got, got
        got = run(end=1, phase=0, length=7)
        assert 'p3' in got and 'stamp' in got, got
        print('PASS END phase1 advance, phase0 p3+stamp')
        got = run(stopped=1)
        assert 'recovery' in got, got
        got = run(end=1, phase=1, length=5)
        assert 'recovery' in got, got
        print('PASS STOPPED/bad-length recovery')
        got = run(end=1, stopped=1, forced=1)
        assert 'recovery' in got, got
        assert m.uc.mem_read(HW + 33, 1) == b'\x00'
        print('PASS forced-stop clears flag, recovery')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
