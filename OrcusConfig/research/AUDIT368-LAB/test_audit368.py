"""AUDIT368 NEXT exact differential via hw_isr END path.

NEXT (recipe289.NEXT) is inline in hw_isr between the
length check and hw_advance; AUDIT364 stubbed past it
routing-only. This test drives the real END path
(wrap/stamp recorder stubs, advance hook-stop captures
exit phase r3) and compares full HW, TIMER/GPIO
sentinel windows and exit phase against a NEXT model
over random phase 1..5 (0 goes p3, >5 recovery: NEXT
unreachable), gate/adaptive bits, probe state
HW+121/123, read counter parity HW+4, TARGET HW+112
and DMA sample byte:

- adaptive phase!=3: exit phase+1, no state change
- adaptive phase3 first probe (HW+121=0): early byte
  HW+41=DMA, HW+121=2, close/release compares
  HW+112 / HW+112-252 to timer, exit 1 iff HW+123
  nonzero and read counter even, else 2
- adaptive phase3 last probe: late byte HW+43=DMA,
  exit 0
- ordinary phase3: release count HW+76++, pending/
  reason HW+142/143 cleared; exit phase+1 for
  phase 2/5, else 0
- END CS raise on GPIO unless adaptive phase2 held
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
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R3

HW = 0x23024000
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
DMA = 0x2FC0E814
BXLR = struct.pack('<H', 0x4770)


def model(hw, phase, adaptive, dma):
    """Mutates hw; returns (exit_phase, timer_writes,
    gpio_write_or_None)."""
    w = {}
    if phase == 5:                   # write_end timer kick
        w[4] = 1
    gpio = None if (adaptive and phase == 2) else 128
    if adaptive:
        if phase != 3:
            return phase + 1, w, gpio
        if hw[121] == 0:
            hw[41] = dma
            hw[121] = 2
            target = struct.unpack_from('<I', hw, 112)[0]
            w[0x54C] = target
            w[0x550] = (target - 252) & 0xFFFFFFFF
            reads = struct.unpack_from('<I', hw, 4)[0]
            exit_phase = 1 if hw[123] and not reads & 1 else 2
            return exit_phase, w, gpio
        hw[43] = dma
        return 0, w, gpio
    if phase == 3:
        struct.pack_into('<I', hw, 76,
                         (struct.unpack_from('<I', hw, 76)[0]
                          + 1) & 0xFFFFFFFF)
        struct.pack_into('<H', hw, 142, 0)
    return (phase + 1 if phase in (2, 5) else 0), w, gpio


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(368)
    exit_phase = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        m.uc.mem_map(GPIO, 0x1000)
        m.uc.mem_map(0x2FC0E000, 0x1000)
        for sym in ('hw_wrap', 'stamp210'):
            m.uc.mem_write(b.symbols[sym] & ~1, BXLR)
        advance = b.symbols['hw_advance'] & ~1

        def hook(uc, a, sz, d):
            if a == advance:
                exit_phase.append(uc.reg_read(UC_ARM_REG_R3))
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(30000):
            phase = rng.choice([1, 2, 3, 3, 4, 5])
            gate = rng.randrange(2)
            adaptive = rng.randrange(2)
            dma = rng.randrange(256)
            hw = bytearray(rng.randrange(256) for _ in range(256))
            hw[0] = 3                    # mode
            hw[1] = phase
            hw[33] = 0                   # forced
            hw[121] = rng.choice([0, 0, 1, 2, 255])
            hw[123] = rng.choice([0, 1, 255])
            struct.pack_into('<I', hw, 4,
                             rng.choice([0, 1, 2, 0xFFFFFFFF]))
            struct.pack_into('<I', hw, 76,
                             rng.choice([0, 0xFFFFFFFF]))
            struct.pack_into('<I', hw, 112,
                             rng.choice([0, 252, 1628,
                                         0xFFFFFFFF]))
            word = (20 << 8 | gate << 15 | 91 << 16
                    | adaptive << 23)
            struct.pack_into('<I', hw, 124, word)
            struct.pack_into('<I', hw, 48, 0x57313637)
            want_hw = bytearray(hw)
            want_exit, writes, gpio = model(want_hw, phase,
                                            adaptive, dma)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(TIMER, b'\xA5' * 0x600)
            m.uc.mem_write(GPIO, b'\xA5' * 0x100)
            exp_len = 1 if adaptive and phase in (2, 3) else 2
            for off, val in ((0x100, 1), (0x104, 1),
                             (0x108, 1), (0x70C, exp_len),
                             (0x744, exp_len)):
                m.uc.mem_write(SPIM + off, struct.pack('<I', val))
            m.uc.mem_write(DMA, bytes([dma]))
            exit_phase.clear()
            m.run(b.symbols['hw_isr'])
            assert exit_phase == [want_exit], \
                (trial, phase, adaptive, exit_phase, want_exit)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw), \
                trial
            got = bytearray(m.uc.mem_read(TIMER, 0x600))
            want = bytearray(b'\xA5' * 0x600)
            for off, val in writes.items():
                struct.pack_into('<I', want, off, val)
            assert got == want, (trial, phase, adaptive)
            got_gpio = bytearray(m.uc.mem_read(GPIO, 0x100))
            want_gpio = bytearray(b'\xA5' * 0x100)
            if gpio is not None:
                struct.pack_into('<I', want_gpio, 4, gpio)
            assert got_gpio == want_gpio, (trial, phase, adaptive)
            for off in (0x100, 0x104, 0x108):
                assert m.u32(SPIM + off) == 0
    print('PASS 30000 NEXT invocations exact vs model via '
          'hw_isr END path')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
