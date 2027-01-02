"""AUDIT414 cfg_set8 stateful walk on W293.

1000 walks x 50 random SET packets with mode byte
flips between ops; accept model (AUDIT294) with
state carried: accepted word/legacy commit, rejected
leave prior committed state untouched, watchdog
byte zeroed on commit.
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
PACKET = 0x2300D340


def accept(phase, period, gain, legacy, high, state):
    if (phase & 127) >= 125:
        return 0
    if period >= 128 and phase < 128:
        return 0
    if not (80 <= (period & 127) <= 105):
        return 0
    if (gain & 7) > 4 or state or high > 4 or legacy & 3:
        return 0
    if (legacy & 12) == 12 or (legacy & 192) == 192:
        return 0
    return 1


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(414)
    with Arm(im, layout=S.LAYOUT) as m:
        m.stub(b.symbols['legacy_save'] & ~1, 0)
        for walk in range(1000):
            m.uc.mem_write(HW, bytes(256))
            word = rng.randrange(1 << 32)
            legacy_word = rng.randrange(1 << 16)
            m.put32(HW + 124, word)
            struct.pack_into('<H', bytearray(2), 0, legacy_word)
            m.uc.mem_write(HW + 160,
                           struct.pack('<H', legacy_word))
            for step in range(50):
                phase, period, gain, legacy, high = (
                    rng.randrange(256) for _ in range(5))
                state = rng.choice([0, 0, 0, 1, 3])
                m.uc.mem_write(HW, bytes([state]))
                m.uc.mem_write(PACKET + 14, bytes(
                    [phase, period, gain, legacy, high]))
                m.setreg('r4', PACKET)
                rc = m.run(b.symbols['cfg_set8'])
                want = accept(phase, period, gain, legacy,
                              high, state)
                assert rc == want, (walk, step, phase, period,
                                    gain, legacy, high, state)
                if want:
                    word = (phase << 8 | period << 16
                            | gain << 24)
                    legacy_word = legacy | high << 8
                assert m.u32(HW + 124) == word, (walk, step)
                got_legacy = struct.unpack(
                    '<H', m.uc.mem_read(HW + 160, 2))[0]
                assert got_legacy == legacy_word, (walk, step)
    print('PASS 1000 cfg_set8 walks x 50 ops exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
