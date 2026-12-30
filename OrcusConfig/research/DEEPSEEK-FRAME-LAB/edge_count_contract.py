"""Single-DPPI-channel edge timestamp + exact edge counter contract (OFFLINE MODEL).

Problem
-------
FLASH-MOTION-LAB established that GPIOTE130 -> GRTC capture on nRF54H20 has
exactly one legal DPPI channel (3).  A GRTC capture register keeps only the
most recent edge, so a software read cannot tell 1 edge from 2+ edges between
two reads.

Proposed hardware fan-out (same DPPI channel 3, broadcast to two sinks)
-----------------------------------------------------------------------
  P0.08 (MOTION) -> GPIOTE130 EVENTS_IN[ch]
      PUBLISH_IN[ch] = 0x80000003                    (channel 3)
  DPPIC130 (main APB) CHEN bit3 = 1
  DPPIC132 (GRTC APB) CHEN bit3 = 1
      GRTC SUBSCRIBE_CAPTURE[cc] = 0x80000003        cc in {7,13,14}
      -> GRTC CC[cc] = 52-bit SYSCOUNTER at last edge (1 us tick)
  DPPIC134 (TIMER132/133 APB) CHEN bit3 = 1          [needs board PPIB/SPU]
      TIMER133 SUBSCRIBE_COUNT = 0x80000003
      TIMER133 MODE=Counter(1), BITMODE=32bit(3)
      -> each edge increments a 32-bit counter (read via TASKS_CAPTURE[n])

This pattern is directly precedented on another nRF54H20 board (Hyperdrako
dev mouse_motion.c hc_wire(): GPIOTE130 -> DPPIC130 ch3 -> PPIB -> DPPIC134
ch3 -> TIMER132 capture).  ORCUS-specific PPIB direction / SPU ownership /
DPPIC134 CHEN and TIMER133 availability remain U until an authorized live
readback; nothing here touches hardware.

What the counter buys
---------------------
  delta_count = (count_now - count_prev) mod 2^32
    == 1 : exactly one new edge -> CC timestamp belongs to it (fresh)
    == 0 : no edge (stationary / low speed / stalled) -> no phase vote
    >  1 : several edges; CC is only the LAST one, the other N-1 timestamps
           are unrecoverable.  Reject the vote and flag aliasing.
A timestamp alone cannot distinguish these.  The counter does NOT recover
lost timestamps; it makes the loss visible and blocks false voting.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"

MASK52 = (1 << 52) - 1
MASK32 = (1 << 32) - 1
LEGAL_CHANNEL = 3
LEGAL_CCS = (7, 13, 14)
WINDOW_US = 125  # 8 kHz report period; model constant, not a measurement
HOLD_AFTER_NO_EDGE = 8  # reads (~1 ms at 8 kHz) before freezing votes
RESTORE_AFTER_NO_EDGE = 80  # reads (~10 ms) before restoring nominal P

# Hardware plan, all addresses from the pinned nRF54H20 headers/SVD in
# FLASH-MOTION-LAB/sdk and bin/nrf54h20_types.h.  Values are model inputs.
PLAN = {
    "gpiote130_base": "0x5F934000",
    "dppic130_base": "0x5F922000",
    "dppic132_base": "0x5F991000",
    "dppic134_base": "0x5F9B1000",
    "grtc_base": "0x5F99C000",
    "timer133_base": "0x5F9B3000",
    "dppic_chen_offset": "0x500",
    "gpiote_config_ch_offset": "0x510",
    "gpiote_events_in_offset": "0x100",
    "gpiote_publish_in_offset": "0x180",
    "grtc_subscribe_capture_offset": "0x80",
    "grtc_cc_offset": "0x520",
    "grtc_cc_stride": "0x10",
    "timer_tasks_count": "0x008",
    "timer_tasks_clear": "0x00C",
    "timer_tasks_capture": "0x040",
    "timer_subscribe_count": "0x088",
    "timer_cc": "0x540",
    "timer_mode": "0x504",
    "timer_bitmode": "0x508",
    "timer_prescaler": "0x510",
    "gpiote_config_value": "0x00020081",
    "dppi_subscribe_publish_value": "0x80000003",
    "timer_mode_counter": 1,
    "timer_bitmode_32bit": 3,
}


class Reject(Exception):
    pass


@dataclass(frozen=True)
class Lease:
    epoch: int
    gpiote_ch: int
    cc: int
    channel: int = LEGAL_CHANNEL
    owner: str = "DEEPSEEK-FRAME-LAB"


@dataclass
class EdgeSession:
    lease: Lease | None = None
    state: str = "IDLE"
    quarantine: bool = False
    restore_debt: int = 0
    last_count: int = 0
    last_ts: int | None = None
    accepted: list[dict] = field(default_factory=list)
    rejected: list[str] = field(default_factory=list)
    no_edge_streak: int = 0
    frozen: bool = False
    pending_u: int | None = None
    nominal_u: int = 0x19
    current_u: int = 0x19
    snapshot_valid: bool = False
    attempts: int = 0

    # -- arming -----------------------------------------------------------
    def arm(self, lease: Lease, granted: bool, readback: dict,
            pin_meta: dict, spi_end_enabled: bool, baseline_count: int = 0) -> bool:
        try:
            if self.state != "IDLE" or self.quarantine:
                raise Reject("state")
            if not granted or lease is None:
                raise Reject("grant")
            if lease.epoch <= 0:
                raise Reject("epoch")
            if lease.channel != LEGAL_CHANNEL:
                raise Reject("channel")
            if lease.cc not in LEGAL_CCS:
                raise Reject("cc")
            if not (0 <= lease.gpiote_ch < 8):
                raise Reject("gpiote_ch")
            need = {
                "gpiote_config": 0x20081,
                "publish_in": 0x80000003,
                "subscribe_capture": 0x80000003,
                "subscribe_count": 0x80000003,
                "dppic130_chen": 1 << LEGAL_CHANNEL,
                "dppic132_chen": 1 << LEGAL_CHANNEL,
                "dppic134_chen": 1 << LEGAL_CHANNEL,
                "timer133_mode": 1,
                "timer133_bitmode": 3,
                "timer133_prescaler": 0,
                "ccen": 1,
                "pin_dir_bit8": 0,
                "pin_cnf8": 0x0C,
            }
            for k, v in need.items():
                if readback.get(k) != v:
                    raise Reject("readback:" + k)
            if pin_meta.get("p0_08_in_use") or pin_meta.get("p0_08_te_used"):
                raise Reject("pin_busy")
            if not spi_end_enabled:
                raise Reject("spi_end")
        except Reject as e:
            self.rejected.append(str(e))
            return False
        self.lease = lease
        self.state = "ARMED"
        self.last_count = baseline_count & MASK32
        self.last_ts = None
        self.no_edge_streak = 0
        self.frozen = False
        return True

    # -- one coherent sample ---------------------------------------------
    def sample(self, now: int, count_before: int, cc_high1: int, cc_low: int,
               cc_high2: int, count_after: int, epoch: int) -> dict:
        """Interpret one read window.

        A coherent read is: counter read, CC high/low/high, counter read again,
        with both counter reads equal.  If an edge arrives during the read the
        counters differ -> torn, retry bounded; never use a torn sample.
        """
        try:
            if self.state not in ("ARMED", "CAPTURING") or self.lease is None:
                raise Reject("state")
            if epoch != self.lease.epoch:
                raise Reject("epoch")
            count_before &= MASK32
            count_after &= MASK32
            if count_before != count_after:
                raise Reject("torn_counter")
            if cc_high1 != cc_high2:
                raise Reject("torn_cc")
            if cc_high1 & ~0xFFFFF:
                raise Reject("cc_high_range")
            ts = ((cc_high1 << 32) | (cc_low & 0xFFFFFFFF)) & MASK52
            if ts > now:
                raise Reject("future_ts")
            age = (now - ts) & MASK52
            delta = (count_after - self.last_count) & MASK32
            ts_changed = self.last_ts is not None and ts != self.last_ts
            if delta == 0 and ts_changed:
                raise Reject("count_missing_but_cc_changed")
            if delta > 0 and self.last_ts is not None and not ts_changed:
                raise Reject("count_changed_but_cc_same")
            if delta > 1:
                # GRTC kept only the last edge; N-1 timestamps are lost.
                self.last_count = count_after
                self.last_ts = ts
                self.no_edge_streak = 0
                self.state = "CAPTURING"
                self.frozen = False
                raise Reject(f"multi_edge:{delta}")
            if delta == 0:
                if self.last_ts is None:
                    self.last_ts = ts  # baseline timestamp at arm/first read
                self.no_edge_streak += 1
                if self.no_edge_streak >= HOLD_AFTER_NO_EDGE:
                    self.frozen = True
                if self.no_edge_streak >= RESTORE_AFTER_NO_EDGE:
                    self.pending_u = None
                return {"kind": "no_edge", "delta": 0, "frozen": self.frozen,
                        "restore_due": self.no_edge_streak >= RESTORE_AFTER_NO_EDGE}
            # delta == 1: exactly one new edge
            if age >= WINDOW_US:
                raise Reject("stale")
            self.last_count = count_after
            self.last_ts = ts
            self.no_edge_streak = 0
            self.frozen = False
            self.state = "CAPTURING"
            rec = {"kind": "fresh_edge", "epoch": epoch, "ts": ts, "age": age,
                   "count": count_after}
            self.accepted.append(rec)
            return rec
        except Reject as e:
            self.rejected.append(str(e))
            return {"kind": "reject", "reason": str(e)}

    # -- actuator ---------------------------------------------------------
    def propose_u(self, value: int, owner_ok: bool, rf_idle: bool,
                  in_guard_band: bool, max_attempts: int = 4) -> bool:
        if self.state != "CAPTURING" or self.frozen or self.pending_u is not None:
            return False
        if not owner_ok or not rf_idle or in_guard_band:
            return False
        if self.attempts >= max_attempts:
            return False
        if not (0 <= value <= 255):
            return False
        self.pending_u = value
        self.attempts += 1
        return True

    def commit_u(self, readback_ok: bool, snapshot_ok: bool = True) -> bool:
        if self.pending_u is None:
            return False
        if readback_ok:
            self.current_u = self.pending_u
            self.pending_u = None
            self.snapshot_valid = snapshot_ok
            return True
        # A failed write leaves the real sensor value unknown.
        self.pending_u = None
        self.snapshot_valid = False
        self.restore_debt += 1
        return False

    def mode_script_overwrote_u(self, observed_u: int) -> bool:
        """Stock mode script or host FPS change rewrote 07:42 behind the loop."""
        if observed_u != self.current_u:
            self.current_u = observed_u
            self.snapshot_valid = False
            self.pending_u = None
            self.state = "RECOVER"
            return True
        return False

    # -- stop-frame recovery ---------------------------------------------
    def stop_and_restore(self, endpoint_clear_ok: bool, restore_ok: bool,
                         now: int, last_edge_ts: int | None) -> dict:
        cancelled = self.pending_u
        self.pending_u = None
        if not restore_ok:
            self.restore_debt += 1
        fresh = (last_edge_ts is not None and
                 ((now - last_edge_ts) & MASK52) < WINDOW_US)
        if not endpoint_clear_ok or self.restore_debt or not self.snapshot_valid:
            self.quarantine = True
            self.state = "QUARANTINE"
            self.lease = None
        else:
            self.state = "IDLE"
            self.lease = None
        return {
            "cancelled_pending_u": cancelled,
            "restore_debt": self.restore_debt,
            "fresh_edge_at_stop": fresh,
            "quarantine": self.quarantine,
            "state": self.state,
        }

    def power_cycle_recovery(self) -> None:
        """Only a real power cycle clears quarantine and restore debt."""
        if self.quarantine:
            self.quarantine = False
            self.restore_debt = 0
            self.state = "IDLE"
            self.lease = None
            self.snapshot_valid = False


def valid_readback(ch: int = 3, cc: int = 13) -> dict:
    return {
        "gpiote_config": 0x20081,
        "publish_in": 0x80000003,
        "subscribe_capture": 0x80000003,
        "subscribe_count": 0x80000003,
        "dppic130_chen": 1 << ch,
        "dppic132_chen": 1 << ch,
        "dppic134_chen": 1 << ch,
        "timer133_mode": 1,
        "timer133_bitmode": 3,
        "timer133_prescaler": 0,
        "ccen": 1,
        "pin_dir_bit8": 0,
        "pin_cnf8": 0x0C,
    }


def check() -> dict:
    cases = 0
    accepted = 0
    rejected = 0

    # 1) Arm gate sweep: every readback field, grant, epoch, channel, CC.
    bad_keys = list(valid_readback()) + ["missing"]
    for ch, cc, granted, epoch, bad in product(
            (0, 3, 7), (7, 13, 14, 15), (False, True), (0, 1), [None] + bad_keys):
        rb = valid_readback(3, cc)
        if bad == "missing":
            rb.pop("dppic134_chen")
        elif bad and bad in rb:
            rb[bad] = 1 if rb[bad] == 0 else 0
        s = EdgeSession()
        lease = Lease(epoch=epoch, gpiote_ch=5, cc=cc, channel=ch)
        ok = s.arm(lease, granted, rb,
                   {"p0_08_in_use": False, "p0_08_te_used": False}, True)
        want = (granted and epoch > 0 and ch == LEGAL_CHANNEL and
                cc in LEGAL_CCS and bad is None)
        assert ok == want, (ch, cc, granted, epoch, bad, ok, want)
        cases += 1
        accepted += int(ok)
        rejected += int(not ok)

    # 2) Edge interpretation: 0/1/2/3 edges per read, stale, torn, wrap.
    for edges in (0, 1, 2, 3, 5):
        for age in (0, 1, 18, 124, 125, 200):
            s = EdgeSession()
            assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True,
                         baseline_count=100)
            now = 1_000_000
            ts = (now - age) & MASK52
            cnt = 100 + edges
            r = s.sample(now, cnt, ts >> 32, ts & 0xFFFFFFFF, ts >> 32, cnt, 1)
            if edges == 1 and age < WINDOW_US:
                assert r["kind"] == "fresh_edge", (edges, age, r)
                accepted += 1
            elif edges == 0:
                assert r["kind"] == "no_edge", (edges, age, r)
            elif edges > 1:
                assert r["kind"] == "reject" and r["reason"] == f"multi_edge:{edges}"
                rejected += 1
            else:
                assert r["kind"] == "reject" and r["reason"] == "stale"
                rejected += 1
            cases += 1

    # 3) Torn / inconsistent / revoked / wrap.
    for kind in ("torn_counter", "torn_cc", "count_missing_but_cc_changed",
                 "count_changed_but_cc_same", "epoch", "future", "high_range"):
        s = EdgeSession()
        assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True,
                     baseline_count=5)
        now = 1_000_000
        ts = now - 10
        args = dict(now=now, count_before=5, cc_high1=ts >> 32,
                    cc_low=ts & 0xFFFFFFFF, cc_high2=ts >> 32,
                    count_after=6, epoch=1)
        if kind == "torn_counter":
            args["count_after"] = 7
        elif kind == "torn_cc":
            args["cc_high2"] = args["cc_high1"] + 1
        elif kind == "count_missing_but_cc_changed":
            args.update(count_before=5, count_after=5)
            # first establish a timestamp, then same count with new CC
            assert s.sample(now - 100, 5, (now - 110) >> 32,
                            (now - 110) & 0xFFFFFFFF, (now - 110) >> 32, 5, 1)["kind"] == "no_edge"
            s.last_ts = (now - 110) & MASK52
            s.last_count = 5
            args = dict(now=now, count_before=5, cc_high1=ts >> 32,
                        cc_low=ts & 0xFFFFFFFF, cc_high2=ts >> 32,
                        count_after=5, epoch=1)
        elif kind == "count_changed_but_cc_same":
            assert s.sample(now - 100, 5, (now - 110) >> 32,
                            (now - 110) & 0xFFFFFFFF, (now - 110) >> 32, 5, 1)["kind"] == "no_edge"
            s.last_ts = (now - 110) & MASK52
            s.last_count = 5
            args = dict(now=now, count_before=5, cc_high1=(now - 110) >> 32,
                        cc_low=(now - 110) & 0xFFFFFFFF,
                        cc_high2=(now - 110) >> 32, count_after=6, epoch=1)
        elif kind == "epoch":
            args["epoch"] = 2
        elif kind == "future":
            args["cc_high1"] = (now + 5) >> 32
            args["cc_low"] = (now + 5) & 0xFFFFFFFF
            args["cc_high2"] = args["cc_high1"]
        elif kind == "high_range":
            args["cc_high1"] = 0x100000
            args["cc_high2"] = 0x100000
        r = s.sample(**args)
        assert r["kind"] == "reject", (kind, r)
        rejected += 1
        cases += 1

    # 32-bit counter wrap with exactly one edge.
    s = EdgeSession()
    assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True,
                 baseline_count=MASK32)
    now = 2_000_000
    r = s.sample(now, 0, (now - 5) >> 32, (now - 5) & 0xFFFFFFFF,
                 (now - 5) >> 32, 0, 1)
    assert r["kind"] == "fresh_edge", r
    accepted += 1
    cases += 1

    # 4) Stationary / low speed: no votes, hold then restore due; reacquire.
    s = EdgeSession()
    assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True, baseline_count=7)
    t = 3_000_000
    assert s.sample(t, 7, 0, 0, 0, 7, 1)["kind"] == "no_edge"
    # Establish a fresh edge first, then let it go quiet.
    s = EdgeSession()
    assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True, baseline_count=7)
    assert s.sample(t, 8, (t - 5) >> 32, (t - 5) & 0xFFFFFFFF,
                    (t - 5) >> 32, 8, 1)["kind"] == "fresh_edge"
    assert s.propose_u(26, True, True, False)
    assert s.commit_u(True)
    for k in range(RESTORE_AFTER_NO_EDGE):
        r = s.sample(t + 125 * (k + 1), 8, (t - 5) >> 32,
                     (t - 5) & 0xFFFFFFFF, (t - 5) >> 32, 8, 1)
        assert r["kind"] == "no_edge", (k, r)
        if k < HOLD_AFTER_NO_EDGE - 1:
            assert not r["frozen"]
        if k >= HOLD_AFTER_NO_EDGE - 1:
            assert r["frozen"]
            assert not s.propose_u(24, True, True, False)
        if k == RESTORE_AFTER_NO_EDGE - 1:
            assert r["restore_due"]
    t2 = t + 125 * (RESTORE_AFTER_NO_EDGE + 1)
    r = s.sample(t2, 9, (t2 - 3) >> 32, (t2 - 3) & 0xFFFFFFFF,
                 (t2 - 3) >> 32, 9, 1)
    assert r["kind"] == "fresh_edge" and not s.frozen
    assert s.propose_u(24, True, True, False)
    cases += 3

    # 5) Actuator guards: RF not idle / owner revoked / guard band / budget.
    for owner_ok, rf_idle, guard in product((False, True), repeat=3):
        s = EdgeSession()
        assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True)
        t = 4_000_000
        assert s.sample(t, 1, (t - 10) >> 32, (t - 10) & 0xFFFFFFFF,
                        (t - 10) >> 32, 1, 1)["kind"] == "fresh_edge"
        want = owner_ok and rf_idle and not guard
        assert s.propose_u(26, owner_ok, rf_idle, guard) == want
        cases += 1

    # 6) Stop-frame recovery: debt, quarantine, power cycle, stale stop edge.
    for clear_ok, restore_ok, fresh in product((False, True), repeat=3):
        s = EdgeSession()
        assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True)
        now = 5_000_000
        assert s.sample(now, 1, (now - 18) >> 32, (now - 18) & 0xFFFFFFFF,
                        (now - 18) >> 32, 1, 1)["kind"] == "fresh_edge"
        assert s.propose_u(26, True, True, False)
        assert s.commit_u(True)
        res = s.stop_and_restore(clear_ok, restore_ok, now,
                                 now - 18 if fresh else now - 200)
        assert res["cancelled_pending_u"] is None
        assert res["restore_debt"] == int(not restore_ok)
        assert res["fresh_edge_at_stop"] == fresh
        assert res["quarantine"] == (not clear_ok or not restore_ok)
        assert s.state == ("QUARANTINE" if res["quarantine"] else "IDLE")
        cases += 1

    # 7) Mode script overwrite / failed write debt.
    s = EdgeSession()
    assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True)
    assert s.sample(6_000_000, 1, 0, 6_000_000 - 5, 0, 1, 1)["kind"] == "fresh_edge"
    assert s.propose_u(24, True, True, False)
    assert s.commit_u(True)
    assert s.mode_script_overwrote_u(0x28) and s.state == "RECOVER"
    assert not s.snapshot_valid
    s2 = EdgeSession()
    assert s2.arm(Lease(1, 5, 13), True, valid_readback(), {}, True)
    assert s2.sample(6_000_000, 1, 0, 6_000_000 - 5, 0, 1, 1)["kind"] == "fresh_edge"
    assert s2.propose_u(24, True, True, False)
    assert not s2.commit_u(False)
    assert s2.restore_debt == 1
    res = s2.stop_and_restore(True, False, 6_000_000, 6_000_000 - 5)
    assert res["quarantine"] and s2.restore_debt == 2
    s2.power_cycle_recovery()
    assert not s2.quarantine and s2.restore_debt == 0
    cases += 3

    # 8) Multi-edge loss accounting: 3 edges -> 2 timestamps unrecoverable.
    lost = 0
    s = EdgeSession()
    assert s.arm(Lease(1, 5, 13), True, valid_readback(), {}, True, baseline_count=0)
    t = 7_000_000
    r = s.sample(t, 3, (t - 2) >> 32, (t - 2) & 0xFFFFFFFF,
                 (t - 2) >> 32, 3, 1)
    assert r["reason"] == "multi_edge:3"
    lost += 3 - 1
    cases += 1

    return {
        "cases": cases,
        "accepted_edges": accepted,
        "rejected_events_or_arms": rejected,
        "unrecoverable_timestamps_in_multi_edge_case": lost,
        "model_only": True,
        "mmio_accesses": 0,
        "hardware_verified": False,
        "channel": LEGAL_CHANNEL,
        "ccs": list(LEGAL_CCS),
        "hardware_plan": PLAN,
        "key_contract": [
            "delta_count == 1 required for a phase vote",
            "delta_count == 0 -> no edge; hold/coast; restore after bounded quiet",
            "delta_count > 1 -> GRTC kept only last edge; reject vote, flag aliasing",
            "counter/CC read must be stable before/after; CC high-low-high equal",
            "DPPIC134 CHEN bit3 + TIMER133 count subscription need board authorization",
        ],
    }


if __name__ == "__main__":
    data = check()
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "edge_count_contract.json").write_text(
        json.dumps(data, indent=2), encoding="utf8")
    print(json.dumps(data, indent=2))
