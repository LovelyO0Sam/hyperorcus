"""AUDIT487 long-run upgrade-preempt simulation 2.

AUDIT486 upgrade-preempt combo as long
runs: 40 walks x 45000 ops (1.8M ops,
counters wrap many times, queue/ring
steady-state), seed 487, cfg preemption of hw_advance is a
shallow rate upgrade (period -11, adaptive
set) instead of AUDIT479's deep downgrade,
cfg-branch change is a deep downgrade
(period +9, adaptive cleared), producer
preemption is merge/lift-biased
(0x80/0x81/0x88/0xFF/0x89) at saturated
counters
(full-queue lift/barrier/merge hits counted
as stacked),
plus drift/late/mode/lift/downgrade/saturation
throughout:
- hw_advance preempted by queue producer
  idle282: descriptor exact, queue model exact
- hw_advance preempted by cfg_set8 upgrade
  flip: ptr exact, length old-or-new, both
  length regs agree, cfg model exact
- producer idle282 preempted by hw_advance:
  descriptor exact, queue model exact
Every op checked exact against its subsystem
model. No firmware change.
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
TIMER = 0x5F9A3000
SPIM = 0x5F9A5000
GPIO = 0x5F938000
BUF = 0x2FC0E800
PACKET = 0x2300D340
Q, QBUF, SAMPLE, ITEM = 0x2300DE70, 0x2300DE98, 0x2300E04C, 0x2300F000
DEST = 0x2300F100
QSAMPLE = 0x2300F200
BXLR = struct.pack('<H', 0x4770)
XY = [-32768, -30000, -1000, -1, 0, 1, 1000, 30000, 32767]


def sat16(v):
    return max(-32768, min(32767, v))


def cfg_accept(phase, period, gain, legacy, high, state):
    if (phase & 127) >= 125:
        return 0
    if period >= 128 and phase < 128:
        return 0
    if not (80 <= (period & 127) <= 105):
        return 0
    if (gain & 7) > 4 or state or high > 4 or legacy & 3:
        return 0
    if (legacy & 12) == 12 or (legacy & 192) == 192:
        return 0
    return 1


def packq(btn, x, y, flags=0x80):
    return struct.pack('<BBBhhB', btn, flags, 0, x, y, 0)


class Queue:
    # AUDIT356 model, counters preset near saturation.
    def __init__(self):
        self.depth = 0
        self.first = bytes(8)
        self.spare = bytes(8)
        self.merge_cnt = 0xFFFE
        self.barrier = 254
        self.probe_cnt = 0xFFFE
        self.token_word = (1 << 16) | 0x707
        self.gate = 1
        self.probe = 0

    def produce(self, s):
        s = bytearray(s)
        if self.depth == 0 and (s[1] & 0x88) == 0 \
                and not self.gate and self.probe:
            s[1] |= 128
            self.probe_cnt = (self.probe_cnt + 1) & 0xFFFF
            s[3:7] = bytes(4)
        if self.depth >= 2:
            if (s[1] & 0x88) == 0x80:
                sp = bytearray(self.spare)
                for off in (3, 5):
                    a = struct.unpack_from('<h', s, off)[0]
                    c = struct.unpack_from('<h', sp, off)[0]
                    struct.pack_into('<h', sp, off,
                                     sat16(a + c))
                self.spare = bytes(sp)
                self.merge_cnt = (self.merge_cnt + 1) & 0xFFFF
            else:
                self.barrier = min(255, self.barrier + 1)
            return
        if not (s[1] & 0x80):
            s[3:7] = bytes(4)
        if self.depth == 0:
            self.first = bytes(s)
            self.token_word = (s[0] << 16) | 0x707
        else:
            if s[1] & 0x08:
                return
            self.spare = bytes(s)
        self.depth += 1

    def consume(self):
        out = bytearray(self.first)
        if out[1] & 0x08:
            out[3:8] = bytes(5)
        out[1] &= ~0x08
        self.depth -= 1
        if self.depth:
            self.first = self.spare
        return bytes(out)


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    from capstone import (Cs, CS_ARCH_ARM, CS_MODE_THUMB,
                          CS_MODE_MCLASS)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    bounds = {}
    for name in ('hw_advance', 'idle282'):
        al = [x for x in b.allocations
              if x['name'] == name][0]
        a0 = int(al['address'], 16)
        bounds[name] = [i.address for i in
                        md.disasm(im.get(a0, al['bytes']), a0)]
    rng = random.Random(487)
    ops = {'cfg': 0, 'adv': 0, 'put': 0, 'get': 0,
           'prod': 0, 'cons': 0, 'down': 0, 'lift': 0,
           'pre_prod': 0, 'pre_cfg': 0, 'pre_adv': 0,
           'stacked': 0, 'down_pre': 0}
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(TIMER, 0x3000)
        m.uc.mem_map(GPIO, 0x1000)
        m.uc.mem_map(0xE000E000, 0x1000)
        m.stub(b.symbols['legacy_save'] & ~1, 0)
        for sym in ('deadline290', 'slew208'):
            m.uc.mem_write(b.symbols[sym] & ~1, BXLR)
        kick = b.symbols['hw_isr_kick'] & ~1
        m.uc.hook_add(
            UC_HOOK_CODE,
            lambda uc, a, sz, d:
            uc.reg_write(UC_ARM_REG_PC, m.stop)
            if a == kick else None)

        for walk in range(40):
            m.uc.mem_write(HW, bytes(256))
            m.put32(HW + 12, (1 << 16) | 0x707)
            # Config state (committed).
            cfg_word = (91 << 16) | (128 << 8)
            legacy_word = 0
            m.put32(HW + 124, cfg_word)
            m.uc.mem_write(HW + 160,
                           struct.pack('<H', legacy_word))
            # Drift state.
            period = rng.randrange(80, 106)
            phase_t = rng.randrange(0, 125)
            # XY ring state.
            read = rng.randrange(8)
            slots = [(0, 0)] * 8
            nib = 0
            count = 0
            sample = rng.choice([0, 1, 127, 128, 129, 255])
            drain = rng.choice([0, 65534, 65535])
            m.uc.mem_write(HW + 140,
                           struct.pack('<H', drain))
            for i in range(8):
                m.put32(QBUF + i * 4, 0)
            m.put32(0x2300E048, 0)
            m.uc.mem_write(SAMPLE, bytes([sample]))
            m.put32(Q, Q)
            m.put32(Q + 8, 4)
            m.put32(Q + 12, 8)
            m.put32(Q + 16, QBUF)
            m.put32(Q + 20, QBUF + 32)
            m.put32(Q + 24, QBUF + read * 4)
            m.put32(Q + 28, QBUF + read * 4)
            m.put32(Q + 32, 0)
            queue = Queue()
            m.uc.mem_write(HW + 136,
                           struct.pack('<H', 0xFFFE))
            m.uc.mem_write(HW + 145, bytes([254]))
            m.uc.mem_write(HW + 146,
                           struct.pack('<H', 0xFFFE))
            m.uc.mem_write(HW + 148, bytes([254] * 4))
            adv_phase = 0
            mode = 0

            def nibble(slot):
                return (nib >> ((QBUF + slot * 4) & 28)) & 15

            for step in range(45000):
                if rng.random() < 0.08:
                    if rng.random() < 0.4 and mode:
                        mode = 2 if mode == 3 else 0
                        ops['down'] += 1
                    else:
                        mode = rng.choice([0, 1, 2, 3, 3])
                m.uc.mem_write(HW, bytes([mode]))
                # Queue depth byte lives at HW+104 and
                # cfg/advance/XY do not touch it; but
                # mem_write above only writes HW[0].
                choice = rng.random()
                if choice < 0.18:
                    # Drift + SET attempt.
                    ops['cfg'] += 1
                    period = max(75, min(110, period
                                 + rng.choice([-1, 0, 0, 1])))
                    phase_t = max(0, min(130, phase_t
                                  + rng.choice([-1, 0, 1])))
                    gate = rng.random() < 0.8
                    adaptive = gate and rng.random() < 0.5
                    if rng.random() < 0.12:
                        # Deep downgrade: longer
                        # period, adaptive cleared.
                        period = min(105, period + 9)
                        adaptive = False
                        ops['down'] += 1
                    ph = phase_t | (128 if gate else 0)
                    pe = period | (128 if adaptive else 0)
                    gain = rng.choice([0, 1, 2, 3, 4, 5])
                    legacy = rng.choice([0, 4, 8, 16, 32, 64])
                    high = rng.choice([0, 1, 4, 5])
                    m.uc.mem_write(PACKET + 14, bytes(
                        [ph, pe, gain, legacy, high]))
                    m.setreg('r4', PACKET)
                    rc = m.run(b.symbols['cfg_set8'])
                    want = cfg_accept(ph, pe, gain, legacy,
                                      high, mode)
                    assert rc == want, (walk, step, 'cfg')
                    if want:
                        cfg_word = (ph << 8 | pe << 16
                                    | gain << 24)
                        legacy_word = legacy | high << 8
                    assert m.u32(HW + 124) == cfg_word
                    assert struct.unpack(
                        '<H', m.uc.mem_read(HW + 160, 2))[0] \
                        == legacy_word
                elif choice < 0.42:
                    ops['adv'] += 1
                    adaptive = (cfg_word >> 23) & 1
                    length = 2
                    if adv_phase in (2, 3) and adaptive:
                        length = 1
                    if adv_phase == 5:
                        ptr = BUF + 28
                    elif adv_phase == 0 or adv_phase > 5:
                        ptr, length = BUF, 7
                    else:
                        ptr = BUF + 4 + 4 * adv_phase
                    first = (b.symbols['hw_advance'],
                             (0, SPIM, 0, adv_phase, HW))
                    roll = rng.random()
                    if roll < 0.35:
                        # Producer interrupt mid-advance.
                        btn = rng.randrange(256)
                        flags = rng.choice(
                            [0x80, 0x81, 0x88, 0xFF, 0x89])
                        sample_q = packq(
                            btn, rng.choice(XY),
                            rng.choice(XY), flags)
                        m.uc.mem_write(QSAMPLE, sample_q)
                        hit = m.preempt(
                            first,
                            (b.symbols['idle282'],
                             (0, 0, 0, 0, HW, QSAMPLE,
                              m.byte(HW + 104))),
                            rng.choice(bounds['hw_advance']))
                        if hit:
                            ops['pre_prod'] += 1
                            if queue.depth == 2 and \
                                    flags & 0x08:
                                ops['stacked'] += 1
                            queue.gate = (cfg_word >> 15) & 1
                            queue.probe = \
                                (legacy_word >> 4) & 1
                            queue.produce(sample_q)
                            assert m.byte(HW + 104) == \
                                queue.depth
                            assert bytes(m.uc.mem_read(
                                HW + 88, 8)) == queue.first
                            assert bytes(m.uc.mem_read(
                                HW + 128, 8)) == queue.spare
                        assert m.u32(SPIM + 0x73C) == ptr
                        assert m.u32(SPIM + 0x740) == length
                        assert m.u32(SPIM + 0x708) == length
                    elif roll < 0.55:
                        # cfg shallow-upgrade interrupt.
                        ph = (cfg_word >> 8) & 255
                        pe = max(80, ((cfg_word >> 16)
                                       & 127) - 11) | 128
                        gain = (cfg_word >> 24) & 255
                        legacy = legacy_word & 255
                        high = legacy_word >> 8
                        m.uc.mem_write(PACKET + 14, bytes(
                            [ph, pe, gain, legacy, high]))
                        hit = m.preempt(
                            first,
                            (b.symbols['cfg_set8'],
                             (0, 0, 0, 0, PACKET)),
                            rng.choice(bounds['hw_advance']))
                        new_len = length
                        if hit:
                            ops['pre_cfg'] += 1
                            ops['down_pre'] += 1
                            want = cfg_accept(
                                ph, pe, gain, legacy, high,
                                mode)
                            if want:
                                cfg_word = (ph << 8
                                            | pe << 16
                                            | gain << 24)
                                legacy_word = legacy | high << 8
                                if adv_phase in (2, 3):
                                    new_len = 1 if pe & 128 \
                                        else 2
                            assert m.u32(HW + 124) == cfg_word
                        assert m.u32(SPIM + 0x73C) == ptr
                        assert m.u32(SPIM + 0x740) in \
                            (length, new_len)
                        assert m.u32(SPIM + 0x708) == \
                            m.u32(SPIM + 0x740)
                    else:
                        m.setreg('r1', SPIM)
                        m.setreg('r3', adv_phase)
                        m.setreg('r4', HW)
                        m.run(b.symbols['hw_advance'])
                        assert m.u32(SPIM + 0x73C) == ptr
                        assert m.u32(SPIM + 0x740) == length
                        assert m.u32(SPIM + 0x708) == length
                    stored = adv_phase if adv_phase < 5 else \
                        (5 if adv_phase == 5 else 0)
                    assert m.byte(HW + 1) == stored
                    adv_phase = (adv_phase + 1) % 8 \
                        if rng.random() < 0.85 \
                        else rng.randrange(16)
                elif choice < 0.66:
                    # Late injection burst biased at full.
                    ops['put'] += 1
                    tok = rng.choice([4, 5, 5, 6, 0, 1, 15, 8])
                    dx, dy = rng.choice(XY), rng.choice(XY)

                    def store_nib(slot):
                        nonlocal nib
                        shift = (QBUF + slot * 4) & 28
                        nib = (nib & ~(15 << shift)
                               | tok << shift) & 0xFFFFFFFF
                    if count < 8:
                        slot = (read + count) % 8
                        slots[slot] = (dx, dy)
                        store_nib(slot)
                        count += 1
                    else:
                        last = (read + 7) % 8
                        lx, ly = slots[last]
                        if tok == 5 and nibble(last) == 5 and \
                                -32768 <= lx + dx <= 32767 and \
                                -32768 <= ly + dy <= 32767:
                            slots[last] = (lx + dx, ly + dy)
                        else:
                            slots[read] = (dx, dy)
                            store_nib(read)
                            read = (read + 1) % 8
                    m.uc.mem_write(
                        ITEM, bytes([tok, 0, 0, 0])
                        + struct.pack('<hh', dx, dy))
                    assert m.run(b.symbols['putXY'], Q,
                                 ITEM + 4, 0, 0) == 0
                    assert m.u32(Q + 32) == count
                    assert m.u32(Q + 24) == QBUF + read * 4
                    assert m.u32(0x2300E048) == nib
                elif choice < 0.82 and count:
                    ops['get'] += 1
                    dx, dy = slots[read]
                    tok0 = nibble(read)
                    merged = 0
                    if mode == 3:
                        while merged + 1 < count and \
                                nibble((read + merged + 1)
                                       % 8) == tok0:
                            merged += 1
                            x, y = slots[(read + merged) % 8]
                            dx, dy = sat16(dx + x), sat16(dy + y)
                    if sample != 128:
                        sample = tok0
                    drain = (drain + merged) & 0xFFFF
                    read = (read + 1 + merged) % 8
                    count -= 1 + merged
                    m.put32(DEST, 0)
                    assert m.run(b.symbols['getXY'], Q, DEST,
                                 0xFFFFFFFF, 0xFFFFFFFF) == 0
                    assert struct.unpack(
                        '<hh', m.uc.mem_read(DEST, 4)) == (dx, dy)
                    assert m.u32(Q + 32) == count
                    assert m.byte(SAMPLE) == sample
                    assert struct.unpack(
                        '<H', m.uc.mem_read(HW + 140, 2))[0] \
                        == drain
                elif choice < 0.92 or not queue.depth:
                    ops['prod'] += 1
                    btn = rng.randrange(256)
                    flags = rng.choice(
                        [0x80, 0x80, 0x88, 0x08, 0x00, 0xFF, 0x81, 0x89, 0x7F])
                    if flags & 0x08:
                        ops['lift'] += 1
                    x = rng.choice([rng.randrange(-100, 101),
                                    30000, -30000, 32767])
                    y = rng.choice([rng.randrange(-100, 101),
                                    30000, -30000, -32768])
                    queue.gate = (cfg_word >> 15) & 1
                    queue.probe = (legacy_word >> 4) & 1
                    sample_q = packq(btn, x, y, flags)
                    queue.produce(sample_q)
                    m.uc.mem_write(QSAMPLE, sample_q)
                    if rng.random() < 0.6:
                        # Advance interrupt mid-producer.
                        adaptive = (cfg_word >> 23) & 1
                        dlen = 2
                        if adv_phase in (2, 3) and adaptive:
                            dlen = 1
                        if adv_phase == 5:
                            dptr = BUF + 28
                        elif adv_phase == 0 or adv_phase > 5:
                            dptr, dlen = BUF, 7
                        else:
                            dptr = BUF + 4 + 4 * adv_phase
                        hit = m.preempt(
                            (b.symbols['idle282'],
                             (0, 0, 0, 0, HW, QSAMPLE,
                              m.byte(HW + 104))),
                            (b.symbols['hw_advance'],
                             (0, SPIM, 0, adv_phase, HW)),
                            rng.choice(bounds['idle282']))
                        if hit:
                            ops['pre_adv'] += 1
                            assert m.u32(SPIM + 0x73C) == dptr
                            assert m.u32(SPIM + 0x740) == dlen
                            assert m.u32(SPIM + 0x708) == dlen
                            stored = adv_phase \
                                if adv_phase < 5 else \
                                (5 if adv_phase == 5 else 0)
                            assert m.byte(HW + 1) == stored
                    else:
                        m.run(b.symbols['idle282'], 0, 0, 0, 0,
                              HW, QSAMPLE, m.byte(HW + 104))
                    assert m.byte(HW + 104) == queue.depth
                    assert bytes(m.uc.mem_read(
                        HW + 88, 8)) == queue.first
                    assert bytes(m.uc.mem_read(
                        HW + 128, 8)) == queue.spare
                    assert struct.unpack(
                        '<H', m.uc.mem_read(HW + 136, 2))[0] \
                        == queue.merge_cnt
                    assert m.byte(HW + 145) == queue.barrier
                    assert struct.unpack(
                        '<H', m.uc.mem_read(HW + 146, 2))[0] \
                        == queue.probe_cnt
                    assert m.u32(HW + 12) == queue.token_word
                    assert bytes(m.uc.mem_read(
                        HW + 148, 4)) == bytes([254] * 4)
                else:
                    ops['cons'] += 1
                    want = queue.consume()
                    m.run(b.symbols['dequeue276'],
                          0, 0, 0, 0, HW)
                    popped = bytes(m.uc.mem_read(
                        S.LAYOUT.stack, 8))
                    assert popped == want, (walk, step)
                    assert m.byte(HW + 104) == queue.depth
    assert ops['pre_prod'] > 75000 and ops['pre_cfg'] > 43000 \
        and ops['pre_adv'] > 11000 and ops['stacked'] > 17500 \
        and ops['down_pre'] > 43000, ops
    print(f'PASS long-run 40x45000 upgrade-preempt exact {ops}')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
