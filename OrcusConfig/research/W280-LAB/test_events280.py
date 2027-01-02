"""W280 audit fixes: B1/B2/B4/B5/B6 verification under Unicorn.

B1: W276-W279 adaptive guard late/wrapped adr/bx even-address
INVSTATE fault; W280 adds the Thumb bit at both sites. This test
runs the same adaptive late and wrapped scenarios on W279 (must
fault) and W280 (must return with HW+82 incremented).
B2: gate close 288 -> 256 (39-tick publish budgets both segments)
and a late gate segment force-releases at capture+48 instead of
skipping the release and leaving the sensor paused.
B4: gate-only Period becomes the release-lead knob
(release = 1856 - 16*min(Period,92)); sync_enter forces U=91 in
gate-only mode, adaptive keeps the Period seed.
B5: gate counters satisfy close = release + skip + pending at
every step (model below covers normal/force/reopen/lost-beat/arm
paths; Unicorn covers the edge/guard counting sites).
B6: 64 consecutive non-motion gate beats force a release-only
reopen beat and bump the HW+138 recovery counter.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe253
import recipe280
from pair import Arm, S

HW = 0x23024000
TIMER = 0x5F9A3000
CC3, CC4, CAPTURE = TIMER + 0x54C, TIMER + 0x550, TIMER + 0x554


def model():
    # B4 lead table.
    assert [recipe280.lead_release(p) for p in (80, 91, 92, 93, 105)] \
        == [576, 400, 384, 384, 384]
    # Lead at Period 91 stays the W278 value: 1629 ticks = 101.8us.
    assert 1997 + 32 - recipe280.lead_release(91) == 1629
    # B2 publish budgets.
    assert recipe280.CLOSE - (169 + 48) == 39
    assert recipe280.RELEASE - (recipe280.CLOSE + 57 + 48) == 39
    # B4 sync_enter: gate-only forces U=91, adaptive uses seed.
    ops = recipe253.sync_enter(0x1000, 0x2000, 0x3000, gate280=True)
    assert 'movs r1,#91' in ops and 'ubfx r2,r3,#24,#7' in ops

    # B5 identity over every beat path. State mirrors the firmware:
    # close HW+116, release HW+76, skip HW+82 (u16), pending HW+142.
    class Gate:
        def __init__(self):
            self.close = self.release = self.skip = self.pending = 0
            self.recovery = 0

        def check(self):
            # Exact until the u16 skip counter wraps; then modulo.
            assert (self.close - self.release - self.pending) \
                & 0xFFFF == self.skip, vars(self)
            if self.close < 0x10000:
                assert self.close == \
                    self.release + self.skip + self.pending
            assert self.pending in (0, 1)

        def schedule(self):
            if self.pending:            # lost beat counted at schedule
                self.skip = (self.skip + 1) & 0xFFFF
                self.pending = 0
            self.close += 1
            self.pending = 1
            self.check()

        def release_end(self):          # normal, forced, or reopen
            assert self.pending == 1
            self.release += 1
            self.pending = 0
            self.check()

        def arm(self):
            self.close = self.release = self.skip = self.pending = 0
            self.check()

    g = Gate()
    for _ in range(1000):               # normal beats
        g.schedule(); g.release_end()
    for _ in range(100):                # systematically late: forced
        g.schedule(); g.release_end()   # release still counts release
    g.schedule()                        # in-flight pending
    g.schedule()                        # previous beat lost -> skip
    g.release_end()
    g.recovery += 1                     # watchdog reopen beat
    g.schedule(); g.release_end()
    g.schedule(); g.arm()               # arm resets the epoch
    g.schedule(); g.release_end()
    # Skip counter u16 wrap: identity holds modulo 65536 for skip.
    g.skip = 0xFFFF
    g.close = g.release + g.skip + g.pending
    g.schedule()                        # pending=0: no skip yet
    g.schedule()                        # lost beat wraps skip to 0
    assert g.skip == 0
    assert (g.close - g.release - g.pending) & 0xFFFF == g.skip
    print('PASS model: lead table, 39-tick budgets, sync_enter U, '
          'close = release + skip + pending on all paths')


def guard_run(m, b, phase, capture, gate=True, adaptive=False,
              period=91, wrapped=False):
    word = (((128 if adaptive else 0) | period) << 16) | \
        ((128 if gate else 20) << 8)
    m.put32(HW + 124, word)
    m.uc.mem_write(HW + 1, b'\x00')
    m.uc.mem_write(HW + 82, struct.pack('<H', 7))
    m.put32(CAPTURE, capture)
    m.put32(CC3, recipe280.RELEASE)
    m.put32(CC4, recipe280.CLOSE)
    m.put32(TIMER + 0x148, 0)
    m.setreg('r1', 0x5F9A5000)
    m.setreg('r3', phase)
    m.setreg('r4', HW)
    m.setreg('r6', 1 if wrapped else 0)
    name = 'deadline280' if 'deadline280' in b.symbols else 'deadline278'
    m.run(b.symbols[name])
    skip = struct.unpack('<H', m.uc.mem_read(HW + 82, 2))[0]
    return m.reg('r3'), skip, m.u32(CC3), m.u32(CC4)


def edge_run(m, b, kind, period=91):
    m.setreg('r0', kind)
    m.setreg('r2', period)
    m.setreg('r4', HW)
    m.setreg('r6', HW + 64)
    m.run(b.symbols['edge280'])
    return m.reg('r3'), m.u32(CC3), m.u32(CC4)


def firmware():
    b, im = firmware87.build(extended=280)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')
    assert total >= 32, free

    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x25b'

    b9, im9 = firmware87.build(extended=279)
    with Arm(im, layout=S.LAYOUT) as m, Arm(im9, layout=S.LAYOUT) as m9:
        for mm in (m, m9):
            mm.uc.mem_map(TIMER, 0x1000)
            mm.uc.mem_map(0x5F938000, 0x1000)
            mm.uc.mem_map(0x5F9A1000, 0x1000)
            mm.uc.mem_map(0xE000E000, 0x1000)

        # B1 regression: adaptive wrapped + late fault on W279,
        # return cleanly with HW+82 incremented on W280.
        for phase, capture, wrapped in ((3, 200, True), (3, 380, False)):
            try:
                guard_run(m9, b9, phase, capture, adaptive=True,
                          wrapped=wrapped)
                raise AssertionError('W279 adaptive guard did not fault')
            except Exception as e:
                assert 'AssertionError' not in type(e).__name__, e
            r3, skip, cc3, cc4 = guard_run(
                m, b, phase, capture, adaptive=True, wrapped=wrapped)
            assert skip == 8, (phase, capture, skip)
        # Late adaptive keep path rewrites CC3 to capture+48+16.
        r3, skip, cc3, cc4 = guard_run(m, b, 3, 380, adaptive=True)
        assert (skip, cc3) == (8, 444), (skip, cc3)
        print('PASS B1: W279 adaptive late/wrapped fault, '
              'W280 returns, HW+82 counts, keep rewrite intact')

        # B2: on-time gate segments pass; late close/release force
        # a release at capture+48 returning phase3; extreme late
        # caps into the next cycle at 96. No skip counting.
        assert guard_run(m, b, 2, 200) == (2, 7, 400, 256)
        assert guard_run(m, b, 3, 300) == (3, 7, 400, 256)
        assert guard_run(m, b, 2, 260) == (3, 7, 308, 256)
        assert guard_run(m, b, 3, 380) == (3, 7, 428, 256)
        assert guard_run(m, b, 3, 1900) == (3, 7, 96, 256)
        for _ in range(10):  # systematic lateness never pauses
            assert guard_run(m, b, 2, 260)[0] == 3
        # Gate wrapped/sentinel events proceed without skip count.
        assert guard_run(m, b, 3, 200, wrapped=True)[1] == 7
        assert guard_run(m, b, 3, 1616)[1] == 7
        # Continuous late release still ASAP-rewrites (old path).
        r3, skip, cc3, cc4 = guard_run(m, b, 3, 380, gate=False)
        assert cc3 == 428, cc3
        print('PASS B2: 39-tick budgets, late gate force-release, '
              'no permanent pause, gate events uncounted')

        # B4/B5/B6 edge: lead knob, pending/close counting,
        # lost-beat skip, watchdog reopen at 64 non-motion beats.
        def reset_edge(close=41, pending=0, stall=0, recovery=5,
                       skip=7):
            m.put32(HW + 116, close)
            m.uc.mem_write(HW + 142, bytes([pending, 0, stall, 0]))
            m.uc.mem_write(HW + 138, struct.pack('<H', recovery))
            m.uc.mem_write(HW + 82, struct.pack('<H', skip))

        for period, release in ((80, 576), (91, 400), (92, 384),
                                (93, 384), (105, 384)):
            reset_edge()
            assert edge_run(m, b, 1, period) == (2, release, 256)
            assert m.u32(HW + 116) == 42 and m.byte(HW + 142) == 1
        # Lost beat: pending still set at schedule -> skip + 1.
        reset_edge(pending=1)
        edge_run(m, b, 1)
        assert struct.unpack('<H', m.uc.mem_read(HW + 82, 2))[0] == 8
        assert m.u32(HW + 116) == 42 and m.byte(HW + 142) == 1
        # Watchdog: 63 non-motion beats normal, 64th reopens.
        reset_edge(stall=62)
        assert edge_run(m, b, 2) == (2, 400, 256)
        assert m.byte(HW + 144) == 63
        reset_edge(stall=63)
        assert edge_run(m, b, 0) == (3, 320, 256)
        assert m.byte(HW + 144) == 0
        assert struct.unpack('<H', m.uc.mem_read(HW + 138, 2))[0] == 6
        # Motion clears the stall streak.
        reset_edge(stall=63)
        assert edge_run(m, b, 1) == (2, 400, 256)
        assert m.byte(HW + 144) == 0
        print('PASS B4/B5/B6 edge: lead knob + clamp, pending/skip '
              'counting, 64-beat watchdog reopen + recovery count')

        # Delivery page 4: recovery HW+138 and pending HW+142 slots.
        packet = 0x2300D340
        m.uc.mem_write(HW + 136, struct.pack('<HH', 111, 222))
        m.uc.mem_write(HW + 140, struct.pack('<HH', 333, 1))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        assert m.u32(packet + 16 + 32) == (222 << 16) | 111
        assert m.u32(packet + 16 + 36) == (1 << 16) | 333

        # Dispatcher split blocks: body3 reject, feed-arm failure,
        # GET page 4 via body route, cfg-set tail reject.
        disp = []
        for word8, magic, kind, length, entry in (
                (0, 0x7F5A, 0x16, 0, 'hw167_b2'),
                (1, 0x7F5A, 0x16, 0, 'hw167_b2'),
                (1, 0x7F58, 0x96, 0x800, 'hw167_body'),
                (1, 0x7F58, 0x96, 0x1000, 'hw167_body')):
            m.uc.mem_write(packet, bytes(64))
            m.put32(packet + 8, word8)
            m.uc.mem_write(packet + 2, struct.pack('<H', length))
            m.uc.mem_write(packet + 12, struct.pack('<H', magic))
            m.uc.mem_write(packet + 14, struct.pack('<H', 4))
            m.uc.mem_write(0x2300E1EF, b'\x00')  # arm fails
            frame = [0] * 8 + [0, S.LAYOUT.stop | 1]
            for i, v in enumerate(frame):
                m.put32(S.LAYOUT.stack - 40 + 4 * i, v)
            m.setreg('sp', S.LAYOUT.stack - 40)
            m.setreg('r4', packet)
            m.setreg('r5', kind)
            m.uc.emu_start(b.symbols[entry] | 1,
                           S.LAYOUT.stop, count=40000)
            disp.append((m.byte(packet + 3), m.byte(packet),
                         m.reg('pc') == S.LAYOUT.stop))
        assert disp[0] == (0, 163, True), disp
        assert disp[1] == (0, 163, True), disp
        assert disp[2][2] and disp[3][2], disp
        print('PASS dispatcher split: reject/feed-fail/GET routes, '
              f'replies {disp}')

        # arm_a early failure and stop_c teardown unchanged.
        m.uc.mem_write(HW, bytes(128))
        assert m.run(b.symbols['hw_arm_a']) == 0
        assert m.byte(HW + 3) == 1
        m.uc.mem_write(HW, bytes([3, 2]) + bytes(126))
        m.uc.mem_write(HW + 2, bytes([5]))
        m.put32(HW + 56, 0xDEADBEEF)
        m.put32(HW + 84, 0xDEADBEEF)
        m.uc.mem_write(0x2300E1EC, b'\x01')
        m.uc.mem_write(0x2300DF78, b'\x01')
        assert m.run(b.symbols['hw_stop_c']) == 1
        assert m.u32(HW + 56) == 0 and m.u32(HW + 84) == 0
        print('PASS arm_a failure / stop_c teardown; '
              f'schema 0x025b, pools {total}B/{biggest}B')


if __name__ == '__main__':
    model()
    firmware()
