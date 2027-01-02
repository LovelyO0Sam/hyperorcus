"""AUDIT418 DMA descriptor invariants + write order.

Exhaustive phase 0..7 x adaptive x previous phase
byte {0,1,5,255} x publish patterns on W293,
recording every memory write via Unicorn hook and
comparing the exact ordered write sequence against
a model. Invariants asserted on the live sequence:
descriptor (ptr, len, len) committed before GPIO
CS raise, CS before subscribe/publish, phase byte
after publish, timer writes last and only for
phase>=5, no writes outside the whitelist, ptr
4-aligned, ptr+len within BUF..BUF+35, adaptive
shrinks only phase 2/3 (2->1). No firmware change.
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
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC

HW = 0x23024000
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
BUF = 0x2FC0E800
ROUTE = [0, 4, 16, 12, 20, 0, 0, 0]
BXLR = struct.pack('<H', 0x4770)


def model_writes(phase, adaptive, publish):
    length = 2
    if phase in (2, 3) and adaptive:
        length = 1
    if phase == 5:
        ptr = BUF + 28
    elif phase == 0 or phase > 5:
        ptr, length = BUF, 7
    else:
        ptr = BUF + 4 + 4 * phase
    w = [(SPIM + 0x73C, 4, ptr),
         (SPIM + 0x740, 4, length),
         (SPIM + 0x708, 4, length),
         (GPIO + 8, 4, 0x80)]
    cc = TIMER + 0x1C0
    if phase in (0, 6):
        w.append((cc - 236, 4, 0x80000001))
    w.append((cc + ROUTE[phase], 4, publish))
    stored = phase if phase < 5 else (5 if phase == 5 else 0)
    w.append((HW + 1, 1, stored))
    if phase >= 5:
        w += [(TIMER + 0xC, 4, 1), (TIMER, 4, 1)]
    return w


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        m.uc.mem_map(GPIO, 0x1000)
        for sym in ('deadline290', 'slew208'):
            m.uc.mem_write(b.symbols[sym] & ~1, BXLR)
        kick = b.symbols['hw_isr_kick'] & ~1
        m.uc.hook_add(
            UC_HOOK_CODE,
            lambda uc, a, sz, d:
            uc.reg_write(UC_ARM_REG_PC, m.stop)
            if a == kick else None)
        writes = []
        m.uc.hook_add(
            UC_HOOK_MEM_WRITE,
            lambda uc, acc, a, sz, val, d:
            writes.append((a, sz, val)))
        for phase in range(8):
            for adaptive in (0, 1):
                for prev in (0, 1, 5, 255):
                    for publish in (0, 0x11223344,
                                    0xFFFFFFFF, 0x80000001):
                        cases += 1
                        hw = bytearray(256)
                        hw[1] = prev
                        struct.pack_into('<I', hw, 16, publish)
                        struct.pack_into(
                            '<I', hw, 124,
                            (91 << 16) | (adaptive << 23))
                        m.uc.mem_write(HW, bytes(hw))
                        writes.clear()
                        m.setreg('r1', SPIM)
                        m.setreg('r3', phase)
                        m.setreg('r4', HW)
                        m.run(b.symbols['hw_advance'])
                        want = model_writes(
                            phase, adaptive, publish)
                        assert writes == want, \
                            (phase, adaptive, prev, publish,
                             writes, want)
                        # Invariants on the live sequence.
                        addrs = [a for a, _, _ in writes]
                        assert addrs.index(GPIO + 8) == 3
                        ptr = writes[0][2]
                        assert ptr % 4 == 0
                        assert BUF <= ptr
                        assert ptr + writes[1][2] <= BUF + 35
                        assert writes[1][2] == writes[2][2]
                        timer_writes = [
                            a for a in addrs
                            if a in (TIMER, TIMER + 0xC)]
                        assert bool(timer_writes) == \
                            (phase >= 5)
                        if timer_writes:
                            assert addrs[-2:] == \
                                [TIMER + 0xC, TIMER]
    print(f'PASS {cases} exhaustive DMA descriptor cases: '
          'exact write order + invariants')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
