"""AUDIT367 deadline290 guard exact Unicorn differential.

AUDIT339 checked boundedness over extreme combos.
This test transcribes recipe290.guard into a model
and compares, per invocation, the full HW block,
sentinel TIMER window and exit r3 against the real
W293 image: phase 0..7 (>3 early-out, no writes),
all four gate/adaptive config-bit combos, capture
edge values (incl. 1616/1856/1920/1956/1984 and
0xFFFFFFFF wrap), CC values, wrap sticky r6/register,
previous phase byte, counters preset near u16 wrap.

Paths: classic/in_time/wrapped/rescue/check with
adaptive late (invalidate+recovery count+skip+CC
rewrite), gate force-release (reason byte, timer
write, r3=3), continuous ordinary (phase1 U clear,
phase3 release clamp, r3=0), inc82 skip counting
(suppressed only in gate-only mode).

Capture is static in the main scan (poll exhausts,
r0=capture); a second scan hooks the trigger write
to update capture immediately (poll succeeds on the
first read, r0=new capture). No firmware change.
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
TIMER = 0x5F9A3000
ROUTE = [0, 4, 16, 12]
M32 = 0xFFFFFFFF


def u16(hw, off):
    return struct.unpack_from('<H', hw, off)[0]


def model(hw, phase, gate, adaptive, capture, cc,
          sticky, r6):
    """Mutates hw; returns (exit_r3, {timer_off: word})."""
    w = {}
    if phase > 3:
        return phase, w
    w[84] = 1                        # capture trigger

    def inc82():
        if adaptive or not gate:     # suppressed gate-only
            struct.pack_into('<H', hw, 82,
                             (u16(hw, 82) + 1) & 0xFFFF)

    def rescue():
        if capture <= 512:
            w[0x540] = capture + 96
        elif capture >= 1984:
            w[0x540] = 96
        return phase, w

    def check():
        c48 = (capture + 48) & M32
        cc_addr = ROUTE[phase] + 0x540
        if c48 <= cc:
            return phase, w
        if adaptive:                 # late274
            if c48 - cc > 36:
                hw[40] = 0
                hw[42] = 1
                struct.pack_into('<H', hw, 138,
                                 (u16(hw, 138) + 1) & 0xFFFF)
            inc82()
            if c48 >= 1956:
                w[cc_addr] = 96
            else:
                v = c48 + 16
                w[cc_addr] = 1920 if v > 1984 else v
            return phase, w
        if gate:                     # force281
            if c48 > 1920:
                hw[143] = 3
                out = 96
            else:
                hw[143] = (phase - 1) & 0xFF
                out = c48
            w[0x54C] = out           # 0x5f9a354c
            return 3, w
        # ordinary_old (continuous)
        if phase == 3:
            if c48 <= 1856:
                w[cc_addr] = c48
            return phase, w
        if phase == 1:
            hw[80] = 0
        return 0, w

    if not adaptive:                 # classic
        if phase == 0:
            return phase, w
        return check()
    if r6 or sticky:                 # wrapped
        inc82()
        if phase == 0:
            return rescue()
        if capture == 1616:
            return phase, w
        return check()
    if capture < 1984:               # in_time
        if phase == 0:
            return phase, w
        if capture == 1616:          # count274
            inc82()
            return phase, w
        if hw[1]:
            w[0x554] = 1616
        return check()
    if phase != 0:                   # wrapped
        inc82()
        if capture == 1616:
            return phase, w
        return check()
    return rescue()


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(367)
    live = {'capture': None}

    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x1000)

        def hook(uc, access, addr, size, value, data):
            if live['capture'] is not None and \
                    addr == TIMER + 84:
                uc.mem_write(TIMER + 0x554,
                             struct.pack('<I', live['capture']))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, hook)

        def run_one(live_capture=False):
            phase = rng.choice([0, 1, 2, 3, 3, 4, 7])
            gate = rng.randrange(2)
            adaptive = rng.randrange(2)
            capture = rng.choice(
                [0, 32, 96, 464, 512, 513, 1568, 1616, 1617,
                 1808, 1856, 1872, 1920, 1921, 1955, 1956,
                 1983, 1984, 2000, 4000, 0xFFFFFFD0,
                 0xFFFFFFFF])
            cc = rng.choice([0, 96, 500, 1616, 1856, 1920,
                             1984, 4000, 0xFFFFFFFF])
            sticky = rng.choice([0, 0, 1])
            r6 = rng.choice([0, 0, 1])
            hw = bytearray(rng.randrange(256) for _ in range(256))
            hw[1] = rng.choice([0, 1, 3])
            word = (20 << 8 | gate << 15 | 91 << 16
                    | adaptive << 23)
            struct.pack_into('<I', hw, 124, word)
            struct.pack_into('<H', hw, 82,
                             rng.choice([0, 0xFFFE, 0xFFFF]))
            struct.pack_into('<H', hw, 138,
                             rng.choice([0, 0xFFFE, 0xFFFF]))
            want_hw = bytearray(hw)
            want_r3, writes = model(want_hw, phase, gate,
                                    adaptive, capture, cc,
                                    sticky, r6)
            m.uc.mem_write(HW, bytes(hw))
            m.uc.mem_write(TIMER, b'\xA5' * 0x600)
            # Preset capture/CC/sticky (model inputs, not
            # guard writes unless overwritten).
            preset = {0x554: 0 if live_capture else capture,
                      0x148: sticky}
            for ph in range(4):
                preset[ROUTE[ph] + 0x540] = cc
            for off, val in preset.items():
                m.uc.mem_write(TIMER + off,
                               struct.pack('<I', val))
            live['capture'] = capture if live_capture else None
            m.setreg('r3', phase)
            m.setreg('r4', HW)
            m.setreg('r6', r6)
            m.run(b.symbols['deadline290'])
            live['capture'] = None
            assert m.reg('r3') == want_r3, (phase, gate, adaptive)
            assert bytes(m.uc.mem_read(HW, 256)) == bytes(want_hw)
            got = bytearray(m.uc.mem_read(TIMER, 0x600))
            want = bytearray(b'\xA5' * 0x600)
            for off, val in preset.items():
                struct.pack_into('<I', want, off, val)
            if live_capture and phase <= 3:
                struct.pack_into('<I', want, 0x554, capture)
            for off, val in writes.items():
                struct.pack_into('<I', want, off, val)
            assert got == want, (phase, gate, adaptive,
                                 capture, cc, sticky, r6)

        for _ in range(30000):
            run_one()
        print('PASS 30000 guard invocations exact vs model '
              '(static capture)')
        for _ in range(5000):
            run_one(live_capture=True)
        print('PASS 5000 guard invocations exact vs model '
              '(live capture update)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
