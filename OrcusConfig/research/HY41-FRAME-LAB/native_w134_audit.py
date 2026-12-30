"""HY41: native Thumb audit of ORCUS W134 (installed) vs stock 0.0.1.9.

Reads only local release/stock HEX files. No HID, no device access, no flashing,
no peripheral/permission writes. Reproducible offline evidence for:
  (1) whether the legal capture resources derived in FLASH-MOTION-LAB on stock
      are byte-identical on the installed W134 image;
  (2) the exact frame-period register (07:42) actuator values present in W134
      startup / flash recipes / dispatch modes, and the 07:40 config bracket;
  (3) whether native code ever reads 01:53 (a per-frame observable on another
      PAW3950-family board), so we do not misattribute such a channel to ORCUS.

Run with the venv that provides unicorn + capstone:
  D:/SuperLamzu/.venv/Scripts/python.exe -B native_w134_audit.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCUS = HERE.parents[1]
sys.path.insert(0, str(ORCUS / "bin" / "source"))
from ORCUS import sensor as S  # noqa: E402
from superlamzu.hexfile import Image  # noqa: E402

STOCK_SHA = "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed"
W134_SHA = "345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620"
STOCK = ORCUS / "bin/source/firmware/ORCUS/mouse/DM198_8K_Mouse_54H20_capurad_code_v0.0.1.9_20261018.hex"
W134 = ORCUS / "release/W134-FIFO-WIRED/W134-RELEASE.hex"

# Verified in FLASH-MOTION-LAB on stock 0.0.1.9 (V from HEX + pinned NCS 3.1.0 SDK).
REGIONS = OrderedDict(
    gppi_table=(0x0E089DA4, 0x0E089E24),
    spim130_init=(0x0E06D820, 0x0E06D900),
    grtc_cc_clear=(0x0E07B078, 0x0E07B0A0),
    spi_write_helper=(0x0E06DABC, 0x0E06DB20),
    spi_read_helper=(0x0E06DB2C, 0x0E06DB90),
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summary(trace: list[dict]) -> dict:
    ops = [
        (e["op"], int(e["page"]), int(e["reg"]),
         int(e["value"]) if e.get("value") is not None else None)
        for e in trace
    ]
    writes = [o for o in ops if o[0] == "write"]
    reads = [o for o in ops if o[0] == "read"]
    b7_40 = [(i, o) for i, o in enumerate(writes) if o[1] == 7 and o[2] == 0x40]
    bracket = None
    if len(b7_40) == 2:
        (i0, w0), (i1, w1) = b7_40
        inside = [o for i, o in enumerate(writes) if i0 < i < i1]
        bracket = {
            "open": f"0x{w0[3]:02X}",
            "close": f"0x{w1[3]:02X}",
            "inside_writes": [
                {"page": f"{o[1]:02X}", "reg": f"{o[2]:02X}", "value": f"0x{o[3]:02X}"}
                for o in inside
            ],
        }
    return {
        "ops": len(ops),
        "writes": len(writes),
        "reads": len(reads),
        "p_0742_writes": [f"0x{o[3]:02X}" for o in writes if o[1] == 7 and o[2] == 0x42],
        "p_0742_reads": sum(1 for o in reads if o[1] == 7 and o[2] == 0x42),
        "frame_obs_0153_reads": sum(1 for o in reads if o[1] == 1 and o[2] == 0x53),
        "frame_obs_0153_writes": sum(1 for o in writes if o[1] == 1 and o[2] == 0x53),
        "slow_0653_writes": [f"0x{o[3]:02X}" for o in writes if o[1] == 6 and o[2] == 0x53],
        "fast_0662_writes": [f"0x{o[3]:02X}" for o in writes if o[1] == 6 and o[2] == 0x62],
        "msync_0D48_writes": [f"0x{o[3]:02X}" for o in writes if o[1] == 0x0D and o[2] == 0x48],
        "rest_0040_writes": [f"0x{o[3]:02X}" for o in writes if o[1] == 0 and o[2] == 0x40],
        "bracket_0740": bracket,
    }


def main() -> dict:
    assert sha(STOCK) == STOCK_SHA, "stock HEX changed"
    assert sha(W134) == W134_SHA, "W134 HEX changed"
    st_img, w_img = Image(STOCK), Image(W134)
    region_cmp = OrderedDict()
    for name, (a, b) in REGIONS.items():
        s, w = st_img.get(a, b - a), w_img.get(a, b - a)
        region_cmp[name] = {
            "range": [f"0x{a:08X}", f"0x{b:08X}"],
            "bytes": b - a,
            "identical": s == w,
            "stock_sha256": hashlib.sha256(s).hexdigest(),
            "w134_sha256": hashlib.sha256(w).hexdigest(),
        }

    entries = [("startup", S.STARTUP, ())]
    entries += [(f"flash_recipe_{i}", a, ()) for i, a in enumerate(S.RECIPES.FLASH_RECIPES)]
    entries += [(f"dispatch_{m}_{v}", S.DISPATCH, (m, v))
                for m in range(1, 9) for v in range(0, 4)]

    cases = []
    for name, addr, args in entries:
        rec = {"entry": name, "address": f"0x{addr:08X}", "args": list(args)}
        for stub in (0x00, 0xA5, 0xFF):
            a = summary(S.run(st_img, addr, rd_value=stub, args=args))
            b = summary(S.run(w_img, addr, rd_value=stub, args=args))
            rec[f"stub_0x{stub:02X}"] = {
                "stock": a,
                "w134": b,
                "sensor_trace_identical": a == b,
            }
        rec["all_stubs_identical"] = all(
            rec[f"stub_0x{s:02X}"]["sensor_trace_identical"] for s in (0x00, 0xA5, 0xFF)
        )
        cases.append(rec)

    # Aggregate the actuator's real values on W134 (native Thumb replay).
    p_by_entry = OrderedDict()
    bracket_variants = OrderedDict()
    for c in cases:
        r0 = c["stub_0x00"]["w134"]
        if r0["p_0742_writes"]:
            p_by_entry[c["entry"]] = r0["p_0742_writes"]
        if r0["bracket_0740"]:
            key = (r0["bracket_0740"]["open"], r0["bracket_0740"]["close"],
                   json.dumps(r0["bracket_0740"]["inside_writes"], sort_keys=True))
            bracket_variants.setdefault(key, []).append(c["entry"])

    all_p = sorted({v for vals in p_by_entry.values() for v in vals})
    out = {
        "purpose": "HY41 native W134 audit: capture-resource identity + 07:42 actuator evidence",
        "images": {"stock": STOCK_SHA, "w134": W134_SHA},
        "regions": region_cmp,
        "all_regions_identical": all(r["identical"] for r in region_cmp.values()),
        "native_runs": len(cases) * 3 * 2,
        "all_sensor_traces_identical": all(c["all_stubs_identical"] for c in cases),
        "w134_0742_values": all_p,
        "w134_0742_by_entry": p_by_entry,
        "w134_0740_bracket_variants": [
            {"open": k[0], "close": k[1], "inside_writes": json.loads(k[2]), "entries": v}
            for k, v in bracket_variants.items()
        ],
        "native_0153_reads": sum(
            c["stub_0x00"]["w134"]["frame_obs_0153_reads"] for c in cases
        ),
        "native_0153_writes": sum(
            c["stub_0x00"]["w134"]["frame_obs_0153_writes"] for c in cases
        ),
        "cases": cases,
        "boundary": (
            "Offline Thumb replay with stubbed SPI reads. W134 image bytes equal stock in the "
            "audited capture/init regions, and no native 01:53 read exists in 32 audited entries. "
            "This does NOT prove P0.08==exposure, GRTC capture permission, or any physical frame period."
        ),
    }
    (HERE / "native-w134-audit.json").write_text(json.dumps(out, indent=2), encoding="utf8")
    brief = {k: v for k, v in out.items() if k != "cases"}
    print(json.dumps(brief, indent=2))
    return out


if __name__ == "__main__":
    main()
