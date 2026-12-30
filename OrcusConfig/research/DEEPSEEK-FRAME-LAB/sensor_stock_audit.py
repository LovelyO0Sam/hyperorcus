"""Offline audit of ORCUS 0.0.1.9 sensor-side timing / Motion Sync writes.

Only the stock CPURAD HEX and the existing offline Unicorn/Thumb harness are
used.  SPI reads are stubbed to 0x00/0xA5/0xFF.  No HID, no serial, no debug
probe, no device MMIO.  This script is intentionally independent of Dot's
firmware work and of FLASH-MOTION-LAB: it only reads the stock image and the
existing read-only replay helpers in OrcusConfig/bin/source.

Run:
  python -B sensor_stock_audit.py
Output:
  evidence/sensor_stock_audit.json
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCUS_ROOT = HERE.parents[1]  # OrcusConfig
sys.path.insert(0, str(ORCUS_ROOT / "bin" / "source"))

from ORCUS import sensor as S  # noqa: E402
from ORCUS import target as T  # noqa: E402
from superlamzu.hexfile import Image  # noqa: E402

EXPECTED_SHA = "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed"
READ_STUBS = (0x00, 0xA5, 0xFF)
TIMING_REGS = {0x40, 0x41, 0x42, 0x43, 0x4A, 0x51, 0x53}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump_trace(trace: list[dict]) -> dict:
    """Summarise one synthetic execution of a stock sensor script."""
    ops = []
    for e in trace:
        ops.append(
            {
                "op": e["op"],
                "page": int(e["page"]),
                "reg": int(e["reg"]),
                "value": int(e["value"]) if e.get("value") is not None else None,
                "site": e.get("site"),
            }
        )
    writes = [(i, o) for i, o in enumerate(ops) if o["op"] == "write"]
    reads = [(i, o) for i, o in enumerate(ops) if o["op"] == "read"]

    # Bank 07 writes (the harness records a bank-select write on the new page;
    # 07:7F is the selector itself, exclude it from register payload analysis).
    b7 = [(i, o) for i, o in writes if o["page"] == 7 and o["reg"] != 0x7F]
    r40 = [(i, o) for i, o in b7 if o["reg"] == 0x40]
    bracket = None
    if len(r40) == 2:
        (open_i, open_o), (close_i, close_o) = r40
        between = [o for i, o in writes if open_i < i < close_i]
        between_same_page = [
            o for i, o in writes if open_i < i < close_i and o["page"] == 7
        ]
        bracket = {
            "open_value": f"0x{open_o['value']:02X}",
            "close_value": f"0x{close_o['value']:02X}",
            "open_bit0": bool(open_o["value"] & 1),
            "close_bit0": bool(close_o["value"] & 1),
            "base_bits_equal_0x40": (open_o["value"] & ~1)
            == (close_o["value"] & ~1)
            == 0x40,
            "write_events_between": len(between),
            "pages_between": sorted({o["page"] for o in between}),
            "bank7_writes_between": [
                {
                    "reg": f"0x{o['reg']:02X}",
                    "value": f"0x{o['value']:02X}",
                }
                for o in between_same_page
                if o["reg"] != 0x40
            ],
            "all_bank7_writes_outside_bracket": [
                {"reg": f"0x{o['reg']:02X}", "value": f"0x{o['value']:02X}"}
                for i, o in b7
                if o["reg"] != 0x40 and not (open_i < i < close_i)
            ],
        }
    else:
        bracket = {"error": f"expected two 07:40 writes, got {len(r40)}"}

    def reg_writes(page: int, reg: int):
        return [
            f"0x{o['value']:02X}"
            for _i, o in writes
            if o["page"] == page and o["reg"] == reg
        ]

    def reg_reads(page: int, reg: int) -> int:
        return sum(
            1 for _i, o in reads if o["page"] == page and o["reg"] == reg
        )

    # Values written while 07:40.bit0 is open, by page.
    open_regs = OrderedDict()
    if bracket and "open_bit0" in bracket:
        open_i = r40[0][0]
        close_i = r40[1][0]
        for i, o in writes:
            if open_i < i < close_i and o["page"] != 7:
                open_regs.setdefault(f"{o['page']:02X}:{o['reg']:02X}", []).append(
                    f"0x{o['value']:02X}"
                )

    timing = OrderedDict()
    for page, reg in (
        (6, 0x53),
        (6, 0x62),
        (6, 0x6D),
        (6, 0x6E),
        (6, 0x6F),
        (7, 0x41),
        (7, 0x42),
        (7, 0x43),
        (7, 0x4A),
        (7, 0x51),
        (7, 0x53),
    ):
        vals = reg_writes(page, reg)
        if vals:
            timing[f"{page:02X}:{reg:02X}"] = vals

    return {
        "ops": len(ops),
        "write_events": len(writes),
        "read_events": len(reads),
        "pages_written": sorted({o["page"] for _i, o in writes}),
        "bracket": bracket,
        "writes_inside_bracket_by_page": open_regs,
        "timing": timing,
        "motion_sync_0D48_writes": reg_writes(0x0D, 0x48),
        "rest_0040_writes": reg_writes(0x00, 0x40),
        "bank7_0740_reads": reg_reads(7, 0x40),
        "bank7_0742_reads": reg_reads(7, 0x42),
        "frame_reg_0153_reads": reg_reads(1, 0x53),
        "bank6_0653_reads": reg_reads(6, 0x53),
        "write_sites": sorted({o["site"] for _i, o in writes if o.get("site")}),
    }


def model_period(timing: dict) -> dict | None:
    """Third-party PAW3955 U/slow/fast model, model-only (not ORCUS measured)."""
    try:
        u = int(timing["07:42"][-1], 16)
        slow = int(timing["06:53"][-1], 16)
        fast = int(timing["06:62"][-1], 16)
    except (KeyError, IndexError, ValueError):
        return None
    return {
        "U_0742": f"0x{u:02X}",
        "slow_0653": f"0x{slow:02X}",
        "fast_0662": f"0x{fast:02X}",
        "fixed": slow == fast,
        "nominal_period_us": round(u * fast * 1.25, 3),
        "nominal_min_hz": round(800000 / (u * slow), 1),
        "nominal_max_hz": round(800000 / (u * fast), 1),
    }


def main() -> dict:
    image_path = T.IMAGES["mouse"].path
    digest = sha256(image_path)
    if digest != EXPECTED_SHA:
        raise SystemExit(f"stock SHA mismatch: {digest}")
    image = Image(image_path)

    entries = [("stock_startup", S.STARTUP, ())]
    entries += [
        (f"stock_flash_recipe_{i}", addr, ())
        for i, addr in enumerate(S.RECIPES.FLASH_RECIPES)
    ]
    entries += [
        (f"dispatch_mode_{mode}_variant_{variant}", S.DISPATCH, (mode, variant))
        for mode in range(1, 9)
        for variant in range(0, 4)
    ]

    cases = []
    for stub in READ_STUBS:
        for name, addr, args in entries:
            trace = S.run(image, addr, rd_value=stub, args=args)
            if not trace:
                continue
            rec = dump_trace(trace)
            rec.update(
                {
                    "name": name,
                    "stub": f"0x{stub:02X}",
                    "entry": f"0x{addr:08X}",
                    "args": list(args),
                    "model": model_period(rec["timing"]),
                }
            )
            cases.append(rec)

    # Unique timing profiles per entry (stub should not change write trace).
    profiles = OrderedDict()
    for rec in cases:
        if rec["stub"] != "0x00":
            continue
        key = json.dumps(rec["timing"], sort_keys=True)
        profiles.setdefault(key, []).append(rec["name"])

    summary = {
        "stock_sha256": digest,
        "read_stubs": [f"0x{x:02X}" for x in READ_STUBS],
        "cases_total": len(cases),
        "unique_timing_profiles": [
            {
                "timing": json.loads(k),
                "model": next(
                    r["model"]
                    for r in cases
                    if r["stub"] == "0x00"
                    and json.dumps(r["timing"], sort_keys=True) == k
                ),
                "entries": v,
            }
            for k, v in profiles.items()
        ],
        "bracket_span_summary": {
            "all_cases_two_writes": all(
                "open_bit0" in (r["bracket"] or {}) for r in cases
            ),
            "all_open_0x41_close_0x40": all(
                (r["bracket"] or {}).get("open_value") == "0x41"
                and (r["bracket"] or {}).get("close_value") == "0x40"
                for r in cases
            ),
            "pages_written_inside_bracket": sorted(
                {
                    p
                    for r in cases
                    for p in (r["bracket"] or {}).get("pages_between", [])
                }
            ),
            "bank7_regs_outside_bracket": sorted(
                {
                    w["reg"]
                    for r in cases
                    for w in (r["bracket"] or {}).get(
                        "all_bank7_writes_outside_bracket", []
                    )
                }
            ),
        },
        "motion_sync_write_cases": sum(
            1 for r in cases if r["motion_sync_0D48_writes"]
        ),
        "motion_sync_values": sorted(
            {v for r in cases for v in r["motion_sync_0D48_writes"]}
        ),
        "rest_0040_write_cases": sum(1 for r in cases if r["rest_0040_writes"]),
        "rest_0040_values": sorted(
            {v for r in cases for v in r["rest_0040_writes"]}
        ),
        "frame_reg_0153_read_cases": sum(
            1 for r in cases if r["frame_reg_0153_reads"]
        ),
        "bank7_0740_read_cases": sum(
            1 for r in cases if r["bank7_0740_reads"]
        ),
        "bank7_0742_read_cases": sum(
            1 for r in cases if r["bank7_0742_reads"]
        ),
        "notes": [
            "Stock ORCUS writes 07:40.bit0 only as a 0x41 -> 0x40 configuration bracket.",
            "No per-frame 07:40 write, no 07:40/07:42 read, no 01:53 read in these 84 scripts.",
            "The PAW3955 U/slow/fast period model is third-party and model-only; ORCUS coefficients are unmeasured.",
            "Reads are stubbed; this is an offline SPI write trace, not a sensor measurement.",
        ],
    }
    out = {"summary": summary, "cases": cases}
    (HERE / "evidence" / "sensor_stock_audit.json").write_text(
        json.dumps(out, indent=2), encoding="utf8"
    )
    print(json.dumps(summary, indent=2))
    return out


if __name__ == "__main__":
    main()
