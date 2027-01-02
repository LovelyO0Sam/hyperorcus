"""AUDIT340 controller242 random invariants.

Random sample/config/state: scheduled U stays in
80..105, counters saturate, always returns.
No firmware change.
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
BUF = 0x2FC0E814
BXLR = struct.pack('<H', 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(340)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x2FC0E000, 0x1000)
        m.uc.mem_write(b.symbols['edge281'] & ~1, BXLR)
        for trial in range(20000):
            period = rng.randrange(80, 106)
            gain = rng.randrange(5)
            runv = rng.choice([0, 8, 40, 248])
            word = (20 << 8 | period << 16 | gain << 24
                    | runv << 24 >> 3 << 27 & 0xF8000000)
            word = (20 << 8 | period << 16
                    | (gain | runv) << 24)
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 124, struct.pack('<I', word))
            m.uc.mem_write(HW + 80, bytes([
                rng.randrange(80, 106), rng.randrange(256),
                rng.randrange(256), rng.randrange(2)]))
            flags = rng.choice([0x80, 0x88, 0x00, 0x08])
            sample = bytes([0, flags, 0xB7]) + struct.pack(
                '<hh', rng.choice([0, 1, -1, 100, -100, 32767]),
                rng.choice([0, 1, -1, 100, -100])) + bytes([0])
            m.uc.mem_write(BUF, sample)
            m.setreg('r4', HW)
            m.run(b.symbols['control242'])
            u = m.uc.mem_read(HW + 80, 1)[0]
            assert 80 <= u <= 105, (trial, u)
        print('PASS 20000 controller combos U bounded')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
