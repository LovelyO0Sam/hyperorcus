"""Offline Unicorn Thumb-2 verification for W234-FRAME-LAB (no device access)."""
import hashlib
import json
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB))
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent / 'W63-V3-DPLL-LAB'))

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
import build234g as B
from pair import Arm, S, M, Image
import factory_check as fc
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_LR, UC_ARM_REG_PC


def _pkt(op_code, magic, target=0, nonce=0x12345678, payload=b''):
    q = bytearray(64)
    q[0] = 1
    q[2] = target
    q[3] = 8
    q[4] = 1
    q[5] = op_code
    q[7] = 0x7a
    struct.pack_into('<I', q, 8, nonce)
    struct.pack_into('<H', q, 12, magic)
    q[14:14 + len(payload)] = payload
    return bytes(q)


def _probe_pkt(op, bank, reg, samples=64, gap_us=0, flags=0, arg0=0, arg1=0, target=0):
    payload = struct.pack('<BBBBBBHH', op, bank, reg, samples, gap_us, flags, arg0, arg1)
    return _pkt(0x16, 0x7f5b, target=target, payload=payload)


class SimSensor:
    """Realistic SPI/EasyDMA PAW3955 model wired to W234b's SPIM130 + GRTC + GPIO.

    Models the peripheral facts the claim/restore rely on: ENABLE=7 is required
    for TASKS_START, TASKS_STOP clears ENABLE and aborts an in-flight stock burst,
    and an optional Bank-0 write failure exercises the no-replay guard.
    Also models multi-byte motion bursts (16 + 0x00*n -> [FF, obs, motion, dx, dy])
    with configurable latch clearing on partial 3-byte reads and write-window stalls.
    """

    def __init__(self, m, *, frame_us=94, period_fn=None, pulse_mode='none',
                 timeout_on_xfer=None, replay_ok=1, changing_regs=None, st17=0,
                 fail_bank0=False, ready=1, partial_clears_motion=True,
                 stall_write_window=None):
        self.m = m
        self.frame_us = frame_us
        self.period_fn = period_fn
        self.pulse_mode = pulse_mode  # 'none' | 'hold' | 'trigger'
        self.timeout_on_xfer = timeout_on_xfer
        self.replay_ok = replay_ok
        self.changing_regs = changing_regs if changing_regs is not None else {(0, 0x07), (1, 0x53)}
        self.st17 = st17
        self.fail_bank0 = fail_bank0
        self.partial_clears_motion = partial_clears_motion
        self.stall_write_window = stall_write_window  # None or (lo, hi) us after frame edge

        self.t_us = 1000
        self.frame_origin = 1000
        self.held = False
        self.bank = 0
        self.regs = {(0, 0x17): st17, (7, 0x40): 0x40, (7, 0x42): 0x19, (6, 0x53): 3, (6, 0x62): 3}
        self.csn_low = False
        self.await_data = False
        self.last_addr = 0
        self.last_motion_frame = -1
        self.last_frame_time = 1000
        self.latched_motion = False
        self.latched_dx = 0
        self.latched_dy = 0
        self.xfer_count = 0
        self.writes = []
        self.reads = []
        self.bursts = []
        self.replays = 0
        self.replay_in_wrong_bank = False
        self.t130_events = []
        self.icpr_clears = 0
        self.inten_events = []
        self.txd_ptr = 0
        self.rxd_ptr = 0
        self.txd_cnt = 0
        self.rxd_cnt = 0
        # SPIM enable / in-flight stock burst bookkeeping
        self.enabled = True
        self.enable_writes = []
        self.reg610_writes = []
        self.stops = 0
        self.ignored_starts = 0
        self.inflight = False
        self.inflight_age = 0
        self.aborted = 0
        self.collided = 0
        self.bank0_timeouts = 0

        for base, size in ((0x2FC0E000, 0x2000), (0x5F938000, 0x1000),
                           (0x5F99C000, 0x1000), (0x5F9A2000, 0x1000),
                           (0x5F9A5000, 0x1000), (0xE000E000, 0x1000)):
            try:
                m.uc.mem_map(base, size)
            except Exception:
                pass
        m.put32(0x2300BB7C, B.TXBUF)
        m.put32(0x2300BB78, B.RXBUF)
        m.put32(B.DF78, 0)
        m.uc.mem_write(B.E1EC, b'\x00')
        m.uc.mem_write(B.F37D, bytes([ready]))
        m.put32(B.SPIM + 0x100, 0)
        m.put32(B.SPIM + 0x104, 0)
        m.put32(B.SPIM + 0x108, 0)
        m.put32(B.GRTC, self.t_us)

        m.uc.hook_add(UC_HOOK_MEM_READ, self._on_read, begin=B.GRTC, end=B.GRTC + 3)
        m.uc.hook_add(UC_HOOK_MEM_WRITE, self._on_write, begin=B.SPIM, end=B.SPIM + 0x7FF)
        m.uc.hook_add(UC_HOOK_MEM_WRITE, self._on_gpio, begin=B.GPIO, end=B.GPIO + 0x10)
        m.uc.hook_add(UC_HOOK_MEM_WRITE, self._on_t130, begin=B.TIMER130, end=B.TIMER130 + 0x10)
        m.uc.hook_add(UC_HOOK_MEM_WRITE, self._on_icpr, begin=B.ICPR5, end=B.ICPR5 + 3)
        # Intercept REPLAY (0x0e07f348) so unit tests don't execute full stock init.
        m.uc.hook_add(UC_HOOK_CODE, self._on_replay, begin=B.REPLAY, end=B.REPLAY)

    def _cur_period(self):
        if self.period_fn is not None:
            return self.period_fn(self.regs)
        return self.frame_us

    def _advance_frames(self):
        if self.held:
            return
        p = self._cur_period()
        elapsed = max(0, self.t_us - self.frame_origin)
        idx = elapsed // p
        if idx > self.last_motion_frame:
            new_frames = idx - max(0, self.last_motion_frame)
            self.last_motion_frame = idx
            self.last_frame_time = self.frame_origin + idx * p
            if (0, 0x16) in self.changing_regs or (7, 0x16) in self.changing_regs:
                self.latched_motion = True
                self.latched_dx = (self.latched_dx + 2 * new_frames) & 0xFFFF
                self.latched_dy = (self.latched_dy - 1 * new_frames) & 0xFFFF

    def _reg_value(self, bank, reg):
        if (bank, reg) == (0, 0x17) and not self.changing_regs & {(0, 0x17)}:
            return self.st17
        if (bank, reg) in self.changing_regs:
            if self.held:
                return 0x55
            p = self._cur_period()
            elapsed = max(0, self.t_us - self.frame_origin)
            idx = elapsed // p
            return (0x10 + (idx * 37 + reg * 7 + bank * 3)) & 0xFF
        return self.regs.get((bank, reg), 0x2A)

    def _on_read(self, uc, access, addr, size, value, data):
        # Advance 1 us per GRTC poll so delay_us loops terminate deterministically.
        self.t_us += 1
        if self.inflight:
            # A stock burst still on the bus completes ~15 us after it began.
            self.inflight_age += 1
            if self.inflight_age >= 15:
                self.inflight = False
                uc.mem_write(B.SPIM + 0x108, struct.pack('<I', 1))
        uc.mem_write(B.GRTC, struct.pack('<I', self.t_us & 0xFFFFFFFF))

    def _on_gpio(self, uc, access, addr, size, value, data):
        if addr == B.GPIO + 8 and (value & 0x80):
            self.csn_low = True
            self.await_data = False
        elif addr == B.GPIO + 4 and (value & 0x80):
            self.csn_low = False
            self.await_data = False

    def _on_t130(self, uc, access, addr, size, value, data):
        if addr == B.TIMER130 + 4 and value == 1:
            self.t130_events.append('stop')
        elif addr == B.TIMER130 and value == 1:
            self.t130_events.append('start')

    def _on_icpr(self, uc, access, addr, size, value, data):
        if value == 32:
            self.icpr_clears += 1

    def _on_replay(self, uc, addr, size, data):
        self.replays += 1
        if self.bank != 0:
            self.replay_in_wrong_bank = True
        self.bank = 0
        self.held = False
        self.regs[(7, 0x40)] = 0x40
        self.regs[(7, 0x42)] = 0x19
        self.regs[(6, 0x53)] = 3
        self.regs[(6, 0x62)] = 3
        uc.reg_write(UC_ARM_REG_R0, self.replay_ok)
        uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))

    def _on_write(self, uc, access, addr, size, value, data):
        off = addr - B.SPIM
        if off == 0x73C:
            self.txd_ptr = value
        elif off == 0x704:
            self.rxd_ptr = value
        elif off == 0x740:
            self.txd_cnt = value
        elif off == 0x708:
            self.rxd_cnt = value
        elif off == 0x308:
            self.inten_events.append(('clr', value))
        elif off == 0x304:
            self.inten_events.append(('set', value))
        elif off == 0x500:
            self.enable_writes.append(value)
            self.enabled = (value == 7)
        elif off == 0x610:
            self.reg610_writes.append(value)
        elif off == 0x004 and value == 1:
            self.stops += 1
            self.enabled = False
            if self.inflight:
                self.inflight = False
                self.aborted += 1
        elif off == 0x000 and value == 1:
            if not self.enabled:
                self.ignored_starts += 1
                return
            if self.inflight:
                self.collided += 1
            self.xfer_count += 1
            if self.timeout_on_xfer is not None and self.xfer_count == self.timeout_on_xfer:
                return  # omit EVENTS_END to trigger timeout
            self.t_us += 2 if self.txd_cnt == 2 else 1
            tx = bytes(uc.mem_read(self.txd_ptr, self.txd_cnt))
            assert self.csn_low, f'SPI transfer with CSN high at xfer #{self.xfer_count}'
            if self.txd_cnt == 2 and (tx[0] & 0x80):
                reg, val = tx[0] & 0x7F, tx[1]
                if reg == 0x7F and val == 0 and self.fail_bank0:
                    self.bank0_timeouts += 1
                    return  # sensor never completes Bank-0 selects
                if reg == 0x7F:
                    self.bank = val
                else:
                    self.regs[(self.bank, reg)] = val
                    self.writes.append((self.t_us, self.bank, reg, val))
                    if (self.bank, reg) == (7, 0x40):
                        if self.pulse_mode == 'hold':
                            if val == 0x41:
                                self.held = True
                            elif val == 0x40:
                                self.held = False
                                self.frame_origin = self.t_us
                                # A release starts a new frame sequence; reset
                                # the relative index so the first new frame
                                # can latch motion (needed for repeated cycles).
                                self.last_motion_frame = -1
                        elif self.pulse_mode == 'trigger' and val == 0x40:
                            self.frame_origin = self.t_us
                    elif (self.bank, reg) == (7, 0x42) and self.stall_write_window is not None:
                        self._advance_frames()
                        phase = self.t_us - self.last_frame_time
                        lo, hi = self.stall_write_window
                        if lo <= phase <= hi:
                            self.held = True
            elif self.txd_cnt == 1:
                if not self.await_data:
                    self.last_addr = tx[0] & 0x7F
                    self.await_data = True
                else:
                    v = self._reg_value(self.bank, self.last_addr)
                    uc.mem_write(self.rxd_ptr, bytes([v]))
                    self.reads.append((self.t_us, self.bank, self.last_addr, v))
                    self.await_data = False
            elif self.txd_cnt >= 3:
                self._advance_frames()
                reg = tx[0] & 0x7F
                mot = 0xA4 if self.latched_motion else 0x24
                obs = 0xBF
                dx = self.latched_dx if (self.latched_motion or self.txd_cnt >= 7) else 0
                dy = self.latched_dy if (self.latched_motion or self.txd_cnt >= 7) else 0
                buf = bytes([0xFF, mot, obs, dx & 0xFF, dx >> 8, dy & 0xFF, dy >> 8])[:self.txd_cnt]
                uc.mem_write(self.rxd_ptr, buf)
                self.bursts.append((self.t_us, self.bank, reg, self.txd_cnt, buf))
                if self.txd_cnt >= 7 or self.partial_clears_motion:
                    self.latched_motion = False
                if self.txd_cnt >= 7:
                    self.latched_dx = 0
                    self.latched_dy = 0
            uc.mem_write(B.SPIM + 0x108, struct.pack('<I', 1))
            uc.mem_write(B.GRTC, struct.pack('<I', self.t_us & 0xFFFFFFFF))


def call_g1(m, pkt, limit=None):
    m.uc.mem_write(B.PACKET, pkt)
    if limit is None:
        m.run(M.GROUP1)
    else:
        m.run(M.GROUP1, count=limit)
    return bytes(m.uc.mem_read(B.PACKET, 64))


def _decode_p4(reply):
    assert reply[0] == 160 and reply[3] == 58
    assert struct.unpack_from('<H', reply, 14)[0] == B.SCHEMA
    words = struct.unpack_from('<12I', reply, 16)
    return dict(
        status=words[0] & 0xFF,
        changes=(words[0] >> 8) & 0xFF,
        done=(words[0] >> 16) & 0xFF,
        st17_pre=(words[0] >> 24) & 0xFF,
        first=words[1] & 0xFF,
        last=(words[1] >> 8) & 0xFF,
        minv=(words[1] >> 16) & 0xFF,
        maxv=(words[1] >> 24) & 0xFF,
        total_us=words[2] & 0xFFFF,
        st17_post=(words[2] >> 16) & 0xFF,
        op=(words[2] >> 24) & 0xFF,
        t_pulse=words[3] & 0xFFFF,
        t_release=(words[3] >> 16) & 0xFFFF,
        words=words,
        timestamps=list(struct.unpack_from('<16H', reply, 32)),
        raw=list(reply[32:64]),
    )


def _scan_regs(s):
    """(bank, reg) of every read between the setup 01:17 read and the pack 01:17 read."""
    return [(bk, rg) for _, bk, rg, _ in s.reads[1:-1]]


def _restored(m, s):
    """The state the stock sensor path needs back after any W234 command."""
    assert m.u32(B.DF78) == 0 and m.byte(B.E1EC) == 0, 'stock busy flags left set'
    assert s.t130_events[-1] == 'start', s.t130_events
    assert s.enabled, 'SPIM130 left disabled'
    assert not s.csn_low, 'CS left low'
    assert ('set', 4) in s.inten_events and s.inten_events[-1] == ('set', 4), s.inten_events
    assert s.icpr_clears >= 1


def run_all():
    b, im = B.build()
    results = {}

    # 1. Stock 192 recipe compatibility
    base = fc.run_image(b.source)
    assert len(base) == 192 and fc.run_image(LAB / 'W234g.hex') == base
    assert Image(LAB / 'W234g.hex').mem == im.mem
    results['factory'] = 192

    # 2. Validation & safety rejections
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m)
        # Non-zero target passes straight through to stock fallback (no probe SPI)
        stock_hits = []
        sh = b.symbols['stock_fallback']
        hk = m.uc.hook_add(UC_HOOK_CODE, lambda uc, addr, sz, d: (stock_hits.append(addr), uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))), begin=sh, end=sh)
        call_g1(m, _probe_pkt(0, 0, 0x07, target=2))
        m.uc.hook_del(hk)
        assert len(stock_hits) == 1
        # Bank 1 without opt-in flag rejected
        assert call_g1(m, _probe_pkt(0, 1, 0x53, flags=0))[0] == 0xA3
        # Bank-select register 0x7F rejected
        assert call_g1(m, _probe_pkt(0, 0, 0x7F))[0] == 0xA3
        # op=3 U out of bounds rejected
        assert call_g1(m, _probe_pkt(3, 0, 0x07, arg0=10))[0] == 0xA3
        assert call_g1(m, _probe_pkt(3, 0, 0x07, arg0=130))[0] == 0xA3
        assert call_g1(m, _probe_pkt(3, 0, 0x07, arg0=100, arg1=6))[0] == 0xA3
        # No SPI traffic on any rejected command!
        assert s.xfer_count == 0
        # Busy DF78 / E1EC rejected cleanly with status=8
        m.put32(B.DF78, 1)
        assert call_g1(m, _probe_pkt(0, 0, 0x07))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 8
        m.put32(B.DF78, 0)
        m.uc.mem_write(B.E1EC, b'\x01')
        assert call_g1(m, _probe_pkt(0, 0, 0x07))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 8
        m.uc.mem_write(B.E1EC, b'\x00')
        # Bad DMA pointer rejected with status=9
        m.put32(0x2300BB7C, 0x23024000)
        assert call_g1(m, _probe_pkt(0, 0, 0x07))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 9
        assert s.xfer_count == 0 and s.t130_events == []
    results['guards'] = 11

    # 2b. Sensor not ready (stock 0x2300F37D != 1) -> status 10, nothing touched
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, ready=0)
        assert call_g1(m, _probe_pkt(0, 0, 0x07))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 10
        assert call_g1(m, _pkt(0x16, 0x7f5f))[0] == 0xA3
        assert s.xfer_count == 0 and s.t130_events == [] and m.u32(B.DF78) == 0
    results['not_ready'] = True

    # 3. op=0 Bank-0 SQUAL scan (frame=94 us) + raw mode + Bank-1 01:53 opt-in
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, st17=0)
        assert call_g1(m, _probe_pkt(0, 0, 0x07, samples=80, gap_us=0))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 80 and r['changes'] >= 8
        assert s.bank == 0 and s.writes == [] and s.replays == 0
        assert s.t130_events == ['stop', 'start'] and s.icpr_clears == 1
        assert ('clr', 4) in s.inten_events and ('set', 4) in s.inten_events
        # Claim/finish perform the validated SPIM reset (ENABLE 7 -> 0 -> 7, 0x610 cleared).
        assert s.enable_writes[0] == 0 and s.enable_writes[-1] == 7 and s.stops >= 2
        assert s.enable_writes.count(7) == 2 and len(s.reg610_writes) == 2 and s.reg610_writes[0] == 0xFFFFFFFF
        assert s.ignored_starts == 0 and not s.csn_low
        _restored(m, s)
        ts = [t for t in r['timestamps'] if t > 0]
        diffs = [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]
        assert all(80 <= d <= 115 for d in diffs), diffs
        # Raw mode
        assert call_g1(m, _probe_pkt(0, 1, 0x53, samples=32, flags=3))[0] == 0xA0
        rr = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert rr['status'] == 1 and rr['done'] == 32 and len(set(rr['raw'])) >= 2
        assert s.bank == 0  # always restored to Bank 0
    results['op0_scan'] = diffs

    # 3b. A stock burst still on the bus at claim time is aborted, not collided with.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94)
        s.inflight = True
        assert call_g1(m, _probe_pkt(0, 0, 0x07, samples=40))[0] == 0xA0
        assert s.aborted == 1 and s.collided == 0 and s.ignored_starts == 0
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 1
    results['inflight_aborted'] = True

    # 4. op=1 hold 07:40=0x41 on Bank 1 (opt-in): origin = the 0x41 write
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold')
        assert call_g1(m, _probe_pkt(1, 1, 0x53, samples=60, gap_us=0, flags=1, arg0=350))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and not s.held and s.bank == 0
        assert s.replays == 1, 'op 1 must replay the stock recipe'
        # t_start is the 0x41 landing, so t_release is the true hold length.
        t41 = [t for t, bk, rg, v in s.writes if (bk, rg, v) == (7, 0x40, 0x41)][0]
        t40 = [t for t, bk, rg, v in s.writes if (bk, rg, v) == (7, 0x40, 0x40)][0]
        assert abs((t40 - t41) - r['t_release']) <= 2, (t40 - t41, r['t_release'])
        assert r['t_release'] >= 350 and r['t_pulse'] == 0
        # No changes while held!
        ts = [t for t in r['timestamps'] if t > 0]
        assert ts and ts[0] >= r['t_release'], (r['t_release'], ts)
    results['op1_hold_first_edge_after_release'] = (r['t_release'], ts[0])

    # 4b. Same hold on Bank 0: the scan after the hold must observe Bank 0, not Bank 7.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', changing_regs={(0, 0x07)})
        assert call_g1(m, _probe_pkt(1, 0, 0x07, samples=60, gap_us=0, flags=0, arg0=350))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and not s.held and s.bank == 0 and s.replays == 1
        scan = _scan_regs(s)
        assert scan and set(scan) == {(0, 0x07)}, scan[:4]
        # Every Bank-0 read between the re-assert (t_pulse) and the release must see the held value.
        t41 = max(t for t, bk, rg, v in s.writes if (bk, rg, v) == (7, 0x40, 0x41))
        t40 = min(t for t, bk, rg, v in s.writes if (bk, rg, v) == (7, 0x40, 0x40) and t > t41)
        held_reads = [v for t, bk, rg, v in s.reads if t41 < t < t40]
        assert len(held_reads) >= 20 and set(held_reads) == {0x55}, (len(held_reads), held_reads[:4])
        ts = [t for t in r['timestamps'] if t > 0]
        assert ts and ts[0] >= r['t_release'], (r['t_release'], ts)
        _restored(m, s)
    results['op1_hold_bank0'] = (r['t_pulse'], r['t_release'], ts[0], len(held_reads))

    # 4c. W234D: hold with the public sync configuration. 41 must still pause
    # the frame engine; the common sync setup must run first and all writes
    # must be restored by the stock replay on exit.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', changing_regs={(0, 0x07)})
        assert call_g1(m, _probe_pkt(1, 0, 0x07, samples=60, gap_us=0, flags=0x8, arg0=350))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and not s.held and s.bank == 0 and s.replays == 1
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((0, 0x40, 0xAA), (0x0D, 0x48, 0xFC),
                     (6, 0x53, 3), (6, 0x62, 3), (6, 0x6D, 0x8F), (6, 0x6E, 0x70),
                     (7, 0x42, 0x19), (7, 0x40, 0x40), (7, 0x40, 0x41)):
            assert item in W, (item, W)
        assert W.index((6, 0x6D, 0x8F)) < W.index((7, 0x40, 0x41))
        assert W.index((7, 0x42, 0x19)) < W.index((7, 0x40, 0x41))
        ts = [t for t in r['timestamps'] if t > 0]
        assert ts and ts[0] >= r['t_release'], (r['t_release'], ts)
        _restored(m, s)
    results['op1_sync_hold'] = (r['t_release'], ts[0] if ts else None)

    # 5. op=2 edge-sync pulse 07:40=0x41->0x40 (H-C trigger vs free-run)
    pulse_results = {}
    for pmode in ('trigger', 'none'):
        t_firsts = []
        for phase in (15, 45):
            with Arm(im, layout=S.LAYOUT) as m:
                s = SimSensor(m, frame_us=100, pulse_mode=pmode)
                assert call_g1(m, _probe_pkt(2, 0, 0x07, samples=40, gap_us=0, arg0=phase, arg1=10))[0] == 0xA0
                r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
                assert r['status'] == 1 and s.bank == 0 and s.replays == 1
                assert (7, 0x40, 0x41) in [(bk, rg, v) for _, bk, rg, v in s.writes]
                assert (7, 0x40, 0x40) in [(bk, rg, v) for _, bk, rg, v in s.writes]
                # t_pulse includes the two bank/0x41 writes after the phase delay; width >= arg1.
                assert 0 <= r['t_pulse'] - phase <= 30 and r['t_release'] - r['t_pulse'] >= 10, r['words'][3]
                post = [t for t in r['timestamps'] if t > r['t_release']]
                assert post
                t_firsts.append((post[0] - r['t_release'], post[0]))
        pulse_results[pmode] = t_firsts
    # Trigger mode: first edge after release tracks t_release closely (~constant).
    trig_rel = [x[0] for x in pulse_results['trigger']]
    free_abs = [x[1] for x in pulse_results['none']]
    assert abs(trig_rel[0] - trig_rel[1]) <= 15, pulse_results
    # Free-running mode: edge stays locked to the 100 us natural grid (modulo 100 us).
    phase_diff = abs(free_abs[1] - free_abs[0]) % 100
    assert min(phase_diff, 100 - phase_diff) <= 20, pulse_results
    # Meanwhile trigger mode's (post - t_release) difference is much tighter than free-run.
    assert abs((pulse_results['none'][0][0]) - (pulse_results['none'][1][0])) >= 20, pulse_results
    results['op2_pulse'] = pulse_results

    # 6. op=2 no-edge timeout on static register
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, changing_regs=set())
        assert call_g1(m, _probe_pkt(2, 0, 0x07, samples=20, arg0=20, arg1=10))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 7
        assert s.bank == 0 and s.replays == 1
        _restored(m, s)
    results['op2_no_edge'] = True

    # 6b. W234D: op2 under the public sync configuration. The sync setup must
    # land before the pulse, and the stock recipe must be replayed on exit.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=100, pulse_mode='trigger')
        assert call_g1(m, _probe_pkt(2, 0, 0x07, samples=40, gap_us=0, flags=0x8,
                                     arg0=15, arg1=10))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and s.bank == 0 and s.replays == 1
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((0, 0x40, 0xAA), (0x0D, 0x48, 0xFC),
                     (6, 0x53, 3), (6, 0x62, 3), (6, 0x6D, 0x8F), (6, 0x6E, 0x70),
                     (7, 0x42, 0x19), (7, 0x40, 0x40), (7, 0x40, 0x41)):
            assert item in W, (item, W)
        assert W.index((6, 0x6D, 0x8F)) < W.index((7, 0x40, 0x41)), W
        assert W.index((7, 0x42, 0x19)) < W.index((7, 0x40, 0x41)), W
        assert r['t_release'] - r['t_pulse'] >= 10
        _restored(m, s)
    results['op2_sync_cfg'] = True

    # 7. op=3 timing write (U=100, slow=fast=1 -> 125 us nominal) + mandatory replay
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, period_fn=lambda regs: round(regs.get((7, 0x42), 25) * regs.get((6, 0x62), 3) * 1.25))
        assert call_g1(m, _probe_pkt(3, 0, 0x07, samples=80, gap_us=0, arg0=100, arg1=1))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and s.replays == 1 and s.bank == 0
        assert (6, 0x53, 1) in [(b_, rg, v) for _, b_, rg, v in s.writes]
        assert (6, 0x62, 1) in [(b_, rg, v) for _, b_, rg, v in s.writes]
        assert (7, 0x42, 100) in [(b_, rg, v) for _, b_, rg, v in s.writes]
        # Replay restores the stock values the lab overwrote.
        assert s.regs[(7, 0x42)] == 0x19 and s.regs[(6, 0x53)] == 3 and s.regs[(6, 0x62)] == 3
        ts = [t for t in r['timestamps'] if t > 0]
        diffs = [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]
        # Regression: setup leaves the sensor in Bank 7; the scan must still run on Bank 0
        # (the first draft skipped the bank-select write for bank 0 and read 07:07 instead).
        scan = _scan_regs(s)
        assert scan and set(scan) == {(0, 0x07)}, scan[:4]
        assert len(diffs) >= 4, diffs
        assert all(110 <= d <= 145 for d in diffs), diffs
        _restored(m, s)
    results['op3_u100_diffs'] = diffs

    # 7b. op=3 nominal 8 kHz working point (U=100, slow=fast=1 -> 125 us) measured against
    #     a longer period (U=100, slow=fast=4 -> 500 us): the scan must track the written period.
    periods = {}
    for sf, lo, hi in ((1, 110, 145), (4, 470, 530)):
        with Arm(im, layout=S.LAYOUT) as m:
            s = SimSensor(m, period_fn=lambda regs: round(regs.get((7, 0x42), 25) * regs.get((6, 0x62), 3) * 1.25))
            assert call_g1(m, _probe_pkt(3, 0, 0x07, samples=128, gap_us=0, arg0=100, arg1=sf))[0] == 0xA0
            r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
            assert r['status'] == 1 and s.replays == 1 and s.bank == 0
            ts = [t for t in r['timestamps'] if t > 0]
            d = [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]
            assert d and all(lo <= x <= hi for x in d), (sf, d)
            periods[sf] = d
    results['op3_period_by_slowfast'] = periods

    # 7c. W234C --sync: full public sync configuration and 07:40 pulse order.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=60, pulse_mode='trigger', changing_regs={(0, 0x07)})
        assert call_g1(m, _probe_pkt(3, 0, 0x07, samples=128, gap_us=0, flags=0x8,
                                     arg0=0x19, arg1=3))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and s.replays == 1 and s.bank == 0
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        # SimSensor's unknown (0,0x40) default is 0x2A; the probe writes OR 0x80.
        assert (0, 0x40, 0xAA) in W, W
        assert (0x0D, 0x48, 0xFC) in W, W
        for b_, rg, v in ((6, 0x53, 3), (6, 0x62, 3), (6, 0x6D, 0x8F), (6, 0x6E, 0x70)):
            assert (b_, rg, v) in W, (b_, rg, v)
        order = [(rg, v) for _, b_, rg, v in s.writes if b_ == 7 and rg in (0x40, 0x42)]
        assert order[-4:] == [(0x40, 0x40), (0x42, 0x19), (0x40, 0x41), (0x40, 0x40)], order
        assert any(t > 0 for t in r['timestamps']), r['timestamps']
        _restored(m, s)
    results['op3_sync_cfg'] = True

    # 7d. W234D --w233-order: reproduce W233's original final state after the
    # legacy cfg_apply pass. The sync table is written, then its 06:53/62 and
    # 07:42 values are overwritten by arg1/arg0, while 06:6D/6E stay 8F/70.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=60, pulse_mode='trigger', changing_regs={(0, 0x07)})
        assert call_g1(m, _probe_pkt(3, 0, 0x07, samples=128, gap_us=0, flags=0x18,
                                     arg0=0x14, arg1=5))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and s.replays == 1 and s.bank == 0
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((0, 0x40, 0xAA), (0x0D, 0x48, 0xFC),
                     (6, 0x53, 5), (6, 0x62, 5), (6, 0x6D, 0x8F), (6, 0x6E, 0x70),
                     (7, 0x42, 0x14), (7, 0x40, 0x40), (7, 0x40, 0x41)):
            assert item in W, (item, W)
        # The FPS/divider overwrite must happen after the sync divider writes.
        assert W.index((6, 0x53, 3)) < W.index((6, 0x53, 5)), W
        order = [(rg, v) for _, b_, rg, v in s.writes if b_ == 7 and rg in (0x40, 0x42)]
        assert order[-5:] == [(0x40, 0x40), (0x42, 0x19), (0x42, 0x14),
                              (0x40, 0x41), (0x40, 0x40)], order
        assert any(t > 0 for t in r['timestamps']), r['timestamps']
        _restored(m, s)
    results['op3_w233_order'] = True

    # 8. op=4 register sweep auto-discovers changing registers
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, changing_regs={(0, 0x07), (0, 0x08)})
        assert call_g1(m, _probe_pkt(4, 0, 0x05, samples=20, gap_us=0, arg0=8))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['changes'] == 2 and s.bank == 0 and s.replays == 0
        pairs = [(r['raw'][2 * i], r['raw'][2 * i + 1]) for i in range(r['changes'])]
        assert [p[0] for p in pairs] == [0x07, 0x08] and all(p[1] > 0 for p in pairs), pairs
        assert set(_scan_regs(s)) == {(0, r_) for r_ in range(0x05, 0x0D)}
        assert all(rg < 0x7F for _, _, rg, _ in s.reads)
    results['op4_sweep'] = pairs

    # 9. SPI timeout cleans up, releases 07:40=0x40, triggers stock replay, leaves SPIM enabled
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', timeout_on_xfer=12)
        assert call_g1(m, _probe_pkt(1, 0, 0x07, samples=40, arg0=500), limit=500000)[0] == 0xA3
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 4 and s.replays == 1 and not s.held and s.bank == 0
        # The timed-out transfer stopped the SPIM; the timeout path must re-enable it so the
        # release write, Bank-0 select and stock replay can proceed.
        assert s.ignored_starts == 0, 'a transfer was started on a disabled SPIM'
        _restored(m, s)
    results['spi_timeout_cleanup'] = True

    # 9b. Bank 0 cannot be restored -> status 5 and NO stock replay (it would land in the wrong bank)
    for opc, pkt in (('op3', _probe_pkt(3, 0, 0x07, samples=16, arg0=100, arg1=1)),
                     ('reinit', _pkt(0x16, 0x7f5f))):
        with Arm(im, layout=S.LAYOUT) as m:
            s = SimSensor(m, fail_bank0=True)
            assert call_g1(m, pkt, limit=2000000)[0] == 0xA3, opc
            r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
            assert r['status'] == 5 and s.replays == 0, (opc, r['status'], s.replays)
            # op 3: setup's first Bank-0 select + 8 bank0 retries; reinit: 8 retries only.
            assert s.bank0_timeouts == (9 if opc == 'op3' else 8), s.bank0_timeouts
            _restored(m, s)
    results['bank0_fail_no_replay'] = True

    # 9c. Replay failure after a clean run is reported as status 6, stock path still released
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, replay_ok=0)
        assert call_g1(m, _probe_pkt(3, 0, 0x07, samples=16, arg0=100, arg1=1))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 6
        _restored(m, s)
    results['replay_fail_status6'] = True

    # 10. Manual reinit (0x7F5F) & GET page 8 schema
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m)
        g8 = call_g1(m, _pkt(0x96, 0x7f58))
        assert g8[0] == 0xA0 and struct.unpack_from('<H', g8, 14)[0] == B.SCHEMA
        assert call_g1(m, _pkt(0x16, 0x7f5f))[0] == 0xA0
        assert s.replays == 1 and s.bank == 0 and not s.replay_in_wrong_bank
        _restored(m, s)
    results['reinit_and_page8'] = True

    # 11. op=5 burst pair: partial 3B -> gap_us -> full 7B, both clearing and non-clearing models, Bank 0 & Bank 7
    pair_out = {}
    for clears in (True, False):
        for bk, fl in ((0, 0), (7, 1)):
            with Arm(im, layout=S.LAYOUT) as m:
                s = SimSensor(m, frame_us=50, changing_regs={(0, 0x16), (7, 0x16)},
                              partial_clears_motion=clears)
                s.t_us = 1070
                assert call_g1(m, _probe_pkt(5, bk, 0x16, gap_us=5, flags=fl))[0] == 0xA0
                r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
                assert r['status'] == 1 and r['done'] == 2 and s.bank == 0 and s.replays == 0
                assert len(s.bursts) == 2 and s.bursts[0][3] == 3 and s.bursts[1][3] == 7
                assert s.bursts[0][1] == bk and s.bursts[1][1] == bk
                p3, p7 = r['raw'][0:3], r['raw'][4:11]
                assert p3[2] == 0xBF and (p3[1] >> 7) == 1, (p3, p7, s.bursts)
                assert p7[2] == 0xBF and (p7[1] >> 7) == (0 if clears else 1), (clears, p3, p7, s.bursts)
                assert struct.unpack_from('<h', bytes(p7[3:5]))[0] != 0
                assert r['t_release'] >= r['t_pulse'] + 5
                _restored(m, s)
        pair_out[f'clears_{clears}'] = dict(p3=p3, p7=p7, t1=r['t_pulse'], t2=r['t_release'])
    results['op5_burst_pair'] = pair_out

    # 12. op=6 burst scan: 3B partial bursts detect motion RX[1] bit7 0->1 edges at frame period (normal & raw)
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=55, changing_regs={(0, 0x16)}, partial_clears_motion=True)
        assert call_g1(m, _probe_pkt(6, 0, 0x16, samples=64, gap_us=8))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 64 and r['changes'] >= 8
        ts = [t for t in r['timestamps'] if t > 0]
        diffs = [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]
        assert all(40 <= d <= 75 for d in diffs) and 50 <= r['timestamps'][1] - r['timestamps'][0] <= 60, diffs
        # Raw mode captures (RX[1], RX[2]) pairs
        assert call_g1(m, _probe_pkt(6, 7, 0x16, samples=16, gap_us=5, flags=3))[0] == 0xA0
        rr = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert rr['status'] == 1 and rr['done'] == 16
        assert all((rr['raw'][2 * i] & 0x7F) == 0x24 and rr['raw'][2 * i + 1] == 0xBF for i in range(16))
        _restored(m, s)
    results['op6_burst_scan'] = diffs

    # 13. op=7 post-frame write window: safe delay continues 0x17 updates, bad window stalls, no-motion times out
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=55, changing_regs={(0, 0x16), (0, 0x17)},
                      period_fn=lambda regs: round(regs.get((7, 0x42), 25) * 1.36) if regs.get((7, 0x42), 25) > 37 else 55,
                      stall_write_window=(0, 15))
        assert call_g1(m, _probe_pkt(7, 0, 0x16, samples=60, arg0=25, arg1=92))[0] == 0xA0
        r_ok = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r_ok['status'] == 1 and s.replays == 1 and s.bank == 0
        assert (7, 0x42, 92) in [(bk, rg, v) for _, bk, rg, v in s.writes]
        assert r_ok['t_release'] >= 25
        ts_ok = [t for t in r_ok['timestamps'] if t > 0]
        assert len(ts_ok) >= 4, ts_ok
        _restored(m, s)
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=55, changing_regs={(0, 0x16), (0, 0x17)},
                      stall_write_window=(0, 35))
        assert call_g1(m, _probe_pkt(7, 0, 0x16, samples=60, arg0=0, arg1=92))[0] == 0xA0
        r_stall = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r_stall['status'] == 1 and s.replays == 1 and r_stall['changes'] == 0
        _restored(m, s)
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=55, changing_regs=set())
        assert call_g1(m, _probe_pkt(7, 0, 0x16, samples=40, arg0=20, arg1=92))[0] == 0xA3
        assert _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))['status'] == 7
        assert s.replays == 1 and s.bank == 0
        _restored(m, s)
    results['op7_write_window'] = dict(safe_edges=len(ts_ok), stall_changes=r_stall['changes'], no_edge=True)

    # 14. op=8 gate-train: once per interval release 07:40=40, wait for the
    # first frame-marker change, then immediately pause with 07:40=41.  The
    # paused scan must see no extra changes.  Four 250 us cycles are enough to
    # exercise release, first-edge latency, pause, cadence and replay.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', changing_regs={(7, 0x17)})
        assert call_g1(m, _probe_pkt(8, 7, 0x17, samples=16, gap_us=0,
                                     flags=0x9, arg0=250, arg1=4))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 4 and s.replays == 1 and s.bank == 0
        assert not s.held, 'gate-train must leave the sensor paused only until replay'
        assert r['changes'] == 4, r['changes']  # exactly one observed frame per cycle
        ts = r['timestamps']
        assert len(ts) == 16 and all(70 <= t <= 190 for t in ts[:4]) and not any(ts[4:]), ts
        # First/last release offsets are carried in the old t_pulse/t_release
        # fields.  Three 250 us intervals should separate the first and last.
        assert 700 <= r['t_release'] - r['t_pulse'] <= 800, (r['t_pulse'], r['t_release'])
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((0, 0x40, 0xAA), (0x0D, 0x48, 0xFC),
                     (6, 0x53, 3), (6, 0x62, 3), (6, 0x6D, 0x8F), (6, 0x6E, 0x70),
                     (7, 0x42, 0x19), (7, 0x40, 0x40), (7, 0x40, 0x41)):
            assert item in W, (item, W)
        assert W.index((7, 0x42, 0x19)) < W.index((7, 0x40, 0x40)), W
        _restored(m, s)
    results['op8_gate_train'] = dict(first_last=r['t_release'] - r['t_pulse'], edges=ts)

    # 14b. op8 --w233-order uses the same gate loop but 05/05, 8F/70, U=0x14.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', changing_regs={(7, 0x17)})
        assert call_g1(m, _probe_pkt(8, 7, 0x17, samples=16, gap_us=0,
                                     flags=0x19, arg0=250, arg1=2))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 2 and s.replays == 1 and s.bank == 0
        assert r['changes'] == 2 and len(r['timestamps']) == 16, (r['changes'], r['timestamps'])
        assert all(t > 0 for t in r['timestamps'][:2]) and not any(r['timestamps'][2:])
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((6, 0x53, 5), (6, 0x62, 5), (7, 0x42, 0x14),
                     (6, 0x6D, 0x8F), (6, 0x6E, 0x70)):
            assert item in W, (item, W)
        _restored(m, s)
    results['op8_gate_train_w233_order'] = True

    # 15. op=9 paused-read. First read Motion_Burst while still running, then
    # pause. The 7-byte response must carry the frame's motion/deltas.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold',
                      changing_regs={(7, 0x17), (7, 0x16)})
        assert call_g1(m, _probe_pkt(9, 7, 0x17, samples=1, gap_us=0,
                                     flags=0x9, arg0=2000, arg1=0))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 1 and r['changes'] == 1
        assert s.replays == 1 and s.bank == 0 and not s.held
        rx = r['raw'][:7]
        assert rx[0] == 0xFF and (rx[1] & 0x80) and rx[2] == 0xBF, rx
        assert r['raw'][7] == 0, r['raw'][7]
        assert 70 <= r['t_pulse'] <= 190, r['t_pulse']
        assert r['t_release'] > r['t_pulse'], (r['t_pulse'], r['t_release'])
        _restored(m, s)
    results['op9_read_before_pause'] = dict(rx=rx, edge=r['t_pulse'], read_end=r['t_release'])

    # 15b. Pause first, wait 50 us, then read while paused. The response must
    # remain valid and the read end must be after the pause delay.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold',
                      changing_regs={(7, 0x17), (7, 0x16)})
        # SimSensor only latches motion at burst time. Pre-latch a frame here
        # to model a completed frame whose motion data is already available
        # when the gate writes 41; the read must not clear it before use.
        s.latched_motion = True
        s.latched_dx = 7
        s.latched_dy = 0xFFFC  # -4 as the simulator's unsigned 16-bit accumulator
        assert call_g1(m, _probe_pkt(9, 7, 0x17, samples=1, gap_us=0,
                                     flags=0x29, arg0=2000, arg1=50))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 1 and r['changes'] == 1
        assert s.replays == 1 and s.bank == 0 and not s.held
        rx = r['raw'][:7]
        assert rx[0] == 0xFF and (rx[1] & 0x80) and rx[2] == 0xBF, rx
        assert struct.unpack_from('<hh', bytes(rx[3:7])) == (7, -4), rx
        assert r['raw'][7] == 1, r['raw'][7]
        assert 70 <= r['t_pulse'] <= 190, r['t_pulse']
        assert r['t_release'] - r['t_pulse'] >= 50, (r['t_pulse'], r['t_release'])
        _restored(m, s)
    results['op9_pause_before_read'] = dict(rx=rx, edge=r['t_pulse'], read_end=r['t_release'])

    # 15c. W233 original registers are selected through the same train_cfg path.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold',
                      changing_regs={(7, 0x17), (7, 0x16)})
        assert call_g1(m, _probe_pkt(9, 7, 0x17, samples=1, gap_us=0,
                                     flags=0x19, arg0=2000, arg1=0))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and s.replays == 1
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((6, 0x53, 5), (6, 0x62, 5), (7, 0x42, 0x14),
                     (6, 0x6D, 0x8F), (6, 0x6E, 0x70)):
            assert item in W, (item, W)
        _restored(m, s)
    results['op9_w233_order'] = True

    # 15d. No frame edge: timeout status 7, paused, stock replay still runs.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', changing_regs=set())
        assert call_g1(m, _probe_pkt(9, 7, 0x17, samples=1, gap_us=0,
                                     flags=0x9, arg0=100, arg1=0))[0] == 0xA3
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 7 and s.replays == 1 and s.bank == 0
        _restored(m, s)
    results['op9_no_edge'] = True

    # 16. op=10 multi-cycle gate+read, read before pause. Three 500 us cycles
    # must each record a first-edge latency and a valid Motion_Burst result.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold',
                      changing_regs={(7, 0x17), (7, 0x16)})
        # flags: bit0 bank7, bit2 forced replay (host sets this for op10),
        # bit3 public sync.  gap_us is unused in read-before-pause mode.
        assert call_g1(m, _probe_pkt(10, 7, 0x17, samples=4, gap_us=0,
                                     flags=0x0D, arg0=500, arg1=3))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 3 and r['changes'] == 3
        assert s.replays == 1 and s.bank == 0 and not s.held
        recs = [struct.unpack_from('<HBBhh', bytes(r['raw']), 8 * i) for i in range(3)]
        assert all(70 <= lat <= 190 for lat, rx1, rx2, dx, dy in recs), recs
        assert all((rx1 & 0x80) and rx2 == 0xBF and (dx or dy)
                   for lat, rx1, rx2, dx, dy in recs), recs
        assert 950 <= r['t_release'] - r['t_pulse'] <= 1050, (r['t_pulse'], r['t_release'])
        W = [(b_, rg, v) for _, b_, rg, v in s.writes]
        for item in ((0, 0x40, 0xAA), (0x0D, 0x48, 0xFC),
                     (6, 0x53, 3), (6, 0x62, 3), (6, 0x6D, 0x8F), (6, 0x6E, 0x70),
                     (7, 0x42, 0x19)):
            assert item in W, (item, W)
        _restored(m, s)
    results['op10_cycle_read'] = recs

    # 16b. op=10 pause-before-read (bit5) with a pre-latched motion frame.
    # As with op9, SimSensor only latches at burst time; pre-setting the latch
    # tests that the paused path returns and preserves data in this code path.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold',
                      changing_regs={(7, 0x17), (7, 0x16)})
        s.latched_motion = True
        s.latched_dx = 7
        s.latched_dy = 0xFFFC
        assert call_g1(m, _probe_pkt(10, 7, 0x17, samples=4, gap_us=50,
                                     flags=0x2D, arg0=500, arg1=1))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 1 and r['changes'] == 1
        assert s.replays == 1 and s.bank == 0 and not s.held
        lat, rx1, rx2, dx, dy = struct.unpack_from('<HBBhh', bytes(r['raw']), 0)
        assert 70 <= lat <= 190 and (rx1 & 0x80) and rx2 == 0xBF, (lat, rx1, rx2)
        assert (dx, dy) == (7, -4), (dx, dy)
        _restored(m, s)
    results['op10_cycle_read_pause_first'] = (lat, rx1, rx2, dx, dy)

    # 16c. No frame-marker changes: records stay zero, status ok, replay runs.
    with Arm(im, layout=S.LAYOUT) as m:
        s = SimSensor(m, frame_us=94, pulse_mode='hold', changing_regs=set())
        assert call_g1(m, _probe_pkt(10, 7, 0x17, samples=4, gap_us=0,
                                     flags=0x0D, arg0=500, arg1=2))[0] == 0xA0
        r = _decode_p4(call_g1(m, _pkt(0x96, 0x7f54)))
        assert r['status'] == 1 and r['done'] == 2 and r['changes'] == 0
        assert not any(r['raw']), r['raw']
        assert s.replays == 1 and s.bank == 0
        _restored(m, s)
    results['op10_no_edge'] = True

    results['hex_sha256'] = hashlib.sha256((LAB / 'W234g.hex').read_bytes()).hexdigest()
    (LAB / 'test234.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    print(json.dumps(results, indent=2))
    print('ALL W234b TESTS PASSED')


if __name__ == '__main__':
    run_all()
