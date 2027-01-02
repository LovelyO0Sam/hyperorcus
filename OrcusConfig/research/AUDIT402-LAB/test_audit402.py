"""AUDIT402 write_delta interpreter exact differential.

Compact inline-data entry: LR-1 displacement byte,
[LR] count, u16 base/patch table offsets in the
0xE08 segment. For i in count: reg = registers255
table (offset +66 if count==64, +1 if count==65)
[i], val = base[i]; patch entry (index|0x80?,
[reg], val) overrides when index matches. Sensor
writes recorded; return LR = LR+disp+500 (disp 0 ->
common tail, checked separately by symbol).
Random tables/patches/counts 1..70.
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

WR = 0xE06DAE0
SEG = 0xE080000
BASE_OFF = 0x1000
PATCH_OFF = 0x2000
INLINE = 0x2303F000 - 515
REGS_ADDR = 0xE085F46


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    regs = im.get(REGS_ADDR, 130)
    rng = random.Random(402)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0600000, 0x100000)
        m.uc.mem_write(WR, bytes.fromhex('7047'))
        seq = []
        m.stub(WR, effect=lambda mach: seq.append(
            (mach.reg('r0') & 0xFF, mach.reg('r1') & 0xFF)) or 1)
        for trial in range(5000):
            count = rng.choice([1, 2, 5, 63, 64, 65, 66, 70])
            base = bytes(rng.randrange(256) for _ in range(count))
            # Random patch list: sorted unique indices.
            idx = sorted(rng.sample(range(count),
                                    rng.randrange(count + 1)))
            patch = bytearray()
            overrides = {}
            for i in idx:
                if rng.random() < 0.5:
                    reg, val = rng.randrange(256), \
                        rng.randrange(256)
                    patch += bytes([i | 0x80, reg, val])
                    overrides[i] = (reg, val)
                else:
                    val = rng.randrange(256)
                    patch += bytes([i, val])
                    overrides[i] = (None, val)
            patch += b'\xff'
            m.uc.mem_write(SEG + BASE_OFF, base)
            m.uc.mem_write(SEG + PATCH_OFF, bytes(patch))
            # Inline: disp byte, count, base_off, patch_off.
            # Return target = lr + disp + 500; choose lr so
            # disp lands on stop.
            lr = INLINE + 5
            disp = (m.stop - 500 - lr) & 0xFF
            assert lr + disp + 500 == m.stop
            m.uc.mem_write(INLINE + 4, bytes([disp, count]) +
                           struct.pack('<HH', BASE_OFF,
                                       PATCH_OFF))
            seq.clear()
            m.setreg('lr', lr)
            # run() resets lr; emulate entry manually.
            m.setreg('sp', S.LAYOUT.stack)
            m.uc.emu_start(b.symbols['write_delta'] | 1,
                           m.stop, count=100000)
            assert m.reg('pc') == m.stop, (trial, hex(m.reg('pc')))
            shift = 66 if count == 64 else 1 if count == 65 else 0
            want = []
            for i in range(count):
                reg, val = regs[shift + i], base[i]
                if i in overrides:
                    oreg, val = overrides[i]
                    if oreg is not None:
                        reg = oreg
                want.append((reg, val))
            assert seq == want, (trial, count, seq, want)
    print('PASS 5000 write_delta interpretations exact '
          'vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
