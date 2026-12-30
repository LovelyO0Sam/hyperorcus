"""Static gate audit for the single-channel fan-out to TIMER133 (OFFLINE).

Reads only:
  * stock ORCUS HEX (aligned literal scan for TIMER133/DPPIC134 bases)
  * FLASH-MOTION-LAB/evidence/gppi_routes.json (already derived GPPI records/E2 masks)
  * pinned SDK dtsi/header files in FLASH-MOTION-LAB/sdk and bin/nrf54h20_types.h
No device access, no writes.  Live PPIB/SPU/CHEN permissions stay U.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCUS_ROOT = HERE.parents[1]
FLASH = ORCUS_ROOT / "research" / "FLASH-MOTION-LAB"
sys.path.insert(0, str(FLASH))
from hexmap import Image  # noqa: E402

STOCK_SHA = "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed"


def main() -> dict:
    im = Image()
    if im.sha256 != STOCK_SHA:
        raise SystemExit("stock SHA mismatch")

    routes = json.loads((FLASH / "evidence" / "gppi_routes.json").read_text(encoding="utf8"))
    rec = routes["records"]
    e2 = routes["e2_live_cross_check"]

    dtsi = (FLASH / "sdk" / "nrf54h20.dtsi").read_text(encoding="utf8")
    timer133 = {}
    m = re.search(r"timer133:\s*timer@9b3000\s*\{(.*?)\};", dtsi, re.S)
    if m:
        body = m.group(1)
        for key, pat in (
            ("reg", r"reg\s*=\s*<([^>]+)>"),
            ("cc_num", r"cc-num\s*=\s*<([^>]+)>"),
            ("interrupts", r"interrupts\s*=\s*<([^>]+)>"),
            ("max_bit_width", r"max-bit-width\s*=\s*<([^>]+)>"),
        ):
            mm = re.search(pat, body)
            timer133[key] = mm.group(1).strip() if mm else None

    types = (ORCUS_ROOT / "bin" / "nrf54h20_types.h").read_text(encoding="utf8", errors="ignore")
    def field_offset(struct_marker: str, field: str) -> str | None:
        start = types.find(struct_marker)
        if start < 0:
            return None
        end = types.find("}", start)
        seg = types[start:end]
        mm = re.search(rf"{re.escape(field)}\s*;\s*/\*!< \(@ (0x[0-9A-Fa-f]+)\)", seg)
        return mm.group(1) if mm else None

    offsets = {
        "TIMER_TASKS_COUNT": field_offset("TIMER Structure", "TASKS_COUNT"),
        "TIMER_TASKS_CLEAR": field_offset("TIMER Structure", "TASKS_CLEAR"),
        "TIMER_TASKS_CAPTURE": field_offset("TIMER Structure", "TASKS_CAPTURE[8]"),
        "TIMER_SUBSCRIBE_COUNT": field_offset("TIMER Structure", "SUBSCRIBE_COUNT"),
        "TIMER_MODE": field_offset("TIMER Structure", "MODE"),
        "TIMER_BITMODE": field_offset("TIMER Structure", "BITMODE"),
        "TIMER_PRESCALER": field_offset("TIMER Structure", "PRESCALER"),
        "TIMER_CC": field_offset("TIMER Structure", "CC[8]"),
        "DPPIC_CHEN": field_offset("DPPIC Structure", "CHEN"),
        "DPPIC_CHENSET": field_offset("DPPIC Structure", "CHENSET"),
        "GRTC_SUBSCRIBE_CAPTURE": field_offset("GRTC Structure", "SUBSCRIBE_CAPTURE[16]"),
    }

    summary = {
        "stock_sha256": im.sha256,
        "model_only": False,
        "offline_static_only": True,
        "mmio_accesses": 0,
        "records": {
            "DPPIC130": rec["DPPIC130"],
            "DPPIC132": rec["DPPIC132"],
            "DPPIC134": rec["DPPIC134"],
        },
        "e2_live_masks": e2,
        "checks": {
            "dppic134_sub_mask_allows_ch3": int(rec["DPPIC134"]["dppi_sub_channels_mask"], 16) & 0x08 != 0,
            "dppic134_pub_mask_is_0x05": rec["DPPIC134"]["dppi_pub_channels_mask"] == "0x5",
            "dppic134_sw_mask_bit3_free": bool(e2["DPPIC134"] & 0x08),
            "dppic130_sw_mask_bit3_free": bool(e2["DPPIC130"] & 0x08),
            "dppic132_sw_mask_bit3_free": bool(e2["DPPIC132"] & 0x08),
            "grtc_free_has_cc7_13_14": (e2["GRTC_FREE"] & 0x6080) == 0x6080,
        },
        "literal_hits": {
            "timer133_base_0x5F9B3000": [hex(a) for a in im.find_u32(0x5F9B3000)],
            "timer132_base_0x5F9B2000": [hex(a) for a in im.find_u32(0x5F9B2000)],
            "dppic134_base_0x5F9B1000": [hex(a) for a in im.find_u32(0x5F9B1000)],
            "note": "Aligned literal hits only; absence does not prove TIMER133 unused (dynamic/pointer/other-core use not excluded).",
        },
        "timer133_dtsi": timer133,
        "register_offsets": offsets,
        "live_gates_still_U": [
            "DPPIC134 CHEN bit3 current value and CPURAD write permission",
            "PPIB 130->134 direction/channel authorization in UICR.PERIPHCONF/SPU",
            "TIMER133 SPU ownership, clock/power and idle state",
            "DPPIC134 channel 3 SPU permission",
            "P0.08 MOTION electrical identity and per-frame semantics",
        ],
        "precedent": {
            "source": "Hyperdrako dev mouse_motion.c hc_wire()",
            "topology": "GPIOTE130 PUBLISH_IN ch3 -> DPPIC130 CHENSET 8 -> PPIB -> DPPIC134 CHENSET 8 -> TIMER132 SUBSCRIBE_CAPTURE[4]=0x80000003",
            "note": "Same MCU family, different board; PPIB channel numbers are board-specific.",
        },
    }
    out = HERE / "evidence" / "fanout_gate_audit.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf8")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    main()
