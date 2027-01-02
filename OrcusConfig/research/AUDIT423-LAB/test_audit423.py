"""AUDIT423 counter saturation combination on W293.

AUDIT365 drove each counter across its boundary in
isolation. Here all counters are preset near their
boundaries simultaneously and driven interleaved
for 5 rounds in one HW session: skip buckets
HW+148..151 and barrier HW+145 saturate at 255;
merge HW+136, recovery HW+138, drain HW+140,
probe HW+146 and skip HW+82 wrap u16 modularly;
queue spare merge and getXY same-token merge
ssat16 at both extremes. Final readout via
delivery264 snapshot plus direct HW checks: no
cross-talk between saturating/wrapping counters.
No firmware change.
"""
import os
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
Q, QBUF, LATCH, DEST = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x2300F200
PAGE4 = [0, 1, 13, 27, 25, 2, 36, 37, 34, 35, 31]
ROUNDS = 5


def packq(btn, x, y, flags=0x80):
    return struct.pack('<BBBhhB', btn, flags, 0, x, y, 0)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x1000)
        m.uc.mem_map(0xE000E000, 0x1000)
        m.uc.mem_write(HW, bytes(256))
        # Preset every counter near its boundary.
        m.uc.mem_write(HW + 148, bytes([254] * 4))
        m.uc.mem_write(HW + 145, bytes([254]))
        for off in (136, 138, 140, 146, 82):
            m.uc.mem_write(HW + off,
                           struct.pack('<H', 0xFFFE))
        m.uc.mem_write(HW + 160, struct.pack('<H', 0x10))
        m.put32(HW + 12, (1 << 16) | 0x707)

        def edge(kind, r2):
            m.setreg('r0', kind)
            m.setreg('r2', r2)
            m.setreg('r4', HW)
            m.setreg('r6', HW + 64)
            m.run(b.symbols['edge281'])

        def idle(depth, flags, x=100, y=-100):
            m.uc.mem_write(SAMPLE, packq(7, x, y, flags))
            m.setreg('r4', HW)
            m.setreg('r5', SAMPLE)
            m.setreg('r6', depth)
            m.run(b.symbols['idle282'])

        for rnd in range(ROUNDS):
            # Buckets + skip: one lost beat per reason.
            for reason in range(4):
                m.uc.mem_write(HW + 142, bytes([1, reason]))
                edge(1, 91)
            # Recovery: gate stall.
            m.uc.mem_write(HW + 144, bytes([63]))
            edge(0, 91)
            # Barrier sample, then merge sample with
            # queue-spare ssat at both extremes.
            idle(2, 0x88)
            m.uc.mem_write(HW + 128,
                           packq(7, 30000, -30000))
            idle(2, 0x80, 30000, -30000)
            assert bytes(m.uc.mem_read(HW + 128, 8)) == \
                packq(7, 32767, -32768), rnd
            # Probe sample at depth 0, then consume.
            idle(0, 0x00)
            m.uc.mem_write(HW + 104, bytes([0]))
            # Drain + XY ssat: 3 same-token slots.
            slots = [(30000, -30000), (30000, -30000),
                     (100, -100)]
            nib = 0
            for i, (dx, dy) in enumerate(slots):
                m.put32(QBUF + i * 4,
                        (dx & 0xFFFF) | (dy & 0xFFFF) << 16)
                nib |= 5 << ((QBUF + i * 4) & 28)
            m.put32(0x2300E048, nib)
            m.uc.mem_write(LATCH, b'\0')
            m.uc.mem_write(HW, bytes([3]))  # armed
            m.put32(Q, Q)
            m.put32(Q + 8, 4)
            m.put32(Q + 12, 8)
            m.put32(Q + 16, QBUF)
            m.put32(Q + 20, QBUF + 32)
            m.put32(Q + 24, QBUF)
            m.put32(Q + 28, QBUF + 12)
            m.put32(Q + 32, 3)
            m.put32(DEST, 0)
            assert m.run(b.symbols['getXY'], Q, DEST,
                         0xFFFFFFFF, 0xFFFFFFFF) == 0
            assert struct.unpack(
                '<hh', m.uc.mem_read(DEST, 4)) == \
                (32767, -32768), rnd
            m.uc.mem_write(HW, bytes([0]))

        # Direct HW checks.
        assert bytes(m.uc.mem_read(HW + 148, 4)) == \
            b'\xFF' * 4
        assert m.byte(HW + 145) == 255

        def u16(off):
            return struct.unpack(
                '<H', m.uc.mem_read(HW + off, 2))[0]
        assert u16(136) == (0xFFFE + ROUNDS) & 0xFFFF
        assert u16(138) == (0xFFFE + ROUNDS) & 0xFFFF
        assert u16(140) == (0xFFFE + 2 * ROUNDS) & 0xFFFF
        assert u16(146) == (0xFFFE + ROUNDS) & 0xFFFF
        # Skip increments on bucket beats and on the
        # recovery stall beat: 5 per round.
        assert u16(82) == (0xFFFE + 5 * ROUNDS) & 0xFFFF
        # Delivery snapshot readout agrees.
        m.uc.mem_write(PACKET, b'\xA5' * 96)
        m.setreg('r4', PACKET)
        m.run(b.symbols['delivery264'])
        words = struct.unpack_from('<11I',
                                   m.uc.mem_read(PACKET, 96),
                                   16)
        assert words[7] == 0xFFFFFFFF
        assert (words[6] >> 8) & 0xFF == 255
        assert words[8] & 0xFFFF == u16(136)
        assert words[8] >> 16 == u16(138)
        assert words[6] >> 16 == u16(146)
    print(f'PASS saturation combination {ROUNDS} rounds: '
          'buckets/barrier saturate, merge/recovery/'
          'drain/probe/skip wrap, XY+queue ssat, '
          'no cross-talk')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
