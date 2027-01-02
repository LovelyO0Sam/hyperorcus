"""AUDIT375 dispatch callback gate exact differential.

fifo.dispatch: worker callback handoff. Random latch
token byte, callback pointer (null / stub) and
HW+108 counter preset; compare dest bytes, counter
and callback invocation against a model:

- null callback: nothing
- token>>2 != 1 (outside 4..7, incl. 128 resetting):
  nothing, callback not invoked
- token 4..7: dest[0]=token&1 (lift bit), dest[1]=0
  (stock lift byte masked), HW+108++ u32 wrap, tail
  call callback with dest in r0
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
from unicorn.arm_const import UC_ARM_REG_R0

HW = 0x23024000
SAMPLE = 0x2300E04C
DEST = 0x2300F000
HOLDER = HW + 0x74
BXLR = struct.pack('<H', 0x4770)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(375)
    calls = []
    with Arm(im, layout=S.LAYOUT) as m:
        # Callback stub in a scratch RAM slot.
        stub = 0x2300F100
        m.uc.mem_write(stub, BXLR)

        def hook(uc, a, sz, d):
            if a == stub:
                calls.append(uc.reg_read(UC_ARM_REG_R0))
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(20000):
            token = rng.choice([0, 1, 3, 4, 5, 6, 7, 8,
                                127, 128, 255])
            has_cb = rng.randrange(2)
            counter = rng.choice([0, 1, 0xFFFFFFFF])
            dest = bytes(rng.randrange(256) for _ in range(8))
            m.uc.mem_write(SAMPLE, bytes([token]))
            m.put32(HOLDER, stub | 1 if has_cb else 0)
            m.put32(HW + 108, counter)
            m.uc.mem_write(DEST, dest)
            calls.clear()
            m.run(b.symbols['dispatch'], DEST, 0, 0, 0, 0,
                  HOLDER)
            fire = has_cb and (token >> 2) == 1
            want_dest = bytearray(dest)
            if fire:
                want_dest[0] = token & 1
                want_dest[1] = 0
            assert bytes(m.uc.mem_read(DEST, 8)) == \
                bytes(want_dest), (trial, token, has_cb)
            assert m.u32(HW + 108) == \
                ((counter + 1) & 0xFFFFFFFF if fire
                 else counter)
            assert calls == ([DEST] if fire else [])
    print('PASS 20000 dispatch invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
