"""HY41 reproducible evidence runner. Offline only; no device access.

Produces hy41-evidence.json from:
  - native-w134-audit.json (240 native Thumb runs, W134 vs stock 0.0.1.9)
  - F0: installed W134 default calibration -> actuator hard-locked, 0 writes
  - F1: native P envelope + transplanted REF_HD_V k -> no integer-divisor 8K lock
  - F2: synthetic safe ±1 envelope + hypothetical ORCUS k -> safe servo vs 3 unsafe policies
  - calibration fitter + integer-divisor feasibility
"""
from __future__ import annotations

import json
from pathlib import Path

import hy41_core as H

HERE = Path(__file__).resolve().parent


def scenario_bundle(cfg: H.PlantConfig, cal: H.Calibration,
                    steps: int = 1000, seed: int = 7) -> dict:
    return {
        pol: H.run_scenario(cfg, cal, pol, steps=steps, seed=seed)
        for pol in ("HY41-SAFE", "HY41-UNSAFE-NOGUARD",
                    "HY41-UNSAFE-PAUSE-PROBE", "HY41-UNSAFE-REGRID")
    }


def main() -> dict:
    native = json.loads((HERE / "native-w134-audit.json").read_text(encoding="utf8"))
    assert native["all_regions_identical"] and native["all_sensor_traces_identical"]
    assert native["native_0153_reads"] == 0

    kb = (62.5 - (-0.156)) / 0x25   # hypothetical k making native P=0x25 -> 62.5 us
    f0_cal = H.Calibration()
    f0_cfg = H.PlantConfig(k_us_per_p=H.REF_HD_V["frame_k_us_per_p"],
                           init_phase_us=50, drift_ppm=50,
                           pause_at=300, pause_reads=80,
                           frame_stop_at=700, frame_stop_reads=30,
                           rf_slip_rate=0.001, seed=7)

    f1_cal = H.calibrated_for_orcus(k=H.REF_HD_V["frame_k_us_per_p"],
                                    b=-0.156, envelope="native")
    f1_cfg = H.PlantConfig(k_us_per_p=H.REF_HD_V["frame_k_us_per_p"],
                           init_phase_us=50, drift_ppm=50, seed=7)

    f2_cal = H.calibrated_for_orcus(k=kb, b=-0.156, envelope="synthetic_pm1")
    f2_cfg_steady = H.PlantConfig(k_us_per_p=kb, init_phase_us=50,
                                  drift_ppm=50, seed=7)
    f2_cfg_stress = H.PlantConfig(k_us_per_p=kb, init_phase_us=50, drift_ppm=50,
                                  pause_at=300, pause_reads=80,
                                  frame_stop_at=700, frame_stop_reads=30,
                                  rf_slip_rate=0.001, seed=7)

    out = {
        "purpose": "HY41-FRAME-LAB reproducible offline evidence (not firmware, not hardware SensorLock)",
        "native_w134": {
            "images": native["images"],
            "all_regions_identical": native["all_regions_identical"],
            "all_sensor_traces_identical": native["all_sensor_traces_identical"],
            "native_runs": native["native_runs"],
            "w134_0742_values": list(native["w134_0742_values"]),
            "native_0153_reads": native["native_0153_reads"],
            "bracket_0740": H.ORCUS_V["native_0740_bracket"],
        },
        "F0_calibration_gate_closed": {
            "calibration": H.Calibration().__dict__,
            "block_reasons": f0_cal.block_reasons,
            "actuator_allowed": f0_cal.actuator_allowed,
            "results": scenario_bundle(f0_cfg, f0_cal),
        },
        "F1_native_p_envelope_transplanted_k": {
            "k_us_per_p": H.REF_HD_V["frame_k_us_per_p"],
            "b_us": -0.156,
            "allowed_p": list(f1_cal.allowed_p),
            "integer_divisor_feasibility": H.integer_divisor_feasibility(
                H.REF_HD_V["frame_k_us_per_p"], -0.156),
            "steady_results": scenario_bundle(f1_cfg, f1_cal),
        },
        "F2_synthetic_safe_envelope": {
            "k_us_per_p": round(kb, 6),
            "b_us": -0.156,
            "note": "Synthetic calibration/envelope ONLY; demonstrates controller mechanics, NOT ORCUS coefficients.",
            "steady_50ppm": scenario_bundle(f2_cfg_steady, f2_cal),
            "stress_pause_stop_rf": scenario_bundle(f2_cfg_stress, f2_cal),
        },
        "fit_frame_model_selftest": {
            "insufficient": H.fit_frame_model([(0x25, 62.5)]),
            "two_points": H.fit_frame_model([(0x14, 24.82), (0x28, 49.80)]),
        },
        "hardware_status": {
            "sensorlock_verified": False,
            "frame_sync_verified": False,
            "orcus_hardware_verified": False,
            "physical_latency_measured": False,
            "firmware_emitted": False,
            "device_accessed": False,
            "hardware_protection_bypassed": False,
        },
    }
    (HERE / "hy41-evidence.json").write_text(json.dumps(out, indent=2), encoding="utf8")
    brief = {
        "F0_writes": {k: v["writes"] for k, v in out["F0_calibration_gate_closed"]["results"].items()},
        "F1_best_integer_fit": out["F1_native_p_envelope_transplanted_k"]["integer_divisor_feasibility"]["best_integer_fit"],
        "F1_writes": {k: v["writes"] for k, v in out["F1_native_p_envelope_transplanted_k"]["steady_results"].items()},
        "F2_steady_p99": {k: v["p99_abs_err_us"] for k, v in out["F2_synthetic_safe_envelope"]["steady_50ppm"].items()},
        "F2_stress_faults": {k: {"long_frame": v["long_frame_fault"],
                                 "double_reports": v["double_reports"],
                                 "reacquire": v["reacquire"]}
                             for k, v in out["F2_synthetic_safe_envelope"]["stress_pause_stop_rf"].items()},
        "fit_selftest": out["fit_frame_model_selftest"],
    }
    print(json.dumps(brief, indent=2))
    return out


if __name__ == "__main__":
    main()
