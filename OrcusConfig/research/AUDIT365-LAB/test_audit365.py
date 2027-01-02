"""AUDIT365 delivery saturation-counter scan.

Page4 delivery (and page8 cfg_get8, same snapshot
mechanism) expose the diagnostic counters. Two parts:

A. 20000 random full-range HW blocks: delivery output
   is exactly the 11 table words [0,1,13,27,25,2,36,
   37,34,35,31] + RF submit halfwords, cfg_get8 exactly
   its 12 words; header/tail sentinels and HW itself
   untouched. Saturated values (0xFF buckets/barrier,
   0xFFFF merge/recovery/drain/probe, 0xFFFFFFFF words)
   read back verbatim, no clamp/sign extension.

B. Drive each exposed counter through its real
   increment path across its boundary, then read it
   back through delivery:
   - skip buckets HW+148..151 saturate at 255
     (edge281 lost gate beats, each reason)
   - barrier HW+145 saturates at 255 (merge284)
   - merge HW+136, recovery HW+138, probe HW+146
     are u16 and wrap 0xFFFE -> 1 (documented wrap,
     driver deltas are modular)
   - skip HW+82 u16 wrap read via cfg_get8 word20
   Drain HW+140 is the same ldrh/adds/strh u16 form
   (fifo.py); covered by A at 0xFFFF.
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
SAMPLE = 0x2300F100
RF = 0x2300E02E
PAGE4 = [0, 1, 13, 27, 25, 2, 36, 37, 34, 35, 31]
PAGE8 = [31, 0, 1, 24, 29, 17, 18, 19, 20, 9, 13, 40]


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(365)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x1000)   # edge timer
        m.uc.mem_map(0xE000E000, 0x1000)   # NVIC pend

        def snapshot(sym, table, tail=b''):
            m.uc.mem_write(PACKET, b'\xA5' * 96)
            m.setreg('r4', PACKET)
            m.run(b.symbols[sym])
            got = bytes(m.uc.mem_read(PACKET, 96))
            assert got[:16] == b'\xA5' * 16
            words = struct.unpack_from(
                f'<{len(table)}I', got, 16)
            end = 16 + 4 * len(table)
            assert got[end + len(tail):] == \
                b'\xA5' * (96 - end - len(tail))
            if tail:
                assert got[end:end + len(tail)] == tail
            return words

        def delivery():
            return snapshot('delivery264', PAGE4,
                            bytes(m.uc.mem_read(RF, 4)))

        # A. Random exact snapshots, both pages.
        for trial in range(20000):
            hw = bytes(rng.randrange(256) for _ in range(256))
            if trial % 4 == 0:      # saturated counters
                hw = bytearray(hw)
                hw[144:152] = b'\xFF' * 8
                hw[136:142] = b'\xFF' * 6
                hw = bytes(hw)
            m.uc.mem_write(HW, hw)
            m.uc.mem_write(RF, struct.pack(
                '<HH', rng.randrange(65536),
                rng.randrange(65536)))
            want4 = tuple(struct.unpack_from('<I', hw, w * 4)[0]
                          for w in PAGE4)
            assert delivery() == want4, trial
            want8 = tuple(struct.unpack_from('<I', hw, w * 4)[0]
                          for w in PAGE8)
            assert snapshot('cfg_get8', PAGE8) == want8, trial
            assert bytes(m.uc.mem_read(HW, 256)) == hw
        print('PASS 20000 random delivery+cfg_get8 exact '
              'snapshots incl. saturated counters')

        def edge(kind, r2):
            m.setreg('r0', kind)
            m.setreg('r2', r2)
            m.setreg('r4', HW)
            m.setreg('r6', HW + 64)
            m.run(b.symbols['edge281'])

        def idle(depth, flags):
            sample = struct.pack('<BBBh hB'.replace(' ', ''),
                                 7, flags, 0, 100, -100, 0)
            m.uc.mem_write(SAMPLE, sample)
            m.setreg('r4', HW)
            m.setreg('r5', SAMPLE)
            m.setreg('r6', depth)
            m.run(b.symbols['idle282'])

        # B1. Buckets saturate at 255, each reason.
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW + 148, bytes([254, 254, 254, 254]))
        for reason in range(4):
            for _ in range(3):
                m.uc.mem_write(HW + 142, bytes([1, reason]))
                edge(1, 91)
        assert delivery()[7] == 0xFFFFFFFF
        print('PASS buckets saturate 255 x4 via edge281')

        # B2. Barrier saturates; merge wraps u16.
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW + 145, bytes([254]))
        m.uc.mem_write(HW + 136, struct.pack('<H', 0xFFFE))
        m.uc.mem_write(HW + 128, bytes(8))
        for _ in range(3):
            idle(2, 0x88)           # barrier sample
        for _ in range(3):
            idle(2, 0x80)           # merge sample
        words = delivery()
        assert (words[6] >> 8) & 0xFF == 255, hex(words[6])
        assert words[8] & 0xFFFF == 1, hex(words[8])
        print('PASS barrier saturates 255, merge u16 wraps')

        # B3. Recovery wraps u16 via gate stall.
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW + 138, struct.pack('<H', 0xFFFE))
        for _ in range(3):
            m.uc.mem_write(HW + 144, bytes([63]))
            edge(0, 91)
        assert delivery()[8] >> 16 == 1
        print('PASS recovery u16 wraps via gate stall')

        # B4. Probe wraps u16 via idle probe.
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW + 146, struct.pack('<H', 0xFFFE))
        m.uc.mem_write(HW + 160, struct.pack('<H', 0x10))
        for _ in range(3):
            idle(0, 0x00)
            m.uc.mem_write(HW + 104, bytes([0]))  # consume
        assert delivery()[6] >> 16 == 1
        print('PASS probe u16 wraps via idle282')

        # B5. Skip wraps u16, read via cfg_get8 word20.
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW + 82, struct.pack('<H', 0xFFFE))
        for _ in range(3):
            m.uc.mem_write(HW + 142, bytes([1, 0]))
            edge(1, 91)
        assert snapshot('cfg_get8', PAGE8)[8] >> 16 == 1
        print('PASS skip u16 wraps, cfg_get8 readout')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
