#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reproduce all evidence and run the offline tests.

Read-only with respect to the supplied firmware directory.  No device, HID,
debug probe, network, decryption, signature recovery, or flashing is used.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRMWARE = HERE.parents[1] / "kunai-firmware"
EVIDENCE = HERE / "evidence"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def input_snapshot() -> list[tuple[str, int, str]]:
    names = ["kunai-settings-index.html", "releases-manifest.json", "README.md"]
    paths = [FIRMWARE / name for name in names]
    paths += sorted(FIRMWARE.rglob("*.bin"))
    return [(path.relative_to(FIRMWARE).as_posix(), path.stat().st_size, digest(path))
            for path in paths]


def run(script: str) -> None:
    result = subprocess.run(
        [sys.executable, "-B", str(HERE / script)],
        cwd=str(HERE), capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr)
        raise SystemExit(f"{script} failed with {result.returncode}")
    print(result.stdout.strip())


def main() -> None:
    before = input_snapshot()
    run("analyze_kunai.py")
    run("extract_host_surface.py")
    outputs = [EVIDENCE / "firmware_inventory.json", EVIDENCE / "host_surface.json"]
    first = {path.name: path.read_bytes() for path in outputs}

    # A second run must produce byte-identical, deterministic evidence.
    run("analyze_kunai.py")
    run("extract_host_surface.py")
    second = {path.name: path.read_bytes() for path in outputs}
    if first != second:
        raise SystemExit("evidence output is not deterministic")
    if before != input_snapshot():
        raise SystemExit("an original firmware input changed during verification")

    inventory = json.loads(first["firmware_inventory.json"].decode("utf-8"))
    assert inventory["physical_bin_files"] == 35
    assert inventory["unique_bin_content_hashes"] == 32
    assert inventory["hash_or_size_mismatches"] == []
    assert inventory["scope_and_protection"]["decryption_attempted"] is False
    assert inventory["scope_and_protection"]["signature_verified_by_this_script"] is False

    host = json.loads(first["host_surface.json"].decode("utf-8"))
    assert host["derived_observations"]["host_has_public_sensorlock_setting_or_control"] is False
    assert host["sensor_view"]["is_control_loop_feedback"] is False

    result = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-v", "test_kunai_lab.py"],
        cwd=str(HERE), capture_output=True, text=True)
    print(result.stderr.strip())
    if result.returncode != 0:
        print(result.stdout)
        raise SystemExit("unit tests failed")

    print("evidence outputs:")
    for path in outputs:
        print(f"  {path.name} sha256={digest(path)}")
    print("input files unchanged; verify_all OK")


if __name__ == "__main__":
    main()
