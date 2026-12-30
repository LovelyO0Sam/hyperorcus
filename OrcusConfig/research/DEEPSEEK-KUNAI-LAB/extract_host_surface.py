#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract only public, host-side evidence from the captured Kunai settings page.

The HTML is a single-file browser application.  This script does not execute
it, does not open WebHID, and does not modify it.  It records exact line
locations for firmware/update-route comments, release notes, and the public
diagnostic controls relevant to exposure and timing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_HTML = HERE.parents[1] / "kunai-firmware" / "kunai-settings-index.html"
DEFAULT_OUTPUT = HERE / "evidence" / "host_surface.json"
ANALYSIS_DATE = "2026-12-28"
EXPECTED_HTML_SHA256 = "491940fc9be423881cc1ef16cb51861fe95eefbe468227bbe6aad74be0f78ec7"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    blob = args.html.read_bytes()
    text = blob.decode("utf-8")
    lines = text.splitlines()
    digest = sha256_bytes(blob)

    def line_at(needle: str, start: int = 1) -> dict:
        for number in range(max(1, start), len(lines) + 1):
            if needle in lines[number - 1]:
                value = lines[number - 1].strip()
                if len(value) > 700:
                    value = value[:700] + " ...[clipped]"
                return {"line": number, "text": value}
        raise AssertionError(f"missing expected host text: {needle!r}")

    def lines_between(start: int, end: int) -> list[dict]:
        return [
            {"line": number, "text": lines[number - 1].strip()[:700]}
            for number in range(start, end + 1)
        ]

    meta_version = re.search(
        r'<meta name="kunai-product-version" content="([^"]+)">', text)
    meta_build = re.search(
        r'<meta name="kunai-build-id" content="([^"]+)">', text)
    assert meta_version and meta_build

    # FirmwareNews is a plain JavaScript literal of arrays of string pairs.
    news_start = text.index("const FirmwareNews = [")
    news_end = text.index("];", news_start)
    news_block = text[news_start:news_end]
    news: list[dict] = []
    for row_match in re.finditer(
            r'\{ version: "([^"]+)", items: \[(.*?)\]\s*\}',
            news_block, flags=re.S):
        version, body = row_match.groups()
        items = []
        for en_raw, zh_raw in re.findall(
                r'\["((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)"\]', body):
            items.append({
                "en": json.loads('"' + en_raw + '"'),
                "zh": json.loads('"' + zh_raw + '"'),
            })
        news.append({
            "version": version,
            "line": text.count("\n", 0, news_start + row_match.start()) + 1,
            "items": items,
        })
    assert news, "FirmwareNews parse produced no rows"

    # Exact public evidence for the update path.  The update body is not decoded.
    update_route = {
        "header_comment": line_at("sends stored bytes as they are"),
        "comusb_header_gate": line_at('"ComUsbUpgradeFile"'),
        "nordic_payload_comment": line_at("A Nordic package as the vendor engine sends it"),
        "nordic_payload_send": line_at("function nordicFrames"),
        "nordic_b1_copy": line_at("pkg.subarray(0x2000 + off"),
        "chip_transfer_comment": line_at("A USB chip transfer file"),
        "chip_frame_send": line_at("function cxFrames"),
        "signed_manifest_comment": line_at("A signed part: its first 256 bytes"),
        "signed_manifest_parser": line_at("function manifestOf"),
        "signed_manifest_verification_owner": line_at("the loaders check the signature"),
        "signed_body_upload": line_at("file.subarray(256 + off"),
        "signed_public_fields_comment": line_at("A manifest's public fields"),
        "host_decodes_update_body": False,
        "interpretation": (
            "The page checks lengths and SHA-256, parses plaintext headers/public manifest "
            "fields, and sends stored bytes unchanged to the loader. It does not contain a "
            "firmware decryption or analysis implementation."
        ),
    }

    sensor_view = {
        "protocol_comment": line_at("Sensor View: the mouse on its cable, command 0x12, tag 0xEE"),
        "open_status_frame_ops": line_at("const SensorViewOp ="),
        "legacy_status_exposure_decode": line_at("exposure: reply[9] | reply[10] << 8"),
        "ksc3_status_exposure_decode": line_at("exposure: payload[5] | payload[6] << 8"),
        "exposure_display_scale_note": lines_between(6724, 6728),
        "ui_scale_min": line_at("const SensorViewShutterEmpty = 90;"),
        "ui_scale_max": line_at("const SensorViewShutterFull = 1800;"),
        "aggregation_comment": lines_between(7074, 7079),
        "status_add_rules": line_at("if (this.done || ms <= 0 || figures.moved === 0"),
        "status_update": line_at("if (figures.exposure !== 0) { this.shutter"),
        "fast_shutter_hint_en": line_at("Shorter exposure on each frame reduces motion blur"),
        "fast_shutter_hint_zh": line_at("缩短每帧的曝光时间，减少运动模糊"),
        "fast_shutter_field": line_at("const QuickReadField = 31"),
        "observed_public_exposure_fields": [
            "detailLow", "detail", "detailHigh", "exposure", "lifted", "moved",
        ],
        "frame_id_or_timestamp_in_status_fields": False,
        "is_control_loop_feedback": False,
        "interpretation": (
            "Sensor View exposes a 16-bit exposure number as one of several status figures. "
            "The captured host comment says a Status covers the reads since the previous "
            "Status and that, with no picture capture, the mouse reads about once per "
            "millisecond. The host tracks low/high/time-weighted means for a diagnostic "
            "reading. It does not receive a per-frame timestamp, phase error, control "
            "correction, SPI schedule, or stall-recovery event from this interface."
        ),
    }

    recovery_files = {
        "comment": lines_between(9749, 9751),
        "validator": line_at("const recFiles = r.recovery_files"),
        "meaning_confirmed_by_host": (
            "These are full signed firmware images offered for update/repair when a chip "
            "sits in a recovery loader with a supported-newer manifest. They are not a "
            "runtime SensorLock stop-frame recovery log or algorithm."
        ),
    }

    # Keyword scan is deliberately limited to exact technical phrases.  It
    # records occurrence locations and does not claim that absence proves a
    # negative about code that is not shipped in this HTML.
    terms = [
        "SensorLock", "PAW3955", "PAW3950", "PAW NEXT I", "exposure feedback",
        "per-frame", "phase error", "phase-error", "SPI timing",
        "SPI read timing", "stop-frame", "frame stop", "sensor stall",
        "stall recovery", "exposure", "fast shutter",
    ]
    keyword_scan = {}
    for term in terms:
        positions = [m.start() for m in re.finditer(re.escape(term), text, flags=re.I)]
        matched_lines = sorted({text.count("\n", 0, pos) + 1 for pos in positions})
        keyword_scan[term] = {"occurrences": len(positions), "lines": matched_lines}

    sensorlock_lines = keyword_scan["SensorLock"]["lines"]
    news_lines = {row["line"] for row in news}
    sensorlock_only_in_news = bool(sensorlock_lines) and all(
        any(abs(line - news_line) <= 2 for news_line in news_lines)
        for line in sensorlock_lines
    )

    result = {
        "schema_version": 1,
        "analysis_date": ANALYSIS_DATE,
        "source": {
            "path": "OrcusConfig/kunai-firmware/kunai-settings-index.html",
            "bytes": len(blob),
            "lines": len(lines),
            "sha256": digest,
            "matches_expected_snapshot": digest == EXPECTED_HTML_SHA256,
            "product_version_meta": {"value": meta_version.group(1),
                                     "line": text.count("\n", 0, meta_version.start()) + 1},
            "build_id_meta": {"value": meta_build.group(1),
                              "line": text.count("\n", 0, meta_build.start()) + 1},
        },
        "update_route": update_route,
        "firmware_news": news,
        "sensor_view": sensor_view,
        "update_recovery_files": recovery_files,
        "keyword_scan_case_insensitive": keyword_scan,
        "derived_observations": {
            "explicit_sensorlock_mentions_only_in_release_news": sensorlock_only_in_news,
            "sensorlock_mentions_all_lines": sensorlock_lines,
            "host_has_public_sensorlock_setting_or_control": False,
            "host_has_public_exposure_status_value": True,
            "host_exposure_status_is_explicitly_per_frame_feedback": False,
            "host_has_public_sensor_spi_schedule": False,
            "host_has_public_runtime_stop_frame_recovery": False,
            "limitations": (
                "The host page is not the MCU firmware. Absence in this page only says that "
                "the public host surface does not disclose or control these mechanisms; it "
                "does not prove what the protected firmware does internally."
            ),
        },
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
    print(f"wrote {args.output}")
    print("SensorLock lines:", sensorlock_lines, "only release news:", sensorlock_only_in_news)
    print("exposure keyword lines:", keyword_scan["exposure"]["lines"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
