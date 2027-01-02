"""W284 merge barrier: model + Unicorn.

Depth>=2 producer samples merge only when valid on-surface
motion ((flags & 0x88) == 0x80); empty/lift samples drop at
the barrier and count in HW+145 (saturating). Everything
else is W283 verbatim, including the default-off idle probe.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe284
from pair import Arm, S

HW = 0x23024000
TIMER = 0x5F9A3000


def model():
    assert recipe284.barrier_action(0x80) == 'merge'
    assert recipe284.barrier_action(0x00) == 'drop'
    assert recipe284.barrier_action(0x88) == 'drop'
    assert recipe284.barrier_action(0x08) == 'drop'
    assert recipe284.should_probe(0, False, 0x10, 0x00)
    assert not recipe284.should_probe(0, False, 0x00, 0x00)
    print('PASS model: barrier merge iff motion and not lift; '
          'idle probe inherited')


def sample_bytes(flags, x, y):
    return bytes([0x11, flags, 0xb7]) + struct.pack('<hh', x, y) + b'\0'


def firmware():
    b, im = firmware87.build(extended=284)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x25f'

    b0, im0 = firmware87.build(extended=283)
    sample = HW + 0x200
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (TIMER, 0x5F938000, 0x5F9A1000, 0x5F9A5000,
                         0xE000E000, 0x2FC0E000):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass

        def producer(mm, bb, depth, flags, x, y, barrier=0,
                     spare=(10, -5), legacy=0):
            mm.uc.mem_write(HW + 88, bytes(80))
            mm.uc.mem_write(HW + 104, bytes([depth]))
            mm.uc.mem_write(HW + 124, bytes([0, 20, 91, 0]))
            mm.uc.mem_write(HW + 128, sample_bytes(0x80, *spare))
            mm.uc.mem_write(HW + 136, struct.pack('<H', 41))
            mm.uc.mem_write(HW + 145, bytes([barrier]))
            mm.uc.mem_write(HW + 146, struct.pack('<H', 7))
            mm.uc.mem_write(HW + 160, bytes([legacy, 0]))
            mm.uc.mem_write(sample, sample_bytes(flags, x, y))
            mm.setreg('r4', HW)
            mm.setreg('r5', sample)
            mm.setreg('r6', depth)
            mm.run(bb.symbols['idle282'])
            spare_xy = struct.unpack(
                '<hh', mm.uc.mem_read(HW + 131, 4))
            return (spare_xy,
                    struct.unpack('<H', mm.uc.mem_read(HW + 136, 2))[0],
                    mm.byte(HW + 145), mm.byte(HW + 104),
                    mm.byte(sample + 1),
                    struct.unpack('<H', mm.uc.mem_read(HW + 146, 2))[0])

        # Empty sample at depth 2: barrier drop, spare untouched.
        assert producer(m, b, 2, 0x00, 100, 100)[:3] == ((10, -5), 41, 1)
        # Lift sample at depth 2: barrier drop, counted.
        assert producer(m, b, 2, 0x88, 100, 100)[:3] == ((10, -5), 41, 1)
        # Motion sample at depth 2: merges, merge counter moves.
        assert producer(m, b, 2, 0x80, 5, 5)[:3] == ((15, 0), 42, 0)
        # Saturation extreme merge still ssat-bounded.
        assert producer(m, b, 2, 0x80, 32767, -32768,
                        spare=(32767, -32768))[:3] == \
            ((32767, -32768), 42, 0)
        # Barrier counter saturates at 255.
        assert producer(m, b, 2, 0x00, 1, 1, barrier=255)[2] == 255
        # Depth 1 empty sample still becomes the spare (unchanged).
        got = producer(m, b, 1, 0x00, 3, 4)
        assert got[0] == (3, 4) and got[3] == 2 and got[2] == 0, got
        # Idle probe inherited: enabled probes, default off does not.
        assert producer(m, b, 0, 0x00, 0, 0, legacy=0x10)[4:] == (0x80, 8)
        assert producer(m, b, 0, 0x00, 0, 0, legacy=0x00)[4:] == (0x00, 7)
        print('PASS producer: empty/lift barrier drop+count, motion '
              'merge, saturation, depth1/idle unchanged')
        # W283 contrast: empty sample merges its XY into the spare.
        assert producer(m0, b0, 2, 0x00, 100, 100)[:2] == ((110, 95), 42)
        print('PASS contrast: W283 merged empty-sample XY, W284 drops it')
        # Arm epoch inherited (strd reclaim): HW+136..151 zero
        # except drain HW+140..141.
        m.uc.mem_write(HW + 136, bytes(range(1, 17)))
        m.run(b.symbols['hw_arm_b'])
        got = bytes(m.uc.mem_read(HW + 136, 16))
        want = bytearray(16)
        want[4], want[5] = 5, 6
        assert got == bytes(want), got.hex()
        print('PASS arm epoch: epoch clear intact incl. barrier byte')
        print(f'PASS schema 0x025f, pools {total}B/{biggest}B')


def historical():
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282, 283):
        bb, _ = firmware87.build(extended=ext)
        path = LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex'
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(path.read_bytes()).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        print(f'PASS historical W{ext} rebuild byte-identical '
              f'{got[:12]}')


if __name__ == '__main__':
    model()
    firmware()
    historical()
