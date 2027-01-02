"""W291 adaptive edge pop-return fix.

W276 slim edge pushed only r7 but popped {r7,pc}, so
adaptive edge returned to the caller's stack word (saved
r0 in the ISR) with sp+4. W291 pushes {r7,lr} same size.
Edge sweep invariants + historical rebuilds.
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

HW = 0x23024000
TIMER = 0x5F9A3000


def edge(mm, bb, kind, paired, prev, early, late, missed,
         stale, gainrun, balance, streak):
    mm.uc.mem_write(HW, bytes(256))
    mm.uc.mem_write(HW + 40, bytes([prev, early, missed, late]))
    mm.uc.mem_write(HW + 64, struct.pack('<hh', balance, streak))
    mm.uc.mem_write(HW + 80, bytes([91, paired]))
    mm.uc.mem_write(HW + 122, bytes([stale]))
    mm.uc.mem_write(HW + 124, bytes([0, 148, 219, gainrun]))
    mm.put32(S.LAYOUT.stack, 0xDEADBEEF)
    mm.setreg('r0', kind)
    mm.setreg('r2', 219)
    mm.setreg('r4', HW)
    mm.setreg('r6', HW + 64)
    mm.setreg('r7', 0x12345678)
    mm.run(bb.symbols['edge281'])
    assert mm.reg('sp') == S.LAYOUT.stack, hex(mm.reg('sp'))
    assert mm.reg('r7') == 0x12345678
    return (mm.byte(HW + 80), mm.byte(HW + 81), mm.u32(HW + 112))


def main():
    b, im = firmware87.build(extended=291)
    b0, im0 = firmware87.build(extended=290)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    assert (total, biggest) == (33, 8), (total, biggest, free)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x266', ins[0].op_str
    eaddr = b.symbols['edge276']
    eins = list(md.disasm(im.get(eaddr, 8), eaddr))
    assert eins[0].mnemonic == 'push' and 'lr' in eins[0].op_str, eins[0]
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (TIMER, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, 0x2FC0E000):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass
        # W290 contrast: returns to stack word, sp+4.
        m0.uc.mem_write(HW, bytes(256))
        m0.uc.mem_write(HW + 80, bytes([91, 91]))
        m0.uc.mem_write(HW + 124, bytes([0, 148, 219, 1]))
        m0.put32(S.LAYOUT.stack, S.LAYOUT.stop | 1)
        m0.setreg('r0', 1); m0.setreg('r2', 219)
        m0.setreg('r4', HW); m0.setreg('r6', HW + 64)
        m0.run(b0.symbols['edge281'])
        assert m0.reg('sp') == S.LAYOUT.stack + 4
        print('PASS W290 contrast pop-to-stack-word sp+4, '
              'W291 push {r7,lr} balanced')
        cases = 0
        for kind in (0, 1, 2, 3):
            for paired in (0, 80, 91, 105):
                for prev, early, late in ((0, 0, 0), (1, 1, 2),
                                          (2, 1, 1), (1, 2, 2),
                                          (255, 1, 2), (1, 255, 2),
                                          (254, 254, 254), (1, 1, 1)):
                    for missed in (0, 1):
                        for stale in (0, 1, 2, 11, 12, 255):
                            for gainrun in (0, 1, 2, 4, 24, 40, 248, 252):
                                for balance, streak in ((0, 0), (32767, 4),
                                                        (-32768, -4),
                                                        (100, 3), (-100, -3)):
                                    u, center, target = edge(
                                        m, b, kind, paired, prev, early,
                                        late, missed, stale, gainrun,
                                        balance, streak)
                                    cases += 1
                                    assert 80 <= u <= 105, (u, kind, paired)
                                    assert 80 <= center <= 105, center
                                    assert 1448 <= target <= 1736, target
        print(f'PASS adaptive edge sweep {cases} cases, '
              'U/center/TARGET bounded, sp/r7 preserved')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285, 286, 287, 288, 289, 290):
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
