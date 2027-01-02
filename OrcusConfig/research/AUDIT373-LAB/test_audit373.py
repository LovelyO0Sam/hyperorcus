"""AUDIT373 getXY sequential drain-to-empty differential.

AUDIT291 swept single pops structured. This test runs
3000 randomized rings (read slot, depth 1..8, token
nibbles 0..15, XY extremes, armed mode, latch byte
incl. 128 blocked, drain counter preset near wrap)
through repeated real getXY pops until empty,
comparing each pop against a model: destination XY
(ssat merge of contiguous same-token backlog, armed
mode 3 only), remaining count, read slot advance
past last merged slot (stock tail), latch token
update (suppressed while SAMPLE=128), drain counter
HW+140 u16 wrap per merged extra, rc 0.
Empty-queue get is not exercised: the stock prefix
waits on the wait list (worker timeout path).
No firmware change.
"""
import os
import random
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from pair import Arm, S

HW = 0x23024000
Q, BUF, SAMPLE, DEST = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x2300F000


def sat16(v):
    return max(-32768, min(32767, v))


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(373)
    pops = 0
    with Arm(im, layout=S.LAYOUT) as m:
        for _ring in range(3000):
            read = rng.randrange(8)
            n = rng.randrange(1, 9)
            armed = rng.choice([0, 1, 2, 3, 3, 4])
            sample = rng.choice([0, 4, 128, 255])
            drain = rng.choice([0, 65534, 65535])
            slots = [(rng.choice([-32768, -1000, -1, 0, 1,
                                   1000, 32767]),
                      rng.choice([-32768, -1000, -1, 0, 1,
                                  1000, 32767]))
                     for _ in range(n)]
            tokens = [rng.choice([4, 4, 5, 6, 0, 15])
                      for _ in range(n)]
            nibbles = 0
            for i, ((dx, dy), tok) in enumerate(
                    zip(slots, tokens)):
                slot = (read + i) % 8
                m.put32(BUF + slot * 4,
                        (dx & 0xFFFF) | (dy & 0xFFFF) << 16)
                nibbles |= tok << ((BUF + slot * 4) & 28)
            m.put32(0x2300E048, nibbles)
            m.uc.mem_write(SAMPLE, bytes([sample]))
            m.put32(Q, Q)
            m.put32(Q + 8, 4)
            m.put32(Q + 12, 8)
            m.put32(Q + 16, BUF)
            m.put32(Q + 20, BUF + 32)
            m.put32(Q + 24, BUF + read * 4)
            m.put32(Q + 28, BUF + ((read + n) % 8) * 4)
            m.put32(Q + 32, n)
            m.uc.mem_write(HW, bytes([armed]))
            m.uc.mem_write(HW + 140, struct.pack('<H', drain))
            idx = 0
            while idx < n:
                pops += 1
                dx, dy = slots[idx]
                merged = 0
                if armed == 3:
                    while idx + 1 + merged < n and \
                            tokens[idx + 1 + merged] == \
                            tokens[idx]:
                        merged += 1
                        x, y = slots[idx + merged]
                        dx, dy = sat16(dx + x), sat16(dy + y)
                if sample != 128:
                    sample = tokens[idx]
                idx += 1 + merged
                drain = (drain + merged) & 0xFFFF
                m.put32(DEST, 0)
                rc = m.run(b.symbols['getXY'], Q, DEST,
                           0xFFFFFFFF, 0xFFFFFFFF)
                assert rc == 0
                assert struct.unpack(
                    '<hh', m.uc.mem_read(DEST, 4)) == (dx, dy)
                assert m.u32(Q + 32) == n - idx
                assert m.u32(Q + 24) == \
                    BUF + ((read + idx) % 8) * 4
                assert m.byte(SAMPLE) == sample
                assert struct.unpack(
                    '<H', m.uc.mem_read(HW + 140, 2))[0] == drain
    print(f'PASS {pops} getXY pops in 3000 randomized '
          'rings drained to empty exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
