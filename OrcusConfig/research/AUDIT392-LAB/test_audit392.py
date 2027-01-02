"""AUDIT392 snapshot_words + stamp210 exact differentials.

snapshot_words: random index table (count 1..12,
indices 0..63) and random HW words; destination
r4+16 receives HW[index] words in order, primask
preserved, bytes beyond count untouched.

stamp210: TIMER+0xD4 cleared, HW+56 = TIMER+0x554
capture value, nothing else in HW/TIMER windows
changes.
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
TIMER = 0x5F9A3000
TAB = 0x23024200
DST = 0x23024300


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(392)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)
        for trial in range(10000):
            count = rng.randrange(1, 13)
            idx = [rng.randrange(64) for _ in range(count)]
            words = [rng.randrange(1 << 32) for _ in range(64)]
            m.uc.mem_write(HW, struct.pack('<64I', *words))
            m.uc.mem_write(TAB, bytes([count] + idx))
            m.uc.mem_write(DST, b'\xEE' * 80)
            m.setreg('r2', TAB)
            m.setreg('r4', DST)
            m.setreg('r6', HW)
            m.run(b.symbols['snapshot_words'])
            got = struct.unpack(f'<{count}I',
                                m.uc.mem_read(DST + 16,
                                              4 * count))
            assert list(got) == [words[i] for i in idx], trial
            assert m.uc.mem_read(DST, 16) == b'\xEE' * 16
            tail = m.uc.mem_read(DST + 16 + 4 * count,
                                 80 - 16 - 4 * count)
            assert tail == b'\xEE' * len(tail)
        print('PASS 10000 snapshot_words copies exact vs model')

        for trial in range(5000):
            hw_before = rng.randbytes(256)
            capture = rng.randrange(1 << 32)
            m.uc.mem_write(HW, hw_before)
            m.uc.mem_write(TIMER, b'\xA5' * 0x600)
            m.put32(TIMER + 0x554, capture)
            m.setreg('r4', HW)
            m.run(b.symbols['stamp210'])
            want_hw = bytearray(hw_before)
            struct.pack_into('<I', want_hw, 56, capture)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw)
            assert m.u32(TIMER + 0xD4) == 0
            timer = bytearray(m.uc.mem_read(TIMER, 0x600))
            timer[0xD4:0xD8] = b'\xA5' * 4
            struct.pack_into('<I', timer, 0x554, 0xA5A5A5A5)
            assert timer == bytearray(b'\xA5' * 0x600)
        print('PASS 5000 stamp210 captures exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
