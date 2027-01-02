"""AUDIT343 gate edge bucket invariants.

Random pending/reason/bucket/kind inputs to edge281
gate path: buckets saturate, skip identity holds,
pending/reason reset. No firmware change.
"""
import random
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(343)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x1000)
        for trial in range(20000):
            pending = rng.randrange(2)
            reason = rng.randrange(4)
            buckets = [rng.choice([0, 1, 254, 255])
                       for _ in range(4)]
            skip = rng.randrange(65536)
            kind = rng.choice([0, 1, 2])
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 142, bytes([pending, reason]))
            m.uc.mem_write(HW + 148, bytes(buckets))
            m.uc.mem_write(HW + 82, struct.pack('<H', skip))
            word = 20 << 8 | 1 << 15 | 91 << 16
            m.uc.mem_write(HW + 124, struct.pack('<I', word))
            m.setreg('r0', kind)
            m.setreg('r2', 91)
            m.setreg('r4', HW)
            m.setreg('r6', HW + 64)
            m.run(b.symbols['edge281'])
            new_buckets = list(m.uc.mem_read(HW + 148, 4))
            new_skip = struct.unpack(
                '<H', m.uc.mem_read(HW + 82, 2))[0]
            assert all(n >= o for n, o in
                       zip(new_buckets, buckets)), trial
            assert all(n <= 255 for n in new_buckets)
            if pending:
                assert new_skip == (skip + 1) & 0xFFFF, trial
                delta = sum(new_buckets) - sum(buckets)
                assert delta in (0, 1), (trial, delta)
                if buckets[reason] < 255:
                    assert delta == 1, trial
            assert m.uc.mem_read(HW + 142, 2) == b'\x01\x00'
        print('PASS 20000 gate edge bucket invariants')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
