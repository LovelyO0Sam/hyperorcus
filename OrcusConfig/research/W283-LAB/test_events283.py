"""W283 stall streak arm-epoch reset: model + Unicorn.

HW+144 stall streak / HW+145 reserved join the arm epoch
reset (pending/reason, probe counter, buckets). Everything
else is W282 verbatim, including the default-off idle probe.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe283
from pair import Arm, S

HW = 0x23024000
TIMER = 0x5F9A3000


def model():
    assert 144 in recipe283.arm_epoch_clears(283)
    assert 145 in recipe283.arm_epoch_clears(283)
    assert 144 not in recipe283.arm_epoch_clears(282)
    # Idle probe semantics inherited unchanged.
    assert recipe283.should_probe(0, False, 0x10, 0x00)
    assert not recipe283.should_probe(0, False, 0x00, 0x00)
    assert not recipe283.should_probe(0, True, 0x10, 0x00)
    print('PASS model: stall/reserved in W283 arm epoch only; '
          'idle probe inherited')


def firmware():
    b, im = firmware87.build(extended=283)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x25e'

    b0, im0 = firmware87.build(extended=282)
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (TIMER, 0x5F938000, 0x5F9A1000, 0x5F9A5000,
                         0xE000E000, 0x2FC0E000):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass

        def arm_epoch(mm, bb):
            mm.uc.mem_write(HW + 82, struct.pack('<H', 77))
            mm.uc.mem_write(HW + 116, struct.pack('<I', 55))
            # merge/recovery, drain, pending/reason, stall/reserved,
            # probe counter, buckets: all nonzero before arm.
            mm.uc.mem_write(HW + 136, bytes(range(1, 17)))
            mm.run(bb.symbols['hw_arm_b'])
            return bytes(mm.uc.mem_read(HW + 136, 16))

        got = arm_epoch(m, b)
        # HW+136..151 all zero except drain HW+140..141 (bytes
        # 5,6), which arm does not reset in any generation.
        want = bytearray(16)
        want[4], want[5] = 5, 6
        assert got == bytes(want), got.hex()
        assert m.byte(HW + 144) == 0 and m.byte(HW + 145) == 0
        # W282 arm leaves stall/reserved carrying over (the bug).
        got0 = arm_epoch(m0, b0)
        assert got0[8] == 9 and got0[9] == 10, got0.hex()
        print('PASS arm epoch: W283 clears stall HW+144/reserved '
              'HW+145 with pending/reason/probe/buckets; W282 '
              'carried them over')

        # Idle probe inherited: enabled continuous empty depth0
        # probes and counts; default off does not.
        sample = HW + 0x200

        def producer(flags):
            m.uc.mem_write(HW + 88, bytes(48))
            m.uc.mem_write(HW + 104, bytes([0]))
            m.uc.mem_write(HW + 124, bytes([0, 20, 91, 0]))
            m.uc.mem_write(HW + 146, struct.pack('<H', 41))
            m.uc.mem_write(HW + 160, bytes([flags, 0]))
            m.uc.mem_write(sample, bytes([0x11, 0, 0xb7, 0, 0, 0, 0, 0]))
            m.setreg('r4', HW)
            m.setreg('r5', sample)
            m.setreg('r6', 0)
            m.run(b.symbols['idle282'])
            return (m.byte(sample + 1),
                    struct.unpack('<H', m.uc.mem_read(HW + 146, 2))[0])

        assert producer(0x10) == (0x80, 42)
        assert producer(0x00) == (0x00, 41)
        print('PASS producer: idle probe inherited, default off')
        print(f'PASS schema 0x025e, pools {total}B/{biggest}B')


def historical():
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282):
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
