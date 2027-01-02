"""W287 empty spare XY zeroing: Unicorn producer paths.

Depth1 empty spare stored with XY zeroed; motion verbatim;
lift dropped; depth2 merge onto the zeroed spare adds only
the incoming XY. W286 contrast merges onto the stale base.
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


def sample_bytes(flags, x, y):
    return bytes([0x11, flags, 0xb7]) + struct.pack('<hh', x, y) + b'\0'


def main():
    b, im = firmware87.build(extended=287)
    b0, im0 = firmware87.build(extended=286)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    addr = b.symbols['hw167_okcommon']
    ins = list(md.disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x262', ins[0].op_str
    # Narrow tail branches must land on their targets.
    for name, want in (('enqueue287', {'merge284', 'pend418'}),
                       ('idle282', {'enqueue287'})):
        a = b.symbols[name]
        n = [x['bytes'] for x in b.allocations if x['name'] == name][0]
        targets = {int(i.op_str[1:], 16) for i in md.disasm(im.get(a, n), a)
                   if i.mnemonic == 'b' and i.op_str.startswith('#')}
        assert {b.symbols[w] for w in want} <= targets, (name, targets)
    sample = HW + 0x200
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (0x5F9A3000, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, 0x2FC0E000):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass

        def run(mm, bb, depth, flags, x, y, spare=(10, -5),
                spare_flags=0x80, legacy=0):
            mm.uc.mem_write(HW + 88, sample_bytes(0x80, 1, 2) + bytes(72))
            mm.uc.mem_write(HW + 104, bytes([depth]))
            mm.uc.mem_write(HW + 124, bytes([0, 20, 91, 1]))
            mm.uc.mem_write(HW + 128, sample_bytes(spare_flags, *spare))
            mm.uc.mem_write(HW + 136, struct.pack('<H', 41))
            mm.uc.mem_write(HW + 145, bytes([0]))
            mm.uc.mem_write(HW + 146, struct.pack('<H', 7))
            mm.uc.mem_write(HW + 160, bytes([legacy, 0]))
            mm.uc.mem_write(sample, sample_bytes(flags, x, y))
            mm.setreg('r4', HW); mm.setreg('r5', sample)
            mm.setreg('r6', depth)
            mm.run(bb.symbols['idle282'])
            spare_xy = struct.unpack('<hh', mm.uc.mem_read(HW + 131, 4))
            return (mm.byte(HW + 104), mm.byte(HW + 129), spare_xy,
                    struct.unpack('<H', mm.uc.mem_read(HW + 136, 2))[0],
                    mm.byte(HW + 145), mm.byte(sample + 1),
                    struct.unpack('<H', mm.uc.mem_read(HW + 146, 2))[0])

        # Depth1 empty: stored, XY zeroed, flags preserved.
        assert run(m, b, 1, 0x00, 100, -100)[:3] == (2, 0, (0, 0))
        # Depth1 motion: stored verbatim.
        assert run(m, b, 1, 0x80, 100, -100)[:3] == (2, 0x80, (100, -100))
        # Depth1 lift: dropped, spare untouched, depth stays 1.
        assert run(m, b, 1, 0x88, 100, -100)[:3] == (1, 0x80, (10, -5))
        # Depth2 motion merge onto zeroed empty spare: incoming only.
        assert run(m, b, 2, 0x80, 5, 7, spare=(0, 0),
                   spare_flags=0)[:4] == (2, 0, (5, 7), 42)
        # W286 contrast: empty spare kept stale XY and merge added it.
        assert run(m0, b0, 1, 0x00, 100, -100)[:3] == (2, 0, (100, -100))
        assert run(m0, b0, 2, 0x80, 5, 7, spare=(100, -100),
                   spare_flags=0)[:4] == (2, 0, (105, -93), 42)
        # Barrier and probe inherited.
        assert run(m, b, 2, 0x00, 100, 100)[4] == 1
        assert run(m, b, 0, 0x00, 0, 0, legacy=0x10)[5:] == (128, 8)
        assert run(m, b, 0, 0x00, 0, 0, legacy=0)[5:] == (0, 7)
        print('PASS empty spare XY zeroed, motion verbatim, lift '
              'dropped, merge base zero, barrier/probe inherited, '
              'schema 0x0262')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285, 286):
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
