"""Audit the readable ORCUS stock-firmware input set and its provenance.

This is a read-only input audit. It never executes an installer or updater.
The two factory SFX packages are parsed as archives with 7-Zip; their inner
ZIP payloads are opened in memory, and only member metadata and SHA-256 values
are written to evidence. The only output is evidence/input-provenance.json.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import zipfile


HERE = Path(__file__).resolve().parent
LAB = HERE.parent
ORCUS = HERE.parents[2]
EVIDENCE = HERE / "evidence"
TARGET_MANIFEST = ORCUS / "bin/source/ORCUS/target.py"
STOCK_DIRECTORY = ORCUS / "bin/source/firmware/ORCUS"
INSTALLER_DIRECTORY = ORCUS / "bin/stock"
PAYLOAD_PASSWORD = b"@@88$$"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_target_manifest():
    name = "orcus_stock_target_for_input_audit"
    spec = importlib.util.spec_from_file_location(name, TARGET_MANIFEST)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def find_7zip() -> Path:
    candidates = [
        shutil.which("7z"),
        r"C:\Program Files\7-Zip\7z.exe",
        r"C:\Program Files (x86)\7-Zip\7z.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise FileNotFoundError("7-Zip (7z.exe) is required to inspect the stock SFX packages")


def read_payload_zip(installer: Path, seven_zip: Path) -> bytes:
    result = subprocess.run(
        [str(seven_zip), "x", "-so", str(installer), "XVI.zip"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        detail = (result.stderr or result.stdout).decode(errors="replace").strip()
        raise RuntimeError(f"7-Zip failed to extract XVI.zip from {installer.name}: {detail}")
    return result.stdout


def core_from_filename(filename: str) -> str:
    lower = filename.lower()
    if "capurad" in lower:
        return "CPURAD"
    if "capuapp" in lower:
        return "CPUAPP"
    return "unknown"


def main() -> None:
    target = load_target_manifest()
    seven_zip = find_7zip()

    image_rows = []
    registered_by_filename = {}
    registered_hashes = set()
    for manifest_key, facts in target.IMAGES.items():
        path = facts.path
        digest = sha256(path)
        assert path.is_file(), path
        assert digest == facts.sha256, (manifest_key, digest)
        assert path.stat().st_size == facts.size, (manifest_key, path.stat().st_size)
        row = {
            "manifest_key": manifest_key,
            "filename": facts.filename,
            "path": path.relative_to(ORCUS).as_posix(),
            "file_bytes": facts.size,
            "sha256": digest,
            "base": hex(facts.base),
            "end_exclusive": hex(facts.end),
            "defined_bytes": facts.defined_bytes,
            "inferred_core_from_filename": core_from_filename(facts.filename),
        }
        image_rows.append(row)
        registered_by_filename[facts.filename] = row
        registered_hashes.add(digest)

    mouse_images = [row for row in image_rows if row["manifest_key"] == "mouse"]
    mouse_cpuapp_images = [
        row
        for row in image_rows
        if row["manifest_key"].startswith("mouse")
        and row["inferred_core_from_filename"] == "CPUAPP"
    ]
    assert len(image_rows) == 3
    assert len(mouse_images) == 1
    assert mouse_images[0]["inferred_core_from_filename"] == "CPURAD"
    assert mouse_cpuapp_images == []

    updater_rows = []
    installers = sorted(
        path for path in INSTALLER_DIRECTORY.iterdir() if path.is_file() and path.suffix.lower() == ".exe"
    )
    assert len(installers) == 2, [path.name for path in installers]
    for installer in installers:
        is_mouse = " ORCUS " in installer.name and "Mouse" in installer.name
        is_receiver = "Crystal" in installer.name and "Receiver" in installer.name
        assert is_mouse != is_receiver, installer.name
        if is_mouse:
            expected_hex_names = {facts.filename for facts in target.IMAGES.values() if facts.role == "mouse"}
        else:
            expected_hex_names = {
                facts.filename
                for facts in target.IMAGES.values()
                if facts.role in ("receiver_cpuapp", "receiver_cpurad")
            }
        payload_zip = read_payload_zip(installer, seven_zip)
        with zipfile.ZipFile(io.BytesIO(payload_zip)) as archive:
            member_names = archive.namelist()
            firmware_members = []
            for member in member_names:
                if not member.lower().endswith(".hex"):
                    continue
                data = archive.read(member, pwd=PAYLOAD_PASSWORD)
                digest = hashlib.sha256(data).hexdigest()
                registered = registered_by_filename.get(member)
                firmware_members.append(
                    {
                        "name": member,
                        "bytes": len(data),
                        "sha256": digest,
                        "registered_stock_role": registered["manifest_key"] if registered else None,
                        "registered_stock_core": (
                            registered["inferred_core_from_filename"] if registered else None
                        ),
                        "matches_registered_stock_sha256": bool(
                            registered and digest == registered["sha256"]
                        ),
                    }
                )
        actual_hex_names = {member["name"] for member in firmware_members}
        assert actual_hex_names == expected_hex_names, (installer.name, actual_hex_names)
        assert all(member["matches_registered_stock_sha256"] for member in firmware_members)
        has_mouse_cpuapp = any(
            "mouse" in name.lower() and ("cpuapp" in name.lower() or "capuapp" in name.lower())
            for name in actual_hex_names
        )
        assert not has_mouse_cpuapp
        updater_rows.append(
            {
                "path": installer.relative_to(ORCUS).as_posix(),
                "file_bytes": installer.stat().st_size,
                "sha256": sha256(installer),
                "device_kind": "mouse" if is_mouse else "receiver",
                "failure_domain": "embedded XVI.zip payload; installer executable not launched",
                "payload_archive_name": "XVI.zip",
                "payload_archive_bytes": len(payload_zip),
                "payload_archive_sha256": hashlib.sha256(payload_zip).hexdigest(),
                "payload_member_names": member_names,
                "firmware_member_count": len(firmware_members),
                "firmware_members": firmware_members,
                "all_firmware_members_match_registered_stock": True,
                "has_mouse_cpuapp_firmware_member": has_mouse_cpuapp,
            }
        )
    assert sum(row["firmware_member_count"] for row in updater_rows) == 3

    # Inventory every HEX in the ORCUS workspace; only three are registered stock inputs.
    hex_inventory = []
    for path in sorted(ORCUS.rglob("*.hex")):
        digest = sha256(path)
        rel = path.relative_to(ORCUS).as_posix()
        if rel.startswith("bin/source/firmware/ORCUS/") and digest in registered_hashes:
            classification = "registered_stock_input"
            role = next(row["manifest_key"] for row in image_rows if row["sha256"] == digest)
        elif digest in registered_hashes:
            classification = "identical_copy_of_registered_stock"
            role = next(row["manifest_key"] for row in image_rows if row["sha256"] == digest)
        else:
            classification = "outside_registered_stock_hash_set"
            role = None
        hex_inventory.append(
            {
                "path": rel,
                "file_bytes": path.stat().st_size,
                "sha256": digest,
                "classification": classification,
                "registered_stock_role": role,
            }
        )
    registered_hex = [row for row in hex_inventory if row["classification"] == "registered_stock_input"]
    identical_hex = [
        row for row in hex_inventory if row["classification"] == "identical_copy_of_registered_stock"
    ]
    outside_stock_hex = [
        row for row in hex_inventory if row["classification"] == "outside_registered_stock_hash_set"
    ]
    assert len(registered_hex) == 3
    assert len(identical_hex) == 1
    assert len(outside_stock_hex) == 49
    assert len(hex_inventory) == 53
    assert len({row["sha256"] for row in hex_inventory}) == 40

    # The beta/preview files under build/orcus/super carry explicit changed_bytes
    # evidence. Record the manifest matches so modified versions are not mistaken
    # for the registered stock inputs.
    super_directory = ORCUS / "bin/source/build/orcus/super"
    super_manifests = []
    for path in sorted(super_directory.glob("ORCUS_0.0.1.9_ZERO-beta*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        super_manifests.append((path, data))
    super_modified = []
    for path in sorted(super_directory.glob("*.hex")):
        digest = sha256(path)
        if digest in registered_hashes:
            continue
        matches = []
        for manifest_path, data in super_manifests:
            for artifact_role, artifact in data.get("artifacts", {}).items():
                if artifact.get("sha256") == digest:
                    matches.append(
                        {
                            "manifest": manifest_path.relative_to(ORCUS).as_posix(),
                            "profile": data.get("profile"),
                            "artifact_role": artifact_role,
                            "changed_bytes": artifact.get("changed_bytes"),
                            "stock_sha256": artifact.get("stock_sha256"),
                        }
                    )
        assert matches, (path.name, digest)
        assert all((match["changed_bytes"] or 0) > 0 for match in matches)
        assert all(match["stock_sha256"] in registered_hashes for match in matches)
        super_modified.append(
            {
                "path": path.relative_to(ORCUS).as_posix(),
                "file_bytes": path.stat().st_size,
                "sha256": digest,
                "classification": "explicitly_modified_derivative_not_stock",
                "manifest_matches": matches,
            }
        )
    assert len(super_modified) == 11

    # Scan archive member names for firmware images. No archive supplies a mouse CPUAPP.
    zip_rows = []
    zip_errors = []
    for path in sorted(ORCUS.rglob("*.zip")):
        try:
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
        except Exception as exc:  # pragma: no cover - reported in evidence
            zip_errors.append({"path": path.relative_to(ORCUS).as_posix(), "error": str(exc)})
            continue
        firmware_names = [name for name in names if name.lower().endswith((".hex", ".bin"))]
        cpuapp_names = [
            name
            for name in names
            if "cpuapp" in name.lower() or "capuapp" in name.lower()
        ]
        zip_rows.append(
            {
                "path": path.relative_to(ORCUS).as_posix(),
                "firmware_member_count": len(firmware_names),
                "firmware_members": firmware_names,
                "cpuapp_named_member_count": len(cpuapp_names),
                "cpuapp_named_members": cpuapp_names,
                "mouse_cpuapp_named_member_count": sum(
                    1 for name in cpuapp_names if "mouse" in name.lower()
                ),
            }
        )
    assert len(zip_rows) == 168
    assert not zip_errors
    assert sum(row["firmware_member_count"] for row in zip_rows) == 4
    assert sum(row["cpuapp_named_member_count"] for row in zip_rows) == 0
    assert sum(row["mouse_cpuapp_named_member_count"] for row in zip_rows) == 0

    # Scan executable byte strings for the stock firmware names. This scans
    # repository copies of installers, test harnesses, and updater payloads; it
    # does not execute any of them.
    exe_markers = {
        "mouse_cpurad": b"dm198_8k_mouse_54h20_capurad",
        "receiver_cpuapp": b"dm198_8k_dongle_54h20_capuapp",
        "receiver_cpurad": b"dm198_8k_dongle_54h20_capurad",
        "mouse_cpuapp": b"dm198_8k_mouse_54h20_cpuapp",
    }
    exe_paths = sorted(ORCUS.rglob("*.exe"))
    marker_hits = {
        key: {"count": 0, "sample_paths": []} for key in exe_markers
    }
    generic_cpuapp_token = 0
    for path in exe_paths:
        data = path.read_bytes().lower()
        for key, marker in exe_markers.items():
            if marker in data:
                hit = marker_hits[key]
                hit["count"] += 1
                if len(hit["sample_paths"]) < 5:
                    hit["sample_paths"].append(path.relative_to(ORCUS).as_posix())
        if b"cpuapp" in data or b"capuapp" in data:
            generic_cpuapp_token += 1
    assert len(exe_paths) == 1401
    assert marker_hits["mouse_cpuapp"]["count"] == 0
    assert marker_hits["mouse_cpurad"]["count"] == 426
    assert marker_hits["receiver_cpuapp"]["count"] == 206
    assert marker_hits["receiver_cpurad"]["count"] == 284
    assert generic_cpuapp_token == 206

    evidence = {
        "scope": (
            "Readable ORCUS stock 0.0.1.9 firmware inputs in this workspace; "
            "name/content inventory only, no device I/O, no flashing, no installer execution"
        ),
        "target_manifest": {
            "path": TARGET_MANIFEST.relative_to(ORCUS).as_posix(),
            "sha256": sha256(TARGET_MANIFEST),
            "platform_declared": getattr(target, "PLATFORM", None),
            "registered_image_count": len(image_rows),
            "registered_mouse_image_count": len(mouse_images),
            "registered_mouse_cpuapp_image_count": len(mouse_cpuapp_images),
            "registered_images": image_rows,
        },
        "factory_updaters": updater_rows,
        "factory_updater_summary": {
            "count": len(updater_rows),
            "embedded_firmware_members": sum(row["firmware_member_count"] for row in updater_rows),
            "mouse_updater_firmware_members": next(
                row["firmware_member_count"] for row in updater_rows if row["device_kind"] == "mouse"
            ),
            "receiver_updater_firmware_members": next(
                row["firmware_member_count"]
                for row in updater_rows
                if row["device_kind"] == "receiver"
            ),
            "all_members_match_registered_stock": all(
                row["all_firmware_members_match_registered_stock"] for row in updater_rows
            ),
            "mouse_cpuapp_member_found": any(
                row["has_mouse_cpuapp_firmware_member"] for row in updater_rows
            ),
        },
        "hex_inventory": {
            "root": "OrcusConfig",
            "total_hex_files": len(hex_inventory),
            "unique_sha256_count": len({row["sha256"] for row in hex_inventory}),
            "registered_stock_input_count": len(registered_hex),
            "registered_stock_inputs": registered_hex,
            "identical_copy_of_stock_count": len(identical_hex),
            "identical_copies_of_stock": identical_hex,
            "outside_registered_stock_hash_set_count": len(outside_stock_hex),
            "outside_registered_stock_hash_set": outside_stock_hex,
            "explicitly_modified_build_orcus_super_count": len(super_modified),
            "explicitly_modified_build_orcus_super": super_modified,
        },
        "zip_inventory": {
            "archive_count": len(zip_rows),
            "read_error_count": len(zip_errors),
            "read_errors": zip_errors,
            "hex_or_bin_member_count": sum(row["firmware_member_count"] for row in zip_rows),
            "hex_or_bin_members": [
                {"archive": row["path"], "member": member}
                for row in zip_rows
                for member in row["firmware_members"]
            ],
            "cpuapp_named_member_count": sum(
                row["cpuapp_named_member_count"] for row in zip_rows
            ),
            "mouse_cpuapp_named_member_count": sum(
                row["mouse_cpuapp_named_member_count"] for row in zip_rows
            ),
        },
        "exe_inventory": {
            "exe_count": len(exe_paths),
            "firmware_filename_marker_hits": marker_hits,
            "generic_cpuapp_or_capuapp_token_exe_count": generic_cpuapp_token,
            "mouse_cpuapp_filename_marker_hits": marker_hits["mouse_cpuapp"]["count"],
        },
        "missing_roles": [
            {
                "role": "mouse_cpuapp",
                "status": (
                    "Not registered in the target stock image set; absent as a firmware "
                    "member from both factory installers; no matching mouse CPUAPP "
                    "filename marker in the workspace executable inventory"
                ),
                "impact": "No independent readable stock mouse CPUAPP image exists to decompile",
                "interpretation_limit": (
                    "This is an input-availability finding. It does not prove whether "
                    "runtime uses CPUAPP, or whether an image exists elsewhere or in an "
                    "unreadable/protected location."
                ),
            }
        ],
        "excluded_nonstock_variants": [
            {
                "family": "build/orcus/super ZERO-beta and CPURAD preview images",
                "reason": (
                    "Their matching JSON manifests bind them to modified bytes relative "
                    "to the registered stock SHA-256; they are experimental derivatives"
                ),
            },
            {
                "family": "W88/R38 receiver and W-series laboratory builds",
                "reason": (
                    "Experimental/modified releases outside the stock target image set; "
                    "the R38 CPURAD plaintext is not present in the readable HEX inventory"
                ),
            },
        ],
        "method": {
            "factory_payload_parsing": (
                "7-Zip extracted XVI.zip from each installer as data, not execution; "
                "Python zipfile decrypted members in memory using the repository's "
                "existing payload password; only names, sizes and hashes were retained"
            ),
            "hex_inventory": "SHA-256 over every *.hex under OrcusConfig",
            "zip_inventory": "Member-name scan over every *.zip under OrcusConfig",
            "exe_inventory": "Lowercased byte-marker scan over every *.exe under OrcusConfig",
            "device_io": False,
            "installer_execution": False,
            "firmware_output": False,
        },
    }
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    output = EVIDENCE / "input-provenance.json"
    output.write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "target_registered_images": len(image_rows),
                "factory_updaters": len(updater_rows),
                "embedded_firmware_members": sum(
                    row["firmware_member_count"] for row in updater_rows
                ),
                "mouse_firmware_members": evidence["factory_updater_summary"][
                    "mouse_updater_firmware_members"
                ],
                "mouse_cpuapp_member_found": evidence["factory_updater_summary"][
                    "mouse_cpuapp_member_found"
                ],
                "hex_files": len(hex_inventory),
                "unique_hex_hashes": len({row["sha256"] for row in hex_inventory}),
                "explicitly_modified_super_images": len(super_modified),
                "zips": len(zip_rows),
                "exes": len(exe_paths),
                "mouse_cpuapp_marker_hits": marker_hits["mouse_cpuapp"]["count"],
                "output": output.as_posix(),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
