"""AUDIT449 expanded mixed walk, mode1/phase/token variant on W293.

AUDIT422 mixed temperature drift + late injection +
mode switching. This expands the combination on one
shared HW block, 300 walks x 300 ops, latch byte initial in
  {0,1,127,128,129,255}, drain preset near u16
  wrap, adv_phase jumps across 0..15, mode 1
  interleaved with 0/2/3, full-range buttons and
  extra flag mixes (0x81/0x89/0x7F):
- lift/drop: queue samples carry lift flag 0x08
  (0x88/0x08/0x00/0xFF mixes) through the full
  AUDIT356 queue model (probe/barrier/merge,
  lift drop at depth1, lift XY-clear on consume),
  gate/probe bits tracked from committed cfg
- rate downgrade: occasional period +8 step with
  adaptive bit dropped, and mode downgrade
  3->2->0, interleaved with drift SETs
- counter saturation preset: merge HW+136 and
  probe HW+146 at 0xFFFE (u16 wrap), barrier
  HW+145 and skip buckets HW+148..151 at 254
  (saturate / no cross-talk), drain near wrap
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
    rng = random.Random(449)
    ops = {'cfg': 0, 'adv': 0, 'put': 0, 'get': 0,
           'prod': 0, 'cons': 0, 'down': 0, 'lift': 0}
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

        for walk in range(300):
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

            for step in range(300):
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
                        # Rate downgrade: longer period,
                        # adaptive dropped.
                        period = min(105, period + 8)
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
                    m.setreg('r1', SPIM)
                    m.setreg('r3', adv_phase)
                    m.setreg('r4', HW)
                    m.run(b.symbols['hw_advance'])
                    length = 2
                    if adv_phase in (2, 3) and adaptive:
                        length = 1
                    if adv_phase == 5:
                        ptr = BUF + 28
                    elif adv_phase == 0 or adv_phase > 5:
                        ptr, length = BUF, 7
                    else:
                        ptr = BUF + 4 + 4 * adv_phase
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
    print(f'PASS expanded mixed 300x300 mode1/phase ops exact {ops}')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
