"""Model the observable consequences of MOTION-pin hypotheses (OFFLINE ONLY).

No device access.  The point is to show, for each candidate meaning of P0.08,
what a 125 us read window would see and whether a single GRTC capture is
enough.  These are hypotheses to be discriminated by the Stage-2 scope /
photodiode measurement, not sensor facts.
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"

# Third-party PAW3955 U/slow/fast nominal model (SuperLamzu frame_timing.py):
#   fixed period_us = U * fast * 1.25 ; variable range = U*fast*1.25 .. U*slow*1.25
RECIPES = {
    "stock_startup_timing (07:42=28, slow=?, fast=?)": None,
    "stock_20k_fixed (28,01,01)": (0x28, 0x01, 0x01),
    "stock_21_6k_fixed (25,01,01)": (0x25, 0x01, 0x01),
    "stock_variable_6_67_20k (28,03,01)": (0x28, 0x03, 0x01),
    "stock_variable_13_3_20k (14,03,02)": (0x14, 0x03, 0x02),
    "dot_w60_sync_profile (19,03,03)": (0x19, 0x03, 0x03),
    "hypothetical_16k_fixed (32,01,01)": (0x32, 0x01, 0x01),
    "hypothetical_8k_fixed (64,01,01)": (0x64, 0x01, 0x01),
}


def recipe_period(u: int, slow: int, fast: int) -> dict:
    lo = u * fast * 1.25
    hi = u * slow * 1.25
    return {
        "U": u,
        "slow": slow,
        "fast": fast,
        "fixed": slow == fast,
        "min_period_us": round(lo, 3),
        "max_period_us": round(hi, 3),
        "nominal_min_hz": round(1_000_000 / hi, 1),
        "nominal_max_hz": round(1_000_000 / lo, 1),
    }


def edges_in_window(period_us: float, window_us: float = 125.0):
    """Number of frame completions in a window; exact rational for fixed period."""
    frac = Fraction(window_us) / Fraction(str(period_us))
    lo = int(frac)
    hi = lo if frac.denominator == 1 else lo + 1
    return lo, hi, str(frac)


def main() -> dict:
    rows = {}
    for name, vals in RECIPES.items():
        if vals is None:
            continue
        u, slow, fast = vals
        p = recipe_period(u, slow, fast)
        if p["fixed"]:
            lo, hi, frac = edges_in_window(p["min_period_us"])
            p["frames_per_125us"] = f"{frac} ({lo})" if lo == hi else f"{frac} ({lo}..{hi})"
        else:
            # variable period: compute min/max frames in 125 us
            lo_edges = int(Fraction(125) / Fraction(str(p["max_period_us"])))
            hi_edges = int(Fraction(125) / Fraction(str(p["min_period_us"]))) + 1
            p["frames_per_125us"] = f"{lo_edges}..{hi_edges} (variable)"
        rows[name] = p

    hypotheses = {
        "H1_datasheet_level_data_ready_motion_sync_off": {
            "description": "MOTION is active-low data-ready; stays low while delta!=0; any SPI motion read clears it; at rest no edge.",
            "max_falling_edges_per_read_window": 1,
            "edges_at_rest": 0,
            "edge_marks": "first frame with motion data after the previous read (not necessarily the last frame)",
            "single_grtc_capture_sufficient_for_phase": "yes when exactly one edge per read; phase mod T still gives frame phase if T stable",
            "counter_needed": "only to detect 0 vs 1 vs impossible >1 (e.g. pin not cleared or per-frame pulses)",
        },
        "H2_hypothetical_per_frame_exposure_pulse": {
            "description": "Undocumented behavior: one pulse per frame/exposure under some sync/gate mode. Not supported by PAW3950 datasheet, Hyperdrako, Nuitfanee or XBAB public material.",
            "max_falling_edges_per_read_window": "unbounded (frame rate / read rate)",
            "edges_at_rest": "unknown; must be measured (datasheet says no data-ready edge at rest)",
            "single_grtc_capture_sufficient_for_phase": "no when >1 edge/window: CC holds only the last edge, N-1 timestamps lost",
            "counter_needed": "yes: TIMER133 count gives exact N; reject vote if N>1 unless frame rate <= control rate (1:1)",
        },
        "H3_motion_sync_buffered": {
            "description": "0D:48=FD Motion Sync: buffers/scales motion across reads; requires fixed-interval polling and double read after MOTION low; does not change sensor frame rate.",
            "max_falling_edges_per_read_window": "data-ready handshake, not a frame count",
            "edges_at_rest": "none expected without data",
            "single_grtc_capture_sufficient_for_phase": "no proof of per-frame phase; adds up to ~1 poll interval latency",
            "counter_needed": "not sufficient; feedback semantics differ from exposure",
        },
    }

    out = {
        "model_only": True,
        "mmio_accesses": 0,
        "read_period_us": 125,
        "recipes": rows,
        "hypotheses": hypotheses,
        "key_observation": (
            "The W60 sync profile (07:42=0x19, slow=fast=3) is 93.75 us nominal "
            "under the third-party model = 4/3 frames per 125 us read. If true "
            "on ORCUS, a per-frame pulse hypothesis gives 1 or 2 edges per read "
            "and single-GRTC phase voting would alias; a level-held MOTION pin "
            "gives at most one falling edge per read and hides the 2nd frame."
        ),
        "timing_budget_model": {
            "spi_8mbps_us_per_2byte_write": 2.0,
            "dot_per_frame_gate_3_writes_pure_serial_us": 6.0,
            "five_write_bracket_pure_serial_us": 10.0,
            "note": "Pure serial bits only; CS/gaps/software/DMA/IRQ not included.",
        },
    }
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "motion_hypotheses.json").write_text(
        json.dumps(out, indent=2), encoding="utf8")
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    main()
