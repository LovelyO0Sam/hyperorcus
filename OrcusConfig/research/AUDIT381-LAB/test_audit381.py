"""AUDIT381 hw_deferred exact Unicorn differential.

TIMER130 deferred decoder: random magic/mode/queue
depth/first sample/counter; compare tail, HW state,
stack sample, stall/decode calls against a model:

- magic bad or mode!=3: stock_tick tail, no writes
- depth 0: stall208 called, stock_tick tail
- depth>0: dequeue276 under primask (sample popped
  to stack, lift bit cleared by consumer), HW+52
  decode counter++, flag 0x2300f37d=1, stock decode
  0xe07ef18(stack+1, 6), stock_tick tail
stall208/decode are recorders; stock_tick hook-stop.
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
STOCK_TICK = 0xE06DD0C


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(381)
    tails = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE000E000, 0x1000)
        stall = b.symbols['stall208'] & ~1
        m.stub(stall, 0)
        m.stub(0xE07EF18, 0)
        names = {stall: 'stall', 0xE07EF18: 'decode'}

        def hook(uc, a, sz, d):
            if a == STOCK_TICK:
                tails.append('stock_tick')
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(20000):
            magic = rng.randrange(2)
            mode = rng.choice([0, 1, 2, 3, 3, 4])
            depth = rng.choice([0, 1, 2])
            first = struct.pack(
                '<BBBh hB'.replace(' ', ''),
                rng.randrange(256),
                rng.choice([0, 8, 0x80, 0x88, 0xFF]),
                rng.randrange(256), rng.choice([-100, 100]),
                rng.choice([-100, 100]), rng.randrange(256))
            spare = bytes(rng.randrange(256) for _ in range(8))
            counter = rng.choice([0, 0xFFFFFFFF])
            hw = bytearray(rng.randrange(256) for _ in range(256))
            hw[0] = mode
            hw[104] = depth
            hw[88:96] = first
            hw[128:136] = spare
            struct.pack_into('<I', hw, 48,
                             0x57313637 if magic else 0)
            struct.pack_into('<I', hw, 52, counter)
            want_hw = bytearray(hw)
            want_calls = []
            want_stack = None
            if magic and mode == 3:
                if depth == 0:
                    want_calls = ['stall']
                else:
                    out = bytearray(first)
                    if out[1] & 8:
                        out[3:8] = bytes(5)
                    out[1] &= ~8
                    want_stack = bytes(out)
                    want_hw[104] = depth - 1
                    if depth == 2:
                        want_hw[88:96] = spare
                    struct.pack_into(
                        '<I', want_hw, 52,
                        (counter + 1) & 0xFFFFFFFF)
                    want_calls = ['decode']
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(0x2300F37D, b'\xA5')
            tails.clear()
            m.calls.clear()
            m.run(b.symbols['hw_deferred'])
            assert tails == ['stock_tick'], trial
            got_calls = [names[a] for a, _, _ in m.calls
                         if a in names]
            assert got_calls == want_calls, (trial, magic,
                                             mode, depth)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw), \
                trial
            if want_stack is not None:
                # Sample sits at sp after push {r0,r1,r4,lr}
                # frame + dequeue strd [sp]: decode arg is
                # sp+1 at call time.
                decode_arg = [r0 for a, r0, _ in m.calls
                              if a == 0xE07EF18][0]
                assert bytes(m.uc.mem_read(decode_arg - 1, 8)) \
                    == want_stack
                assert [r1 for a, _, r1 in m.calls
                        if a == 0xE07EF18] == [6]
                assert m.byte(0x2300F37D) == 1
            else:
                assert m.byte(0x2300F37D) == 0xA5
    print('PASS 20000 hw_deferred invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
