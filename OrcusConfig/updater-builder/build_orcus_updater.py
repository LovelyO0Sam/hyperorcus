"""Build local ORCUS/Crystal 1.10 updater EXEs from supplied Intel HEX files.

The official 1.10 updater executables contain their own packaging methods. This
script invokes those methods to create a new XVI container for user-supplied
firmware candidates, replaces the HSTXVI01 resource in a copy of the updater,
and validates the result. Generated executables are never run by this tool.

Mouse CPURAD, receiver CPURAD, and optionally receiver CPUAPP are accepted.
Only the ORCUS H20 8K Mouse and Crystal 8K Receiver 1.10 updaters are supported.
"""
from __future__ import annotations

import argparse
import configparser
import ctypes
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from ctypes import wintypes
from pathlib import Path


TOOL_DIR = Path(__file__).resolve().parent
ORCUS = TOOL_DIR.parent
V110 = ORCUS / "research" / "DEEPSEEK-STOCK-LAB" / "v1.10"
DEFAULT_OFFICIAL_DIR = Path(r"D:\Orcus\1.10")
DEFAULT_CSC = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")
DEFAULT_CPUAPP = V110 / "inputs" / "receiver_cpuapp.hex"
SHARED_GUIDE = ORCUS / "research" / "W215-LAB" / "UPDATER-PACKAGING.md"

OFFICIAL_MOUSE = (
    "LAMZU ORCUS H20 8K Mouse 00.00.01.10 Fac 37B0 0042 37B0 0043 1 "
    "20261207_14_16_16.exe"
)
OFFICIAL_RECEIVER = (
    "LAMZU Crystal 8K Receiver 00.00.01.10 Fac 37B0 0036 37B0 0037 2 "
    "20261207_14_17_42.exe"
)
OFFICIAL_SHA256 = {
    "mouse": "a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f",
    "receiver": "5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f",
}
FW = "00.00.01.10"
MODELS = {"mouse": "LAMZU ORCUS H20 8K", "receiver": "LAMZU Crystal 8K"}
STOCK_CPUAPP_SHA256 = "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1"

# Address envelopes (inclusive base, exclusive end) for supplied full HEX files.
# They leave room for growth while rejecting an obvious wrong-role input.
ROLE_WINDOWS = {
    "mouse": (0x0E067000, 0x0E0A0000),
    "receiver": (0x0E0B1000, 0x0E0E0000),
    "cpuapp": (0x0E030000, 0x0E050000),
}
STOCK_RANGES = {
    "mouse": (0x0E067000, 0x0E091F94),
    "receiver": (0x0E0B1000, 0x0E0C7D84),
    "cpuapp": (0x0E03A800, 0x0E045044),
}
HOST_NAMES = [
    "HidSharp.dll",
    "ICSharpCode.SharpZipLib.dll",
    "INIFileParser.dll",
    "SmoothProgressBar.dll",
    "XVI.meta",
    "XVI.zip",
]

sys.path.insert(0, str(V110))
import extract_v110 as xvi  # noqa: E402

sys.path.insert(0, str(ORCUS / "bin" / "source"))
from superlamzu.hexfile import Image  # noqa: E402


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha256(path.read_bytes())


def canonical_hex_eol(raw: bytes) -> bytes:
    """Normalize Intel HEX line endings to the official updater's CRLF form."""
    return raw.replace(b"\r\n", b"\n").replace(b"\r", b"\n").replace(b"\n", b"\r\n")


def cleanup_workdir(path: Path, attempts: int = 12, delay: float = 0.25) -> bool:
    """Best-effort temp cleanup without masking build errors or masking a lock."""
    for attempt in range(attempts):
        try:
            shutil.rmtree(path)
            return True
        except FileNotFoundError:
            return True
        except OSError:
            if attempt + 1 < attempts:
                time.sleep(delay)
    return False


def markdown_target(target: Path, start: Path) -> str:
    try:
        return os.path.relpath(target, start).replace("\\", "/")
    except ValueError:
        # Different Windows drives cannot be expressed as a relative link.
        return target.as_posix()


def clean_ascii(value: str, what: str) -> str:
    value = str(value)
    if not value or any(ch in value for ch in "\r\n\x00"):
        raise ValueError(what + " must be non-empty single-line ASCII")
    try:
        value.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError(what + " must be ASCII") from exc
    return value


def slug(value: str) -> str:
    value = clean_ascii(value, "name")
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-.")
    if not value:
        raise ValueError("name contains no usable characters")
    return value


def title_tag(value: str) -> str:
    return clean_ascii(value, "title tag").strip()


def mouse_default_title(tag: str) -> str:
    return f"LAMZU ORCUS H20 8K Mouse {tag} EXPERIMENTAL UPDATER"


def receiver_default_title(tag: str) -> str:
    return f"LAMZU Crystal 8K Receiver {tag} EXPERIMENTAL UPDATER"


def read_official(spec: dict, official_dir: Path) -> dict:
    source = official_dir / spec["official"]
    if not source.is_file():
        raise FileNotFoundError(source)
    if file_sha(source) != spec["official_sha256"]:
        raise ValueError("official installer hash changed: " + source.name)
    resource = xvi.read_resource(source, xvi.RESOURCE_NAME)
    host = xvi.decrypt_host_blob(resource)
    host_files = dict(host["files"])
    if list(host_files) != HOST_NAMES:
        raise ValueError("unexpected official host member order: " + repr(list(host_files)))
    meta = xvi.parse_meta(host_files["XVI.meta"])
    if meta["model"] != spec["model"] or meta["fw"] != spec["fw"]:
        raise ValueError("official model/fw mismatch")
    zip_bytes, password = xvi.unwrap_zip(meta, host_files["XVI.zip"])
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        config = archive.read("Config.ini", pwd=password.encode("ascii"))
        logo = archive.read("logo.ico", pwd=password.encode("ascii"))
    return {
        "source": source,
        "resource": resource,
        "host_files": host_files,
        "config": config,
        "logo": logo,
        "meta": meta,
    }


def decorated_config(original: bytes, spec: dict, images: list[dict]) -> bytes:
    parser = configparser.ConfigParser(interpolation=None, strict=True)
    parser.read_string(original.decode("ascii"))
    nordic = parser["Nordic"]
    expected_files = [image["member"] for image in images]
    configured = [nordic["FWFile"].strip(), nordic["FWFile2"].strip()]
    if [item for item in configured if item] != expected_files:
        raise ValueError("candidate list does not match official Config.ini slots")
    if nordic["FwVersion"] != spec["fw"] or parser["Debug"]["IsFactoryProduceMode"] != "1":
        raise ValueError("unexpected official config firmware/mode")
    raw, count_title = re.subn(
        rb"(?m)^Title[^\r\n]*", ("Title =" + spec["title"]).encode("ascii"), original
    )
    raw, count_mode = re.subn(
        rb"(?m)^IsFactoryProduceMode =1(?=\r?$)",
        b"IsFactoryProduceMode =0",
        raw,
    )
    if (count_title, count_mode) != (1, 1):
        raise ValueError("could not patch title and Lab mode exactly once")
    parser.read_string(raw.decode("ascii"))
    if parser["App"]["Title"] != spec["title"]:
        raise ValueError("new title mismatch")
    if parser["Debug"]["IsFactoryProduceMode"] != "0":
        raise ValueError("new Lab mode mismatch")
    configured_after = [
        parser["Nordic"]["FWFile"].strip(),
        parser["Nordic"]["FWFile2"].strip(),
    ]
    if [item for item in configured_after if item] != expected_files:
        raise ValueError("candidate order changed")
    return raw


def compile_packager(tool: Path, official: dict, csc: Path) -> Path:
    if not csc.is_file():
        raise FileNotFoundError(csc)
    tool.mkdir(parents=True, exist_ok=True)
    shutil.copy2(official["source"], tool / "FirmwareUpdate.exe")
    for name in HOST_NAMES[:4]:
        (tool / name).write_bytes(official["host_files"][name])
    source = TOOL_DIR / "UpdaterPackager.cs"
    if not source.is_file():
        raise FileNotFoundError(source)
    shutil.copy2(source, tool / "UpdaterPackager.cs")
    executable = tool / "UpdaterPackager.exe"
    subprocess.run(
        [
            str(csc),
            "/nologo",
            "/target:exe",
            "/platform:x64",
            "/out:" + str(executable),
            str(tool / "UpdaterPackager.cs"),
            "/r:" + str(tool / "FirmwareUpdate.exe"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return executable


def set_rcdata_resource(exe: Path, data: bytes) -> None:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
    kernel32.BeginUpdateResourceW.restype = wintypes.HANDLE
    kernel32.UpdateResourceW.argtypes = [
        wintypes.HANDLE,
        wintypes.LPCVOID,
        wintypes.LPCVOID,
        wintypes.WORD,
        wintypes.LPVOID,
        wintypes.DWORD,
    ]
    kernel32.UpdateResourceW.restype = wintypes.BOOL
    kernel32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
    kernel32.EndUpdateResourceW.restype = wintypes.BOOL
    handle = kernel32.BeginUpdateResourceW(str(exe), False)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    buffer = ctypes.create_string_buffer(data, len(data))
    ok = kernel32.UpdateResourceW(
        handle,
        ctypes.c_void_p(10),  # RT_RCDATA
        ctypes.cast(ctypes.c_wchar_p(xvi.RESOURCE_NAME), ctypes.c_void_p),
        0,
        ctypes.cast(buffer, ctypes.c_void_p),
        len(data),
    )
    if not ok:
        error = ctypes.get_last_error()
        kernel32.EndUpdateResourceW(handle, True)
        raise ctypes.WinError(error)
    if not kernel32.EndUpdateResourceW(handle, False):
        raise ctypes.WinError(ctypes.get_last_error())


def section_hashes(exe: Path) -> dict:
    import pefile

    pe = pefile.PE(str(exe))
    try:
        return {
            section.Name.rstrip(b"\0").decode("ascii"): sha256(section.get_data())
            for section in pe.sections
        }
    finally:
        pe.close()


def authenticode_signed(exe: Path) -> bool:
    import pefile

    pe = pefile.PE(str(exe))
    try:
        directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[4]
        return bool(directory.VirtualAddress or directory.Size)
    finally:
        pe.close()


def verify_container(
    exe: Path,
    spec: dict,
    original: dict,
    images: list[dict],
    tool: Path,
    work: Path,
) -> dict:
    generated = exe.read_bytes()
    source_resource = original["resource"]
    resource = xvi.read_resource(exe, xvi.RESOURCE_NAME)
    host = xvi.decrypt_host_blob(resource)
    host_files = dict(host["files"])
    if list(host_files) != HOST_NAMES:
        raise ValueError("new host member set/order mismatch")
    for name in HOST_NAMES[:4]:
        if host_files[name] != original["host_files"][name]:
            raise ValueError("host dependency changed: " + name)
    meta = xvi.parse_meta(host_files["XVI.meta"])
    if meta["model"] != spec["model"] or meta["fw"] != spec["fw"]:
        raise ValueError("new metadata model/fw mismatch")
    expected_members = [image["member"] for image in images]
    if meta["files"] != "|".join(expected_members):
        raise ValueError("new metadata file list mismatch")
    zip_bytes, password = xvi.unwrap_zip(meta, host_files["XVI.zip"])
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        member_names = archive.namelist()
        if sorted(member_names) != sorted(["Config.ini", "logo.ico", *expected_members, "XVI.meta"]):
            raise ValueError("new ZIP member set mismatch: " + repr(member_names))
        config_raw = archive.read("Config.ini", pwd=password.encode("ascii"))
        config = configparser.ConfigParser(interpolation=None, strict=True)
        config.read_string(config_raw.decode("ascii"))
        if config["App"]["Title"] != spec["title"]:
            raise ValueError("new updater title mismatch")
        if config["Debug"]["IsFactoryProduceMode"] != "0":
            raise ValueError("new updater is not in explicit Lab mode")
        if config["Nordic"]["FwVersion"] != spec["fw"]:
            raise ValueError("new updater firmware version label changed")
        configured = [
            config["Nordic"]["FWFile"].strip(),
            config["Nordic"]["FWFile2"].strip(),
        ]
        if [item for item in configured if item] != expected_members:
            raise ValueError("new updater firmware slot order mismatch")
        if archive.read("XVI.meta", pwd=password.encode("ascii")) != host_files["XVI.meta"]:
            raise ValueError("host/ZIP metadata differs")
        if archive.read("logo.ico", pwd=password.encode("ascii")) != original["logo"]:
            raise ValueError("official logo changed")
        payloads = []
        for image in images:
            encrypted = archive.read(image["member"], pwd=password.encode("ascii"))
            plaintext, record = xvi.decrypt_firmware_file(encrypted, meta, image["member"])
            if plaintext != image["packed_hex"]:
                raise ValueError("decrypted payload differs from candidate: " + image["role"])
            payloads.append(
                {
                    "member": image["member"],
                    "role": image["role"],
                    "plaintext_sha256": sha256(plaintext),
                    "plaintext_bytes": len(plaintext),
                    "xvi_magic": record["xvi_magic"],
                    "xvi_version": record["xvi_version"],
                    "mac_ok": record["mac_ok"],
                    "encrypted_sha256": record["encrypted_sha256"],
                }
            )

    before = section_hashes(original["source"])
    after = section_hashes(exe)
    for name in (".text", ".sdata", ".reloc"):
        if before.get(name) != after.get(name):
            raise ValueError("launcher section changed: " + name)
    if authenticode_signed(exe):
        raise ValueError("unexpected Authenticode signature on generated updater")

    extract_dir = work / (
        "source-extract-" + spec["role"] + "-" + hashlib.sha256(generated).hexdigest()[:8]
    )
    result = subprocess.run(
        [str(tool / "UpdaterPackager.exe"), "extract", str(exe), str(extract_dir)],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.stdout.strip() != "extract=true":
        raise ValueError("upstream extractor did not succeed: " + result.stdout + result.stderr)
    for name in HOST_NAMES:
        extracted = extract_dir / name
        expected = host_files[name]
        if not extracted.is_file() or extracted.read_bytes() != expected:
            raise ValueError("upstream-extracted host file mismatch: " + name)

    return {
        "file": exe.name,
        "sha256": sha256(generated),
        "bytes": len(generated),
        "resource_sha256": sha256(resource),
        "resource_bytes": len(resource),
        "resource_changed": resource != source_resource,
        "host_blob_sha256": sha256(resource),
        "salt": host["salt"],
        "meta_model": meta["model"],
        "meta_fw": meta["fw"],
        "meta_files": meta["files"],
        "zip_members": member_names,
        "zip_password": password,
        "config_title": config["App"]["Title"],
        "factory_mode": config["Debug"]["IsFactoryProduceMode"],
        "firmware_slots": {
            "FWFile": config["Nordic"]["FWFile"].strip(),
            "FWFile2": config["Nordic"]["FWFile2"].strip(),
        },
        "payloads": payloads,
        "updater_launcher_sections_unchanged": {
            name: before[name] for name in (".text", ".sdata", ".reloc")
        },
        "source_extractor_verified": True,
        "authenticode_signed": False,
    }


def build_package(
    spec: dict,
    original: dict,
    images: list[dict],
    tool: Path,
    work: Path,
    out: Path,
) -> dict:
    stage = work / ("stage-" + spec["role"])
    stage.mkdir()
    for name in HOST_NAMES[:4]:
        (stage / name).write_bytes(original["host_files"][name])
    (stage / "Config.ini").write_bytes(decorated_config(original["config"], spec, images))
    (stage / "logo.ico").write_bytes(original["logo"])
    for image in images:
        (stage / image["member"]).write_bytes(image["packed_hex"])
    blob_path = work / (spec["role"] + "-host-blob.bin")
    command = [
        str(tool / "UpdaterPackager.exe"),
        "pack",
        str(stage),
        spec["model"],
        spec["fw"],
        str(blob_path),
        "Config.ini",
        *[image["member"] for image in images],
    ]
    subprocess.run(command, check=True, capture_output=True, text=True, timeout=180)
    host_blob = blob_path.read_bytes()
    if xvi.decrypt_host_blob(host_blob)["salt"] == original["meta"]["salt"]:
        raise ValueError("new package reused the original salt")

    exe = out / spec["output"]
    shutil.copy2(original["source"], exe)
    set_rcdata_resource(exe, host_blob)
    report = verify_container(exe, spec, original, images, tool, work)
    if report["resource_sha256"] != sha256(host_blob):
        raise ValueError("resource changed after injection")
    report.update(
        {
            "official_installer": spec["official"],
            "official_installer_sha256": spec["official_sha256"],
            "firmware": [
                {
                    "member": image["member"],
                    "role": image["role"],
                    "sha256": image["sha256"],
                    "bytes": image["bytes"],
                    "packed_sha256": image["packed_sha256"],
                    "packed_bytes": len(image["packed_hex"]),
                    "line_endings_normalized": image["line_endings_normalized"],
                }
                for image in images
            ],
            "launcher_mode": "official 1.10 updater in explicit Lab mode",
            "automatic_flash": False,
            "build_type": "community experimental",
            "hardware_validation": "not performed in this build",
        }
    )
    return report


def parse_hex_input(path: Path, role: str, label: str, member: str, origin: str) -> tuple[dict, dict]:
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        image = Image(path)
    except Exception as exc:
        raise ValueError(f"{label}: invalid Intel HEX ({path}): {exc}") from exc
    low, high = ROLE_WINDOWS[role]
    if image.base < low or image.end > high:
        raise ValueError(
            f"{label}: address range 0x{image.base:08x}..0x{image.end:08x} "
            f"is outside the supported {role} envelope 0x{low:08x}..0x{high:08x}"
        )
    raw = path.read_bytes()
    digest = sha256(raw)
    packed_hex = canonical_hex_eol(raw)
    packed_sha = sha256(packed_hex)
    line_endings_normalized = packed_hex != raw
    role_name = f"{label}-{'CPUAPP' if role == 'cpuapp' else 'CPURAD'}"
    payload = {
        "member": member,
        "role": role_name,
        "path": path,
        "sha256": digest,
        "bytes": len(raw),
        "packed_hex": packed_hex,
        "packed_sha256": packed_sha,
        "line_endings_normalized": line_endings_normalized,
    }
    source = {
        "input": role,
        "payload_role": role_name,
        "member": member,
        "origin": origin,
        "path": str(path),
        "name": path.name,
        "sha256": digest,
        "hex_bytes": path.stat().st_size,
        "packed_sha256": packed_sha,
        "packed_bytes": len(packed_hex),
        "line_endings_normalized": line_endings_normalized,
        "span_bytes": image.end - image.base,
        "defined_bytes": len(image.mem),
        "hex_base": f"0x{image.base:08x}",
        "hex_end_exclusive": f"0x{image.end:08x}",
        "stock_layout_equal": (image.base, image.end) == STOCK_RANGES[role],
        "allowed_window": [f"0x{low:08x}", f"0x{high:08x}"],
    }
    return payload, source


def check_replace(output: Path, inputs: list[Path], replace: bool, official_dir: Path) -> None:
    resolved = output.resolve()
    protected = {
        ORCUS.resolve(),
        TOOL_DIR.resolve(),
        V110.resolve(),
        official_dir.resolve(),
    }
    if resolved in protected:
        raise ValueError("refusing to use a repository or input directory as output")
    for item in inputs:
        try:
            item.resolve().relative_to(resolved)
        except ValueError:
            continue
        raise ValueError("refusing to replace an output directory that contains input data")
    if not output.exists():
        return
    if not replace:
        raise ValueError(f"{output} already exists; pass --replace")
    if not any(output.iterdir()):
        return
    manifest = output / "manifest.json"
    if not manifest.is_file():
        raise ValueError("refusing to replace a non-empty directory without a generated manifest")
    old = json.loads(manifest.read_text(encoding="utf-8"))
    if old.get("build_type") != "community experimental":
        raise ValueError("refusing to replace a directory with an unexpected manifest")


def load_selection(args: argparse.Namespace) -> tuple[dict, Path, Path]:
    if args.config:
        if any(
            value is not None
            for value in (
                args.mouse,
                args.receiver,
                args.cpuapp,
                args.label,
                args.mouse_label,
                args.receiver_label,
                args.mouse_title,
                args.receiver_title,
                args.note,
            )
        ):
            raise ValueError("--config cannot be combined with candidate/label/note arguments")
        raw = json.loads(args.config.read_text(encoding="utf-8-sig"))
        if raw.get("schema") != 1:
            raise ValueError("unsupported build-config schema")
        base = args.config.resolve().parent

        def config_path(value: str) -> Path:
            p = Path(value).expanduser()
            return (p if p.is_absolute() else base / p).resolve()

        selection = {
            "label": slug(raw["label"]),
            "note": raw.get("note", "") or "",
            "mouse": None,
            "receiver": None,
        }
        if raw.get("mouse"):
            m = raw["mouse"]
            selection["mouse"] = {
                "path": config_path(m["path"]),
                "label": slug(m["label"]),
                "title": clean_ascii(m["title"], "mouse title"),
            }
        if raw.get("receiver"):
            r = raw["receiver"]
            selection["receiver"] = {
                "path": config_path(r["path"]),
                "label": slug(r["label"]),
                "title": clean_ascii(r["title"], "receiver title"),
                "cpuapp_path": config_path(r["cpuapp_path"]),
                "cpuapp_origin": r["cpuapp_origin"],
            }
    else:
        mouse = args.mouse.resolve() if args.mouse else None
        receiver = args.receiver.resolve() if args.receiver else None
        if not mouse and not receiver:
            raise ValueError("specify --mouse and/or --receiver")
        if args.cpuapp and not receiver:
            raise ValueError("--cpuapp requires --receiver")
        raw_label = slug(args.label) if args.label else None
        implied_mouse, implied_receiver = None, None
        if raw_label:
            parts = raw_label.split("-", 1)
            implied_mouse = parts[0]
            implied_receiver = parts[1] if len(parts) > 1 else None
        if mouse and not receiver:
            mouse_tag = slug(args.mouse_label) if args.mouse_label else (raw_label or slug(mouse.stem))
            receiver_tag = None
        elif receiver and not mouse:
            mouse_tag = None
            receiver_tag = slug(args.receiver_label) if args.receiver_label else (raw_label or slug(receiver.stem))
        else:
            mouse_tag = slug(args.mouse_label) if args.mouse_label else (implied_mouse or slug(mouse.stem))
            receiver_tag = slug(args.receiver_label) if args.receiver_label else (implied_receiver or slug(receiver.stem))
        label = raw_label or "-".join(item for item in (mouse_tag, receiver_tag) if item)
        if not label:
            label = "CUSTOM"
        selection = {
            "label": label,
            "note": (args.note or "").replace("\r", " ").replace("\n", " ").strip(),
            "mouse": None,
            "receiver": None,
        }
        if mouse:
            selection["mouse"] = {
                "path": mouse,
                "label": mouse_tag,
                "title": clean_ascii(
                    args.mouse_title or mouse_default_title(mouse_tag), "mouse title"
                ),
            }
        if receiver:
            cpuapp = args.cpuapp.resolve() if args.cpuapp else DEFAULT_CPUAPP
            selection["receiver"] = {
                "path": receiver,
                "label": receiver_tag,
                "title": clean_ascii(
                    args.receiver_title or receiver_default_title(receiver_tag), "receiver title"
                ),
                "cpuapp_path": cpuapp,
                "cpuapp_origin": "custom" if args.cpuapp else "stock",
            }
    if not selection["mouse"] and not selection["receiver"]:
        raise ValueError("configuration selects no firmware")
    for role in ("mouse", "receiver"):
        entry = selection[role]
        if entry:
            if not entry["path"].is_file():
                raise FileNotFoundError(entry["path"])
            if role == "receiver":
                if not entry["cpuapp_path"].is_file():
                    raise FileNotFoundError(entry["cpuapp_path"])
                if entry["cpuapp_origin"] not in ("stock", "custom"):
                    raise ValueError("invalid cpuapp_origin")
    if not args.output:
        output = (ORCUS / "release" / f"{selection['label']}-1.10-CUSTOM-UPDATER").resolve()
    else:
        output = (Path(args.output).expanduser()).resolve()
    return selection, output, args.config.resolve() if args.config else None


def write_wrapper(out: Path, label: str) -> str:
    name = f"Build-{slug(label)}-Updater.ps1"
    tool_path = (TOOL_DIR / "build_orcus_updater.py").as_posix()
    text = f"""[CmdletBinding()]
param(
    [switch]$Replace,
    [switch]$Help
)

$ErrorActionPreference = 'Stop'

if ($Help) {{
    Write-Host 'Usage: .\\{name} [-Replace]'
    Write-Host '  -Replace  rebuild this updater directory from build-config.json'
    exit 0
}}

$builder = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) 'updater-builder\\build_orcus_updater.py'
if (-not (Test-Path -LiteralPath $builder)) {{
    $builder = '{tool_path}'
}}
$config = Join-Path $PSScriptRoot 'build-config.json'
if (-not (Test-Path -LiteralPath $builder)) {{
    Write-Error "Builder not found: $builder"
    exit 1
}}
if (-not (Test-Path -LiteralPath $config)) {{
    Write-Error "Build configuration not found: $config"
    exit 1
}}

$builderArgs = @('-B', $builder, '--config', $config, '--output', $PSScriptRoot)
if ($Replace) {{
    $builderArgs += '--replace'
}}

& python @builderArgs
exit $LASTEXITCODE
"""
    (out / name).write_text(text, encoding="utf-8", newline="\n")
    return name


def write_readme(
    out: Path,
    selection: dict,
    sources: list[dict],
    reports: dict,
    wrapper: str,
) -> None:
    lines = [
        f"# {selection['label']} 1.10 固件更新器（社区实验构建）",
        "",
        "本目录由通用构建脚本在本地生成。载荷使用官方 1.10 更新器内置的打包组件封装，"
        "原厂安装器未修改；生成的更新器副本没有 Authenticode 数字签名，本轮没有连接硬件测试。"
        "请在可恢复的实验环境中评估兼容性。",
        "",
    ]
    if selection.get("note"):
        lines += ["## 版本备注", "", selection["note"], ""]
    lines += [
        "## 文件",
        "",
        "| 文件 | 目标 | 载荷 |",
        "|---|---|---|",
    ]
    if "mouse" in reports:
        lines.append(
            f"| [`{reports['mouse']['file']}`]({reports['mouse']['file']}) | "
            f"ORCUS H20 8K Mouse，VID:PID 37B0:0042 | {selection['mouse']['label']} CPURAD（1.hex） |"
        )
    if "receiver" in reports:
        app = "CPUAPP-1.10（1.hex）" if selection["receiver"]["cpuapp_origin"] == "stock" else "CPUAPP（1.hex）"
        lines.append(
            f"| [`{reports['receiver']['file']}`]({reports['receiver']['file']}) | "
            f"Crystal 8K Receiver，VID:PID 37B0:0036 | {app} + {selection['receiver']['label']} CPURAD（2.hex） |"
        )
    lines += ["", "鼠标更新器只包含 CPURAD；官方 1.10 鼠标安装器没有独立 CPUAPP 镜像。", ""]
    if "receiver" in reports:
        lines += [
            "接收器更新器包含 CPUAPP 与 CPURAD 两个载荷；CPUAPP 默认使用官方 1.10 镜像，"
            "也可用 `--cpuapp` 指定。写入顺序沿用官方槽位。",
            "",
        ]
    lines += [
        "## 输入镜像",
        "",
        "| 用途 | 来源 | 地址范围 | HEX SHA-256 |",
        "|---|---|---|---|",
    ]
    for source in sources:
        origin = "官方 1.10" if source["origin"] == "stock" else "本地候选"
        lines.append(
            f"| {source['payload_role']} | {source['name']}（{origin}） | "
            f"{source['hex_base']}–{source['hex_end_exclusive']} | `{source['sha256']}` |"
        )
    normalized_sources = [source for source in sources if source.get("line_endings_normalized")]
    if normalized_sources:
        lines += [
            "",
            "> **Intel HEX 行尾规范化：** 下列输入在封装前仅将 LF 或 CR 行尾统一为原厂更新器使用的 CRLF；"
            "输入文件本身未修改，Intel HEX 记录内容不变。`Firmware` 中保留的是原始输入副本。"
            "原始文件哈希与封装副本哈希均记录在 `manifest.json`。",
        ]
        for source in normalized_sources:
            lines.append(
                f"- `{source['name']}`：原始 `{source['sha256']}`；"
                f"封装副本 `{source['packed_sha256']}`"
            )
    lines += [
        "",
        "输入的原始 Intel HEX 副本保存在 [`Firmware`](Firmware)。公开的 EXE 中只包含封装后的载荷。",
        "",
        "## 构建与验证",
        "",
        "- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换 `HSTXVI01` 资源。",
        "- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）；启动后需要在界面中显式确认更新，不会自动开始。",
        "- 固件槽位、VID/PID、传输与校验设置沿用官方 1.10。",
        "- Python 侧重新解析生成后的 `HSTXVI01`，核对 HMAC、ZIP 成员和 XVI1 载荷，并确认解出的 HEX 与输入逐字节一致。",
        "- 同时调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload` 检查主机文件；具体结果见 [`manifest.json`](manifest.json)。",
        "",
        "## 重建",
        "",
        f"本目录提供 [`{wrapper}`]({wrapper}) 和 [`build-config.json`](build-config.json)。在仓库环境中运行：",
        "",
        "```powershell",
        f".\\{wrapper} -Replace",
        "```",
        "",
        "脚本会调用通用构建器。每次重建都会生成新的随机 salt 和 AES IV，因此 EXE 哈希会变化，"
        "但解出的固件明文应保持一致。`-Help` 可查看用法；不传 `-Replace` 时不会覆盖目录。",
        "",
        f"工具说明：[updater-builder README](<{markdown_target(TOOL_DIR / 'README.md', out)}>)。",
        f"容器与打包细节：[1.10 打包说明](<{markdown_target(SHARED_GUIDE, out)}>)。",
        "",
        "输入路径记录在 `build-config.json`；若原候选 HEX 被移动，重建前需要更新其中的路径。",
        "",
    ]
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def write_checksums(out: Path) -> None:
    manifest = out / "SHA256SUMS.txt"
    lines = []
    for path in sorted(
        (p for p in out.rglob("*") if p.is_file() and p != manifest),
        key=lambda p: p.relative_to(out).as_posix(),
    ):
        lines.append(f"{file_sha(path)}  {path.relative_to(out).as_posix()}")
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--mouse", type=Path, help="ORCUS H20 mouse CPURAD Intel HEX")
    parser.add_argument("--receiver", type=Path, help="Crystal 8K receiver CPURAD Intel HEX")
    parser.add_argument("--cpuapp", type=Path, help="receiver CPUAPP Intel HEX; default is official 1.10")
    parser.add_argument("--label", help="ASCII label, e.g. W230-R45; defaults to input file stems")
    parser.add_argument("--mouse-label", help="mouse label used in the title and EXE filename")
    parser.add_argument("--receiver-label", help="receiver label used in the title and EXE filename")
    parser.add_argument("--mouse-title", help="override the full mouse updater window title (ASCII)")
    parser.add_argument("--receiver-title", help="override the full receiver updater window title (ASCII)")
    parser.add_argument("--note", help="optional version note for README.md")
    parser.add_argument("--output", type=Path, help="output directory; default release/<label>-1.10-CUSTOM-UPDATER")
    parser.add_argument("--replace", action="store_true", help="replace an existing generated output directory")
    parser.add_argument("--config", type=Path, help="build-config.json for a previous output (wrapper use)")
    parser.add_argument("--official-dir", type=Path, default=DEFAULT_OFFICIAL_DIR)
    parser.add_argument("--csc", type=Path, default=DEFAULT_CSC)
    args = parser.parse_args(argv)

    try:
        selection, output, config_path = load_selection(args)
        official_dir = args.official_dir.resolve()
        input_paths = [official_dir / OFFICIAL_MOUSE, official_dir / OFFICIAL_RECEIVER]
        for role in ("mouse", "receiver"):
            if selection[role]:
                input_paths.append(selection[role]["path"])
                if role == "receiver":
                    input_paths.append(selection[role]["cpuapp_path"])
        check_replace(output, input_paths, args.replace, official_dir)
        # On Windows, Defender or the search indexer can briefly hold a handle
        # to a freshly generated EXE.  TemporaryDirectory cleanup would then
        # raise WinError 32 and hide either a successful build or the original
        # validation error.  Keep cleanup best-effort; published files are
        # copied out before this context exits.
        with tempfile.TemporaryDirectory(
            prefix="orcus-updater-build-", ignore_cleanup_errors=True
        ) as temp:
            work = Path(temp)
            out = work / "out"
            out.mkdir()
            (out / "Firmware").mkdir()
            images: dict[str, list[dict]] = {}
            sources: list[dict] = []
            if selection["mouse"]:
                m = selection["mouse"]
                payload, source = parse_hex_input(m["path"], "mouse", m["label"], "1.hex", "user")
                images["mouse"] = [payload]
                sources.append(source)
                shutil.copy2(m["path"], out / "Firmware" / f"mouse-{m['label']}.hex")
            if selection["receiver"]:
                r = selection["receiver"]
                cpu_label = (
                    "CPUAPP-1.10" if r["cpuapp_origin"] == "stock" else "CPUAPP-CUSTOM"
                )
                app_payload, app_source = parse_hex_input(
                    r["cpuapp_path"], "cpuapp", "CPUAPP", "1.hex", r["cpuapp_origin"]
                )
                app_payload["role"] = cpu_label
                app_source["payload_role"] = cpu_label
                app_source["input"] = "cpuapp"
                cp_payload, cp_source = parse_hex_input(
                    r["path"], "receiver", r["label"], "2.hex", "user"
                )
                images["receiver"] = [app_payload, cp_payload]
                sources.extend([app_source, cp_source])
                shutil.copy2(r["cpuapp_path"], out / "Firmware" / f"cpuapp-{cpu_label}.hex")
                shutil.copy2(r["path"], out / "Firmware" / f"receiver-{r['label']}.hex")

            specs: dict[str, dict] = {}
            official: dict[str, dict] = {}
            if "mouse" in images:
                m = selection["mouse"]
                specs["mouse"] = {
                    "official": OFFICIAL_MOUSE,
                    "official_sha256": OFFICIAL_SHA256["mouse"],
                    "model": MODELS["mouse"],
                    "fw": FW,
                    "title": m["title"],
                    "output": f"ORCUS-H20-{m['label']}-MOUSE-ONLY.exe",
                    "role": "mouse",
                }
                official["mouse"] = read_official(specs["mouse"], official_dir)
            if "receiver" in images:
                r = selection["receiver"]
                specs["receiver"] = {
                    "official": OFFICIAL_RECEIVER,
                    "official_sha256": OFFICIAL_SHA256["receiver"],
                    "model": MODELS["receiver"],
                    "fw": FW,
                    "title": r["title"],
                    "output": f"CRYSTAL-8K-{r['label']}-RECEIVER-ONLY.exe",
                    "role": "receiver",
                }
                official["receiver"] = read_official(specs["receiver"], official_dir)
            tool = work / "tool"
            compile_packager(tool, next(iter(official.values())), args.csc.resolve())
            reports: dict[str, dict] = {}
            for role in ("mouse", "receiver"):
                if role in images:
                    reports[role] = build_package(
                        specs[role], official[role], images[role], tool, work, out
                    )

            config = {
                "schema": 1,
                "label": selection["label"],
                "note": selection.get("note", ""),
                "mouse": (
                    {
                        "path": str(selection["mouse"]["path"]),
                        "label": selection["mouse"]["label"],
                        "title": selection["mouse"]["title"],
                    }
                    if selection["mouse"]
                    else None
                ),
                "receiver": (
                    {
                        "path": str(selection["receiver"]["path"]),
                        "label": selection["receiver"]["label"],
                        "title": selection["receiver"]["title"],
                        "cpuapp_path": str(selection["receiver"]["cpuapp_path"]),
                        "cpuapp_origin": selection["receiver"]["cpuapp_origin"],
                    }
                    if selection["receiver"]
                    else None
                ),
            }
            (out / "build-config.json").write_text(
                json.dumps(config, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            wrapper = write_wrapper(out, selection["label"])
            write_readme(out, selection, sources, reports, wrapper)
            document = {
                "schema": 1,
                "label": selection["label"],
                "base_stock": "official ORCUS/Crystal 1.10",
                "build_type": "community experimental",
                "provenance": "local build from user-supplied Intel HEX candidates using the upstream 1.10 updater packaging components",
                "source_installers_modified": False,
                "updater_copies_modified": True,
                "authenticode_signed": False,
                "hardware_validation": "not performed in this build",
                "device_compatibility": "requires validation on target hardware",
                "automatic_flash": False,
                "build_hash": "changes between rebuilds because the upstream packer generates fresh salt and IV",
                "updater_engine": "upstream 1.10 FirmwareUpdate 5.0.0.9 assembly; .text/.sdata/.reloc unchanged",
                "packaging_implementation": "upstream XviProtect + ZipHelper invoked by UpdaterPackager.cs; HSTXVI01 replaced via Win32 UpdateResourceW",
                "note": selection.get("note", ""),
                "sources": sources,
                "packages": reports,
                "build_config": "build-config.json",
                "wrapper": wrapper,
                "not_included": ["hardware validation results"],
            }
            (out / "manifest.json").write_text(
                json.dumps(document, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            write_checksums(out)
            if output.exists():
                shutil.rmtree(output)
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(out, output)
            for line in (output / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
                digest, name = line.split("  ", 1)
                if file_sha(output / name) != digest:
                    raise RuntimeError("published checksum mismatch: " + name)
            if not cleanup_workdir(work):
                print(
                    "warning: temporary work directory retained at " + str(work),
                    file=sys.stderr,
                )
        print(json.dumps({
            "output": str(output),
            "label": selection["label"],
            "packages": {
                role: {
                    "file": report["file"],
                    "sha256": report["sha256"],
                    "bytes": report["bytes"],
                    "factory_mode": report["factory_mode"],
                }
                for role, report in reports.items()
            },
        }, ensure_ascii=False, indent=2))
        return 0
    except (FileNotFoundError, KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
