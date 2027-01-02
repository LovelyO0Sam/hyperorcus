"""AUDIT304 ack208/sof208 entry model.

E1 ACK format gates (a8/5/e1, seq mod4, phase<=124)
route to ref208(1,seq,phase) then stock A8 tail;
plain A8 and ordinary frames jump stock tails with
r3/flags restored. sof208 calls ref208(0,0,0).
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
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R1,
                               UC_ARM_REG_R2)

BXLR = struct.pack('<H', 0x4770)
FRAME = 0x2300E000


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        names = {b.symbols['ref208'] & ~1: 'ref',
                 0x230038AE: 'a8tail', 0x230039A0: 'ordinary'}
        for addr in names:
            m.uc.mem_write(addr, BXLR)
        m.uc.hook_add(UC_HOOK_CODE,
                      lambda uc, a, sz, d: hits.append(
                          (names[a], uc.reg_read(UC_ARM_REG_R0),
                           uc.reg_read(UC_ARM_REG_R1),
                           uc.reg_read(UC_ARM_REG_R2)))
                      if a in names else None)

        def ack(b148=0xA8, b146=5, b149=0xE1, seq=8, phase=40):
            hits.clear()
            m.uc.mem_write(FRAME, bytes(0x160))
            m.uc.mem_write(FRAME + 0x148, bytes([b148]))
            m.uc.mem_write(FRAME + 0x146, bytes([b146]))
            m.uc.mem_write(FRAME + 0x149, bytes([b149]))
            m.uc.mem_write(FRAME + 0x14B, bytes([seq]))
            m.uc.mem_write(FRAME + 0x14A, bytes([phase]))
            m.setreg('r4', FRAME)
            m.run(b.symbols['ack208'])
            return list(hits)

        got = ack()
        assert got[0] == ('ref', 1, 8, 40), got
        assert got[1][0] == 'a8tail', got
        print('PASS E1 ACK -> ref208(1,seq,phase) -> A8 tail')
        for kw in (dict(b146=4), dict(b149=0xE0),
                   dict(seq=9), dict(phase=125)):
            got = ack(**kw)
            assert [g[0] for g in got] == ['a8tail'], (kw, got)
        print('PASS bad E1 format/seq/phase -> plain A8 tail')
        got = ack(b148=0xA9)
        assert [g[0] for g in got] == ['ordinary'], got
        print('PASS non-A8 -> ordinary stock tail')
        hits.clear()
        m.run(b.symbols['sof208'])
        assert hits == [('ref', 0, 0, 0)], hits
        print('PASS sof208 -> ref208(0,0,0)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
