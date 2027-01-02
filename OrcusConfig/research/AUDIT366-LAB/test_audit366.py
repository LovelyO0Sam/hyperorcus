"""AUDIT366 hw_advance exact Unicorn differential.

AUDIT315 checked DMA descriptor bounds for phases 0..7
x lift. This test transcribes hw_advance (recipe289
DMA + publish tail) into a model and compares every
write per invocation against the real W293 image over
random phase 0..7 (route table extent), adaptive bit,
previous phase byte and publish word, with sentinel
TIMER/SPIM/GPIO windows:

- DMA ptr/len: phase0/6/7 read7 len7 at buffer base,
  phase5 bank7 +28 len2, phase1..4 +4+4*phase len2,
  adaptive phase2/3 len1; both length regs written
- GPIO CS raise after descriptor commit
- subscribe word 0x80000001 at CC-236 iff phase 0/6
- publish HW+16 word at TIMER+0x1c0+route[phase],
  route = [0,4,16,12,20,0,0,0]
- phase byte: <5 stored as-is (slew iff previous
  phase byte was 0), 5 stored, >5 stored as 0, and
  phase>=5 kicks the timer (TIMER+0xc=TIMER=1)

guard (deadline290) and slew are bx-lr recorders;
kick is hook-stop. No firmware change.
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
    """Returns (hits, {addr: word}) for one advance."""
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
    rng = random.Random(366)
    hits = []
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
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
                else:
                    hits.append(names[a])
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(20000):
            hw = bytearray(rng.randrange(256) for _ in range(256))
            phase = rng.randrange(8)
            adaptive = rng.randrange(2)
            hw[1] = rng.choice([0, 1, 5, 255])
            word = (91 << 16) | (adaptive << 23)
            struct.pack_into('<I', hw, 124, word)
            want_hw = bytearray(hw)
            want_hits, writes = model(want_hw, phase, adaptive)
            m.uc.mem_write(HW, bytes(hw))
            for base, size in WINDOWS:
                m.uc.mem_write(base, b'\xA5' * size)
            hits.clear()
            m.setreg('r1', SPIM)
            m.setreg('r3', phase)
            m.setreg('r4', HW)
            m.run(b.symbols['hw_advance'])
            assert hits == want_hits, (trial, phase, hits)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw), \
                trial
            for base, size in WINDOWS:
                got = bytearray(m.uc.mem_read(base, size))
                want = bytearray(b'\xA5' * size)
                for addr, val in writes.items():
                    if base <= addr < base + size:
                        struct.pack_into('<I', want,
                                         addr - base, val)
                assert got == want, (trial, phase, hex(base))
    print('PASS 20000 hw_advance invocations exact vs model '
          '(DMA/CS/subscribe/publish/phase/slew)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
