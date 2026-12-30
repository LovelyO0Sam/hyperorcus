"""Compare ORCUS-Pulse pulse-summary.csv rows for A/B/C capture groups.

The CSV is appended by OrcusH20Config 1.15 after each 12-second wired capture.
Only valid rows (valid=1) are used for medians. This script is offline and
does not prove exposure; it only compares host cadence signatures.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

NUM = ("flags", "high_dpi", "profile", "stage", "cpi_x", "cpi_y", "windows",
       "events", "cv", "p3", "p4", "reads", "decoded", "callbacks", "errors",
       "split", "recovery", "lift", "drops", "valid")


def load(path):
    rows = []
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            if not row or not row.get("group"):
                continue
            try:
                parsed = {k: (int(row[k]) if k not in ("cv", "p3", "p4") else float(row[k])) for k in NUM}
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"bad row {line}: {exc}") from exc
            parsed["group"] = row["group"].strip()
            parsed["mode"] = row.get("mode", "").strip()
            if "schema" in row:
                parsed.update(schema=row["schema"], motion_sync=row["motion_sync"])
                for field in ("band3", "band4", "k3", "k4"):
                    parsed[field] = float(row[field])
            rows.append(parsed)
    return rows


def comparisons(rows):
    """Keep acquisition order. Never bridge a rejected capture."""
    for start in range(len(rows) - 3):
        block = rows[start:start + 4]
        if [r["group"] for r in block] != list("ACCA"):
            continue
        first = block[0]
        mode = first["mode"]
        if mode not in ("base", "10000fps"):
            continue
        period = "3" if mode == "base" else "4"
        band = "band" + period
        fields = ("mode", "motion_sync", "high_dpi", "profile", "stage", "cpi_x", "cpi_y")
        if any(r.get("schema") != "022A" or r["motion_sync"] not in ("0", "1")
               or r["valid"] != 1 or r["windows"] < 20
               or r["flags"] != (first["flags"] & ~1) + int(r["group"] == "C")
               or bool(r["flags"] & 2) != (mode != "base")
               or any(r[k] != first[k] for k in fields)
               or not math.isfinite(r[band]) or not 0 <= r[band] <= 2
               for r in block):
            continue
        a = max(block[0][band], block[3][band])
        c = min(block[1][band], block[2][band])
        yield dict(first_csv_line=start+2, mode=mode, band=band, max_A=a, min_C=c,
                   separation=c-a, bins=[r["k"+period] for r in block])


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        if r["valid"] != 1:
            continue
        key = (r["mode"], r["flags"] & ~1, r["high_dpi"], r["profile"], r["stage"],
               r["cpi_x"], r["cpi_y"], r.get("schema", "?"), r.get("motion_sync", "?"))
        groups[key].append(r)
    out = []
    for key, members in sorted(groups.items()):
        by = {}
        for g in ("A", "B", "C"):
            gs = [m for m in members if m["group"] == g]
            if not gs:
                continue
            by[g] = {
                "rows": len(gs),
                "windows": int(statistics.median(m["windows"] for m in gs)),
                "p3": statistics.median(m["p3"] for m in gs),
                "p4": statistics.median(m["p4"] for m in gs),
                "cv": statistics.median(m["cv"] for m in gs),
                "events": int(statistics.median(m["events"] for m in gs)),
            }
        out.append({"key": dict(zip(("mode", "flags_no_group", "high_dpi", "profile", "stage", "cpi_x", "cpi_y", "schema", "motion_sync"), key)),
                    "groups": by})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    folder = Path.home() / "Documents" / "ORCUS-Pulse"
    spectrum = folder / "pulse-spectrum.csv"
    ap.add_argument("csv", nargs="?", default=spectrum if spectrum.exists() else folder / "pulse-summary.csv")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = load(a.csv)
    summary = summarize(rows)
    blocks = list(comparisons(rows))
    if a.json:
        print(json.dumps({"rows": len(rows), "conditions": summary, "ACCA": blocks}, ensure_ascii=False, indent=2))
        return 0
    print(f"rows={len(rows)} valid={sum(1 for r in rows if r['valid'])} conditions={len(summary)}")
    if rows and "schema" in rows[0]:
        print(f"matched W230 ACCA blocks={len(blocks)}")
        for block in blocks:
            print("line {first_csv_line} {mode} {band}: max(A)={max_A:.4f} "
                  "min(C)={min_C:.4f} min(C)-max(A)={separation:+.4f} k={bins}".format(**block))
    for item in summary:
        k = item["key"]
        print(f"\n[{k['mode']}] flags_no_group={k['flags_no_group']} high_dpi={k['high_dpi']} "
              f"schema={k['schema']} MS={k['motion_sync']} profile={k['profile']} stage={k['stage']} cpi={k['cpi_x']}/{k['cpi_y']}")
        for g in ("A", "B", "C"):
            if g not in item["groups"]:
                continue
            v = item["groups"][g]
            print(f"  {g}: rows={v['rows']} windows={v['windows']} events={v['events']} "
                  f"p3={v['p3']:.4f} p4={v['p4']:.4f} cv={v['cv']:.4f}")
        by = item["groups"]
        if "A" in by and "C" in by:
            d3 = by["A"]["p3"] - by["C"]["p3"]
            d4 = by["A"]["p4"] - by["C"]["p4"]
            print(f"  A-C median delta: p3={d3:+.4f} p4={d4:+.4f} "
                  f"(positive means A has more of that beat)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
