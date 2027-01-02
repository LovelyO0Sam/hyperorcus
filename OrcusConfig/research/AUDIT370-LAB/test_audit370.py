"""AUDIT370 hw_isr_p3 exact Unicorn differential.

AUDIT329 checked p3 routing cases. This test compares
full HW, call sequence and exit registers against a
model over random mode, DMA token/flags bytes, lift
pause HW+106/107, queue depth and read counter:

- mode!=3 or (token & 0xf7)!=0xb7: no enqueue, no
  lift logic; still probe tail + read count
- lift flag (flags&8): if already paused, deliver
  as-is; else lift count HW+107++ (byte wrap) and
  pause HW+106=1, then enqueue
- motion flag (flags&0x80, no lift): pause cleared
- neither flag: pause state unchanged
- enqueue (idle282) called with depth in r6 iff
  status gate passes; probe tail control242
  always (no slew on this generation); read counter HW+4++ (u32 wrap); exit
  r6=0, r3 preserved for advance phase 0
enqueue/control are bx-lr recorders, advance is
hook-stop. No firmware change.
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
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC

HW = 0x23024000
BUF = 0x2FC0E814
BXLR = struct.pack('<H', 0x4770)


def model(hw, token, flags):
    hits = []
    if hw[0] == 3 and (token & 0xF7) == 0xB7:
        if flags & 8:
            if not hw[106]:
                hw[107] = (hw[107] + 1) & 0xFF
                hw[106] = 1
        elif flags & 0x80:
            hw[106] = 0
        hits.append('enqueue')
    hits += ['control']
    struct.pack_into('<I', hw, 4,
                     (struct.unpack_from('<I', hw, 4)[0] + 1)
                     & 0xFFFFFFFF)
    return hits


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(370)
    hits = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x2FC0E000, 0x1000)
        names = {}
        for sym, name in (('idle282', 'enqueue'),
                          ('slew208', 'slew'),
                          ('control242', 'control'),
                          ('hw_advance', 'advance')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            if name != 'advance':
                m.uc.mem_write(addr, BXLR)

        def hook(uc, a, sz, d):
            if a in names:
                if names[a] == 'advance':
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
                else:
                    hits.append(names[a])
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(30000):
            hw = bytearray(rng.randrange(256) for _ in range(256))
            hw[0] = rng.choice([0, 1, 2, 3, 3, 4])
            hw[104] = rng.choice([0, 1, 2, 255])
            hw[106] = rng.choice([0, 1, 2])
            hw[107] = rng.choice([0, 254, 255])
            struct.pack_into('<I', hw, 4,
                             rng.choice([0, 0xFFFFFFFF]))
            token = rng.choice([0xB7, 0xBF, 0xB6, 0x00, 0xFF])
            flags = rng.choice([0, 8, 0x80, 0x88, 0xFF, 0x7F])
            want_hw = bytearray(hw)
            want_hits = model(want_hw, token, flags)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(BUF, bytes([7, flags, token, 0, 0,
                                       0, 0, 0]))
            hits.clear()
            m.setreg('r3', 0)
            m.setreg('r4', HW)
            m.run(b.symbols['hw_isr_p3'])
            assert hits == want_hits, (trial, hw[0], token, flags)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw)
            assert m.reg('r6') == 0 and m.reg('r3') == 0
    print('PASS 30000 hw_isr_p3 invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
