"""Offline test for pulse_compare.py; uses synthetic host capture summaries."""
import csv, tempfile
from pathlib import Path
from pulse_compare import load, summarize

HEADER = "timestamp,group,mode,flags,high_dpi,profile,stage,cpi_x,cpi_y,windows,events,cv,p3,p4,reads,decoded,callbacks,errors,split,recovery,lift,drops,valid".split(",")
BASE = dict(timestamp="t", mode="base", high_dpi=0, profile=1, stage=1,
            cpi_x=800, cpi_y=800, windows=30, events=3000, cv=0.01, p3=0.0,
            p4=0.0, reads=3100, decoded=3100, callbacks=3100, errors=0,
            split=0, recovery=0, lift=0, drops=0, valid=1)

with tempfile.TemporaryDirectory() as d:
    path = Path(d) / "pulse-summary.csv"
    rows = []
    for group, flags, p3, p4 in [("C", 1, 0.75, 0.0), ("A", 0, 0.0, 0.0),
                                 ("B", 1, 0.60, 0.0), ("A", 0, 0.0, 0.0),
                                 ("C", 1, 0.80, 0.0), ("A", 0, 0.0, 0.0)]:
        rows.append(dict(BASE, group=group, flags=flags, p3=p3, p4=p4))
    rows.append(dict(BASE, group="C", flags=1, p3=0.99, valid=0))
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader(); w.writerows(rows)
    loaded = load(path)
    assert len(loaded) == 7
    s = summarize(loaded)
    assert len(s) == 1 and s[0]["key"]["flags_no_group"] == 0
    by = s[0]["groups"]
    assert by["A"]["p3"] == 0.0 and abs(by["C"]["p3"] - 0.775) < 1e-12
    assert by["B"]["p3"] == 0.6 and by["C"]["rows"] == 2
print("PASS A/C/B summary grouping, invalid-row exclusion and median p3")

from pulse_compare import comparisons
block = [dict(BASE, group=g, flags=int(g=="C"), schema="022A", motion_sync="0",
              band3=b, k3=31, band4=0.0, k4=0) for g,b in zip("ACCA", (.03,.41,.39,.04))]
with tempfile.TemporaryDirectory() as d:
    path = Path(d) / "pulse-spectrum.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=block[0])
        w.writeheader()
        w.writerows(block)
    assert abs(list(comparisons(load(path)))[0]["separation"]-.35)<1e-9
for change in (dict(schema="0229"), dict(motion_sync="1"), dict(valid=0),
               dict(cpi_x=1600), dict(windows=19), dict(band3=float("nan"))):
    assert not list(comparisons([block[0], dict(block[1], **change), *block[2:]]))
fixed = [dict(r, mode="10000fps", flags=r["flags"]|2) for r in block]
assert list(comparisons(fixed))[0]["band"]=="band4"
print("PASS ordered spectrum ACCA, both recipes, mismatches and invalid captures")
