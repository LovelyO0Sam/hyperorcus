"""AUDIT416 hw_advance sequence walk on W293.

AUDIT366 compared isolated invocations. This walk
chains 500 walks x 64 advances with state carried:
phase mostly cycles 0..7 with random restarts/skips,
adaptive bit flips, publish word drifts, previous
phase byte is whatever the prior advance stored.
Every step compares hits, HW block and sentinel
TIMER/SPIM/GPIO windows against the AUDIT366 model,
plus descriptor invariants (ptr/len bounds, both
length regs equal, exactly one kick per advance, slew only
after a stored 0). No firmware change.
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
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
BUF = 0x2FC0E800
ROUTE = [0, 4, 16, 12, 20, 0, 0, 0]
BXLR = struct.pack('<H', 0x4770)
WINDOWS = [(TIMER, 0x800), (SPIM, 0x800), (GPIO, 0x100)]


def model(hw, phase, adaptive):
    writes = {}
    length = 2
    if phase in (2, 3) and adaptive:
        length = 1
    if phase == 5:
        ptr = BUF + 28
    elif phase == 0 or phase > 5:
        ptr, length = BUF, 7
    else:
        ptr = BUF + 4 + 4 * phase
    writes[SPIM + 0x73C] = ptr
    writes[SPIM + 0x740] = length
    writes[SPIM + 0x708] = length
    writes[GPIO + 8] = 0x80
    cc = TIMER + 0x1C0
    if phase in (0, 6):
        writes[cc - 236] = 0x80000001
    writes[cc + ROUTE[phase]] = struct.unpack_from(
        '<I', hw, 16)[0]
    hits = ['guard']
    if phase < 5:
        if hw[1] == 0:
            hits.append('slew')
        hw[1] = phase
    else:
        hw[1] = 5 if phase == 5 else 0
        writes[TIMER + 0xC] = 1
        writes[TIMER] = 1
    return hits, writes


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(416)
    hits = []
    kicks = [0]
    steps = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        m.uc.mem_map(GPIO, 0x1000)
        names = {}
        for sym, name in (('deadline290', 'guard'),
                          ('slew208', 'slew'),
                          ('hw_isr_kick', 'kick')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            if name != 'kick':
                m.uc.mem_write(addr, BXLR)

        def hook(uc, a, sz, d):
            if a in names:
                if names[a] == 'kick':
                    kicks[0] += 1
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
                else:
                    hits.append(names[a])
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for walk in range(500):
            hw = bytearray(rng.randrange(256)
                           for _ in range(256))
            hw[1] = rng.choice([0, 1, 5, 255])
            phase = rng.randrange(8)
            adaptive = rng.randrange(2)
            for step in range(64):
                steps += 1
                # Drift: publish word and adaptive flip.
                if rng.random() < 0.2:
                    adaptive ^= 1
                struct.pack_into(
                    '<I', hw, 16, rng.randrange(1 << 32))
                struct.pack_into(
                    '<I', hw, 124,
                    (91 << 16) | (adaptive << 23))
                want_hw = bytearray(hw)
                want_hits, writes = model(
                    want_hw, phase, adaptive)
                m.uc.mem_write(HW, bytes(hw))
                for base, size in WINDOWS:
                    m.uc.mem_write(base, b'\xA5' * size)
                hits.clear()
                kicks[0] = 0
                m.setreg('r1', SPIM)
                m.setreg('r3', phase)
                m.setreg('r4', HW)
                m.run(b.symbols['hw_advance'])
                assert hits == want_hits, \
                    (walk, step, phase, hits, want_hits)
                assert kicks[0] == 1, \
                    (walk, step, phase, kicks[0])
                hw = bytearray(m.uc.mem_read(HW, 256))
                assert hw == want_hw, (walk, step, phase)
                for base, size in WINDOWS:
                    got = bytearray(m.uc.mem_read(base, size))
                    want = bytearray(b'\xA5' * size)
                    for addr, val in writes.items():
                        if base <= addr < base + size:
                            struct.pack_into(
                                '<I', want, addr - base, val)
                    assert got == want, \
                        (walk, step, phase, hex(base))
                # Descriptor invariants, read back live.
                ptr = m.u32(SPIM + 0x73C)
                ln1 = m.u32(SPIM + 0x740)
                ln2 = m.u32(SPIM + 0x708)
                assert ln1 == ln2 and ln1 in (1, 2, 7)
                assert BUF <= ptr <= BUF + 28
                assert ptr + ln1 <= BUF + 35
                assert (ptr - BUF) % 4 == 0 or phase == 0
                # Next phase: cycle, restart, or skip.
                r = rng.random()
                if r < 0.7:
                    phase = (phase + 1) % 8
                elif r < 0.85:
                    phase = 0
                else:
                    phase = rng.randrange(8)
    print(f'PASS {steps} chained hw_advance steps in '
          '500 walks exact vs model + descriptor invariants')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
