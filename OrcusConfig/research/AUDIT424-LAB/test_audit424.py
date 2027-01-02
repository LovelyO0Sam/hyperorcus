"""AUDIT424 cold/warm boot sequence on W293.

500 walks of repeated hw_init with residual state
between boots: cold garbage, then selector
sequence mixing 2 (full init: HW[0:0xD0] zeroed,
magic, config seed 0x015A1400 = phase20/period90/
gain1, tail HW[0xD0:] preserved, legacy_load
once) and !=2 (HW untouched, no legacy_load).
After each selector-2 boot, a cfg_set8 SET in
mode 0 and an hw_advance cycle run from the seed
state exact vs model, then garbage is scribbled
over HW[0:0xD0] to simulate a warm reboot with
residual counters/config. rc = stock rc always.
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
from unicorn.arm_const import UC_ARM_REG_PC

HW = 0x23024000
STOCK_INIT = 0xE0745E4
PACKET = 0x2300D340
SPIM = 0x5F9A5000
TIMER = 0x5F9A3000
GPIO = 0x5F938000
BUF = 0x2FC0E800
BXLR = struct.pack('<H', 0x4770)
SEED = 0x015A1400


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(424)
    boots = full = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0700000, 0x100000)
        m.uc.mem_map(TIMER, 0x3000)
        m.uc.mem_map(GPIO, 0x1000)
        m.uc.mem_write(STOCK_INIT, bytes.fromhex('7047'))
        state = {}

        def stock(mach):
            state['seq'].append('stock')
            return state['stock_rc']

        def legacy(mach):
            state['seq'].append('legacy_load')
            return mach.reg('r0')

        m.stub(STOCK_INIT, effect=stock)
        m.stub(b.symbols['legacy_load'] & ~1, effect=legacy)
        m.stub(b.symbols['legacy_save'] & ~1, 0)
        for sym in ('deadline290', 'slew208'):
            m.uc.mem_write(b.symbols[sym] & ~1, BXLR)
        kick = b.symbols['hw_isr_kick'] & ~1
        m.uc.hook_add(
            UC_HOOK_CODE,
            lambda uc, a, sz, d:
            uc.reg_write(UC_ARM_REG_PC, m.stop)
            if a == kick else None)

        for walk in range(500):
            hw = bytearray(rng.randbytes(256))
            m.uc.mem_write(HW, bytes(hw))
            for boot in range(rng.randrange(2, 7)):
                boots += 1
                selector = rng.choice([2, 2, 2, 0, 1, 3])
                stock_rc = rng.randrange(1 << 32)
                state.update(seq=[], stock_rc=stock_rc)
                rc = m.run(b.symbols['hw_init'], selector)
                want = bytearray(hw)
                want_seq = ['stock']
                if selector == 2:
                    full += 1
                    want[:0xD0] = bytes(0xD0)
                    struct.pack_into('<I', want, 0x30,
                                     0x57313637)
                    struct.pack_into('<I', want, 124, SEED)
                    want_seq.append('legacy_load')
                assert bytes(m.uc.mem_read(HW, 256)) == \
                    bytes(want), (walk, boot, selector)
                assert state['seq'] == want_seq
                assert rc == stock_rc
                hw = want
                if selector == 2:
                    # Seed decode + live SET/advance.
                    assert (SEED >> 8) & 255 == 20
                    assert (SEED >> 16) & 255 == 90
                    assert (SEED >> 24) & 7 == 1
                    ph = rng.randrange(128, 253)
                    pe = rng.randrange(80, 106) | 128
                    gain = rng.randrange(5)
                    m.uc.mem_write(PACKET + 14, bytes(
                        [ph, pe, gain, 0, 0]))
                    m.setreg('r4', PACKET)
                    assert m.run(b.symbols['cfg_set8']) == 1
                    word = ph << 8 | pe << 16 | gain << 24
                    assert m.u32(HW + 124) == word
                    # Adaptive (period bit7) advance p2.
                    m.setreg('r1', SPIM)
                    m.setreg('r3', 2)
                    m.setreg('r4', HW)
                    m.run(b.symbols['hw_advance'])
                    assert m.u32(SPIM + 0x73C) == BUF + 12
                    assert m.u32(SPIM + 0x740) == 1
                    assert m.byte(HW + 1) == 2
                    hw = bytearray(m.uc.mem_read(HW, 256))
                # Warm-reboot residual: scribble the
                # init-owned region, keep the tail.
                scribble = rng.randbytes(0xD0)
                hw[:0xD0] = scribble
                m.uc.mem_write(HW, bytes(hw))
    print(f'PASS {boots} boots ({full} full init) cold/warm '
          'sequence exact, seed SET/advance live')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
