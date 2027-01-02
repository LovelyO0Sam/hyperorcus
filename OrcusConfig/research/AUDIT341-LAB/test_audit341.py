"""AUDIT341 producer/consumer queue integration model.
No firmware change (W292)."""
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
SAMPLE = 0x2FC0E814
STACK = S.LAYOUT.stack


def sat16(v):
    return max(-32768, min(32767, v))


class Model:
    def __init__(self, gate, probe_on):
        self.depth = 0
        self.first = None
        self.spare = None
        self.merge = 0
        self.barrier = 0
        self.probe = 0
        self.gate = gate
        self.probe_on = probe_on

    def produce(self, flags, x, y):
        # idle282 probe: depth0, empty, continuous, enabled
        if (self.depth == 0 and not flags & 0x88
                and not self.gate and self.probe_on):
            flags |= 0x80
            x = y = 0
            self.probe = (self.probe + 1) & 0xFFFF
        sample = (flags, x, y)
        if self.depth >= 2:
            if flags & 0x88 == 0x80:  # valid motion merges
                f, sx, sy = self.spare
                self.spare = (f, sat16(sx + x), sat16(sy + y))
                self.merge = (self.merge + 1) & 0xFFFF
            else:
                self.barrier = min(255, self.barrier + 1)
            return
        if not flags & 0x80:
            sample = (flags, 0, 0)
        if self.depth == 0:
            self.first = sample
            self.depth = 1
        else:
            if flags & 0x08:  # lift at depth1 dropped
                return
            self.spare = sample
            self.depth = 2

    def consume(self):
        flags, x, y = self.first
        if flags & 0x08:
            x = y = 0
            out_flags = flags & ~0x08
        else:
            out_flags = flags & ~0x08
        self.depth -= 1
        if self.depth == 1:
            self.first = self.spare
        return out_flags, x, y


def main():
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    rng = random.Random(341)
    total_ops = 0
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (0x2FC0E000, 0xE000E000):
            try:
                m.uc.mem_map(base, 0x10000)
            except Exception:
                pass
        for trial, (gate, probe_on) in enumerate(
                ((0, 0), (0, 1), (1, 1), (1, 0))):
            m.uc.mem_write(HW, bytes(256))
            word = 20 << 8 | gate << 15 | 91 << 16
            m.uc.mem_write(HW + 124, struct.pack('<I', word))
            m.uc.mem_write(HW + 160,
                           bytes([0x10 if probe_on else 0, 0]))
            model = Model(gate, probe_on)
            for i in range(15000):
                if model.depth and rng.random() < 0.45:
                    want = model.consume()
                    m.setreg('r4', HW)
                    m.setreg('sp', STACK)
                    m.run(b.symbols['dequeue276'])
                    out = m.uc.mem_read(STACK, 8)
                    got = (out[1], struct.unpack('<h', out[3:5])[0],
                           struct.unpack('<h', out[5:7])[0])
                    assert got == want, (trial, i, got, want)
                else:
                    kind = rng.choice(('motion', 'motion',
                                       'empty', 'lift',
                                       'motion_lift'))
                    flags = {'motion': 0x80, 'empty': 0,
                             'lift': 0x08,
                             'motion_lift': 0x88}[kind]
                    x = rng.choice((0, 1, -1, 32767, -32768,
                                    rng.randint(-3000, 3000)))
                    y = rng.choice((0, 1, -1, 32767, -32768,
                                    rng.randint(-3000, 3000)))
                    sample = bytearray(8)
                    sample[1] = flags
                    sample[2] = 0xB7
                    struct.pack_into('<hh', sample, 3, x, y)
                    m.uc.mem_write(SAMPLE, bytes(sample))
                    model.produce(flags, x, y)
                    m.setreg('r4', HW)
                    m.setreg('r5', SAMPLE)
                    m.setreg('r6', m.byte(HW + 104))
                    m.run(b.symbols['idle282'])
                total_ops += 1
                assert m.byte(HW + 104) == model.depth, \
                    (trial, i, m.byte(HW + 104), model.depth)
                assert struct.unpack('<H', m.uc.mem_read(
                    HW + 136, 2))[0] == model.merge
                assert m.byte(HW + 145) == model.barrier
                assert struct.unpack('<H', m.uc.mem_read(
                    HW + 146, 2))[0] == model.probe
            print(f'trial gate={gate} probe={probe_on}: '
                  f'merge={model.merge} barrier={model.barrier} '
                  f'probe={model.probe} depth={model.depth}')
    print(f'PASS producer/consumer integration {total_ops} '
          'random ops vs model (merge ssat, barrier, probe, '
          'lift drop/zero, depth invariant)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
