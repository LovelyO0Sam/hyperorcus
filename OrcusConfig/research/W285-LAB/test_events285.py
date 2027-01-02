"""W285 idle probe gate-bit fix: model + Unicorn.

Gate-only mode must not probe; continuous probes (default off);
gate+adaptive does not; merge barrier inherited from W284.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe285
from pair import Arm, S

HW = 0x23024000


def sample_bytes(flags, x, y):
    return bytes([0x11, flags, 0xb7]) + struct.pack('<hh', x, y) + b'\0'


def main():
    assert recipe285.should_probe(0, False, 0x10, 0)
    assert not recipe285.should_probe(0, True, 0x10, 0)
    b, im = firmware87.build(extended=285)
    b0, im0 = firmware87.build(extended=284)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].op_str == 'r2, #0x260'
    sample = HW + 0x200
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (0x5F9A3000, 0x5F938000, 0x5F9A1000,
                         0x5F9A5000, 0xE000E000, 0x2FC0E000):
                try:
                    mm.uc.mem_map(base, 0x1000)
                except Exception:
                    pass

        def run(mm, bb, cfg124, cfg125, legacy=0x10, depth=0,
                flags=0, x=0, y=0):
            mm.uc.mem_write(HW + 88, bytes(80))
            mm.uc.mem_write(HW + 104, bytes([depth]))
            mm.uc.mem_write(HW + 124, bytes([cfg124, cfg125, 91, 0]))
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

        assert run(m, b, 20, 91) == (128, 8, 0)        # continuous
        assert run(m, b, 20 | 128, 91) == (0, 7, 0)    # gate-only fixed
        assert run(m, b, 20 | 128, 91 | 128) == (0, 7, 0)
        assert run(m, b, 20, 91, legacy=0) == (0, 7, 0)  # default off
        # W284 contrast: gate-only probed.
        assert run(m0, b0, 20 | 128, 91) == (128, 8, 0)
        # Merge barrier inherited.
        assert run(m, b, 20, 91, depth=2, flags=0, x=100, y=100)[2] == 1
        print('PASS probe gate fix: continuous only, default off, '
              'barrier inherited, schema 0x0260')
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281, 282,
                283, 284):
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
