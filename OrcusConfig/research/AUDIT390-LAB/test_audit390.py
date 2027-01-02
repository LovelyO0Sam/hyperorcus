"""AUDIT390 legacy_load/legacy_save exact differential.

load: NVM_READ stub fills the 16B buffer with random
records (valid, complement-corrupt, high>4, read
error); compare r3 result, LEG snapshot write and
r0/r4/r5/r6 preservation vs model. Valid iff read rc
0, (flags|high<<8) ^ complement == 0x5AA5 and
high <= 4; then LEG halfword = record, r3 = record;
else r3 = 0 and LEG untouched.

save: random r0 halfword; NVM_WRITE stub records
args; buffer bytes 2..5 = value + complement, other
buffer bytes untouched, r3 preserved, call args
(0x1A72E0, BUF, 16).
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

LEG = 0x230240A0
BUF = 0x230240B0
NVM_READ = 0x0E0735C4
NVM_WRITE = 0x0E0735E0


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(390)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE0700000, 0x100000)
        for addr in (NVM_READ, NVM_WRITE):
            m.uc.mem_write(addr, bytes.fromhex('7047'))
        state = {}

        def nvm_read(mach):
            assert mach.reg('r0') == 0x1A72E0
            assert mach.reg('r1') == BUF
            assert mach.reg('r2') == 16
            mach.uc.mem_write(BUF, state['record'])
            return state['rc']

        def nvm_write(mach):
            state['args'] = (mach.reg('r0'), mach.reg('r1'),
                             mach.reg('r2'))
            state['buf'] = bytes(mach.uc.mem_read(BUF, 16))
            mach.setreg('r3', 0x1A72E1)  # odd MRAM addr clobber
            return 0

        m.stub(NVM_READ, effect=nvm_read)
        m.stub(NVM_WRITE, effect=nvm_write)

        for trial in range(20000):
            kind = rng.randrange(4)
            flags = rng.randrange(256)
            high = rng.choice([0, 1, 4, 5, 255])
            value = flags | high << 8
            comp = value ^ 0x5AA5
            if kind == 1:
                comp ^= 1 << rng.randrange(16)
            record = bytearray(rng.randbytes(16))
            struct.pack_into('<HH', record, 2, value, comp)
            state['record'] = bytes(record)
            state['rc'] = 1 if kind == 2 else 0
            valid = (state['rc'] == 0 and kind != 1
                     and high <= 4)
            m.uc.mem_write(LEG, b'\xEE' * 16)
            m.setreg('r4', 0x11111111)
            m.setreg('r5', 0x22222222)
            m.setreg('r6', 0x33333333)
            rc = m.run(b.symbols['legacy_load'], 0x44444444)
            assert rc == 0x44444444  # r0 preserved
            assert m.reg('r3') == (value if valid else 0), \
                (trial, kind, flags, high)
            leg = struct.unpack('<H', m.uc.mem_read(LEG, 2))[0]
            assert leg == (value if valid else 0xEEEE), trial
            assert (m.reg('r4'), m.reg('r5'), m.reg('r6')) == \
                (0x11111111, 0x22222222, 0x33333333)
        print('PASS 20000 legacy_load records exact vs model')

        for trial in range(5000):
            value = rng.randrange(65536)
            before = bytearray(rng.randbytes(16))
            m.uc.mem_write(BUF, bytes(before))
            m.setreg('r3', 0xABCDEF01)
            m.run(b.symbols['legacy_save'], value)
            assert state['args'] == (0x1A72E0, BUF, 16)
            want = bytearray(before)
            struct.pack_into('<HH', want, 2, value,
                             value ^ 0x5AA5)
            assert state['buf'] == bytes(want), trial
            assert m.reg('r3') == 0xABCDEF01
        print('PASS 5000 legacy_save records exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
