"""AUDIT393 quiesce/hw_stop_b2/hw_stop_c exact differentials.

quiesce: random SPIM event words; model rc/write seq:
+0x80=0 always; rc1 immediately if STARTED==0 or
END!=0 or STOPPED!=0; else TASKS_STOP=1, poll END
(static in harness): nonzero -> rc1, zero for 128
polls -> HW[0]=2, SPIM+0x308=4, rc0 (timeout path).

hw_stop_b2: fixed SPIM write sequence, rc1.
hw_stop_c: GPIO CS, DPPIC+0x508=HW[2], NVIC pend
clear 32, busy+df78 bytes clear, HW diag wipe
56..84, HW[0]=HW[1]=0, rc1; write order exact.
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
from unicorn import UC_HOOK_MEM_WRITE

HW = 0x23024000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
DPPIC = GPIO + 0x69000
NVIC = 0xE000E2B4


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(393)
    writes = []
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (SPIM, GPIO, DPPIC, 0xE000E000):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass

        def hook(uc, access, addr, size, value, data):
            writes.append((addr, value & ((1 << (8 * size)) - 1)))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, hook)

        def watched():
            return [(a, v) for a, v in writes
                    if SPIM <= a < SPIM + 0x800
                    or GPIO <= a < GPIO + 0x100
                    or DPPIC <= a < DPPIC + 0x600
                    or a in (HW, HW + 1, NVIC,
                             0x2300E1EC, 0x2300DF78)
                    or HW + 56 <= a < HW + 88]

        for trial in range(5000):
            started, end, stopped = (
                rng.choice([0, 1]) for _ in range(3))
            m.uc.mem_write(SPIM, b'\xA5' * 0x800)
            m.uc.mem_write(HW, bytes(256))
            m.put32(SPIM + 0x100, started)
            m.put32(SPIM + 0x104, end)
            m.put32(SPIM + 0x108, stopped)
            m.setreg('r4', HW)
            writes.clear()
            rc = m.run(b.symbols['quiesce'])
            want = [(SPIM + 0x80, 0)]
            if started and not end and not stopped:
                want += [(SPIM + 4, 1), (HW, 2),
                         (SPIM + 0x308, 4)]
                want_rc = 0
            else:
                want_rc = 1
            assert rc == want_rc, (trial, started, end, stopped)
            assert watched() == want, (trial, watched())
        print('PASS 5000 quiesce invocations exact vs model')

        m.uc.mem_write(SPIM, b'\xA5' * 0x800)
        writes.clear()
        rc = m.run(b.symbols['hw_stop_b2'])
        want = [(SPIM + 0x740, 0), (SPIM + 0x708, 0),
                (SPIM + 0x304, 4), (SPIM + 0x500, 7),
                (SPIM + 0x100, 0), (SPIM + 0x104, 0),
                (SPIM + 0x108, 0)]
        assert rc == 1 and watched() == want, watched()
        print('PASS hw_stop_b2 write sequence exact')

        for trial in range(2000):
            hw = bytearray(rng.randbytes(256))
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(GPIO, b'\xA5' * 0x100)
            m.uc.mem_write(DPPIC, b'\xA5' * 0x600)
            writes.clear()
            rc = m.run(b.symbols['hw_stop_c'])
            want = [(GPIO + 4, 0x80),
                    (DPPIC + 0x508, hw[2]), (NVIC, 32),
                    (0x2300E1EC, 0), (0x2300DF78, 0)]
            want += [(HW + off, 0)
                     for off in range(84, 52, -4)]
            want += [(HW, 0), (HW + 1, 0)]
            assert rc == 1, trial
            assert watched() == want, (trial, watched())
        print('PASS 2000 hw_stop_c invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
