"""AUDIT356 producer/consumer queue Unicorn differential.

Random produce (idle282/enqueue289/merge284) and consume
(dequeue276) operations against the real W293 image,
checked against an independent Python model: depth,
first/spare slots, XY zeroing, merge saturation, merge
and barrier counters, idle-probe counter, consumer
output and lift clearing.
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
SAMPLE = 0x2300F100
STACK = S.LAYOUT.stack


def sat16(v):
    return max(-32768, min(32767, v))


class Model:
    def __init__(self, gate, probe):
        self.depth = 0
        self.first = bytes(8)
        self.spare = bytes(8)
        self.merge_cnt = 0
        self.barrier = 0
        self.probe_cnt = 0
        self.token_word = 0
        self.gate = gate
        self.probe = probe

    def produce(self, s):
        s = bytearray(s)
        if self.depth == 0 and (s[1] & 0x88) == 0 \
                and not self.gate and self.probe:
            s[1] |= 128
            self.probe_cnt = (self.probe_cnt + 1) & 0xFFFF
            s[3:7] = bytes(4)
        if self.depth >= 2:
            if (s[1] & 0x88) == 0x80:
                sp = bytearray(self.spare)
                for off in (3, 5):
                    a = struct.unpack_from('<h', s, off)[0]
                    c = struct.unpack_from('<h', sp, off)[0]
                    struct.pack_into('<h', sp, off, sat16(a + c))
                self.spare = bytes(sp)
                self.merge_cnt = (self.merge_cnt + 1) & 0xFFFF
            else:
                self.barrier = min(255, self.barrier + 1)
            return
        if not (s[1] & 0x80):
            s[3:7] = bytes(4)
        if self.depth == 0:
            self.first = bytes(s)
            self.token_word = (s[0] << 16) | 0x707
        else:
            if s[1] & 0x08:
                return
            self.spare = bytes(s)
        self.depth += 1

    def consume(self):
        out = bytearray(self.first)
        if out[1] & 0x08:
            out[3:8] = bytes(5)
        out[1] &= ~0x08
        self.depth -= 1
        if self.depth:
            self.first = self.spare
        return bytes(out)


def main():
    b, im = firmware87.build(extended=293)
    rng = random.Random(356)
    ops = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE000E000, 0x1000)  # NVIC pend write
        for trial in range(300):
            gate = rng.randrange(2)
            probe = rng.randrange(2)
            model = Model(gate, probe)
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 124,
                           struct.pack('<I', gate << 15))
            m.uc.mem_write(HW + 160,
                           struct.pack('<H', probe << 4))
            for _ in range(40):
                ops += 1
                if model.depth and rng.randrange(3) == 0:
                    want = model.consume()
                    m.setreg('r4', HW)
                    m.run(b.symbols['dequeue276'])
                    got = bytes(m.uc.mem_read(STACK, 8))
                    assert got == want, (trial, got.hex(),
                                         want.hex())
                else:
                    flags = rng.choice(
                        [0x80, 0x80, 0x80, 0x88, 0x08, 0x00,
                         0x00, 0xFF, 0x7F])
                    s = struct.pack(
                        '<BBBh hB'.replace(' ', ''),
                        rng.randrange(256), flags,
                        rng.randrange(256),
                        rng.choice([-32768, -1000, -1, 0, 1,
                                    1000, 32767]),
                        rng.choice([-32768, -1000, -1, 0, 1,
                                    1000, 32767]),
                        rng.randrange(256))
                    model.produce(s)
                    m.uc.mem_write(SAMPLE, s)
                    m.setreg('r4', HW)
                    m.setreg('r5', SAMPLE)
                    m.setreg('r6', m.byte(HW + 104))
                    m.run(b.symbols['idle282'])
                assert m.byte(HW + 104) == model.depth
                assert bytes(m.uc.mem_read(HW + 88, 8)) == \
                    model.first, trial
                if model.depth >= 2 or model.merge_cnt:
                    assert bytes(m.uc.mem_read(HW + 128, 8)) == \
                        model.spare, trial
                assert struct.unpack(
                    '<H', m.uc.mem_read(HW + 136, 2))[0] == \
                    model.merge_cnt
                assert m.byte(HW + 145) == model.barrier
                assert struct.unpack(
                    '<H', m.uc.mem_read(HW + 146, 2))[0] == \
                    model.probe_cnt
                if model.token_word:
                    assert m.u32(HW + 12) == model.token_word
    print(f'PASS {ops} randomized queue ops vs model '
          '(produce/merge/barrier/probe/consume)')


if __name__ == '__main__':
    main()
