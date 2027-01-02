"""AUDIT411 producer/consumer queue random walk.

1000 walks x 50 ops of idle282 produce / dequeue276
consume against a queue model: depth 0->1 first,
1->2 spare, 2 merge into spare (buttons kept, x/y
saturating add); consume pops first and promotes
spare. Depth byte, both slots and popped sample
compared after every op.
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
SAMPLE = 0x2300F100


def pack(btn, x, y):
    return struct.pack('<BBBh hB'.replace(' ', ''),
                       btn, 0x80, 0, x, y, 0)


def sat(v):
    return max(-32768, min(32767, v))


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(411)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE000E000, 0x1000)
        for walk in range(1000):
            m.uc.mem_write(HW, bytes(256))
            m.put32(HW + 12, (1 << 16) | 0x707)
            queue = []  # list of (btn,x,y)
            for step in range(50):
                if queue and rng.random() < 0.45:
                    m.run(b.symbols['dequeue276'],
                          0, 0, 0, 0, HW)
                    popped = bytes(m.uc.mem_read(
                        S.LAYOUT.stack, 8))
                    assert popped == pack(*queue[0]), \
                        (walk, step, popped, queue)
                    queue.pop(0)
                else:
                    btn = rng.randrange(32)
                    x = rng.choice([rng.randrange(-100, 101),
                                    30000, -30000, 32767])
                    y = rng.choice([rng.randrange(-100, 101),
                                    30000, -30000, -32768])
                    m.uc.mem_write(SAMPLE, pack(btn, x, y))
                    m.run(b.symbols['idle282'], 0, 0, 0, 0,
                          HW, SAMPLE, len(queue))
                    if len(queue) < 2:
                        queue.append((btn, x, y))
                    else:
                        ob, ox, oy = queue[1]
                        queue[1] = (ob, sat(ox + x), sat(oy + y))
                assert m.byte(HW + 104) == len(queue), \
                    (walk, step, queue)
                if queue:
                    assert bytes(m.uc.mem_read(HW + 88, 8)) == \
                        pack(*queue[0]), (walk, step, queue)
                if len(queue) == 2:
                    assert bytes(m.uc.mem_read(HW + 128, 8)) == \
                        pack(*queue[1]), (walk, step, queue)
    print('PASS 1000 queue walks x 50 ops exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
