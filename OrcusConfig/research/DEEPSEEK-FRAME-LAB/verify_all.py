"""Reproduce all DEEPSEEK-FRAME-LAB offline evidence and run its tests.

No hardware access, no flashing, no security-register access.  Every script
imported here is offline; the stock audit uses synthetic Unicorn MMIO pages.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
STOCK_SHA = "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(script: str) -> None:
    r = subprocess.run([sys.executable, "-B", str(HERE / script)],
                       cwd=str(HERE), capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        raise SystemExit(f"{script} failed with {r.returncode}")
    print(f"{script} OK")


def main() -> None:
    # Stock image integrity is the anchor for the audit.
    stock = HERE.parents[1] / "bin" / "source" / "firmware" / "ORCUS" / "mouse" / \
        "DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex"
    if not stock.exists():
        raise SystemExit(f"stock HEX missing: {stock}")
    if sha256(stock) != STOCK_SHA:
        raise SystemExit("stock HEX SHA mismatch")

    for s in ("sensor_stock_audit.py", "fanout_gate_audit.py",
              "edge_count_contract.py", "motion_hypotheses.py",
              "closed_loop_model.py"):
        run(s)

    gate = json.loads((EVIDENCE / "fanout_gate_audit.json").read_text(encoding="utf8"))
    assert gate["offline_static_only"] is True and gate["mmio_accesses"] == 0
    assert all(gate["checks"].values())
    assert gate["literal_hits"]["timer133_base_0x5F9B3000"] == []
    assert gate["timer133_dtsi"]["interrupts"].startswith("435")
    assert gate["register_offsets"]["TIMER_SUBSCRIBE_COUNT"] == "0x00000088"

    # Evidence assertions.
    audit = json.loads((EVIDENCE / "sensor_stock_audit.json").read_text(encoding="utf8"))
    s = audit["summary"]
    assert s["cases_total"] == 84
    assert s["bracket_span_summary"]["all_open_0x41_close_0x40"] is True
    assert s["bracket_span_summary"]["all_cases_two_writes"] is True
    assert s["bracket_span_summary"]["bank7_regs_outside_bracket"] == []
    assert len(s["bracket_span_summary"]["pages_written_inside_bracket"]) >= 12
    assert s["motion_sync_write_cases"] == 0
    assert s["frame_reg_0153_read_cases"] == 0

    edge = json.loads((EVIDENCE / "edge_count_contract.json").read_text(encoding="utf8"))
    assert edge["model_only"] is True and edge["mmio_accesses"] == 0
    assert edge["cases"] == 781
    assert edge["unrecoverable_timestamps_in_multi_edge_case"] == 2
    assert edge["channel"] == 3 and edge["ccs"] == [7, 13, 14]

    motion = json.loads((EVIDENCE / "motion_hypotheses.json").read_text(encoding="utf8"))
    assert motion["model_only"] is True
    assert motion["recipes"]["dot_w60_sync_profile (19,03,03)"]["min_period_us"] == 93.75
    assert "4/3" in motion["recipes"]["dot_w60_sync_profile (19,03,03)"]["frames_per_125us"]

    loop = json.loads((EVIDENCE / "closed_loop_model.json").read_text(encoding="utf8"))
    assert loop["model_only"] is True and loop["mmio_accesses"] == 0
    by = {c["name"]: c for c in loop["cases"]}
    assert by["multi_edge_20k_pulse"]["multi_edge_rejected"] == 1000
    assert by["multi_edge_20k_pulse"]["votes"] == 0
    assert by["stationary_restore"]["frozen"] is True
    assert by["guard_band_sweep"]["guard_violations"] == 0

    # Unit tests.
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v",
                        "test_deepseek_frame_lab.py"],
                       cwd=str(HERE), capture_output=True, text=True)
    print(r.stderr.strip())
    if r.returncode != 0:
        print(r.stdout)
        raise SystemExit("unit tests failed")
    print("verify_all OK")


if __name__ == "__main__":
    main()
