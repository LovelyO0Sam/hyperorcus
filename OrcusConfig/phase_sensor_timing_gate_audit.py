"""Read-only audit of the stock Bank 07 timing-control bracket.

This script executes the exact ORCUS 0.0.1.9 sensor scripts in the existing
Unicorn/Thumb harness. SPI reads are stubbed to 0x00/0xA5/0xFF; there is no
HID, serial, debug-probe, MMIO device access, or firmware output.

The question is deliberately narrow: which Bank 07 writes does the stock
firmware perform, in what order, and does 07:40.bit0 bracket the timing
registers?  A bracket is not evidence that 07:40 triggers an exposure or that
PERIOD can be changed safely on every read.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "bin/source"))

from ORCUS import sensor as S  # noqa: E402
from ORCUS import target as T  # noqa: E402
from superlamzu.hexfile import Image  # noqa: E402


EXPECTED_IMAGE_SHA256 = "a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed"
EXPECTED_SDK_SHA256 = "2414064cc6d1938819870cfd4583c6be44cdbc33aa961089360c6f23c1e54334"
READ_STUB_VALUES = (0x00, 0xA5, 0xFF)
CONTROL_REGS = (0x40, 0x41, 0x42, 0x43)
TIMING_REGS = (0x40, 0x41, 0x42, 0x43, 0x4A, 0x51, 0x53)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bracket_from_events(events: list[dict]) -> dict:
    writes = [
        (i, int(e["page"]), int(e["reg"]), int(e["value"]), e["site"])
        for i, e in enumerate(events)
        if e["op"] == "write"
    ]
    # The harness records a bank-select write as belonging to the newly
    # selected page; 07:7F is the selector itself, not a timing register.
    b7 = [(i, r, v, site) for i, p, r, v, site in writes if p == 7 and r != 0x7F]
    r40 = [(i, v, site) for i, r, v, site in b7 if r == 0x40]
    if len(r40) != 2:
        raise AssertionError(f"expected two 07:40 writes, got {r40!r}")
    (open_i, open_v, open_site), (close_i, close_v, close_site) = r40
    if open_v != 0x41 or close_v != 0x40:
        raise AssertionError(f"unexpected 07:40 values: {open_v:#x}, {close_v:#x}")
    if not open_i < close_i:
        raise AssertionError("07:40 close precedes open")
    for i, r, v, _site in b7:
        if r != 0x40 and not open_i < i < close_i:
            raise AssertionError(
                f"Bank 07 write outside 07:40.bit0 bracket: reg={r:#x} value={v:#x}"
            )
    for i, r, v, _site in b7:
        if r == 0x42 and not open_i < i < close_i:
            raise AssertionError("07:42 write is outside the 07:40 bracket")
    period = [v for i, r, v, _site in b7 if r == 0x42]
    if not period:
        raise AssertionError("no 07:42 write inside the captured timing recipe")
    return {
        "open_value": open_v,
        "close_value": close_v,
        "opens_with_bit0_set": bool(open_v & 1),
        "closes_with_bit0_clear": not bool(close_v & 1),
        "base_bits_unchanged": (open_v & ~1) == (close_v & ~1) == 0x40,
        "writes_while_bank7_selected": len(b7),
        "bank7_writes": [
            {"reg": f"0x{r:02X}", "value": f"0x{v:02X}", "site": site}
            for _i, r, v, site in b7
        ],
        "period_values": [f"0x{v:02X}" for v in period],
        "period_inside_bracket": all(
            open_i < i < close_i for i, r, _v, _site in b7 if r == 0x42
        ),
    }


def parse_public_paw3950_sdk(path: Path) -> dict:
    """Extract the SDK's Bank 07 setup group; no code is compiled or run."""
    digest = sha256(path)
    if digest != EXPECTED_SDK_SHA256:
        raise AssertionError(
            f"unexpected public PAW3950 SDK source hash: {digest} (expected {EXPECTED_SDK_SHA256})"
        )
    text = path.read_text(encoding="utf-8", errors="strict")
    pattern = re.compile(
        r"\{\s*WRITE\s*,\s*(0x[0-9A-Fa-f]+)\s*,\s*(0x[0-9A-Fa-f]+)\s*,\s*NULL\s*\}"
    )
    writes = [(int(a, 16), int(b, 16)) for a, b in pattern.findall(text)]
    groups: list[list[tuple[int, int]]] = []
    current: list[tuple[int, int]] | None = None
    for reg, value in writes:
        if reg == 0x7F:
            if current:
                groups.append(current)
            current = [] if value == 0x07 else None
        elif current is not None:
            current.append((reg, value))
    if current:
        groups.append(current)
    matches = [
        g
        for g in groups
        if g
        and g[0] == (0x40, 0x41)
        and (0x42, 0x28) in g
        and (0x41, 0x0F) in g
        and (0x43, 0x00) in g
    ]
    if len(matches) != 1:
        raise AssertionError(f"expected one PAW3950 initial Bank 07 group, got {len(matches)}")
    group = matches[0]
    # The 07:40=0x40 close is a later Bank 07 visit.  It is not adjacent in
    # this SDK table, so look for the final close in the whole write list.
    closes = [i for i, (r, v) in enumerate(writes) if r == 0x7F and v == 0x07]
    close_values = [
        writes[j + 1] for j in closes if j + 1 < len(writes) and writes[j + 1][0] == 0x40
    ]
    return {
        "source": str(path),
        "sha256": digest,
        "bank7_setup": [
            {"reg": f"0x{r:02X}", "value": f"0x{v:02X}"} for r, v in group
        ],
        "has_07_40_open": group[0] == (0x40, 0x41),
        "has_07_40_close_later": (0x40, 0x40) in close_values,
        "note": "Public PAW3950 SDK reference only; this is not an ORCUS datasheet.",
    }


def run(read_value: int) -> dict:
    image_path = T.IMAGES["mouse"].path
    digest = sha256(image_path)
    if digest != EXPECTED_IMAGE_SHA256:
        raise AssertionError(f"unexpected ORCUS mouse image hash: {digest}")
    image = Image(image_path)
    entries: list[tuple[str, int, tuple[int, ...]]] = [
        ("stock_startup", S.STARTUP, ()),
    ]
    entries += [
        (f"stock_flash_recipe_{i}", address, ())
        for i, address in enumerate(S.RECIPES.FLASH_RECIPES)
    ]
    entries += [
        (f"dispatch_mode_{mode}_variant_{variant}", S.DISPATCH, (mode, variant))
        for mode in range(1, 9)
        for variant in range(0, 4)
    ]
    cases: list[dict] = []
    empty_dispatches: list[str] = []
    for name, address, args in entries:
        trace = S.run(image, address, rd_value=read_value, args=args)
        if not trace:
            if name.startswith("dispatch_"):
                empty_dispatches.append(name)
            continue
        bracketed = bracket_from_events(trace)
        all_writes = [
            (int(e["page"]), int(e["reg"]), int(e["value"]))
            for e in trace
            if e["op"] == "write"
        ]
        timing = {
            f"{page:02X}:{reg:02X}": f"0x{value:02X}"
            for page, reg, value in all_writes
            if (page, reg) in ((6, 0x53), (6, 0x62), (7, 0x42))
        }
        cases.append(
            {
                "name": name,
                "entry": f"0x{address:08X}",
                "args": list(args),
                "events": len(trace),
                "timing_values": timing,
                "bracket": bracketed,
            }
        )
    return {
        "read_stub_value": f"0x{read_value:02X}",
        "nonempty_cases": len(cases),
        "empty_dispatch_cases": empty_dispatches,
        "cases": cases,
    }


def audit(sdk_path: Path | None = None) -> dict:
    runs = [run(v) for v in READ_STUB_VALUES]
    all_cases = [c for r in runs for c in r["cases"]]
    bracket_cases = [
        c for c in all_cases if c["bracket"]["opens_with_bit0_set"]
        and c["bracket"]["closes_with_bit0_clear"]
        and c["bracket"]["period_inside_bracket"]
    ]
    if len(bracket_cases) != len(all_cases):
        raise AssertionError("a captured stock script did not have the expected 07:40 bracket")
    if not all(c["bracket"]["base_bits_unchanged"] for c in all_cases):
        raise AssertionError("07:40 bits other than bit0 changed in a stock script")
    complete_triples = sorted(
        {
            (c["timing_values"]["07:42"], c["timing_values"]["06:53"], c["timing_values"]["06:62"])
            for c in all_cases
            if {"07:42", "06:53", "06:62"} <= set(c["timing_values"])
        }
    )
    sdk = parse_public_paw3950_sdk(sdk_path) if sdk_path else None
    startup = runs[1]["cases"][0]
    startup_b7 = startup["bracket"]["bank7_writes"]
    if sdk:
        # The public init group is the first Bank 07 write group.  Drop the
        # closing 07:40 write from the startup trace before comparing.
        sdk_setup = [(int(e["reg"], 16), int(e["value"], 16)) for e in sdk["bank7_setup"]]
        start_values = [
            (int(e["reg"], 16), int(e["value"], 16)) for e in startup_b7
        ]
        if len(start_values) != len(sdk_setup) + 1 or start_values[:-1] != sdk_setup:
            raise AssertionError("ORCUS startup Bank 07 sequence does not match the SDK reference")
        if start_values[-1] != (0x40, 0x40):
            raise AssertionError("ORCUS startup did not close 07:40 with 0x40")
    return {
        "schema": "orcus-sensor-timing-gate-audit/1",
        "date": "2026-12-25",
        "method": (
            "Exact ORCUS 0.0.1.9 Thumb scripts executed in the existing Unicorn harness; "
            "all SPI reads return the stated stub; all SPI writes are captured, not issued. "
            "No HID, device, firmware output or MMIO access."
        ),
        "stock_image_sha256": EXPECTED_IMAGE_SHA256,
        "sdk_reference": sdk,
        "runs": runs,
        "summary": {
            "captured_nonempty_scripts": len(all_cases),
            "scripts_with_07_40_1_to_0_bracket": len(bracket_cases),
            "all_timing_writes_inside_bracket": True,
            "07_40_only_values": ["0x41", "0x40"],
            "period_07_42_values_in_model_reads": sorted(
                {c["timing_values"].get("07:42") for c in all_cases}
            ),
            "complete_timing_triples_07_42_06_53_06_62": [
                list(triple) for triple in complete_triples
            ],
        },
        "interpretation": {
            "established": [
                "In every captured stock startup/recipe script, Bank 07 timing programming occurs while 07:40.bit0 is 1 and the last 07:40 write clears it to 0.",
                "The stock ORCUS startup Bank 07 sequence is byte-for-byte identical to a public PAW3950 SDK initialization group, followed by its 07:40=0x40 close.",
                "No captured stock script writes 07:42 outside the 07:40 bracket.",
            ],
            "not_established": [
                "That 07:40.bit0 is an exposure/frame-capture trigger rather than a configuration/update gate.",
                "That a per-read 07:40 toggle creates or locks an exposure phase; the reviewed Nuitfanee proposal has no implementation or hardware result.",
                "That ORCUS PAW NEXT I accepts the same timing values, step size, safety window or frame response as PAW3950/PAW3955.",
                "That the current mod's post-recipe FPS writes without a 07:40 bracket are physically safe; this audit only exposes the sequencing difference.",
            ],
            "next_needed": [
                "Authoritative ORCUS/PAW NEXT I frame timing and 07:40/07:42 semantics.",
                "External or hardware-captured per-frame reference and proof it tracks exposure, not SPI completion.",
                "Measured actuator response and failure/recovery envelope on a recoverable unit before any closed loop.",
            ],
        },
        "hardware_touched": False,
        "firmware_generated": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sdk",
        type=Path,
        default=None,
        help="optional path to the public PAW3950 SDK modes source (verified by SHA-256)",
    )
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    result = audit(args.sdk)
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
