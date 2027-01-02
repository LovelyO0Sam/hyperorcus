"""W290 adaptive guard phase0 cbz truncation fix.

Guard sweep differential W290 vs W289: only adaptive
phase0 in-time events differ, and there W290 returns
without touching skip/recovery/CC. W289 contrast lands
in adds r2,#1 storing stale r2 to HW+138. Historical
rebuilds byte-identical.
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
CC3, CC4, CAPTURE = TIMER + 0x54C, TIMER + 0x550, TIMER + 0x554


def guard(mm, bb, name, phase, capture, gate, adaptive,
          wrapped, sentinel, cc):
    word = (((128 if adaptive else 0) | 91) << 16) | \
        ((128 if gate else 20) << 8) | 200
    mm.uc.mem_write(HW, bytes(256))
    mm.put32(HW + 124, word)
    mm.uc.mem_write(HW + 82, struct.pack('<H', 7))
    mm.uc.mem_write(HW + 138, struct.pack('<H', 5))
    mm.uc.mem_write(HW + 142, bytes([1, 0, 3, 0]))
    mm.uc.mem_write(HW + 40, bytes([9, 9, 9, 9]))
    mm.uc.mem_write(HW + 80, bytes([91, 0]))
    mm.put32(CAPTURE, capture)
    mm.put32(CC3, cc)
    mm.put32(CC4, 256)
    mm.put32(TIMER + 0x148, sentinel)
    mm.setreg('r1', 0x5F9A5000)
    mm.setreg('r3', phase)
    mm.setreg('r4', HW)
    mm.setreg('r6', 1 if wrapped else 0)
    try:
        mm.run(bb.symbols[name])
        err = None
    except Exception as e:
        err = type(e).__name__
    return (err, mm.reg('r3'),
            struct.unpack('<H', mm.uc.mem_read(HW + 82, 2))[0],
            struct.unpack('<H', mm.uc.mem_read(HW + 138, 2))[0],
            mm.byte(HW + 142), mm.byte(HW + 143),
            bytes(mm.uc.mem_read(HW + 40, 4)), mm.byte(HW + 80),
            mm.u32(CC3), mm.u32(CC4))


def main():
    b, im = firmware87.build(extended=290)
    b0, im0 = firmware87.build(extended=289)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    assert (total, biggest) == (33, 8), (total, biggest, free)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x265', ins[0].op_str
    # Guard disassembly: no cbz r3 in deadline290 except
    # wrap_cont rescue (forward, in range).
    gaddr = b.symbols['deadline290']
    gn = [a['bytes'] for a in b.allocations
          if a['name'] == 'deadline290'][0]
    assert gn == 334, gn
    cbz = [(i.address, i.op_str) for i in md.disasm(im.get(gaddr, gn), gaddr)
           if i.mnemonic == 'cbz']
    assert len(cbz) == 2, cbz
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (TIMER, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, HW):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass
        # Phase0 adaptive in-time: W290 untouched counters/CC.
        got = guard(m, b, 'deadline290', 0, 100, True, True,
                    False, 0, 400)
        assert got[1:4] == (0, 7, 5) and got[8] == 400, got
        # W289 contrast: skip +1, recovery stale-store.
        old = guard(m0, b0, 'deadline281', 0, 100, True, True,
                    False, 0, 400)
        assert old[2] == 8 and old[3] != 5, old
        # Continuous/gate phase0 already correct both.
        for gate, adaptive in ((False, False), (True, False)):
            a = guard(m, b, 'deadline290', 0, 100, gate, adaptive,
                      False, 0, 400)
            c = guard(m0, b0, 'deadline281', 0, 100, gate, adaptive,
                      False, 0, 400)
            assert a == c, (gate, a, c)
        print('PASS phase0 adaptive in-time untouched on W290, '
              'W289 stale recovery contrast, classic identical')
        # Full guard sweep differential.
        cases = diffs = 0
        for phase in range(0, 7):
            for gate, adaptive in ((False, False), (True, False),
                                   (True, True)):
                for capture in (0, 1, 95, 96, 97, 159, 160, 255,
                                256, 303, 304, 351, 352, 383, 384,
                                399, 400, 447, 448, 511, 512, 513,
                                575, 576, 1000, 1567, 1568, 1615,
                                1616, 1617, 1855, 1856, 1857, 1900,
                                1919, 1920, 1921, 1955, 1956, 1983,
                                1984, 1985, 2047, 2048, 4095, 65535,
                                0xFFFFFFFF):
                    for wrapped in (False, True):
                        for sentinel in (0, 1):
                            for cc in (256, 400, 1616, 1856, 1984):
                                a = guard(m, b, 'deadline290', phase,
                                          capture, gate, adaptive,
                                          wrapped, sentinel, cc)
                                c = guard(m0, b0, 'deadline281', phase,
                                          capture, gate, adaptive,
                                          wrapped, sentinel, cc)
                                cases += 1
                                if a != c:
                                    diffs += 1
                                    assert phase == 0 and adaptive \
                                        and not wrapped \
                                        and sentinel == 0 \
                                        and capture < 1984, \
                                        (phase, gate, adaptive, capture,
                                         wrapped, sentinel, cc, a, c)
                                    assert a[2] == 7 and a[3] == 5 \
                                        and a[8] == cc, a
        assert diffs == 200, diffs
        print(f'PASS guard sweep {cases} cases, {diffs} diffs '
              'all adaptive phase0 in-time, W290 untouched')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285, 286, 287, 288, 289):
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
