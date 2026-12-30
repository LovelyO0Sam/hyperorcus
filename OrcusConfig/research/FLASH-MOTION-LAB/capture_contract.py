"""Legal capture and stop-frame recovery contract (OFFLINE MODEL ONLY).

This is a deterministic state machine for the single stock-authorized candidate
route derived in gppi_routes.json:

  P0.08 (MOTION, active low, input/pull-up, SENSE off)
    -> GPIOTE130 CONFIG[ch] (MODE=Event, POLARITY=HiToLo, PSEL=8, no GPIO rewrite)
    -> PUBLISH_IN[ch] = 0x80000003
    -> DPPIC130.ch3 (main APB) + PPIB (secure-domain configured) -> DPPIC132.ch3
    -> GRTC SUBSCRIBE_CAPTURE[cc] = 0x80000003
    -> GRTC CC[cc] (52-bit CCL/CCH)
  anchor: SPIM130 EVENTS_END (IRQ 421, stock INTENSET bit 2), software timestamp
          from GRTC SYSCOUNTER (52-bit).

No MMIO is touched here. No optical exposure, SPU ownership, PPIB direction, or
per-frame MOTION semantics is assumed proven. The model only specifies what a
future authorized live experiment must satisfy before a phase vote is legal.
"""
from __future__ import annotations
import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / 'evidence'
MASK52 = (1 << 52) - 1
U32 = (1 << 32) - 1
LEGAL_CHANNEL = 3
LEGAL_CCS = (7, 13, 14)      # E2 live GRTC free mask 0x6080 (CC15 used by stock)
PERIOD_US = 125              # 8 kHz report period; model constant, not measured


class Reject(Exception):
    pass


@dataclass(frozen=True)
class Lease:
    epoch: int
    gpiote_ch: int
    dppic_src: int
    dppic_dst: int
    grtc_cc: int
    owner: str = 'FLASH-MOTION-LAB'


@dataclass
class Session:
    lease: Lease | None = None
    state: str = 'IDLE'
    pending_u: int | None = None
    restore_debt: int = 0
    accepted: list[dict] = field(default_factory=list)
    rejected: list[str] = field(default_factory=list)
    quarantine: bool = False
    arm_count: int = 0
    stop_count: int = 0

    def arm(self, lease: Lease, granted: bool, route_readback: dict,
            pin_meta: dict, spi_end_enabled: bool) -> bool:
        """Arm only when the exclusive lease and every read-back predicate pass."""
        try:
            if self.state != 'IDLE' or self.quarantine:
                raise Reject('state')
            if not granted or lease is None:
                raise Reject('grant')
            if lease.epoch <= 0:
                raise Reject('epoch')
            if (lease.dppic_src, lease.dppic_dst) != (LEGAL_CHANNEL, LEGAL_CHANNEL):
                raise Reject('route')
            if lease.grtc_cc not in LEGAL_CCS:
                raise Reject('cc')
            if not (0 <= lease.gpiote_ch < 8):
                raise Reject('gpiote_ch')
            # Exact register contract; all values are required read-back evidence.
            need = {
                'gpiote_config': 0x20081,   # MODE=Event, HiToLo, PSEL=P0.08
                'publish_in': 0x80000003,
                'subscribe_capture': 0x80000003,
                'dppic130_chen': 1 << LEGAL_CHANNEL,
                'dppic132_chen': 1 << LEGAL_CHANNEL,
                'ccen': 1,
                'pin_dir_bit8': 0,
                'pin_cnf8': 0x0C,
            }
            for k, v in need.items():
                if route_readback.get(k) != v:
                    raise Reject('readback:' + k)
            if pin_meta.get('p0_08_in_use') or pin_meta.get('p0_08_te_used'):
                raise Reject('pin_busy')
            if not spi_end_enabled:
                raise Reject('spi_end')
        except Reject as e:
            self.rejected.append(str(e))
            self.state = 'QUARANTINE' if self.state == 'CAPTURING' else self.state
            return False
        self.lease = lease
        self.state = 'ARMED'
        self.arm_count += 1
        return True

    def on_edge(self, now: int, cc_raw: int, edge_count: int,
                epoch: int, coherence_ok: bool) -> bool:
        """Accept one fresh, exclusive hardware edge timestamp inside the window."""
        try:
            if self.state not in ('ARMED', 'CAPTURING') or self.lease is None:
                raise Reject('state')
            if epoch != self.lease.epoch:
                raise Reject('epoch')
            if edge_count != 1:
                raise Reject('edge_count')
            if not coherence_ok:
                raise Reject('coherence')
            ts = cc_raw & MASK52
            age = (now - ts) & MASK52
            if age >= PERIOD_US:
                raise Reject('stale')
            self.state = 'CAPTURING'
            self.accepted.append({'epoch': epoch, 'ts': ts, 'age': age})
            return True
        except Reject as e:
            self.rejected.append(str(e))
            return False

    def propose_u(self, value: int, owner_ok: bool, rf_idle: bool) -> bool:
        """Only an exact-owner, RF-idle claim may schedule a U actuator write."""
        if self.state != 'CAPTURING' or self.lease is None or not self.accepted:
            return False
        if not (owner_ok and rf_idle):
            return False
        self.pending_u = value
        return True

    def stop_and_restore(self, endpoint_clear_ok: bool, restore_ok: bool,
                         now: int, last_edge_ts: int | None) -> dict:
        """Stop-frame recovery with restore debt and quarantine.

        Always cancels pending U first; endpoint clearance must be read back.
        A fresh edge older than one report period is not eligible for actuation.
        """
        self.stop_count += 1
        cancelled = self.pending_u
        self.pending_u = None
        if not restore_ok:
            self.restore_debt += 1
        fresh = (last_edge_ts is not None and
                 ((now - last_edge_ts) & MASK52) < PERIOD_US)
        if not endpoint_clear_ok or self.restore_debt:
            self.quarantine = True
            self.state = 'QUARANTINE'
            self.lease = None
        else:
            self.state = 'IDLE'
            self.lease = None
        return {
            'cancelled_pending_u': cancelled,
            'restore_debt': self.restore_debt,
            'fresh_edge_at_stop': fresh,
            'quarantine': self.quarantine,
            'state': self.state,
        }


def valid_readback(ch: int = 3, cc: int = 13) -> dict:
    return {
        'gpiote_config': 0x20081,
        'publish_in': 0x80000003,
        'subscribe_capture': 0x80000003,
        'dppic130_chen': 1 << ch,
        'dppic132_chen': 1 << ch,
        'ccen': 1,
        'pin_dir_bit8': 0,
        'pin_cnf8': 0x0C,
    }


def check() -> dict:
    cases = accepted = rejected = 0
    # 1) Arm predicate sweep: one legal route, three legal CCs, bad readback/lease rejected.
    for ch, cc, granted, epoch, bad in product(
            (0, 3, 7), (7, 13, 14, 15), (False, True), (0, 1), (None, 'ccen', 'publish_in', 'pin_cnf8')):
        rb = valid_readback(ch, cc)
        if bad:
            rb[bad] = 0
        s = Session()
        lease = Lease(epoch=epoch, gpiote_ch=5, dppic_src=ch, dppic_dst=ch, grtc_cc=cc)
        ok = s.arm(lease, granted, rb, {'p0_08_in_use': False, 'p0_08_te_used': False}, True)
        want = (granted and epoch > 0 and ch == LEGAL_CHANNEL and cc in LEGAL_CCS and bad is None)
        assert ok == want, (ch, cc, granted, epoch, bad, ok, want)
        cases += 1
        accepted += int(ok)
        rejected += int(not ok)

    # 2) Edge freshness, coherence, event count, epoch, 52-bit wraparound.
    for now in (0, 1, 124, 125, 10**6, MASK52 - 10, MASK52):
        for age in (0, 1, 18, 124, 125, 126, 1 << 31, 1 << 40):
            for kind in ('ok', 'double', 'missing', 'torn', 'revoked', 'old'):
                s = Session()
                lease = Lease(1, 5, 3, 3, 13)
                assert s.arm(lease, True, valid_readback(), {'p0_08_in_use': False}, True)
                ts = (now - (age if kind != 'old' else 125)) & MASK52
                cnt = {'double': 2, 'missing': 0}.get(kind, 1)
                ok = s.on_edge(now, ts, cnt, 2 if kind == 'revoked' else 1, kind != 'torn')
                want = (kind == 'ok' and 0 <= age < PERIOD_US)
                assert ok == want and len(s.accepted) == int(want), (now, age, kind)
                cases += 1
                accepted += int(ok)
                rejected += int(not ok)

    # 3) Stop-frame recovery: pending U cancelled, debt preserved, quarantine on unconfirmed clear.
    for endpoint_clear_ok, restore_ok, fresh in product((False, True), (False, True), (False, True)):
        s = Session()
        assert s.arm(Lease(1, 5, 3, 3, 13), True, valid_readback(), {'p0_08_in_use': False}, True)
        now = 1_000_000
        assert s.on_edge(now, now - 18, 1, 1, True)
        assert s.propose_u(26, True, True)
        res = s.stop_and_restore(endpoint_clear_ok, restore_ok, now,
                                 now - 18 if fresh else now - 200)
        assert res['cancelled_pending_u'] == 26 and s.pending_u is None
        assert res['restore_debt'] == int(not restore_ok)
        assert res['fresh_edge_at_stop'] == fresh
        assert res['quarantine'] == (not endpoint_clear_ok or not restore_ok)
        assert s.state == ('QUARANTINE' if res['quarantine'] else 'IDLE')
        cases += 1

    # 4) No actuation without a fresh accepted edge or exact owner.
    for owner_ok, rf_idle, has_edge in product((False, True), (False, True), (False, True)):
        s = Session()
        assert s.arm(Lease(1, 5, 3, 3, 13), True, valid_readback(), {'p0_08_in_use': False}, True)
        if has_edge:
            s.on_edge(500, 482, 1, 1, True)
        assert s.propose_u(26, owner_ok, rf_idle) == (owner_ok and rf_idle and has_edge)
        cases += 1

    return {
        'cases': cases,
        'accepted_edges': accepted,
        'rejected_edges_or_arms': rejected,
        'model_only': True,
        'mmio_accesses': 0,
        'spu_grant_proven': False,
        'exposure_semantics_proven': False,
        'hardware_route_enabled': False,
        'candidate_route': 'P0.08 -> GPIOTE130.ch -> DPPIC130.3 -> DPPIC132.3 -> GRTC.CC[7/13/14]',
        'anchor': 'SPIM130 EVENTS_END (IRQ 421) + GRTC SYSCOUNTER',
    }


if __name__ == '__main__':
    data = check()
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / 'capture_contract.json').write_text(json.dumps(data, indent=2), encoding='utf8')
    print(json.dumps(data, indent=2))
