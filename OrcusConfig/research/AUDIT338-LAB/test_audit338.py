"""AUDIT338 dispatcher malformed matrix.

hw167_run over r5 x r7 grid with handler stubs:
GET 0x96 page4->delivery, page8->cfg_get, else fail;
SET page8->cfg_set, page9/15->reinit, else pass.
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
from unicorn import UC_HOOK_CODE

BXLR = struct.pack('<H', 0x4770)
RET1 = struct.pack('<HH', 0x2001, 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        names = {}
        for sym, name in (('delivery264', 'delivery'),
                          ('cfg_get8', 'cfg_get'),
                          ('cfg_set8', 'cfg_set'),
                          ('hw_sensor_reinit', 'reinit'),
                          ('hw167_pass', 'pass'),
                          ('hw167_okget', 'okget'),
                          ('hw167_okctrl', 'okctrl'),
                          ('hw167_fail', 'fail')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            m.uc.mem_write(addr, RET1 if name in
                           ('cfg_set', 'reinit') else BXLR)
        from unicorn.arm_const import UC_ARM_REG_PC

        def hook(uc, a, sz, d):
            if a in names:
                hits.append(names[a])
                if names[a] in ('okget', 'okctrl', 'fail',
                                'pass'):
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        def run(r5, r7):
            hits.clear()
            m.setreg('r4', 0x2300E000)
            m.setreg('r5', r5)
            m.setreg('r7', r7)
            m.run(b.symbols['hw167_run'])
            return list(hits)

        for r7 in range(256):
            got = run(0x96, r7)
            want = (['delivery', 'okget'] if r7 == 4 else
                    ['cfg_get', 'okget'] if r7 == 8 else ['fail'])
            assert got == want, (r7, got)
        print('PASS GET page matrix 0..255')
        for r5 in (0x16, 0x00, 0xFF, 0x95):
            for r7 in range(256):
                got = run(r5, r7)
                want = (['cfg_set', 'okctrl'] if r7 == 8 else
                        ['reinit', 'okctrl'] if r7 in (9, 15)
                        else ['pass'])
                assert got == want, (r5, r7, got)
        print('PASS SET/other page matrix 0..255 x4 commands')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
