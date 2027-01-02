"""AUDIT363 edge281 exact Unicorn differential.

AUDIT342 checked adaptive closed-loop invariants and
AUDIT343 gate bucket invariants; neither compared the
full state transition against an independent model.
This test transcribes recipe281.install (gate path,
r2<128) and recipe264.install(clamp=3, clamp_hi=5,
carryover, keep_center, slim) (adaptive path, r2>=128)
into a Python model and compares, per beat, the whole
256-byte HW block plus the external timer/U writes
against the real W293 image:

- single-shot garbage state (every relevant field drawn
  from edge values, incl. center/U/integrator/streak
  outside their normal ranges, gain 0, run 0/248,
  stale 11/12/255, kind 0/1/2/3/255, r2 0/91/92/127/
  128/219/255 dispatch boundary);
- multi-beat sequences with state carried across beats
  and other-writer pokes between beats (probe triple
  HW+40..43, carryover HW+42, HW+106, config HW+126/
  127, guard pending/reason HW+142/143), including
  gate<->adaptive mode switches mid-sequence.

Reason HW+143 is restricted to its invariant range
0..3 (only guard/arm/edge/NEXT write it); every other
field is unrestricted. No firmware change.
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
TIMER = 0x5F9A3544          # adaptive writes +0/+8/+12
GATE_TIMER = 0x5F9A354C     # gate writes +0/+4
U_OUT = 0x2FC0E809
STALL_LIMIT = 64


def u16(hw, off):
    return struct.unpack_from('<H', hw, off)[0]


def s16(hw, off):
    return struct.unpack_from('<h', hw, off)[0]


def u32(hw, off):
    return struct.unpack_from('<I', hw, off)[0]


def put16(hw, off, v):
    struct.pack_into('<H', hw, off, v & 0xFFFF)


def put32(hw, off, v):
    struct.pack_into('<I', hw, off, v & 0xFFFFFFFF)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def model(hw, kind, r2in):
    """One edge281 beat. Mutates bytearray hw (256B);
    returns dict of external writes {addr: bytes}."""
    ext = {}
    if r2in < 128:                       # gate281
        if hw[142]:                      # pending lost beat
            put16(hw, 82, u16(hw, 82) + 1)       # skip++
            idx = 148 + hw[143]                  # reason bucket
            if hw[idx] < 255:
                hw[idx] += 1
        put16(hw, 142, 1)                # pending=1, reason=0
        put32(hw, 116, u32(hw, 116) + 1)
        if kind == 1:
            hw[144] = 0                  # stall reset
            normal = True
        else:
            # adds+cmp on the register: 255+1=256 still
            # trips the limit, no byte wrap past it.
            stall = hw[144] + 1
            hw[144] = stall & 0xFF
            normal = stall < STALL_LIMIT
            if not normal:
                hw[144] = 0
                put16(hw, 138, u16(hw, 138) + 1)
        if normal:
            out = 1856 - 16 * min(r2in, 92)
        else:
            out = 320
        ext[GATE_TIMER] = struct.pack('<I', out)
        ext[GATE_TIMER + 4] = struct.pack('<I', 256)
        return ext

    # Adaptive: recipe264 clamp=3 clamp_hi=5 carryover
    # keep_center.
    center = hw[81]
    if center:
        r1 = center
        paired = True
    else:
        r1 = r2in & 127
        paired = False

    def discard():
        put32(hw, 40, 0)
        put32(hw, 64, 0)
        hw[122] = 0
        return center_path()

    def center_path():
        return schedule(r1, r1)

    def schedule(r1v, r2v):
        hw[81] = r1v & 0xFF
        u_old = hw[80]
        hw[121] = 0
        if u_old == 0:
            d = 0
        else:
            d = clamp(u_old + r2v - 2 * r1v, -3, 5)
        put32(hw, 112, 1628 - 36 * d)
        ext[TIMER] = struct.pack('<I', 904)
        ext[TIMER + 12] = struct.pack('<I', 400)
        ext[TIMER + 8] = struct.pack('<I', 652)
        hw[123] = (u_old - r2v) & 0xFF
        hw[80] = r2v & 0xFF
        ext[U_OUT] = bytes([r2v & 0xFF])
        return ext

    if not paired or kind == 0 or hw[106]:
        return discard()
    if kind == 2:
        put32(hw, 68, u32(hw, 68) + 1)
    prev, early, late = hw[40], hw[41], hw[43]
    if hw[42]:                           # carryover
        hw[42] = 0
        hw[40] = 0
        # NB: vote logic still uses the pre-clear prev.
    else:
        hw[40] = late
    # Register compare likewise: 255+1=256 > 12/2.
    stale_cnt = hw[122] + 1
    hw[122] = stale_cnt & 0xFF

    def stale():
        if stale_cnt < 12:
            return center_path()
        return discard()                 # keep_center: r1 kept

    if prev == 0 or late == 0 or prev == 255 or late == 255:
        return stale()
    if prev == late:                     # repeat
        if early != late or stale_cnt > 2:
            return stale()
        if (hw[66] & 7) != 4:
            return center_path()
        return schedule(r1, hw[80])      # coast on current U
    if early == prev:
        sign = 1
        put32(hw, 76, u32(hw, 76) + 1)
    elif early == late:
        sign = -1
        put32(hw, 116, u32(hw, 116) + 1)
    else:
        return stale()
    # vote
    hw[122] = 0
    gainrun = hw[127]
    gain = gainrun & 7
    if gain == 0:
        return center_path()
    run = gainrun & 248 or 40
    streak = s16(hw, 66) * sign
    if streak < 0:
        streak = 0
    streak += 1
    integ = s16(hw, 64)
    if streak >= 4:                      # sustained
        seed = hw[126] - 128
        if (r1 - seed) * sign < 0:       # toward seed
            integ += sign * 4
        streak = 4
        gain += 1
        integ += sign * 3
    put16(hw, 66, streak * sign)
    integ += sign
    if abs(integ) >= run:
        r1 = clamp(r1 + sign, 80, 105)
        integ = 0
    put16(hw, 64, integ)
    return schedule(r1, clamp(r1 + sign * gain, 80, 105))


EDGE = [0, 1, 2, 3, 4, 7, 8, 11, 12, 40, 63, 64, 79, 80,
        81, 91, 92, 105, 106, 127, 128, 200, 219, 248,
        254, 255]


def garbage(rng):
    hw = bytearray(rng.randrange(256) for _ in range(256))
    for off in (40, 41, 42, 43, 80, 81, 106, 121, 122,
                123, 126, 127, 142, 144, 148, 149, 150,
                151):
        hw[off] = rng.choice(EDGE)
    hw[143] = rng.randrange(4)           # invariant range
    for off in (64, 66, 82, 138):
        put16(hw, off, rng.choice(
            [0, 1, 3, 4, 5, 0x7FFF, 0x8000, 0xFFFC,
             0xFFFD, 0xFFFF, rng.randrange(65536)]))
    for off in (68, 76, 112, 116):
        put32(hw, off, rng.choice(
            [0, 1, 0xFFFFFFFF, rng.randrange(1 << 32)]))
    return hw


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(363)
    beats = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x1000)
        m.uc.mem_map(0x2FC0E000, 0x1000)

        def beat(hw, kind, r2in):
            nonlocal beats
            beats += 1
            want = bytearray(hw)
            ext = model(want, kind, r2in)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(0x5F9A3540, b'\xA5' * 32)
            m.uc.mem_write(0x2FC0E800, b'\xA5' * 32)
            m.setreg('r0', kind)
            m.setreg('r2', r2in)
            m.setreg('r4', HW)
            m.setreg('r6', HW + 64)
            m.run(b.symbols['edge281'])
            got = bytes(m.uc.mem_read(HW, 256))
            assert got == bytes(want), (
                beats, kind, r2in,
                [(i, hw[i], want[i], got[i])
                 for i in range(256) if want[i] != got[i]])
            for addr, data in ext.items():
                assert bytes(m.uc.mem_read(addr, len(data))) \
                    == data, (beats, hex(addr))
            # No external writes outside the modelled set.
            timer = bytes(m.uc.mem_read(0x5F9A3540, 32))
            for i in range(32):
                addr = 0x5F9A3540 + i
                if not any(a <= addr < a + len(d)
                           for a, d in ext.items()):
                    assert timer[i] == 0xA5, (beats, hex(addr))
            uwin = bytes(m.uc.mem_read(0x2FC0E800, 32))
            for i in range(32):
                if 0x2FC0E800 + i != U_OUT or U_OUT not in ext:
                    assert uwin[i] == 0xA5, beats
            return want

        # Single-shot garbage state, both paths and the
        # r2=127/128 dispatch boundary.
        for _ in range(20000):
            hw = garbage(rng)
            kind = rng.choice([0, 1, 1, 2, 3, 255])
            r2in = rng.choice([0, 1, 63, 91, 92, 93, 127,
                               128, 129, 208, 219, 233, 255])
            beat(hw, kind, r2in)

        # Multi-beat sequences: state carried, other
        # writers poke between beats, mode switches.
        for _ in range(400):
            hw = garbage(rng)
            hw[81] = rng.choice([0, 80, 91, 105])
            hw[80] = rng.choice([0, 80, 91, 105])
            for _ in range(50):
                if rng.randrange(2):
                    hw[40] = rng.choice([0, 1, 2, 255])
                    hw[41] = rng.choice([0, 1, 2, 255])
                    hw[43] = rng.choice([0, 1, 2, 255])
                if rng.randrange(4) == 0:
                    hw[42] = rng.choice([0, 1, 2])
                if rng.randrange(8) == 0:
                    hw[106] = rng.choice([0, 1])
                if rng.randrange(8) == 0:
                    hw[126] = rng.choice([208, 219, 233])
                    hw[127] = rng.choice(
                        [0, 2, 24 | 2, 248 | 2, 40 | 7, 7])
                if rng.randrange(4) == 0:
                    hw[142] = rng.randrange(2)
                    hw[143] = rng.randrange(4)
                kind = rng.choice([0, 1, 1, 1, 2])
                r2in = rng.choice([91, 91, 219, 219, 127,
                                   128])
                hw = beat(hw, kind, r2in)
    print(f'PASS {beats} edge281 beats exact vs model '
          '(gate+adaptive, garbage+sequences, full HW)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
