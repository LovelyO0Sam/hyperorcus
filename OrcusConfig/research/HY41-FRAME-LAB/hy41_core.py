"""HY41-FRAME-LAB: qualification-gated frame phase feedback / servo / recovery model.

Pure standard-library Python. Offline only: no HID, no device access, no flash,
no register/peripheral writes. All sensor/physical numbers are explicitly tagged:

  * ORCUS_V = from native W134 / stock HEX or E1/E2/F1 evidence in this repo;
  * REF_HD_V = measured on HyperDrako's *other* PAW3950 board (plan/66,67,70),
    NOT ORCUS coefficients;
  * REF_V3_V / REF_V4_V = measured on Viper V3/V4 Pro (different sensors);
  * ENG = engineering test constants, not vendor specifications;
  * U = unknown on ORCUS and must be measured by W120/W121 + vendor mapping.

The central invariant: without an independently qualified per-frame exposure
observable AND a calibrated ORCUS P-step coefficient, the actuator is locked
and zero phase writes are emitted. This module is a reproducible decision/
validation harness, NOT a flashable firmware image.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent

# --- Evidence-tagged constants -------------------------------------------------
ORCUS_V = {
    # native_w134_audit.py: 240 native Thumb runs on W134 vs stock 0.0.1.9
    "w134_sha256": "345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620",
    "stock_sha256": "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed",
    "native_p_0742_values": (0x14, 0x25, 0x28),
    "native_0740_bracket": "0x41 -> 0x40 (07:42 written inside bracket)",
    "native_0153_reads": 0,
    # FLASH-MOTION-LAB: unique channel intersection on stock, byte-identical on W134
    "legal_dppi_channel": 3,
    "legal_grtc_cc": [7, 13, 14],
    "spim130_end_irq": 421,
    "spim130_intenset": 0x4,
}
REF_HD_V = {
    # HyperDrako dev 54d2896 plan/66,67,70 (other PAW3950 board, wireless)
    "frame_k_us_per_p": 1.24888,
    "frame_b_us": -0.156,
    "reg_0153_after_flash_us": (45.0, 48.0),
    "bank_write_us": 12.9,
    "reg_0153_read_us": 16.8,
    "p_write_half_step": True,
    "write_guard_before_us": 10.0,
    "write_guard_after_us": 4.0,
    "fl_calset_edges": 96,
    "fl_psettle_reads": 8,
    "fl_ravg_n": 512,
    "outlier_gate_us": 15.0,
    "gap_rewrite_ms": 2.0,
}
REF_V3_V = {
    # Viper V3 Pro OpenV3 v1.20.01 (Focus Pro 35K Gen-2, nRF52840)
    "hw_capture": "GPIOTE7(P1.00 fall) -> PPI12 -> TIMER4 CC4",
    "nominal_p": 0x14,
    "step_clamp": [-1, 1],
    "cooldown_reads": 16,
    "idle_freeze_reads": 6,
    "bus_lease_ns": 60,
    "target_lead_us": {1: 30, 2: 24, 4: 20, 8: 18},
    "deadband_us": {1: 26, 2: 14, 4: 8, 8: 5},
}
REF_V4_V = {
    # Viper V4 Pro v1.13.03 docs/TECHNICAL_NOTES.md (Focus Pro 50K Gen-3)
    "lock_training": "40 pulses @125us, b24:43=0x80, then b24:41 divisor, b24:40=0x41",
    "reg_24_41": {"16K": 0x10, "8K": 0x11, "4K": 0x12, "2K": 0x13, "1K": 0x14},
    "never_blind_40_00_then_41": True,
}
ENG = {
    "uncertainty_limit_ns": 500,
    "min_qualify_frames": 8,
    "phase_p99_limit_us": 2.0,
    "phase_drift_limit_us": 4.0,
    "min_continuous_segments": 3,
    "min_scored_microframes": 10000,
    "pause_settle_reads": 8,
    "relock_streak": 8,
    "cooldown_writes": 18,
    "kp_q16": 273,     # REF_HD_V PI gain (0.25 of error per read)
    "ki_q16": 17,      # REF_HD_V integral gain
    "acc_clamp_steps": 1.5,
    "rate_max_step": 0.95,
    "long_frame_us": 92.0,   # REF_HD_V long-frame fault signature (~90..95 us)
}

POLL_US = {1: 125.0, 2: 250.0, 4: 500.0, 8: 1000.0}


@dataclass(frozen=True)
class Calibration:
    """ORCUS frame-period calibration. Unknown by default -> actuator hard-locked."""
    k_us_per_p: float | None = None      # ORCUS measured: d(frame_us)/d(07:42)
    b_us: float | None = None
    step_uncertainty_us: float | None = None
    exposure_mapping_verified: bool = False  # independent vendor/optical 1:1 proof
    mapping_device: str = "unknown"
    mapping_marker: str = "unknown"
    same_clock_verified: bool = False
    optical_uncertainty_ns: float | None = None
    p_nominal: int = 0x25
    allowed_p: tuple[int, ...] = ORCUS_V["native_p_0742_values"]

    @property
    def actuator_allowed(self) -> bool:
        return (
            self.k_us_per_p is not None
            and self.k_us_per_p > 0
            and self.b_us is not None
            and self.step_uncertainty_us is not None
            and self.step_uncertainty_us <= 0.5
            and self.exposure_mapping_verified
            and self.mapping_device == "ORCUS-W134"
            and self.same_clock_verified
            and self.optical_uncertainty_ns is not None
            and self.optical_uncertainty_ns <= ENG["uncertainty_limit_ns"]
        )

    @property
    def block_reasons(self) -> list[str]:
        out = []
        if self.k_us_per_p is None or self.k_us_per_p <= 0:
            out.append("ORCUS k_us_per_p_unmeasured")
        if self.b_us is None:
            out.append("ORCUS frame_offset_unmeasured")
        if self.step_uncertainty_us is None or self.step_uncertainty_us > 0.5:
            out.append("step_uncertainty_above_0.5us")
        if not self.exposure_mapping_verified or self.mapping_device != "ORCUS-W134":
            out.append("exposure_mapping_unverified_for_ORCUS")
        if not self.same_clock_verified:
            out.append("optical_usb_rf_clock_domain_unverified")
        if self.optical_uncertainty_ns is None or self.optical_uncertainty_ns > ENG["uncertainty_limit_ns"]:
            out.append("optical_uncertainty_above_500ns")
        return out


@dataclass
class Observation:
    """One candidate per-frame feedback observation (all times in microseconds)."""
    t_read: float
    t_edge: float | None            # hardware-captured edge time, or None
    edge_count: int                 # number of independent edges in this window
    microframe_id: int
    frame_id: int
    epoch: int
    source: str                     # "hw_dppi3" / "optical" / "reg_0153" / "motion_gpio"
    mode_known: bool
    lease_valid: bool
    uncertainty_us: float
    rf_slot_ok: bool = True
    bank1_dwell_us: float = 0.0
    read_timer_regrid: bool = False


@dataclass
class FeedbackGate:
    """Admission gate for per-frame exposure feedback. Prioritises safety over lock."""
    calibration: Calibration = field(default_factory=Calibration)
    epoch: int = 1
    streak: int = 0
    qualified: bool = False
    last_frame_id: int | None = None
    last_microframe_id: int | None = None
    last_t_read: float | None = None
    last_t_edge: float | None = None
    high_water_frame: int = 0
    quarantine: bool = False
    reject_counts: dict[str, int] = field(default_factory=dict)
    accepted: int = 0

    def _reject(self, reason: str) -> dict:
        self.reject_counts[reason] = self.reject_counts.get(reason, 0) + 1
        self.streak = 0
        self.qualified = False
        return {"admit": False, "reason": reason, "qualified": False}

    def check_slot(self, o: Observation) -> dict | None:
        """Validate the common slot/lease/timebase constraints on EVERY read slot,
        including pause slots with no edge. Returns a rejection dict or None.
        """
        if self.quarantine:
            return self._reject("quarantined_scope")
        if o.epoch != self.epoch:
            self._invalidate_epoch()
            return self._reject("epoch_mismatch")
        if not self.calibration.actuator_allowed:
            return self._reject("calibration_gate:" + ",".join(self.calibration.block_reasons))
        if not o.mode_known:
            return self._reject("mode_unknown")
        if not o.lease_valid or o.source != "hw_dppi3":
            return self._reject("observable_not_independently_qualified")
        if o.uncertainty_us > ENG["uncertainty_limit_ns"] / 1000.0:
            return self._reject("uncertainty_above_500ns")
        if o.bank1_dwell_us > 0.0:
            # HyperDrako plan/67/70: bank-1 01:53 dwell triggered a long-frame sensor fault.
            return self._reject("bank1_dwell_forbidden")
        if o.read_timer_regrid:
            # HyperDrako plan/78: regrid without re-timing the lock origin caused frame stops/crashes.
            return self._reject("unretimed_regrid_forbidden")
        if not o.rf_slot_ok:
            return self._reject("rf_slot_slip")
        if self.last_t_read is not None:
            if o.t_read <= self.last_t_read:
                return self._reject("non_monotonic_time")
            if o.microframe_id != self.last_microframe_id + 1:
                return self._reject("microframe_gap")
        self.last_t_read = o.t_read
        self.last_microframe_id = o.microframe_id
        self.high_water_frame = max(self.high_water_frame, o.frame_id)
        return None

    def observe(self, o: Observation) -> dict:
        rej = self.check_slot(o)
        if rej is not None:
            return rej
        if o.edge_count != 1 or o.t_edge is None:
            return self._reject("edge_count_not_one")
        if self.last_frame_id is not None and o.frame_id != self.last_frame_id + 1:
            # A one-frame slip can look in phase: never borrow a stale/aliased edge.
            return self._reject("frame_id_gap_or_harmonic_slip")
        age = o.t_read - o.t_edge
        if age < 0 or age > POLL_US[8]:
            return self._reject("edge_outside_window")
        self.last_t_edge = o.t_edge
        self.last_frame_id = o.frame_id
        self.accepted += 1
        self.streak += 1
        if self.streak >= ENG["min_qualify_frames"]:
            self.qualified = True
        return {"admit": True, "reason": "ok", "qualified": self.qualified, "streak": self.streak}

    def pause_slot(self, o: Observation) -> dict | None:
        """A continuous slot with no fresh edge: preserves microframe continuity
        but clears per-frame qualification (no stale feedback may drive P).
        """
        rej = self.check_slot(o)
        if rej is not None:
            return rej
        self.streak = 0
        self.qualified = False
        self.last_frame_id = None
        return None

    def _invalidate_epoch(self):
        self.epoch += 1
        self.streak = 0
        self.qualified = False
        self.last_frame_id = None
        self.last_microframe_id = None
        self.last_t_read = None
        self.last_t_edge = None


@dataclass
class ServoState:
    p_nom: int = 0x25
    cur_p: int | None = 0x25
    base: float = 0.0
    rate: float = 0.0             # steps/read, learned (free range, no fixed 1/3 centre)
    acc: float = 0.0
    dp: float = 0.0
    cooldown: int = 0
    idle_cnt: int = 0
    lost_cnt: int = 0
    lock_streak: int = 0
    locked: bool = False
    writes: int = 0
    guard_defers: int = 0
    bus_busy_skips: int = 0
    quarantine: bool = False
    unknown_outcome_debt: bool = False
    reacquire: int = 0
    last_err_us: float = 0.0
    phase_errors: list[float] = field(default_factory=list)


class FrameServo:
    """HY41 safe exposure-phase servo (decision layer; emits P targets only).

    P writes are permitted only when:
      - calibration.actuator_allowed (FeedbackGate.admit == True, qualified),
      - target P in [p_nom-1, p_nom+1] intersected with native observed P set,
      - outside the write-guard window around the predicted frame edge,
      - bus lease acquired (non-blocking 60ns attempt; no tail SPI work),
      - no unknown-outcome debt, no quarantine,
      - 07:40 bracket discipline preserved (open 0x41, write 07:42, close 0x40).
    """
    def __init__(self, calibration: Calibration, poll_code: int = 1,
                 policy: str = "HY41-SAFE", seed: int = 0):
        assert policy in ("HY41-SAFE", "HY41-UNSAFE-NOGUARD", "HY41-UNSAFE-PAUSE-PROBE",
                          "HY41-UNSAFE-REGRID")
        self.cal = calibration
        self.poll_code = poll_code
        self.policy = policy
        self.gate = FeedbackGate(calibration)
        self.st = ServoState(p_nom=calibration.p_nominal, cur_p=calibration.p_nominal)
        self.rng = random.Random(seed)
        self.poll_us = POLL_US[poll_code]
        # Engineering target lead / deadband (Viper V3 adaptive form, NOT ORCUS spec)
        self.target_lead = REF_V3_V["target_lead_us"][poll_code]
        self.deadband = REF_V3_V["deadband_us"][poll_code]
        self.kp = ENG["kp_q16"] / 65536.0
        self.ki = ENG["ki_q16"] / 65536.0
        self.regrid_pending = False
        self.bank1_probe_events = 0

    @property
    def actuator_allowed(self) -> bool:
        return self.cal.actuator_allowed and self.gate.qualified and not self.st.quarantine

    def _allowed_p(self, want: int) -> int | None:
        lo, hi = self.cal.p_nominal - 1, self.cal.p_nominal + 1
        cand = [p for p in self.cal.allowed_p if lo <= p <= hi and p == want]
        return cand[0] if cand else None

    def _write(self, want: int, t_read: float, t_edge: float | None,
               predicted_edge_us: float, bus_busy: bool, guard_enabled: bool) -> dict:
        if want == self.st.cur_p:
            return {"p_write": None, "reason": "same_p"}
        if bus_busy:
            self.st.bus_busy_skips += 1
            return {"p_write": None, "reason": "bus_lease_busy_nonblocking"}
        safe_p = self._allowed_p(want)
        if safe_p is None:
            return {"p_write": None, "reason": "outside_native_p_envelope"}
        if not self.actuator_allowed:
            return {"p_write": None, "reason": "actuator_locked_no_qualification"}
        if self.st.unknown_outcome_debt or self.st.quarantine:
            return {"p_write": None, "reason": "unknown_outcome_quarantine"}
        if guard_enabled and t_edge is not None:
            # No P write within [-10us, +4us] of a predicted frame edge,
            # and never across the frame boundary that is about to be sampled.
            rel = (t_read - predicted_edge_us)
            if -REF_HD_V["write_guard_before_us"] <= rel <= REF_HD_V["write_guard_after_us"]:
                self.st.guard_defers += 1
                return {"p_write": None, "reason": "edge_write_guard"}
        # 07:40 bracket: open 0x41 -> write 07:42 -> close 0x40 (native W134 discipline)
        self.st.cur_p = safe_p
        self.st.writes += 1
        return {
            "p_write": safe_p,
            "bracket": "07:40=0x41;07:42=0x%02X;07:40=0x40" % safe_p,
            "reason": "bounded_step",
        }

    def on_unknown_write_outcome(self):
        """Call when a submitted P write has no confirmed completion."""
        self.st.unknown_outcome_debt = True
        self.st.quarantine = True
        self.gate.quarantine = True
        self.st.cur_p = None       # physical P unknown: never guess nominal
        self.st.locked = False

    def on_mode_change(self, new_nominal: int, new_poll_code: int):
        """Explicit mode notification: discard phase history and re-qualify."""
        self.cal = Calibration(
            k_us_per_p=self.cal.k_us_per_p, b_us=self.cal.b_us,
            step_uncertainty_us=self.cal.step_uncertainty_us,
            exposure_mapping_verified=self.cal.exposure_mapping_verified,
            mapping_device=self.cal.mapping_device,
            mapping_marker=self.cal.mapping_marker,
            same_clock_verified=self.cal.same_clock_verified,
            optical_uncertainty_ns=self.cal.optical_uncertainty_ns,
            p_nominal=new_nominal, allowed_p=self.cal.allowed_p,
        )
        self.gate = FeedbackGate(self.cal, epoch=self.gate.epoch + 1)
        self.st = ServoState(p_nom=new_nominal, cur_p=new_nominal)
        self.poll_code = new_poll_code
        self.poll_us = POLL_US[new_poll_code]
        self.target_lead = REF_V3_V["target_lead_us"][new_poll_code]
        self.deadband = REF_V3_V["deadband_us"][new_poll_code]

    def on_frame_stop(self):
        """Exposure gap / sensor reset / lost optical anchor: discard phase, re-acquire."""
        self.gate._invalidate_epoch()
        self.st.cur_p = None
        self.st.locked = False
        self.st.lock_streak = 0
        self.st.acc = 0.0
        self.st.rate = 0.0
        self.st.base = 0.0
        self.st.reacquire += 1
        self.st.cooldown = ENG["cooldown_writes"]
        self.regrid_pending = self.policy == "HY41-UNSAFE-REGRID"

    def step(self, o: Observation, bus_busy: bool = False,
             predicted_edge_us: float | None = None) -> dict:
        guard_enabled = self.policy != "HY41-UNSAFE-NOGUARD"

        # Pause / edge starvation: continuous slot, no fresh edge -> clear
        # qualification, never drive P from stale feedback.
        if o.edge_count == 0 or o.t_edge is None:
            slot_rej = self.gate.pause_slot(o)
            self.st.idle_cnt += 1
            self.st.locked = False
            self.st.lock_streak = 0
            self.st.acc = 0.0
            if self.policy == "HY41-UNSAFE-PAUSE-PROBE" and self.st.idle_cnt >= ENG["pause_settle_reads"]:
                self.bank1_probe_events += 1
                return {"admit": False, "reason": "unsafe_pause_bank1_probe",
                        "p_write": None, "locked": False, "bank1_dwell_us": 115.0}
            if self.policy == "HY41-UNSAFE-REGRID" and self.st.idle_cnt == ENG["pause_settle_reads"]:
                return {"admit": False, "reason": "unsafe_regrid",
                        "p_write": None, "locked": False, "regrid": True}
            return {"admit": False,
                    "reason": slot_rej["reason"] if slot_rej else "pause_no_edge_no_write",
                    "p_write": None, "locked": False}

        adm = self.gate.observe(o)
        if not adm["admit"]:
            # No feedback qualification -> zero actuator writes, frozen state.
            self.st.locked = False
            self.st.lock_streak = 0
            return {"admit": False, "reason": adm["reason"], "p_write": None,
                    "locked": False, "writes": self.st.writes}

        t_read, t_edge = o.t_read, o.t_edge
        pred = predicted_edge_us if predicted_edge_us is not None else t_edge
        self.st.idle_cnt = 0

        if self.st.cooldown > 0:
            self.st.cooldown -= 1
        raw_age = t_read - t_edge
        if raw_age < 0 or raw_age > 5000:
            self.st.locked = False
            return {"admit": True, "reason": "implausible_age_drop",
                    "p_write": None, "locked": False}

        # Target an integer number of sensor frames per read slot. If native P
        # cannot supply an integer divisor, ft_target is the nearest integer
        # ratio and the loop will expose that mismatch instead of faking lock.
        ft_nom = (self.cal.k_us_per_p * self.st.p_nom + self.cal.b_us) if self.cal.k_us_per_p else self.poll_us
        if not (20 <= ft_nom <= 200):
            ft_nom = self.poll_us
        n_frames = max(1, round(self.poll_us / ft_nom))
        ft_target = self.poll_us / n_frames
        age_mod = raw_age % ft_target
        err = age_mod - self.target_lead
        half = ft_target / 2.0
        if err > half:
            err -= ft_target
        if err < -half:
            err += ft_target
        # Outlier gate: a >15us single-edge jump while locked is not a control error.
        if self.st.locked and abs(err - self.st.last_err_us) > REF_HD_V["outlier_gate_us"]:
            self.st.locked = False
            self.st.lock_streak = 0
            self.st.last_err_us = err
            return {"admit": True, "reason": "edge_outlier_gate",
                    "p_write": None, "locked": False, "err_us": err}
        self.st.last_err_us = err
        self.st.phase_errors.append(err)

        # PI + first-order sigma-delta (REF_HD_V plan/70 §1; tick->us converted:
        # acquire kp=273*16/65536, ki=6*16/65536; track kp=80*16/65536, ki=2*16/65536).
        kp = (80.0 if self.st.locked else 273.0) * 16.0 / 65536.0
        ki = (2.0 if self.st.locked else 6.0) * 16.0 / 65536.0
        acc = self.st.acc + self.st.rate + kp * err
        dp = max(-1.0, min(1.0, float(round(acc))))
        self.st.acc = max(-ENG["acc_clamp_steps"], min(ENG["acc_clamp_steps"], acc - dp))
        self.st.dp = dp
        self.st.rate = max(-ENG["rate_max_step"], min(ENG["rate_max_step"],
                                                     self.st.rate + ki * err))
        # err > 0 => frame too early => Increase P (slower); err < 0 => decrease P.
        want = self.st.p_nom + int(dp)
        res = self._write(want, t_read, t_edge, pred, bus_busy, guard_enabled)
        if res["reason"] == "edge_write_guard":
            return {"admit": True, "reason": "edge_write_guard", "locked": False,
                    "err_us": err, "p_write": None}
        if abs(err) <= self.deadband:
            self.st.lock_streak += 1
            if self.st.lock_streak >= ENG["relock_streak"]:
                self.st.locked = True
        else:
            self.st.lock_streak = 0
            self.st.locked = False
        return {"admit": True, "reason": "pi_sigma_delta", "locked": self.st.locked,
                "err_us": err, "kp": kp, "ki": ki, "rate": self.st.rate, **res}


@dataclass
class PlantConfig:
    """Synthetic validation plant; REF_HD_V coefficients used ONLY as a proxy."""
    k_us_per_p: float = REF_HD_V["frame_k_us_per_p"]
    b_us: float = REF_HD_V["frame_b_us"]
    p_nom: int = 0x25
    drift_ppm: float = 0.0
    init_phase_us: float = 30.0
    poll_code: int = 1
    pause_at: int | None = None
    pause_reads: int = 0
    frame_stop_at: int | None = None
    frame_stop_reads: int = 0
    rf_slip_rate: float = 0.0
    bank1_probe_triggers_fault: bool = True
    seed: int = 1


class SensorPlant:
    """Deterministic synthetic PAW-style sensor + link for falsification testing."""
    def __init__(self, cfg: PlantConfig):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        self.p = cfg.p_nom
        self.t = 1000.0
        self.t_frame = self.t - cfg.init_phase_us
        self.frame_clock_scale = 1.0 + cfg.drift_ppm * 1e-6
        self.long_frame = False
        self.fault_until = None
        self.motion_on = True
        self.last_edge = None
        self.edge_id = 0
        self.double_reports = 0
        self.reset_events = 0

    def frame_period(self) -> float:
        if self.long_frame:
            return ENG["long_frame_us"]
        return (self.k_us_per_p() * self.p + self.b_us()) * self.frame_clock_scale

    def k_us_per_p(self) -> float:
        return self.cfg.k_us_per_p

    def b_us(self) -> float:
        return self.cfg.b_us

    def apply_p(self, new_p: int, t_read: float) -> float:
        """REF_HD_V plan/66 sweep 2: spanning frame ~= midpoint, next frame new P."""
        old = self.frame_period()
        self.p = new_p
        new = self.frame_period()
        return 0.5 * (old + new)

    def step(self, k: int, p_write: int | None,
             bank1_dwell_us: float = 0.0, regrid: bool = False) -> dict:
        cfg = self.cfg
        poll_us = POLL_US[cfg.poll_code]
        self.t += poll_us
        self.motion_on = not (
            cfg.pause_at is not None and cfg.pause_at <= k < cfg.pause_at + cfg.pause_reads
        )
        stopped = (
            cfg.frame_stop_at is not None
            and cfg.frame_stop_at <= k < cfg.frame_stop_at + cfg.frame_stop_reads
        )
        if stopped:
            self.t_frame = self.t - 5.0
            self.reset_events += 1
            return {"t_read": self.t, "t_edge": None, "edge_count": 0,
                    "predicted_edge_us": None, "stopped": True, "bank1_dwell_us": 0.0,
                    "rf_slot_ok": True}
        if (cfg.bank1_probe_triggers_fault and bank1_dwell_us > 20.0
                and self.rng.random() < 0.35):
            self.long_frame = True
        if self.long_frame and self.rng.random() < 0.02:
            self.long_frame = False
        spanning_override = None
        if p_write is not None:
            spanning_override = self.apply_p(p_write, self.t)
        # Advance frame boundaries that fall inside this read slot [t_prev, t_read].
        seen_edge = False
        while True:
            ft = spanning_override if spanning_override is not None else self.frame_period()
            if self.t_frame + ft > self.t:
                break
            self.t_frame += ft
            spanning_override = None
            # Pause wander / oscillator noise (REF_HD_V plan/67: +-20..40us per 0.33s)
            if not self.motion_on:
                self.t_frame += self.rng.uniform(-6.0, 6.0)
            seen_edge = True
            self.edge_id += 1
            self.last_edge = self.t_frame
        if regrid and seen_edge and self.motion_on and self.rng.random() < 0.25:
            self.double_reports += 1
        rf_ok = not (cfg.rf_slip_rate and self.rng.random() < cfg.rf_slip_rate)
        # MOTION is data-ready: no edge while still (DEEPSEEK-FRAME-LAB / E1/E2).
        edge_val = self.last_edge if (seen_edge and self.motion_on) else None
        return {"t_read": self.t, "t_edge": edge_val,
                "edge_count": 1 if edge_val is not None else 0,
                "predicted_edge_us": self.t_frame + self.frame_period(),
                "stopped": False, "bank1_dwell_us": bank1_dwell_us,
                "rf_slot_ok": rf_ok}


def calibrated_for_orcus(p_nom: int = 0x25, k: float = 1.24888, b: float = -0.156,
                         envelope: str = "native") -> Calibration:
    """A *hypothetical* ORCUS calibration used only for falsification tests.

    k/b are transplanted/synthetic numbers; this is NOT an ORCUS measurement
    and must never be used to enable a real actuator. With envelope="native",
    only the three P values observed in W134 native Thumb replay are allowed;
    with envelope="synthetic_pm1", a synthetic ±1 neighbor set is assumed
    solely to test controller mechanics.
    """
    assert envelope in ("native", "synthetic_pm1")
    allowed = (ORCUS_V["native_p_0742_values"] if envelope == "native"
               else tuple(range(p_nom - 1, p_nom + 2)))
    return Calibration(
        k_us_per_p=k, b_us=b, step_uncertainty_us=0.05,
        exposure_mapping_verified=True, mapping_device="ORCUS-W134",
        mapping_marker="synthetic_fixture", same_clock_verified=True,
        optical_uncertainty_ns=200, p_nominal=p_nom, allowed_p=allowed,
    )


def run_scenario(cfg: PlantConfig, cal: Calibration, policy: str = "HY41-SAFE",
                 steps: int = 1200, seed: int = 0) -> dict:
    plant = SensorPlant(cfg)
    servo = FrameServo(cal, poll_code=cfg.poll_code, policy=policy, seed=seed)
    errors, writes, reasons, stop_handled = [], 0, {}, 0
    for k in range(steps):
        # Feed previously decided P to the plant at the start of this read slot.
        pending = getattr(servo, "_pending_p", None)
        servo._pending_p = None
        raw = plant.step(k, pending,
                         bank1_dwell_us=115.0 if policy == "HY41-UNSAFE-PAUSE-PROBE" and
                         servo.st.idle_cnt >= ENG["pause_settle_reads"] else 0.0,
                         regrid=policy == "HY41-UNSAFE-REGRID")
        if raw["stopped"]:
            servo.on_frame_stop()
            stop_handled += 1
            continue
        o = Observation(
            t_read=raw["t_read"], t_edge=raw["t_edge"], edge_count=raw["edge_count"],
            microframe_id=k, frame_id=k, epoch=servo.gate.epoch,
            source="hw_dppi3", mode_known=True, lease_valid=True,
            uncertainty_us=0.2,
            rf_slot_ok=raw["rf_slot_ok"],
            bank1_dwell_us=raw["bank1_dwell_us"],
            read_timer_regrid=(policy == "HY41-UNSAFE-REGRID" and k % 7 == 0),
        )
        d = servo.step(o, bus_busy=False,
                       predicted_edge_us=raw["predicted_edge_us"])
        reasons[d["reason"]] = reasons.get(d["reason"], 0) + 1
        if d.get("p_write") is not None:
            servo._pending_p = d["p_write"]
            writes += 1
        if d.get("err_us") is not None:
            errors.append(d["err_us"])
    tail = [e for e in errors[-400:] if abs(e) < 40]
    abs_err = sorted(abs(e) for e in tail)
    p95 = abs_err[int(0.95 * (len(abs_err) - 1))] if abs_err else None
    p99 = abs_err[int(0.99 * (len(abs_err) - 1))] if abs_err else None
    return {
        "policy": policy, "steps": steps, "poll_code": cfg.poll_code,
        "drift_ppm": cfg.drift_ppm, "writes": writes,
        "guard_defers": servo.st.guard_defers,
        "bus_busy_skips": servo.st.bus_busy_skips,
        "locked_tail": servo.st.locked,
        "p95_abs_err_us": p95, "p99_abs_err_us": p99,
        "mean_abs_err_us": round(sum(abs_err) / len(abs_err), 3) if abs_err else None,
        "long_frame_fault": plant.long_frame,
        "double_reports": plant.double_reports,
        "stop_handled": stop_handled,
        "reacquire": servo.st.reacquire,
        "bank1_probe_events": servo.bank1_probe_events,
        "reason_counts": reasons,
        "reject_counts": servo.gate.reject_counts,
    }


def integer_divisor_feasibility(k_us_per_p: float, b_us: float,
                                p_values: list[int] = list(ORCUS_V["native_p_0742_values"]),
                                poll_us: float = 125.0, step_envelope: int = 1) -> dict:
    """Check if a 07:42 step around native P can place an integer number of
    sensor frames inside one USB/RF poll (the prerequisite for a 1-edge-per-poll
    phase lock). Uses whatever k/b are supplied; None when unmeasured.
    """
    if k_us_per_p is None or b_us is None or k_us_per_p <= 0:
        return {"evaluable": False, "reason": "ORCUS_k_unmeasured"}
    rows = []
    for p in p_values:
        ft = k_us_per_p * p + b_us
        rows.append({
            "P": f"0x{p:02X}", "frame_us": round(ft, 4),
            "frames_per_poll": round(poll_us / ft, 5),
            "step_envelope": [f"0x{p + d:02X}" for d in range(-step_envelope, step_envelope + 1)],
            "envelope_frame_us": [
                round(k_us_per_p * (p + d) + b_us, 4)
                for d in range(-step_envelope, step_envelope + 1)
            ],
        })
    # Nearest integer frame count achievable inside the native ±1 step envelope.
    candidates = []
    for p in p_values:
        for d in range(-step_envelope, step_envelope + 1):
            ft = k_us_per_p * (p + d) + b_us
            for n in range(1, 9):
                err = abs(ft - poll_us / n)
                candidates.append((err, p + d, n, ft))
    best = min(candidates) if candidates else None
    return {
        "evaluable": True, "poll_us": poll_us,
        "k_us_per_p": k_us_per_p, "b_us": b_us,
        "per_native_p": rows,
        "best_integer_fit": (
            {"P": f"0x{best[1]:02X}", "frames_per_poll": best[2],
             "frame_us": round(best[3], 4),
             "abs_error_vs_exact_divisor_us": round(best[0], 4)}
            if best else None
        ),
        "note": "Transplanted REF_HD_V k/b shown only as a falsification example, NOT ORCUS measured.",
    }


def fit_frame_model(samples: list[tuple[int, float]]) -> dict:
    """Fit frame_us(P) = k*P + b from independently measured (P, frame_us) pairs.

    Intended for real W120/W121 optical captures taken at two different native
    W134 07:42 values (0x14 / 0x25 / 0x28), with an independent calibration.
    Refuses degenerate/insufficient data instead of inventing a coefficient.
    """
    clean = [(int(p), float(f)) for p, f in samples
             if isinstance(p, int) and math.isfinite(f) and f > 0]
    if len(clean) < 2 or len({p for p, _ in clean}) < 2:
        return {"fitted": False, "reason": "need_at_least_two_distinct_P_values",
                "k_us_per_p": None, "b_us": None, "actuator_allowed": False}
    n = len(clean)
    sx = sum(p for p, _ in clean)
    sy = sum(f for _, f in clean)
    sxx = sum(p * p for p, _ in clean)
    sxy = sum(p * f for p, f in clean)
    den = n * sxx - sx * sx
    if den == 0:
        return {"fitted": False, "reason": "zero_denominator",
                "k_us_per_p": None, "b_us": None, "actuator_allowed": False}
    k = (n * sxy - sx * sy) / den
    b = (sy - k * sx) / n
    rms = math.sqrt(sum((f - (k * p + b)) ** 2 for p, f in clean) / n)
    return {
        "fitted": True, "n": n, "p_values": sorted({p for p, _ in clean}),
        "k_us_per_p": round(k, 6), "b_us": round(b, 6),
        "residual_rms_us": round(rms, 6),
        "actuator_allowed": False,  # calibration alone never grants actuation
        "note": "k/b only; exposure mapping, same-clock and <=500ns uncertainty still required",
    }


if __name__ == "__main__":
    print(json.dumps({"default_calibration": asdict(Calibration()),
                      "block_reasons": Calibration().block_reasons,
                      "evidence_tags": {"ORCUS_V": ORCUS_V, "REF_HD_V": REF_HD_V,
                                        "REF_V3_V": REF_V3_V, "REF_V4_V": REF_V4_V,
                                        "ENG": ENG}}, indent=2))
