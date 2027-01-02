"""AUDIT417 XY ring integrated put/get walk on W293.

AUDIT373 drained getXY only, AUDIT374 putXY only.
This walk interleaves both on one ring: 800 walks
x 60 ops, armed mode flips between ops, token 255
nibble bleed, full-ring merge/recycle, armed==3
same-token merge on get with ssat, latch byte
(incl. 128 blocked), drain counter wrap. Count,
read/write slots, all 8 slots and the nibble word
compared after every op. No firmware change.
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
Q, BUF, SAMPLE, ITEM = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x2300F000
DEST = 0x2300F100
XY = [-32768, -30000, -1000, -1, 0, 1, 1000, 30000, 32767]


def sat16(v):
    return max(-32768, min(32767, v))


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(417)
    puts = gets = 0
    with Arm(im, layout=S.LAYOUT) as m:
        for walk in range(800):
            read = rng.randrange(8)
            slots = [(rng.choice(XY), rng.choice(XY))
                     for _ in range(8)]
            nib = 0
            for i in range(8):
                tok = rng.choice([4, 5, 5, 6, 0])
                nib |= tok << ((BUF + i * 4) & 28)
                dx, dy = slots[i]
                m.put32(BUF + i * 4,
                        (dx & 0xFFFF) | (dy & 0xFFFF) << 16)
            m.put32(0x2300E048, nib)
            count = rng.randrange(0, 9)
            sample = rng.choice([0, 4, 128, 255])
            drain = rng.choice([0, 65534, 65535])
            m.uc.mem_write(SAMPLE, bytes([sample]))
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 140,
                           struct.pack('<H', drain))
            m.put32(Q, Q)
            m.put32(Q + 8, 4)
            m.put32(Q + 12, 8)
            m.put32(Q + 16, BUF)
            m.put32(Q + 20, BUF + 32)
            m.put32(Q + 24, BUF + read * 4)
            m.put32(Q + 28, BUF + ((read + count) % 8) * 4)
            m.put32(Q + 32, count)

            def nibble(slot):
                return (nib >> ((BUF + slot * 4) & 28)) & 15

            for step in range(60):
                armed = rng.choice([0, 1, 2, 3, 3, 4])
                m.uc.mem_write(HW, bytes([armed]))
                do_get = count and rng.random() < 0.45
                if do_get:
                    gets += 1
                    dx, dy = slots[read]
                    tok0 = nibble(read)
                    merged = 0
                    if armed == 3:
                        while merged + 1 < count and \
                                nibble((read + merged + 1)
                                       % 8) == tok0:
                            merged += 1
                            x, y = slots[(read + merged) % 8]
                            dx, dy = sat16(dx + x), sat16(dy + y)
                    if sample != 128:
                        sample = tok0
                    drain = (drain + merged) & 0xFFFF
                    read = (read + 1 + merged) % 8
                    count -= 1 + merged
                    m.put32(DEST, 0)
                    rc = m.run(b.symbols['getXY'], Q, DEST,
                               0xFFFFFFFF, 0xFFFFFFFF)
                    assert rc == 0
                    assert struct.unpack(
                        '<hh', m.uc.mem_read(DEST, 4)) == \
                        (dx, dy), (walk, step)
                    assert m.byte(SAMPLE) == sample
                    assert struct.unpack(
                        '<H', m.uc.mem_read(HW + 140, 2))[0] \
                        == drain
                else:
                    puts += 1
                    tok = rng.choice([4, 5, 5, 6, 0, 255])
                    dx, dy = rng.choice(XY), rng.choice(XY)

                    def store_nib(slot):
                        nonlocal nib
                        shift = (BUF + slot * 4) & 28
                        nib = (nib & ~(15 << shift)
                               | tok << shift) & 0xFFFFFFFF
                    if count < 8:
                        slot = (read + count) % 8
                        slots[slot] = (dx, dy)
                        store_nib(slot)
                        count += 1
                    else:
                        last = (read + 7) % 8
                        lx, ly = slots[last]
                        if tok == 5 and nibble(last) == 5 and \
                                -32768 <= lx + dx <= 32767 and \
                                -32768 <= ly + dy <= 32767:
                            slots[last] = (lx + dx, ly + dy)
                        else:
                            slots[read] = (dx, dy)
                            store_nib(read)
                            read = (read + 1) % 8
                    m.uc.mem_write(
                        ITEM, bytes([tok, 0, 0, 0])
                        + struct.pack('<hh', dx, dy))
                    rc = m.run(b.symbols['putXY'], Q,
                               ITEM + 4, 0, 0)
                    assert rc == 0
                assert m.u32(Q + 32) == count, (walk, step)
                assert m.u32(Q + 24) == BUF + read * 4
                assert m.u32(Q + 28) == \
                    BUF + ((read + count) % 8) * 4
                for i in range(8):
                    assert struct.unpack(
                        '<hh', m.uc.mem_read(BUF + i * 4, 4)) \
                        == slots[i], (walk, step, i)
                assert m.u32(0x2300E048) == nib, (walk, step)
    print(f'PASS {puts} puts + {gets} gets interleaved '
          'in 800 XY ring walks exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
