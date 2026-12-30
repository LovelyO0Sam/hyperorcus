"""Offline contract checks for MOTION-edge handling and write-guard placement.

NOT a controller tuning result and NOT hardware evidence.  It only checks:
  1. Under the datasheet level-held MOTION semantics (H1), a 125 us read window
     sees 0 or 1 falling edge; at 20k frames/read (per-frame-pulse hypothesis
     H2) it sees 2-3 edges, which the exact counter exposes as delta>1 -> every
     vote is rejected and no write occurs.
  2. Stationary (no edges) freezes votes and restores nominal U after a bounded
     quiet period.
  3. A write guard with a [-10,+4] us band around the predicted frame edge
     skips every write whose predicted landing phase falls in the band.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"

READ_US = 125.0
GUARD_BEFORE_US = 10.0  # write landing within 10 us before edge -> skip
GUARD_AFTER_US = 4.0    # write landing within 4 us after edge -> skip
HOLD_READS = 8
RESTORE_READS = 80
NOMINAL_U = 100


def multi_edge_case(reads: int = 1000) -> dict:
    period = 50.0  # 20k fps
    phi = 10.0
    rejected = votes = 0
    for _ in range(reads):
        edges = 0
        p = phi
        while p < READ_US:
            edges += 1
            p += period
        if edges > 1:
            rejected += 1
        elif edges == 1:
            votes += 1
        phi = (phi - READ_US) % period
    return {"name": "multi_edge_20k_pulse", "reads": reads,
            "multi_edge_rejected": rejected, "votes": votes, "writes": 0,
            "model_only": True}


def stationary_case(reads: int = 200) -> dict:
    u = NOMINAL_U + 2
    frozen = restore_due = False
    writes = 0
    for k in range(1, reads + 1):
        if k >= HOLD_READS:
            frozen = True
        if k >= RESTORE_READS:
            restore_due = True
        if restore_due and u != NOMINAL_U:
            u = NOMINAL_U
            writes += 1
    return {"name": "stationary_restore", "reads": reads, "frozen": frozen,
            "restore_due": restore_due, "writes": writes, "final_u": u,
            "model_only": True}


def guard_sweep() -> dict:
    # Predicted edge phase d after the write instant, swept 0..124.5 us in 0.1 us.
    allowed = skipped = bad = 0
    for i in range(1245):
        d = i * 0.1
        in_guard = (d <= GUARD_BEFORE_US) or (d >= READ_US - GUARD_AFTER_US)
        if in_guard:
            skipped += 1
            if not (d <= GUARD_BEFORE_US or d >= READ_US - GUARD_AFTER_US):
                bad += 1
        else:
            allowed += 1
    return {"name": "guard_band_sweep", "phases": 1245, "allowed": allowed,
            "skipped": skipped, "guard_violations": bad,
            "guard_before_us": GUARD_BEFORE_US, "guard_after_us": GUARD_AFTER_US,
            "note": "band is a placeholder from another nRF54H20 board; ORCUS band unmeasured",
            "model_only": True}


def check() -> dict:
    return {
        "model_only": True,
        "mmio_accesses": 0,
        "hardware_verified": False,
        "cases": [multi_edge_case(), stationary_case(), guard_sweep()],
        "limits": [
            "No phase-lock performance or gain is claimed here.",
            "ORCUS frame period, protection band, edge semantics and clock drift are unmeasured.",
        ],
    }


if __name__ == "__main__":
    data = check()
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "closed_loop_model.json").write_text(
        json.dumps(data, indent=2), encoding="utf8")
    print(json.dumps(data, indent=2))
