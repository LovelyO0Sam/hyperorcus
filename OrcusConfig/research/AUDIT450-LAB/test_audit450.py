"""AUDIT450 interrupt interleave x DMA boundary, all phases.

hw_advance preempted at every instruction boundary
(pair.preempt) for phase 0..15 x adaptive (AUDIT434 used
{0,2,3,5,7}), nested phase offset +5 mod 16:
- queue producer idle282 interrupt: DMA descriptor
  exact vs model and queue depth/first/spare exact
  at every boundary (valid serialization)
- cfg_set8 flipping the adaptive bit interrupt:
  ptr exact, length is the old or the new adaptive
  length (never torn), both length regs agree,
  cfg word final is the new config, phase byte
  stored
- nested hw_advance (phase+3) census: descriptor
  can tear (ptr/len from different phases, length
  regs disagree) -- but the only callers are the
  ISR-side tail branches hw_realign/hw_isr_p3/
  hw_isr, so same-path re-entry needs a higher
  priority interrupt re-entering the ISR path;
  outcomes are censused, bounded to the two
  phases' ptr/len/stored values. No firmware
  change (recorded, not hard-fixed).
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
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
from capstone import (Cs, CS_ARCH_ARM, CS_MODE_THUMB,
                      CS_MODE_MCLASS)

HW = 0x23024000
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
BUF = 0x2FC0E800
PACKET = 0x2300D340
QSAMPLE = 0x2300F200
BXLR = struct.pack('<H', 0x4770)
A = struct.pack('<BBBhhB', 1, 0x80, 0, 10, 20, 0)
B = struct.pack('<BBBhhB', 2, 0x80, 0, 30, 40, 0)


def desc(phase, adaptive):
    length = 1 if phase in (2, 3) and adaptive else 2
    if phase == 5:
        ptr = BUF + 28
    elif phase == 0 or phase > 5:
        ptr, length = BUF, 7
    else:
        ptr = BUF + 4 + 4 * phase
    stored = phase if phase < 5 else (5 if phase == 5 else 0)
    return ptr, length, stored


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free),
            max(n for _, n in free)) == (33, 8)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    alloc = [x for x in b.allocations
             if x['name'] == 'hw_advance'][0]
    addr, n = int(alloc['address'], 16), alloc['bytes']
    bounds = [i.address for i in md.disasm(im.get(addr, n), addr)]
    # Caller census: ISR-side tail branches only.
    target = b.symbols['hw_advance'] & ~1
    callers = set()
    for al in b.allocations:
        a0, n0 = int(al['address'], 16), al['bytes']
        for i in md.disasm(im.get(a0, n0), a0):
            if i.mnemonic in ('bl', 'b.w', 'b') and \
                    i.op_str.startswith('#') and \
                    int(i.op_str[1:], 0) == target:
                callers.add(al['name'])
    assert callers == {'hw_realign', 'hw_isr_p3', 'hw_isr'}, callers
    print(f'PASS hw_advance callers ISR-side only {sorted(callers)}')
    # Second level: who branches to those callers?
    # Nested advance needs an interrupt re-entering
    # this ISR path; patched code writes no NVIC
    # priority registers (stock priorities are a
    # hardware-record item, not offline-provable).
    for name in sorted(callers):
        tgt = b.symbols[name] & ~1
        up = set()
        for al in b.allocations:
            a0, n0 = int(al['address'], 16), al['bytes']
            for i in md.disasm(im.get(a0, n0), a0):
                if i.mnemonic in ('bl', 'b.w', 'b') and \
                        i.op_str.startswith('#') and \
                        int(i.op_str[1:], 0) == tgt:
                    up.add(al['name'])
        print(f'caller census {name}: from {sorted(up)}')

    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        m.uc.mem_map(GPIO, 0x1000)
        m.uc.mem_map(0xE000E000, 0x1000)
        m.stub(b.symbols['legacy_save'] & ~1, 0)
        for sym in ('deadline290', 'slew208'):
            m.uc.mem_write(b.symbols[sym] & ~1, BXLR)
        kick = b.symbols['hw_isr_kick'] & ~1
        m.uc.hook_add(
            UC_HOOK_CODE,
            lambda uc, a, sz, d:
            uc.reg_write(UC_ARM_REG_PC, m.stop)
            if a == kick else None)

        def setup(phase, adaptive):
            hw = bytearray(256)
            struct.pack_into('<I', hw, 16, 0x11223344)
            struct.pack_into(
                '<I', hw, 124,
                (91 << 16) | (adaptive << 23) | (128 << 8))
            hw[88:96] = A
            hw[104] = 1
            struct.pack_into('<I', hw, 12, (1 << 16) | 0x707)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(QSAMPLE, B)
            for off in (0x73C, 0x740, 0x708):
                m.put32(SPIM + off, 0)

        cases = {'prod': 0, 'cfg': 0, 'nested': 0}
        torn = 0
        for phase in range(16):
            for adaptive in (0, 1):
                ptr, length, stored = desc(phase, adaptive)
                first = (b.symbols['hw_advance'],
                         (0, SPIM, 0, phase, HW))
                for at in bounds:
                    # Producer interrupt.
                    setup(phase, adaptive)
                    hit = m.preempt(
                        first,
                        (b.symbols['idle282'],
                         (0, 0, 0, 0, HW, QSAMPLE, 1)), at)
                    if hit:
                        cases['prod'] += 1
                        assert m.u32(SPIM + 0x73C) == ptr
                        assert m.u32(SPIM + 0x740) == length
                        assert m.u32(SPIM + 0x708) == length
                        assert m.byte(HW + 1) == stored
                        assert m.byte(HW + 104) == 2
                        assert bytes(m.uc.mem_read(
                            HW + 88, 8)) == A
                        assert bytes(m.uc.mem_read(
                            HW + 128, 8)) == B
                    # cfg adaptive-flip interrupt.
                    setup(phase, adaptive)
                    pe = 91 | ((adaptive ^ 1) << 7)
                    m.uc.mem_write(PACKET + 14,
                                   bytes([128, pe, 0, 0, 0]))
                    hit = m.preempt(
                        first,
                        (b.symbols['cfg_set8'],
                         (0, 0, 0, 0, PACKET)), at)
                    if hit:
                        cases['cfg'] += 1
                        _, new_len, _ = desc(phase, adaptive ^ 1)
                        assert m.u32(SPIM + 0x73C) == ptr
                        assert m.u32(SPIM + 0x740) in \
                            (length, new_len)
                        assert m.u32(SPIM + 0x708) == \
                            m.u32(SPIM + 0x740)
                        assert m.byte(HW + 1) == stored
                        assert m.u32(HW + 124) == \
                            (128 << 8) | (pe << 16)
                    # Nested advance census.
                    setup(phase, adaptive)
                    phase2 = (phase + 5) % 16
                    ptr2, len2, stored2 = desc(phase2, adaptive)
                    hit = m.preempt(
                        first,
                        (b.symbols['hw_advance'],
                         (0, SPIM, 0, phase2, HW)), at)
                    if hit:
                        cases['nested'] += 1
                        got = (m.u32(SPIM + 0x73C),
                               m.u32(SPIM + 0x740),
                               m.u32(SPIM + 0x708),
                               m.byte(HW + 1))
                        assert got[0] in (ptr, ptr2), got
                        assert got[1] in (length, len2), got
                        assert got[2] in (length, len2), got
                        assert got[3] in (stored, stored2), got
                        if got not in ((ptr, length, length,
                                        stored),
                                       (ptr2, len2, len2,
                                        stored2)):
                            torn += 1
    print(f'PASS interleave boundaries exact {cases}; '
          f'nested-advance torn outcomes censused {torn} '
          '(ISR-side callers only)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
