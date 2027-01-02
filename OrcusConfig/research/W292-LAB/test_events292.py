"""W292 delivery primask restore fix.

W276 dropped delivery mrs/cpsid but kept msr primask,r7
with caller r7. W292 drops msr; delivery returns with
primask unchanged for any r7 parity. Historical rebuilds.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S
from unicorn.arm_const import UC_ARM_REG_PRIMASK

HW = 0x23024000
PACKET = 0x2300D340


def delivery(mm, bb, r7):
    mm.uc.mem_write(HW, bytes(256))
    mm.uc.mem_write(HW + 136, struct.pack('<HH', 111, 222))
    mm.uc.mem_write(PACKET, bytes(64))
    mm.setreg('r4', PACKET)
    mm.setreg('r7', r7)
    mm.uc.reg_write(UC_ARM_REG_PRIMASK, 0)
    mm.run(bb.symbols['delivery264'])
    return mm.uc.reg_read(UC_ARM_REG_PRIMASK), mm.reg('r7')


def main():
    b, im = firmware87.build(extended=292)
    b0, im0 = firmware87.build(extended=291)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    assert (total, biggest) == (37, 8), (total, biggest, free)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x267', ins[0].op_str
    daddr = b.symbols['delivery264']
    dn = [a['bytes'] for a in b.allocations
          if a['name'] == 'delivery264'][0]
    assert dn == 44, dn
    assert not any(i.mnemonic == 'msr' for i in
                   md.disasm(im.get(daddr, dn), daddr))
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for r7 in (0, 1, 4, 5, 0xFFFFFFFF):
            primask, got_r7 = delivery(m, b, r7)
            assert primask == 0 and got_r7 == r7, (r7, primask, got_r7)
        # W291 contrast: odd r7 masks interrupts on return.
        primask, _ = delivery(m0, b0, 5)
        assert primask == 1, primask
        primask, _ = delivery(m0, b0, 4)
        assert primask == 0, primask
        print('PASS delivery primask unchanged any r7 parity, '
              'W291 odd-r7 masks contrast')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285, 286, 287, 288, 289, 290, 291):
        bb, _ = firmware87.build(extended=ext)
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(
            (LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex').read_bytes()
        ).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        print(f'PASS historical W{ext} rebuild byte-identical {got[:12]}')


if __name__ == '__main__':
    main()
