"""AUDIT374 putXY sequential producer differential.

No prior functional putXY test (AUDIT309/323 are
static scans). 3000 randomized rings (read slot,
initial depth/tokens/XY) receive random puts through
the real putXY (waiter absent: direct ring path),
comparing each put against a model: slot XY contents,
token nibbles, count, read/write slots, rc 0.

- room: store at write slot, nibble=token, count++,
  write wraps
- full (count==8, read==write): merge into last
  slot iff new token==5, last nibble==5 and both
  axis sums fit s16 exactly (no saturation); else
  recycle oldest: read advances, new item stored at
  the freed slot, count stays 8
- malformed queue fields (capacity!=8, count>8,
  full but read!=write): no-op rc 0
Waiter-present direct handoff (stock tail) is not
exercised. No firmware change.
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

Q, BUF, SAMPLE, ITEM = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x2300F000
XY = [-32768, -1000, -1, 0, 1, 1000, 32767]


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(374)
    puts = 0
    with Arm(im, layout=S.LAYOUT) as m:
        def setup(read, slots, tokens):
            nibbles = 0
            for i in range(8):
                dx, dy = slots[i]
                m.put32(BUF + i * 4,
                        (dx & 0xFFFF) | (dy & 0xFFFF) << 16)
                nibbles |= tokens[i] << ((BUF + i * 4) & 28)
            m.put32(0x2300E048, nibbles)
            m.uc.mem_write(SAMPLE, b'\0')
            m.put32(Q, Q)
            m.put32(Q + 8, 4)
            m.put32(Q + 12, 8)
            m.put32(Q + 16, BUF)
            m.put32(Q + 20, BUF + 32)
            m.put32(Q + 24, BUF + read * 4)
            n = len(slots_active)
            m.put32(Q + 28, BUF + ((read + n) % 8) * 4)
            m.put32(Q + 32, n)

        for _ring in range(3000):
            read = rng.randrange(8)
            n0 = rng.randrange(0, 9)
            slots = [(rng.choice(XY), rng.choice(XY))
                     for _ in range(8)]
            tokens = [rng.choice([4, 5, 5, 6, 0])
                      for _ in range(8)]
            # Active window [read, read+n0); model list.
            # Token byte is shifted whole into the nibble
            # word (255 bleeds into higher nibbles).
            nib_word = 0
            for i in range(8):
                nib_word |= tokens[i] << ((BUF + i * 4) & 28)
            active = [(slots[(read + i) % 8],
                       tokens[(read + i) % 8])
                      for i in range(n0)]
            slots_active = active
            setup(read, slots, tokens)
            for _put in range(rng.randrange(1, 15)):
                puts += 1
                tok = rng.choice([4, 5, 5, 6, 0, 255])
                dx, dy = rng.choice(XY), rng.choice(XY)
                # Model.
                def store_nib(slot):
                    nonlocal nib_word
                    shift = (BUF + slot * 4) & 28
                    nib_word = (nib_word & ~(15 << shift)
                                | tok << shift) & 0xFFFFFFFF
                if len(active) < 8:
                    slot = (read + len(active)) % 8
                    slots[slot] = (dx, dy)
                    store_nib(slot)
                    active.append(((dx, dy), tok))
                else:
                    (lx, ly), _lt = active[-1]
                    last = (read + 7) % 8
                    ltok = (nib_word >> ((BUF + last * 4) & 28)) & 15
                    if tok == 5 and ltok == 5 and \
                            -32768 <= lx + dx <= 32767 and \
                            -32768 <= ly + dy <= 32767:
                        slots[last] = (lx + dx, ly + dy)
                        active[-1] = ((lx + dx, ly + dy), 5)
                    else:
                        slot = read
                        slots[slot] = (dx, dy)
                        store_nib(slot)
                        read = (read + 1) % 8
                        active = active[1:] + [((dx, dy), tok)]
                m.uc.mem_write(ITEM, bytes([tok, 0, 0, 0])
                               + struct.pack('<hh', dx, dy))
                rc = m.run(b.symbols['putXY'], Q, ITEM + 4, 0, 0)
                assert rc == 0
                assert m.u32(Q + 32) == len(active)
                assert m.u32(Q + 24) == BUF + read * 4
                assert m.u32(Q + 28) == \
                    BUF + ((read + len(active)) % 8) * 4
                for i in range(8):
                    assert struct.unpack(
                        '<hh', m.uc.mem_read(BUF + i * 4, 4)) \
                        == slots[i], (_ring, i)
                assert m.u32(0x2300E048) == nib_word

        # Malformed queue fields: no-op.
        for cap, count, read, write in (
                (7, 0, 0, 0), (9, 0, 0, 0), (8, 9, 0, 1),
                (8, 8, 0, 1), (8, 255, 0, 0)):
            slots = [(i, -i) for i in range(8)]
            tokens = [5] * 8
            slots_active = [None] * min(count, 8)
            setup(read, slots, tokens)
            m.put32(Q + 12, cap)
            m.put32(Q + 32, count)
            m.put32(Q + 28, BUF + write * 4)
            before = bytes(m.uc.mem_read(BUF, 32))
            m.uc.mem_write(ITEM, bytes([5, 0, 0, 0])
                           + struct.pack('<hh', 10, 10))
            rc = m.run(b.symbols['putXY'], Q, ITEM + 4, 0, 0)
            assert rc == 0
            assert bytes(m.uc.mem_read(BUF, 32)) == before
            assert m.u32(Q + 32) == count
            assert m.u32(Q + 24) == BUF + read * 4
            assert m.u32(Q + 28) == BUF + write * 4
        print('PASS malformed queue fields no-op')
    print(f'PASS {puts} putXY puts in 3000 randomized rings '
          'exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
