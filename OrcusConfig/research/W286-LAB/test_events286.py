"""W286 idle probe shift revert: model + Unicorn, real layout.

Config word at HW+124: [watchdog counter, phase|gate,
period|adaptive, gain]. Gate is word bit15, so shift 16 tests
it; W285 shift 24 tested the counter bit7. This test writes
the real layout (the W285 test wrote it one byte low) and
sweeps the counter across 127/128 so a counter-bit test
cannot pass by accident.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe286
from pair import Arm, S

HW = 0x23024000


def sample_bytes(flags, x, y):
    return bytes([0x11, flags, 0xb7]) + struct.pack('<hh', x, y) + b'\0'


def main():
    assert recipe286.should_probe(0, False, 0x10, 0)
    assert not recipe286.should_probe(0, True, 0x10, 0)
    b, im = firmware87.build(extended=286)
    b285, im285 = firmware87.build(extended=285)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x261', ins[0].op_str
    sample = HW + 0x200
    with Arm(im, layout=S.LAYOUT) as m, Arm(im285, layout=S.LAYOUT) as m285:
        for mm in (m, m285):
            for base in (0x5F9A3000, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, 0x2FC0E000):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass

        def run(mm, bb, phase, period, counter=0, legacy=0x10,
                depth=0, flags=0, x=0, y=0):
            mm.uc.mem_write(HW + 88, bytes(80))
            mm.uc.mem_write(HW + 104, bytes([depth]))
            # Real layout: counter, phase|gate, period|adaptive, gain.
            mm.uc.mem_write(HW + 124, bytes([counter, phase, period, 1]))
            mm.uc.mem_write(HW + 128, sample_bytes(0x80, 10, -5))
            mm.uc.mem_write(HW + 136, struct.pack('<H', 41))
            mm.uc.mem_write(HW + 145, bytes([0]))
            mm.uc.mem_write(HW + 146, struct.pack('<H', 7))
            mm.uc.mem_write(HW + 160, bytes([legacy, 0]))
            mm.uc.mem_write(sample, sample_bytes(flags, x, y))
            mm.setreg('r4', HW); mm.setreg('r5', sample)
            mm.setreg('r6', depth)
            mm.run(bb.symbols['idle282'])
            return (mm.byte(sample + 1),
                    struct.unpack('<H', mm.uc.mem_read(HW + 146, 2))[0],
                    mm.byte(HW + 145))

        for counter in (0, 1, 127, 128, 200, 255):
            # Continuous probes regardless of watchdog counter.
            assert run(m, b, 20, 91, counter) == (128, 8, 0), counter
            # Gate-only and gate+adaptive never probe.
            assert run(m, b, 20 | 128, 91, counter) == (0, 7, 0), counter
            assert run(m, b, 20 | 128, 91 | 128, counter) == (0, 7, 0), counter
        assert run(m, b, 20, 91, legacy=0) == (0, 7, 0)  # default off
        assert run(m, b, 20, 91, flags=0x80, x=3)[:2] == (128, 7)  # motion untouched
        assert run(m, b, 20, 91, flags=0x08)[:2] == (8, 7)          # lift untouched
        assert run(m, b, 20, 91, depth=1)[:2] == (0, 7)             # queue nonempty
        # W285 contrast under the real layout: gate-only probed,
        # continuous suppressed once the counter reached 128.
        assert run(m285, b285, 20 | 128, 91) == (128, 8, 0)
        assert run(m285, b285, 20 | 128, 91 | 128) == (128, 8, 0)
        assert run(m285, b285, 20, 91, counter=200) == (0, 7, 0)
        # Merge barrier inherited from W284.
        assert run(m, b, 20, 91, depth=2, flags=0, x=100, y=100)[2] == 1
        print('PASS probe shift revert: continuous only for all '
              'counter values, W285 contrast, barrier inherited, '
              'schema 0x0261')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284, 285):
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
