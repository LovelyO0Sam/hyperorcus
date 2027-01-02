"""W281 gate skip reason buckets: model + Unicorn verification.

Buckets HW+148..151 (other / late close / late release /
extreme late) partition the W280 skip total: the guard records
the force-release reason in HW+143, the edge counts a lost beat
into that bucket when it counts the skip, and a completed beat
moves no bucket. Identity close = release + skip + pending and
bucket sum == skip (until a saturating bucket hits 255) hold on
every path. Reclaim equivalence: motion_hard table loop write
sequence vs W280, dispatcher split routes.
"""
import hashlib
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
import recipe281
from pair import Arm, S
from unicorn import UC_HOOK_MEM_WRITE

HW = 0x23024000
TIMER = 0x5F9A3000
CC3, CC4, CAPTURE = TIMER + 0x54C, TIMER + 0x550, TIMER + 0x554


def model():
    assert [recipe281.bucket_for(p, c) for p, c in
            ((2, 308), (3, 428), (3, 1948), (2, 1948), (1, 500),
             (2, 1920), (2, 1921))] == [1, 2, 3, 3, 0, 1, 3]

    class Gate:
        def __init__(self):
            self.close = self.release = self.skip = self.pending = 0
            self.reason = 0
            self.buckets = [0, 0, 0, 0]

        def check(self):
            assert self.close == \
                self.release + self.skip + self.pending, vars(self)
            assert sum(self.buckets) <= self.skip, vars(self)
            if max(self.buckets) < 255:
                assert sum(self.buckets) == self.skip, vars(self)
            assert self.pending in (0, 1) and self.reason in range(4)

        def schedule(self):
            if self.pending:
                self.skip += 1
                self.buckets[self.reason] = \
                    min(255, self.buckets[self.reason] + 1)
            self.close += 1
            self.pending, self.reason = 1, 0
            self.check()

        def force(self, phase, capture):
            assert self.pending == 1
            self.reason = recipe281.bucket_for(phase, capture + 48)

        def release_end(self):
            assert self.pending == 1
            self.release += 1
            self.pending = self.reason = 0
            self.check()

        def arm(self):
            self.__init__()
            self.check()

    g = Gate()
    for _ in range(500):                # normal beats
        g.schedule(); g.release_end()
    for phase, capture in ((2, 260), (3, 380), (3, 1900)):
        g.schedule(); g.force(phase, capture); g.release_end()
    assert g.buckets == [0, 0, 0, 0]    # completed: no bucket
    for phase, capture in ((2, 260), (3, 380), (3, 1900), (1, 500)):
        g.schedule(); g.force(phase, capture)
        g.schedule()                    # lost -> bucket by reason
        g.release_end()
    g.schedule(); g.schedule(); g.release_end()   # other (no force)
    assert g.buckets == [2, 1, 1, 1] and g.skip == 5
    # Reason does not leak into the next beat after a release END.
    g.schedule(); g.force(2, 260); g.release_end()
    g.schedule(); g.schedule(); g.release_end()
    assert g.buckets == [3, 1, 1, 1]
    g.schedule(); g.arm()
    assert g.buckets == [0, 0, 0, 0] and g.skip == 0
    # Saturation: bucket stops at 255, skip total keeps counting,
    # bucket sum becomes a lower bound (identity unaffected).
    g.buckets[1] = 255
    g.skip = 255
    g.close = g.release + g.skip + g.pending
    g.schedule(); g.force(2, 260); g.schedule(); g.release_end()
    assert g.buckets[1] == 255 and g.skip == 256
    assert sum(g.buckets) < g.skip
    assert g.close == g.release + g.skip + g.pending
    print('PASS model: bucket partition, identity, saturation, '
          'reason cleared on release/schedule/arm')


def guard_run(m, b, phase, capture, gate=True, adaptive=False,
              period=91, wrapped=False, reason=0):
    word = (((128 if adaptive else 0) | period) << 16) | \
        ((128 if gate else 20) << 8)
    m.put32(HW + 124, word)
    m.uc.mem_write(HW + 1, b'\x00')
    m.uc.mem_write(HW + 82, struct.pack('<H', 7))
    m.uc.mem_write(HW + 143, bytes([reason]))
    m.put32(CAPTURE, capture)
    m.put32(CC3, 400)
    m.put32(CC4, 256)
    m.put32(TIMER + 0x148, 0)
    m.setreg('r1', 0x5F9A5000)
    m.setreg('r3', phase)
    m.setreg('r4', HW)
    m.setreg('r6', 1 if wrapped else 0)
    m.run(b.symbols['deadline281'])
    skip = struct.unpack('<H', m.uc.mem_read(HW + 82, 2))[0]
    return m.reg('r3'), skip, m.u32(CC3), m.byte(HW + 143)


def edge_run(m, b, kind, period=91):
    m.setreg('r0', kind)
    m.setreg('r2', period)
    m.setreg('r4', HW)
    m.setreg('r6', HW + 64)
    m.run(b.symbols['edge281'])
    return m.reg('r3'), m.u32(CC3), m.u32(CC4)


def firmware():
    b, im = firmware87.build(extended=281)
    free = [(a, z - a) for a, z in b.pools if z > a]
    total, biggest = sum(n for _, n in free), max(n for _, n in free)
    print(f'pools total {total} max contiguous {biggest} '
          f'{[(hex(a), n) for a, n in free]}')
    assert total >= 40, free

    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    addr = b.symbols['hw167_okcommon']
    ins = list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
               .disasm(im.get(addr, 12), addr))
    assert ins[0].mnemonic == 'movw' and ins[0].op_str == 'r2, #0x25c'

    b0, im0 = firmware87.build(extended=280)
    with Arm(im, layout=S.LAYOUT) as m, Arm(im0, layout=S.LAYOUT) as m0:
        for mm in (m, m0):
            for base in (TIMER, 0x5F938000, 0x5F9A1000, 0x5F9A5000,
                         0xE000E000):
                mm.uc.mem_map(base, 0x1000)

        # Guard reason recording: late close/release/extreme,
        # on-time and adaptive paths leave the reason untouched.
        assert guard_run(m, b, 2, 260) == (3, 7, 308, 1)
        assert guard_run(m, b, 3, 380) == (3, 7, 428, 2)
        assert guard_run(m, b, 3, 1900) == (3, 7, 96, 3)
        assert guard_run(m, b, 2, 1872) == (3, 7, 1920, 1)
        assert guard_run(m, b, 2, 1873) == (3, 7, 96, 3)
        assert guard_run(m, b, 2, 200, reason=2) == (2, 7, 400, 2)
        assert guard_run(m, b, 3, 300, reason=1) == (3, 7, 400, 1)
        r3, skip, cc3, reason = guard_run(
            m, b, 3, 380, adaptive=True, reason=0)
        assert (skip, cc3, reason) == (8, 444, 0)
        r3, skip, cc3, reason = guard_run(
            m, b, 3, 380, gate=False, reason=0)
        assert cc3 == 428 and reason == 0
        print('PASS guard: reason 1/2/3 by late segment, extreme '
              'boundary 1920/1921, adaptive/continuous untouched')

        # Edge lost-beat bucketing for every reason + saturation.
        def reset_edge(pending=0, reason=0, buckets=(0, 0, 0, 0),
                       skip=7, close=41, stall=0):
            m.put32(HW + 116, close)
            m.uc.mem_write(HW + 142, bytes([pending, reason, stall, 0]))
            m.uc.mem_write(HW + 148, bytes(buckets))
            m.uc.mem_write(HW + 82, struct.pack('<H', skip))
            m.uc.mem_write(HW + 138, struct.pack('<H', 5))

        for reason in range(4):
            reset_edge(pending=1, reason=reason,
                       buckets=(10, 20, 30, 40))
            assert edge_run(m, b, 1) == (2, 400, 256)
            want = [10, 20, 30, 40]
            want[reason] += 1
            assert list(m.uc.mem_read(HW + 148, 4)) == want
            assert struct.unpack('<H', m.uc.mem_read(HW + 82, 2))[0] == 8
            # New beat: pending set, reason cleared.
            assert m.byte(HW + 142) == 1 and m.byte(HW + 143) == 0
            assert m.u32(HW + 116) == 42
        reset_edge(pending=1, reason=1, buckets=(0, 255, 0, 0))
        edge_run(m, b, 1)
        assert list(m.uc.mem_read(HW + 148, 4)) == [0, 255, 0, 0]
        assert struct.unpack('<H', m.uc.mem_read(HW + 82, 2))[0] == 8
        reset_edge(pending=0, reason=3, buckets=(1, 2, 3, 4))
        edge_run(m, b, 1)
        assert list(m.uc.mem_read(HW + 148, 4)) == [1, 2, 3, 4]
        assert m.byte(HW + 143) == 0
        # Watchdog reopen + lead knob inherited from W280.
        reset_edge(stall=63)
        assert edge_run(m, b, 0) == (3, 320, 256)
        reset_edge()
        assert edge_run(m, b, 1, 80) == (2, 576, 256)
        print('PASS edge: lost beat buckets by reason, saturation '
              'at 255, fresh beat clears reason, W280 edge intact')

        # Delivery page4 word7 = buckets, word8/9 unchanged.
        packet = 0x2300D340
        m.uc.mem_write(HW + 136, struct.pack('<HH', 111, 222))
        m.uc.mem_write(HW + 140, struct.pack('<HH', 333, 1))
        m.uc.mem_write(HW + 148, bytes([5, 6, 7, 8]))
        m.setreg('r4', packet)
        m.run(b.symbols['delivery264'])
        assert m.u32(packet + 16 + 28) == 0x08070605
        assert m.u32(packet + 16 + 32) == (222 << 16) | 111
        assert m.u32(packet + 16 + 36) == (1 << 16) | 333
        print('PASS delivery: page4 word7 buckets, word8/9 intact')

        # Reclaim equivalence: motion_hard table loop writes the
        # same peripheral sequence as W280's explicit stores.
        def hard_writes(mm, bb):
            writes = []

            def hook(uc, access, address, size, value, _):
                if address >= 0x5F900000 or address >= 0xE000E000:
                    writes.append((address, size, value))
            mm.add_hook(UC_HOOK_MEM_WRITE, hook)
            mm.stub(0xE08047E, 0)
            mm.stub(0xE0804DA, 0)
            mm.setreg('r6', HW + 0x100)
            mm.setreg('r4', HW + 0x104)
            assert mm.run(bb.symbols['motion_hard']) == 1
            return writes

        w_new, w_old = hard_writes(m, b), hard_writes(m0, b0)
        assert w_new == w_old, (w_new, w_old)
        print(f'PASS reclaim: motion_hard write sequence identical '
              f'({len(w_new)} peripheral writes)')

        # Dispatcher split routes (body3 reject, feed-arm failure,
        # GET page4, cfg-set tail reject) as in the W280 test.
        disp = []
        for word8, magic, kind, length, entry in (
                (0, 0x7F5A, 0x16, 0, 'hw167_body3'),
                (1, 0x7F5A, 0x16, 0, 'hw167_b2'),
                (1, 0x7F58, 0x96, 0x800, 'hw167_body'),
                (1, 0x7F58, 0x96, 0x1000, 'hw167_body')):
            m.uc.mem_write(packet, bytes(64))
            m.put32(packet + 8, word8)
            m.uc.mem_write(packet + 2, struct.pack('<H', length))
            m.uc.mem_write(packet + 12, struct.pack('<H', magic))
            m.uc.mem_write(packet + 14, struct.pack('<H', 4))
            m.uc.mem_write(0x2300E1EF, b'\x00')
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
        print(f'PASS dispatcher split routes, replies {disp}; '
              f'schema 0x025c, pools {total}B/{biggest}B')


def historical():
    # Historical images rebuild byte-identical to committed hexes.
    for ext in (253, 269, 274, 276, 277, 278, 279, 280):
        bb, _ = firmware87.build(extended=ext)
        path = LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex'
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(path.read_bytes()).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
        print(f'PASS historical W{ext} rebuild byte-identical '
              f'{got[:12]}')


if __name__ == '__main__':
    model()
    firmware()
    historical()
