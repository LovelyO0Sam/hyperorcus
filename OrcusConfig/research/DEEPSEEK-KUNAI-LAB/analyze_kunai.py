#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only inventory and public-surface analysis of the Kunai update files.

This script deliberately does NOT decrypt, decompress-with-key, forge, verify
with a recovered key, or patch any firmware.  It only:

* hashes files and checks them against the publisher's own HTML/JSON tables;
* parses plaintext container headers and KSC3 public manifest fields;
* measures whether executable structure is visible in the stored payloads;
* writes deterministic evidence under this lab's evidence/ directory.

The encrypted/protected bodies are treated as opaque bytes.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import re
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_FIRMWARE = HERE.parents[1] / "kunai-firmware"
DEFAULT_OUTPUT = HERE / "evidence" / "firmware_inventory.json"
ANALYSIS_DATE = "2026-12-28"

HEADER_SIZE = 0x2D0
PAYLOAD_OFFSET = 0x2000
EXPECTED_SOURCE_SHA256 = {
    "kunai-settings-index.html": "491940fc9be423881cc1ef16cb51861fe95eefbe468227bbe6aad74be0f78ec7",
    "releases-manifest.json": "ec0ae3c061c104884bc274afa840aa145d2ae10e9f43cc5385df90a4383da3c4",
    "README.md": "763a8fdf79874819003be3277ad67d917e52a9cc6d7de4f6287192e5ea1f219d",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def le32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def be32(data: bytes, offset: int) -> int:
    return struct.unpack_from(">I", data, offset)[0]


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = collections.Counter(data)
    n = len(data)
    return -sum((v / n) * math.log2(v / n) for v in counts.values())


def printable_strings(data: bytes, minimum: int = 6) -> list[str]:
    return [m.group().decode("ascii") for m in
            re.finditer(rb"[\x20-\x7e]{%d,}" % minimum, data)]


def readable_strings(data: bytes) -> list[str]:
    """Same conservative heuristic as AtkConfig/analyze_atk.py.

    Random bytes occasionally produce 8-10 printable characters; this filter
    requires almost all text-like characters and several lowercase letters.
    It is an indicator, not by itself proof of encryption.
    """
    out: list[str] = []
    for text in printable_strings(data, 8):
        text_chars = sum(c.isalpha() or c in " _-./:%()" for c in text)
        if text_chars / len(text) > 0.9 and sum(c.islower() for c in text) >= 3:
            out.append(text)
    return out


def plausible_vector_tables(data: bytes, minimum_entries: int = 40) -> int:
    """Count ARM-style vector-table candidates in raw stored bytes.

    SP is accepted in an SRAM-like 0x2000_0000 range and the reset vector must
    point odd into the buffer.  A candidate also needs at least 40 plausible
    entries among words 2..63.  This is a surface sanity check only.
    """
    found = 0
    for off in range(0, len(data) - 256, 4):
        sp, reset = struct.unpack_from("<II", data, off)
        if not (0x20000000 <= sp <= 0x20080000 and sp % 4 == 0):
            continue
        if not (off <= reset < len(data) and (reset & 1) and (reset - 1) != 0xFF):
            continue
        plausible = 0
        for index in range(2, 64):
            word = struct.unpack_from("<I", data, off + 4 * index)[0]
            if (word == 0 or 0x20000000 <= word <= 0x20080000 or
                    (off <= word < len(data) and (word & 1))):
                plausible += 1
        if plausible >= minimum_entries:
            found += 1
    return found


def payload_stats(payload: bytes) -> dict:
    blocks = [payload[i:i + 16] for i in range(0, len(payload) - 15, 16)]
    block_counts = collections.Counter(blocks)
    readable = readable_strings(payload)
    return {
        "length": len(payload),
        "sha256": sha256_bytes(payload),
        "length_mod_16": len(payload) % 16,
        "entropy_bits_per_byte": round(entropy(payload), 6),
        "zero_bytes": payload.count(0),
        "zero_fraction": round(payload.count(0) / len(payload), 6) if payload else 0.0,
        "printable_runs_ge6": len(printable_strings(payload, 6)),
        "readable_ascii_strings_ge8": len(readable),
        "readable_ascii_samples": readable[:4],
        "blocks_16_total": len(blocks),
        "blocks_16_unique": len(block_counts),
        "top_16_block_count": block_counts.most_common(1)[0][1] if block_counts else 0,
        "plausible_arm_vector_tables": plausible_vector_tables(payload),
    }


def bcd16_to_text(value: int) -> str | None:
    """Convert the host's 0x9749 style version to "97.49"."""
    digits = [value >> shift & 0xF for shift in (0, 4, 8, 12)]
    if any(d > 9 for d in digits):
        return None
    return f"{value >> 8:02x}.{value & 0xFF:02x}"


def host_releases(html_path: Path) -> list[dict]:
    text = html_path.read_text(encoding="utf-8")
    marker = "const Releases = /* RELEASES */"
    at = text.index(marker) + len(marker)
    releases, _ = json.JSONDecoder().raw_decode(text[at:])
    if not isinstance(releases, list):
        raise ValueError("embedded Releases table is not a list")
    return releases


def parse_comusb_header(blob: bytes) -> dict:
    h = blob[:HEADER_SIZE]
    stored = struct.unpack_from("<H", blob, 0)[0]
    calculated = (0x5555 - sum(h[8:HEADER_SIZE])) & 0xFFFF
    name = h[0x57:0x57 + 24].split(b"\0", 1)[0].decode("ascii", "replace")
    sensor = h[0x257:0x257 + 24].split(b"\0", 1)[0].decode("ascii", "replace")
    firmware_length = le32(h, 8)
    b0 = h[0x1D9:0x1D9 + 13]
    return {
        "magic_at_2": h[2:4].hex(),
        "stored_header_checksum": stored,
        "calculated_header_checksum": calculated,
        "header_checksum_ok": stored == calculated,
        "header_size": le32(h, 4),
        "firmware_length": firmware_length,
        "payload_offset": PAYLOAD_OFFSET,
        "next_header_offset": le32(h, 12),
        "single_component": le32(h, 12) == 0,
        "version_raw": le32(h, 16),
        "version": bcd16_to_text(le32(h, 16)),
        "comusb_magic": h[23:40].decode("ascii", "replace"),
        "target_name": name,
        "sensor_field": sensor,
        "padding_2d0_to_2000_all_zero": not any(h[HEADER_SIZE:]),
        "b0_template_prefix_hex": b0.hex(),
        "b0_template_valid": (len(b0) == 13 and b0[0] == 9 and b0[1] == 0xB0 and
                              b0[2:5] == b"\0\0\0"),
        "b0_install_length_be32": be32(b0, 5) if len(b0) == 13 else None,
    }


def parse_chip_frames(blob: bytes) -> tuple[bytes, dict]:
    if len(blob) % 49:
        raise ValueError("chip transfer is not a whole number of 49-byte reports")
    frames = [blob[i:i + 49] for i in range(0, len(blob), 49)]
    if len(frames) < 2 or frames[0][0] != 6 or frames[0][1] != 0xB0:
        raise ValueError("chip transfer does not begin with report 6 / B0")
    payload = bytearray()
    offset = 0
    offsets_ok = True
    for index, frame in enumerate(frames[1:], start=1):
        is_last = index == len(frames) - 1
        count = frame[3]
        recorded_offset = be32(frame, 5)
        flags_ok = frame[0] == 6 and frame[1] == 0xB1 and frame[2] == (0xC1 if is_last else 0xC0)
        if not (flags_ok and 0 < count <= 32 and recorded_offset == offset):
            offsets_ok = False
        payload += frame[17:17 + count]
        offset += count
    info = {
        "report_size": 49,
        "report_frames": len(frames),
        "payload_offset": "reassembled from B1 reports, bytes 17..17+count",
        "payload_length_from_frames": len(payload),
        "frame_sequence_valid": offsets_ok,
        "first_report": "06 B0",
        "last_report_type": frames[-1][2],
        "frame_lengths_match_file_size": len(frames) * 49 == len(blob),
    }
    return bytes(payload), info


def parse_signed_manifest(blob: bytes) -> tuple[bytes, dict, dict]:
    if len(blob) < 256 or blob[:8] != b"KUNAIUP3":
        raise ValueError("not a KUNAIUP3 file")
    m = blob[:256]
    body_length = le32(m, 20)
    chip = m[12]
    role = m[13]
    slot = {0x15: 0x53000, 0x05: 0x52000, 0x64: 0xF000}.get(chip, 0)
    trailer_length = len(blob) - 256 - body_length
    expected_trailer = 16 * ((body_length + 255) // 256)
    fields = {
        "manifest_offset": 0,
        "manifest_length": 256,
        "magic": m[:8].decode("ascii"),
        "manifest_format": struct.unpack_from("<H", m, 8)[0],
        "manifest_header_size": struct.unpack_from("<H", m, 10)[0],
        "chip_byte": chip,
        "role_byte": role,
        "version_raw": le32(m, 16),
        "version": bcd16_to_text(le32(m, 16)),
        "body_length": body_length,
        "slot_limit_used_by_host": slot,
        "field24": le32(m, 24),
        "field28": le32(m, 28),
        "sequence": le32(m, 32),
        "generation": le32(m, 36),
        "manifest_field40": le32(m, 40),
        "manifest_field44": le32(m, 44),
        "profile": le32(m, 168),
        "manifest_field172": le32(m, 172),
        "reserved_176_191_all_zero": not any(m[176:192]),
        "body_offset": 256,
        "trailer_offset": 256 + body_length,
        "trailer_length": trailer_length,
        "expected_trailer_length_from_public_length_formula": expected_trailer,
        "file_bytes_calculated": 256 + body_length + expected_trailer,
        "file_bytes_actual": len(blob),
        "manifest_structural_form_ok": (
            struct.unpack_from("<H", m, 8)[0] == 3 and
            struct.unpack_from("<H", m, 10)[0] == 256 and
            m[14] == 3 and m[15] == 1 and
            le32(m, 16) <= 0xFFFF and bcd16_to_text(le32(m, 16)) is not None and
            le32(m, 40) == 256 and le32(m, 44) == 1 and
            le32(m, 172) == 4 and not any(m[176:192]) and
            bool(slot) and role in (1, 2) and
            (chip == 0x64 or role == (1 if chip == 0x15 else 2)) and
            body_length > 0 and body_length % 16 == 0 and body_length <= slot and
            le32(m, 24) == (0x5000 if chip == 0x64 else 0x10000) and
            le32(m, 28) == (64 if chip == 0x64 else 0) and
            le32(m, 32) > 0 and le32(m, 36) <= 2
        ),
        "file_bytes_match_public_formula": len(blob) == 256 + body_length + expected_trailer,
        "signature_verified_by_this_script": False,
        "signature_verification_note": (
            "The page says loaders check the signature and keys; this script intentionally "
            "does not attempt signature verification or key recovery."
        ),
    }
    body = blob[256:256 + body_length]
    return body, fields, {"offset": 256 + body_length, "length": trailer_length}


def classify_and_analyze(blob: bytes) -> dict:
    if blob.startswith(b"\x06\xb0"):
        payload, details = parse_chip_frames(blob)
        return {
            "format": "compx_chip_49byte_reports",
            "payload": payload,
            "detail": details,
            "payload_offset_description": details["payload_offset"],
        }
    if blob.startswith(b"KUNAIUP3"):
        payload, manifest, trailer = parse_signed_manifest(blob)
        return {
            "format": "kup3_signed3_manifest_body",
            "payload": payload,
            "detail": {"manifest": manifest, "trailer": trailer},
            "payload_offset_description": "bytes 256..256+body_length (protected body)",
        }
    if len(blob) >= PAYLOAD_OFFSET and blob[23:40] == b"ComUsbUpgradeFile":
        details = parse_comusb_header(blob)
        length = le32(blob, 8)
        if PAYLOAD_OFFSET + length > len(blob):
            raise ValueError("ComUsb payload length exceeds file")
        return {
            "format": "compx_comusb_nordic",
            "payload": blob[PAYLOAD_OFFSET:PAYLOAD_OFFSET + length],
            "detail": details,
            "payload_offset_description": "+0x2000, length from header +0x08",
        }
    raise ValueError("unknown package format")


def inventory(firmware: Path) -> dict:
    manifest_path = firmware / "releases-manifest.json"
    html_path = firmware / "kunai-settings-index.html"
    readme_path = firmware / "README.md"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    releases = host_releases(html_path)

    source_hashes = {
        path.name: {"sha256": sha256_bytes(path.read_bytes()),
                    "bytes": path.stat().st_size,
                    "matches_expected_snapshot": sha256_bytes(path.read_bytes()) ==
                    EXPECTED_SOURCE_SHA256.get(path.name)}
        for path in (html_path, manifest_path, readme_path)
    }

    expected: dict[str, tuple[dict, dict, str]] = {}
    row_summaries: list[dict] = []
    for row in manifest:
        directory = f"{row['version']}-{row['channel']}-{row['route']}"
        files = row.get("files", {})
        recovery: dict[str, list[dict]] = row.get("recovery_files", {})
        row_summaries.append({
            "version": row["version"],
            "channel": row["channel"],
            "route": row["route"],
            "directory": directory,
            "top_level_files": sorted(files),
            "recovery_file_counts": {key: len(value) for key, value in recovery.items()},
            "supported_newer_counts": {
                key: len(value) for key, value in row.get("supported_newer", {}).items()
            },
        })
        for key, entry in files.items():
            expected[f"{directory}/files.{key}.bin"] = (row, entry, key)
        for key, entries in recovery.items():
            for index, entry in enumerate(entries):
                expected[f"{directory}/recovery_files.{key}.{index}.bin"] = (row, entry, key)

    actual_paths = sorted(p for p in firmware.rglob("*.bin") if p.is_file())
    details: list[dict] = []
    mismatches: list[str] = []
    missing_on_disk: list[str] = sorted(set(expected) - {
        p.relative_to(firmware).as_posix() for p in actual_paths
    })
    unexpected_on_disk: list[str] = sorted({
        p.relative_to(firmware).as_posix() for p in actual_paths
    } - set(expected))

    for path in actual_paths:
        rel = path.relative_to(firmware).as_posix()
        blob = path.read_bytes()
        row_info = expected.get(rel)
        if row_info is None:
            continue
        row, entry, logical_key = row_info
        analyzed = classify_and_analyze(blob)
        digest = sha256_bytes(blob)
        record = {
            "path": rel,
            "version": row["version"],
            "channel": row["channel"],
            "route": row["route"],
            "logical_key": logical_key,
            "is_recovery_file": rel.rsplit("/", 1)[-1].startswith("recovery_files."),
            "size": len(blob),
            "sha256": digest,
            "size_matches_publisher_table": len(blob) == entry.get("bytes"),
            "sha256_matches_publisher_table": digest == entry.get("sha256"),
            "format": analyzed["format"],
            "payload_offset_description": analyzed["payload_offset_description"],
            "detail": analyzed["detail"],
            "payload_surface": payload_stats(analyzed["payload"]),
        }
        if not record["size_matches_publisher_table"] or not record["sha256_matches_publisher_table"]:
            mismatches.append(rel)
        details.append(record)

    hash_groups: dict[str, list[str]] = collections.defaultdict(list)
    for record in details:
        hash_groups[record["sha256"]].append(record["path"])
    duplicates = [
        {"sha256": digest, "paths": sorted(paths)}
        for digest, paths in hash_groups.items() if len(paths) > 1
    ]
    duplicates.sort(key=lambda item: item["paths"][0])

    formats = collections.Counter(record["format"] for record in details)
    targets = collections.Counter()
    for record in details:
        detail = record["detail"]
        if record["format"] == "compx_comusb_nordic":
            targets[detail["target_name"]] += 1

    return {
        "schema_version": 1,
        "analysis_date": ANALYSIS_DATE,
        "firmware_root_relative_to_OrcusConfig": "kunai-firmware",
        "source_hashes": source_hashes,
        "embedded_release_table_equals_releases_json": releases == manifest,
        "manifest_rows": len(manifest),
        "host_release_rows": len(releases),
        "rows": row_summaries,
        "expected_physical_bin_paths": len(expected),
        "physical_bin_files": len(actual_paths),
        "unique_bin_content_hashes": len(hash_groups),
        "duplicate_content_groups": duplicates,
        "missing_on_disk": missing_on_disk,
        "unexpected_on_disk": unexpected_on_disk,
        "hash_or_size_mismatches": mismatches,
        "format_counts": dict(sorted(formats.items())),
        "comusb_target_name_counts": dict(sorted(targets.items())),
        "files": details,
        "scope_and_protection": {
            "read_only_inputs": True,
            "decryption_attempted": False,
            "decompression_with_key_attempted": False,
            "signature_forgery_or_key_recovery_attempted": False,
            "signature_verified_by_this_script": False,
            "host_sha256_against_publisher_table_checked": True,
            "executable_logic_recovered": False,
            "device_or_debugger_accessed": False,
            "firmware_flashed": False,
            "finding": (
                "All stored binary payloads are high-entropy and have no plausible ARM vector "
                "table under the raw-byte heuristic. Host code separately states that stored "
                "update bytes are sent as-is and that loaders hold the transport key / check "
                "signatures. The bodies are therefore treated as protected and opaque here; "
                "the exact cipher/compression is intentionally not investigated."
            ),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firmware", type=Path, default=DEFAULT_FIRMWARE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = inventory(args.firmware)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8", newline="\n")
    print(f"wrote {args.output}")
    print(f"physical files={result['physical_bin_files']} "
          f"unique={result['unique_bin_content_hashes']} "
          f"formats={result['format_counts']}")
    print(f"hash/size mismatches={len(result['hash_or_size_mismatches'])} "
          f"missing={len(result['missing_on_disk'])} unexpected={len(result['unexpected_on_disk'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
