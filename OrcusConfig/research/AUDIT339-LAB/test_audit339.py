"""AUDIT339 guard extreme-combination invariants.

Random phase/config/capture/CC/wrapped inputs to
deadline290: always returns, CC publish bounded,
phase stays in range. No firmware change.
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
TIMER = 0x5F9A3000


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(312)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)
        for trial in range(20000):
            phase = rng.randrange(8)
            gate = rng.randrange(2)
            adaptive = rng.randrange(2) if gate else 0
            capture = rng.choice([0, 32, 96, 500, 1616, 1856,
                                  1920, 1956, 1984, 2000, 4000])
            cc = rng.choice([0, 96, 500, 1616, 1920, 1984, 4000])
            wrapped = rng.randrange(2)
            m.uc.mem_write(HW, bytes(256))
            word = (20 << 8 | gate << 15 | 91 << 16
                    | adaptive << 23)
            m.uc.mem_write(HW + 124, struct.pack('<I', word))
            m.uc.mem_write(HW + 1, bytes([rng.randrange(6)]))
            m.uc.mem_write(TIMER + 0x554,
                           struct.pack('<I', capture))
            for off in (0x540, 0x544, 0x550, 0x54C):
                m.uc.mem_write(TIMER + off, struct.pack('<I', cc))
            m.uc.mem_write(TIMER + 0x148,
                           struct.pack('<I', wrapped))
            m.setreg('r3', phase)
            m.setreg('r4', HW)
            m.setreg('r6', wrapped)
            m.run(b.symbols['deadline290'])
            r3 = m.reg('r3')
            assert r3 <= 7, (trial, phase, r3)
            for off in (0x540, 0x544, 0x550, 0x54C):
                v = m.u32(TIMER + off)
                assert v <= 4000, (trial, off, v)
        print('PASS 20000 guard extreme combos bounded')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
