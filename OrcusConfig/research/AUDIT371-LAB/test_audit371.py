"""AUDIT371 control242 exact Unicorn differential.

The probe-tail controller routes gate/adaptive polls
to edge281 by kind and runs the legacy continuous
controller otherwise. AUDIT340/314 checked controller
invariants; this test compares full HW, U output byte,
edge route kind/period and exit r3 against a model
over random HW/DMA sample:

- token (buf[2]|8)!=191 or lift flag: reset kind0
- motion flag: hit count HW+72++ first, then kind1
  route if gate bit set; plain path strong/weak XY
  test ((u16+1)&0xffff>2 on either axis), weak ->
  reset, strong -> HW+81 saturating count (restarted
  to 1 when HW+83 rearm fires: movs r0,#0 clobbers
  the count base), rearm window HW+82=14/0, period
  reduced by gain while window open, floored at 80
- empty: kind2 route if gate; plain miss count
  HW+68++ only when HW+81 nonzero, HW+83 latch
- reset plain: HW+80..83 word collapsed to U byte,
  then choose: U byte + 0x2fc0e809 written and r3=1
  iff period changed, else r3=0
edge281 is a bx-lr recorder capturing kind/period.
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
from unicorn.arm_const import (UC_ARM_REG_R0, UC_ARM_REG_R2)

HW = 0x23024000
BUF = 0x2FC0E814
U_OUT = 0x2FC0E809
BXLR = struct.pack('<H', 0x4770)


def u32(hw, off):
    return struct.unpack_from('<I', hw, off)[0]


def model(hw, buf):
    """Mutates hw; returns (edge_kind_or_None, exit_r3
    or None if routed, u_write_or_None)."""
    gate = (u32(hw, 124) >> 15) & 1
    period = hw[126]
    gainrun = hw[127]

    def choose(r2):
        if hw[80] != r2:
            hw[80] = r2
            return None, 1, r2
        return None, 0, None

    def reset():
        if gate:
            return 0, None, None
        struct.pack_into('<I', hw, 80, hw[80])
        return choose(period)

    token, flags = buf[2], buf[1]
    if (token | 8) != 191 or flags & 8:
        return reset()
    if flags & 128:                  # motion
        struct.pack_into('<I', hw, 72,
                         (u32(hw, 72) + 1) & 0xFFFFFFFF)
        if gate:
            return 1, None, None
        x = buf[3] | buf[4] << 8
        y = buf[5] | buf[6] << 8
        if ((x + 1) & 0xFFFF) <= 2 and \
                ((y + 1) & 0xFFFF) <= 2:
            return reset()
        # strong
        if hw[83]:
            run = gainrun & 248 or 40
            hw[82] = 14 if hw[81] >= run else 0
            hw[83] = 0
            hw[81] = 1       # movs r0,#0 restarts count
        elif hw[81] < 255:
            hw[81] += 1
        r2 = period
        if hw[82]:
            hw[82] -= 1
            r2 = max(period - (gainrun & 7), 80)
        return choose(r2)
    # empty
    if gate:
        return 2, None, None
    if hw[81] == 0:
        return reset()
    struct.pack_into('<I', hw, 68,
                     (u32(hw, 68) + 1) & 0xFFFFFFFF)
    if hw[83]:
        return reset()
    hw[83] = 1
    return None, 0, None


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(371)
    edge_calls = []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x2FC0E000, 0x1000)
        edge = b.symbols['edge281'] & ~1
        m.uc.mem_write(edge, BXLR)

        def hook(uc, a, sz, d):
            if a == edge:
                edge_calls.append(
                    (uc.reg_read(UC_ARM_REG_R0),
                     uc.reg_read(UC_ARM_REG_R2)))
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(40000):
            hw = bytearray(rng.randrange(256) for _ in range(256))
            for off in (80, 81, 82, 83, 126, 127):
                hw[off] = rng.choice(
                    [0, 1, 7, 14, 40, 79, 80, 91, 105, 127,
                     128, 219, 248, 254, 255])
            word = (20 << 8 | rng.randrange(2) << 15
                    | 91 << 16 | rng.randrange(2) << 23)
            struct.pack_into('<I', hw, 124, word)
            buf = bytearray(rng.randrange(256) for _ in range(8))
            buf[1] = rng.choice([0, 8, 0x80, 0x88, 0xFF])
            buf[2] = rng.choice([0xB7, 0xBF, 0xB6, 0x00])
            for off in (3, 5):
                struct.pack_into('<H', buf, off, rng.choice(
                    [0, 1, 2, 0xFFFE, 0xFFFF, 1000]))
            want_hw = bytearray(hw)
            want_kind, want_r3, want_u = model(want_hw, buf)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(BUF, bytes(buf))
            m.uc.mem_write(U_OUT, b'\xA5')
            edge_calls.clear()
            m.setreg('r3', 0x5A)
            m.setreg('r4', HW)
            m.setreg('r6', 0)
            m.run(b.symbols['control242'])
            if want_kind is None:
                assert edge_calls == [], (trial, edge_calls)
                assert m.reg('r3') == want_r3, trial
            else:
                assert edge_calls == [(want_kind, hw[126])], \
                    (trial, edge_calls, want_kind)
            got_hw = bytes(m.uc.mem_read(HW, 256))
            assert got_hw == bytes(want_hw), (
                trial, [(i, hw[i], want_hw[i], got_hw[i])
                        for i in range(256)
                        if want_hw[i] != got_hw[i]],
                bytes(buf).hex(), hex(word))
            got_u = m.byte(U_OUT)
            assert got_u == (0xA5 if want_u is None else want_u), \
                trial
    print('PASS 40000 control242 invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
