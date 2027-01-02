"""AUDIT303 ref208 reference producer model.

Wired SOF bootstrap + cadence window, RF ACK sequence
steps, duplicate rejection, bad clock/divider seeding,
transport/magic/mode gates. No firmware change.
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
GRTC = 0x5F99C770


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F99C000, 0x1000)

        def run(transport=0, seq=0, phase=0, grtc=100000,
                anchor=0, ref=None, lastseq=0, valid=0,
                magic=0x57313637, mode=3, cur_transport=None,
                divider=1, ticks=8, grtc_hi=0):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', magic))
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(HW + 20, struct.pack('<I', anchor))
            if ref is None:
                ref = (anchor - phase) & 0xFFFFFFFF
            m.uc.mem_write(HW + 24, struct.pack('<I', ref))
            m.uc.mem_write(HW + 36, struct.pack('<H', lastseq))
            m.uc.mem_write(HW + 38, bytes([valid]))
            if cur_transport is None:
                cur_transport = transport
            m.uc.mem_write(0x2300E70C, bytes([cur_transport]))
            m.uc.mem_write(0x2300E713, bytes([divider]))
            m.uc.mem_write(0x2300E1F4, bytes([ticks]))
            m.uc.mem_write(GRTC, struct.pack('<II', grtc, grtc_hi))
            m.setreg('r0', transport)
            m.setreg('r1', seq)
            m.setreg('r2', phase)
            m.run(b.symbols['ref208'])
            return (m.u32(HW + 20), m.u32(HW + 24),
                    struct.unpack('<H', m.uc.mem_read(HW + 36, 2))[0],
                    m.uc.mem_read(HW + 38, 1)[0])

        # Gates: untouched state.
        assert run(magic=0, anchor=7, valid=1)[3] == 1
        assert run(mode=0, anchor=7, valid=1)[3] == 1
        assert run(cur_transport=1, anchor=7, valid=1)[3] == 1
        print('PASS magic/mode/transport gates leave state')
        # Wired bootstrap: first SOF seeds (anchor moves),
        # second at cadence publishes. The W269 ref_seed
        # cbz reads the anchor after update stored it, so
        # it only fires at grtc==0: dead but harmless,
        # bootstrap takes two SOFs, never stuck.
        a, r, ls, v = run(grtc=100000, phase=30)
        assert (a, v) == (100000, 0), (a, v)
        a, r, ls, v = run(grtc=100125, phase=30, anchor=a,
                          ref=r, lastseq=ls)
        assert (a, r, v) == (100125, 100095, 1), (a, r, v)
        print('PASS wired two-SOF bootstrap publish')
        # Wired cadence: delta 120..130 publish, else seed.
        for delta, want in ((119, 0), (120, 1), (125, 1),
                            (130, 1), (131, 0), (1000, 0)):
            a, r, ls, v = run(grtc=100000 + delta, anchor=100000,
                              lastseq=0x100, valid=1)
            assert v == want, (delta, v)
            assert a == 100000 + delta  # anchor always moves
        print('PASS wired cadence window 120..130')
        # RF: seq step n, delta 125n +/- 120.
        for step, delta, want in ((1, 125, 1), (1, 5, 1),
                                  (1, 245, 1), (1, 246, 0),
                                  (4, 500, 1), (4, 380, 1),
                                  (4, 379, 0)):
            a, r, ls, v = run(transport=1, seq=10 + step,
                              grtc=100000 + delta, anchor=100000,
                              lastseq=10 | (2 << 8), valid=2)
            assert v == (2 if want else 0), (step, delta, v)
        print('PASS RF cadence 125n +/- 120')
        # Duplicate same seq+source ignored entirely.
        a, r, ls, v = run(transport=1, seq=10, grtc=100050,
                          anchor=100000, lastseq=10 | (2 << 8),
                          valid=2)
        assert (a, v) == (100000, 2), (a, v)
        print('PASS duplicate RF retransmission ignored')
        # Bad clock checks seed + clear seq.
        for kw in (dict(divider=2), dict(ticks=7),
                   dict(grtc_hi=1 << 20)):
            a, r, ls, v = run(anchor=100000, lastseq=0x100,
                              valid=1, **kw)
            assert (ls, v) == (0, 0), (kw, ls, v)
        print('PASS bad divider/ticks/GRTC seed and clear seq')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
