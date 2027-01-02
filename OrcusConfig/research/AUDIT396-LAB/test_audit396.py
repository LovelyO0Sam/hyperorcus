"""AUDIT396 hw_init cold-boot exact differential.

Random garbage HW (256B) and selector/stock rc:
- selector != 2: HW untouched, rc = stock rc,
  legacy_load not called
- selector == 2: HW[0:0xD0] zeroed, magic at +0x30,
  config seed 0x015A1400 at +124, HW[0xD0:] garbage
  preserved, legacy_load called once, rc = stock rc
  (legacy_load preserves r0)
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
STOCK_INIT = 0xE0745E4


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(396)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0700000, 0x100000)
        m.uc.mem_write(STOCK_INIT, bytes.fromhex('7047'))
        state = {}

        def stock(mach):
            state['seq'].append('stock')
            return state['stock_rc']

        def legacy(mach):
            state['seq'].append('legacy_load')
            return mach.reg('r0')  # preserves r0

        m.stub(STOCK_INIT, effect=stock)
        m.stub(b.symbols['legacy_load'] & ~1, effect=legacy)
        for trial in range(5000):
            selector = rng.choice([0, 1, 2, 2, 3, 255])
            stock_rc = rng.randrange(1 << 32)
            garbage = rng.randbytes(256)
            state.update(seq=[], stock_rc=stock_rc)
            m.uc.mem_write(HW, garbage)
            rc = m.run(b.symbols['hw_init'], selector)
            want_hw = bytearray(garbage)
            want_seq = ['stock']
            if selector == 2:
                want_hw[:0xD0] = bytes(0xD0)
                struct.pack_into('<I', want_hw, 0x30, 0x57313637)
                struct.pack_into('<I', want_hw, 124, 0x015A1400)
                want_seq.append('legacy_load')
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw), \
                (trial, selector)
            assert state['seq'] == want_seq, trial
            assert rc == stock_rc, (trial, rc, stock_rc)
    print('PASS 5000 hw_init cold-boot invocations exact '
          'vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
