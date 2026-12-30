"""Pinned, read-only verification of these five ORCUS release folders.

No updater execution, firmware extraction, build imports, HID, or device access.
Only ordinary local files in the explicitly selected release root are read.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

SUMS = "SHA256SUMS.txt"
MAX_MANIFEST = 64 * 1024
MAX_FILE = 32 * 1024 * 1024
MAX_ENTRIES = 512
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,159}", re.ASCII)
LINE = re.compile(r"([0-9a-fA-F]{64})  ([^\r\n]+)", re.ASCII)
RESERVED = re.compile(r"(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])", re.ASCII | re.I)

class VerificationError(Exception):
    pass

@dataclass(frozen=True)
class FolderSpec:
    name: str
    count: int
    manifest_sha: str

SPECS = (
    FolderSpec("W134-FIFO-WIRED", 29, "cdcd31e236703a7ed9aac07f3f131cd082437ebfff8fa763cf8907e06dd31f09"),
    FolderSpec("W134-RECOVERY", 7, "750448df0ef2ce3efe40936bf23dcd707cd6d346243e70f917c64a7b86b4a8a5"),
    FolderSpec("W131-PEEK16-WIRED", 29, "b5e689845f67a21bbc2fffccceebae20a394880806b48e640a7b52ce151f6556"),
    FolderSpec("W137-INPUT-CHECK", 9, "36cfef03bd24ebc64020fbd51a1167329c2fd97cd2db5ff2bd9640964e69a05f"),
    FolderSpec("W140-FACTORY-WIRED", 21, "db911f0debac192c3be00cf336df2a6915a5836e64d98f0b7c69d38be06386c1"),
)

# Explicit version/role anchors, independent of editable files in release folders.
W134_EXE = "ORCUS-H20-W134-FIFO-MOUSE.exe"
W134_SHA = "351544a2c213d2b4c9c719a487008cd76f7058fc6d5c37f4e5b39008b3fac745"
W134_HEX = "345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620"
W131_EXE = "ORCUS-H20-W131-PEEK16-MOUSE.exe"
W131_SHA = "4d02efd9e9410393be0d37ae2f849d13fcbdb2c389dd75f3c549f2751707308d"
W131_HEX = "42302a191bd6f21c95392bf4e329b5c2655195cf1c17134c302ebe325900811f"
FACTORY_SHA = "bb2116c25eef415b22a2e9c5104b26c71b52c637d8933ae74a3f81c4a525059c"
W137_SHA = "30a05076736ec0af1be85d3cf0ad41abf48a75f53484a37fa53c540328dce68a"
W140_SHA = "0d408459a6bc9ddb40cb2bc867c80ca9807b0dbcf7d7983905db97e8801123b7"
W140_CONFIG_SHA = "18e0a5249078b46d13840f35edbe7893aa29a120a75a6857c236e82710f9a445"

def require(condition, reason):
    if not condition:
        raise VerificationError(reason)

def safe_name(name):
    return (
        bool(NAME.fullmatch(name))
        and not name.endswith(".")
        and not RESERVED.fullmatch(name.split(".")[0])
        and name.casefold() != SUMS.casefold()
    )

def parse_manifest(data: bytes) -> dict[str, str]:
    require(0 < len(data) <= MAX_MANIFEST, "checksum manifest is empty or too large")
    try:
        raw = data.decode("ascii")
    except UnicodeDecodeError:
        raise VerificationError("checksum manifest is not plain ASCII") from None
    # Permit normal LF/CRLF for parsing; the byte-level pinned hash is stricter.
    raw = raw.replace("\r\n", "\n")
    lines = raw.split("\n")
    if lines[-1] == "":
        lines.pop()
    require(0 < len(lines) <= MAX_ENTRIES, "invalid checksum entry count")
    result = {}
    folded = set()
    for index, line in enumerate(lines, 1):
        m = LINE.fullmatch(line)
        require(m is not None, f"invalid checksum line {index}")
        digest, name = m.groups()
        require(safe_name(name), f"unsupported relative filename on line {index}")
        require(name.casefold() not in folded, f"duplicate or case alias on line {index}")
        folded.add(name.casefold())
        result[name] = digest.lower()
    return result

def no_reparse(st):
    return (
        not stat.S_ISLNK(st.st_mode)
        and not (getattr(st, "st_file_attributes", 0) & 0x400)
        and not getattr(st, "st_reparse_tag", 0)
    )

def check_dir(p):
    st = p.lstat()
    require(no_reparse(st) and stat.S_ISDIR(st.st_mode), "directory is not an ordinary local directory: " + str(p))
    return st

def check_file(st, name):
    require(no_reparse(st) and stat.S_ISREG(st.st_mode), "not an ordinary regular file: " + name)
    require(st.st_nlink == 1, "hard-linked or unverifiable link count: " + name)
    require(0 <= st.st_size <= MAX_FILE, "unexpected file size: " + name)

def fingerprint(st):
    return (st.st_mode, st.st_dev, st.st_ino, st.st_size, st.st_nlink, st.st_mtime_ns, st.st_ctime_ns,
            getattr(st, "st_file_attributes", 0), getattr(st, "st_reparse_tag", 0))

def same_file_identity(st):
    # Windows path lstat and fd fstat may encode .exe execute bits and
    # sub-millisecond creation time differently. Compare file identity
    # across those APIs; compare each API's own full fingerprint over time.
    return (stat.S_IFMT(st.st_mode), st.st_dev, st.st_ino, st.st_size, st.st_nlink,
            getattr(st, "st_file_attributes", 0), getattr(st, "st_reparse_tag", 0))

def root_check(root):
    require(root.is_absolute(), "release root must be an absolute local directory")
    require(os.name != "nt" or bool(re.fullmatch(r"[A-Za-z]:", root.drive)), "UNC/device paths are not supported")
    require(".." not in root.parts, "release root must not contain parent traversal")
    for directory in reversed((root, *root.parents)):
        check_dir(directory)

def inventory(folder):
    check_dir(folder)
    found = {}
    folded = set()
    with os.scandir(folder) as iterator:
        for entry in iterator:
            name = entry.name
            require(name == SUMS or safe_name(name), "unexpected filename in package")
            require(name.casefold() not in folded, "case-alias directory entry")
            require(len(found) < MAX_ENTRIES + 1, "too many package entries")
            folded.add(name.casefold())
            st = (folder / name).lstat()  # Windows DirEntry.stat may omit file identity/link count
            check_file(st, name)
            found[name] = fingerprint(st)
    return found

def read_file(path, expected, *, limit=MAX_FILE, capture=False):
    before = path.lstat()
    check_file(before, path.name)
    require(fingerprint(before) == expected and before.st_size <= limit, "file changed or exceeded limit: " + path.name)
    digest = hashlib.sha256()
    content = bytearray() if capture else None
    total = 0
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        check_file(opened, path.name)
        require(same_file_identity(opened) == same_file_identity(before), "file changed while opening: " + path.name)
        while chunk := stream.read(256 * 1024):
            total += len(chunk)
            require(total <= limit, "file grew past read limit: " + path.name)
            digest.update(chunk)
            if content is not None:
                content.extend(chunk)
        require(total == before.st_size and fingerprint(os.fstat(stream.fileno())) == fingerprint(opened),
                "file changed while reading: " + path.name)
    require(fingerprint(path.lstat()) == expected, "file changed after reading: " + path.name)
    return digest.hexdigest(), bytes(content) if content is not None else None

@dataclass
class VerifiedFolder:
    hashes: dict[str, str]
    metadata: bytes | None
    directory_inventory: dict

def verify_folder(root, spec):
    folder = root / spec.name
    startdir = fingerprint(check_dir(folder))
    before = inventory(folder)
    require(SUMS in before, "missing SHA256SUMS.txt")
    actual, raw = read_file(folder / SUMS, before[SUMS], limit=MAX_MANIFEST, capture=True)
    entries = parse_manifest(raw)
    require(len(entries) == spec.count, "checksum entry count differs from pinned release")
    require(actual == spec.manifest_sha, "checksum manifest differs from pinned release (wrong version or changed manifest)")
    expected_names = set(entries) | {SUMS}
    missing = sorted(expected_names - before.keys())
    extra = sorted(before.keys() - expected_names)
    require(not (missing or extra), f"file inventory differs: missing={missing}; unexpected={extra}")
    metadata = None
    for name, expected in sorted(entries.items()):
        capture = name == "manifest.json"
        got, data = read_file(folder / name, before[name], limit=MAX_MANIFEST if capture else MAX_FILE, capture=capture)
        require(got == expected, "SHA256 mismatch: " + name)
        if capture:
            metadata = data
    require(inventory(folder) == before and fingerprint(check_dir(folder)) == startdir, "directory changed during verification")
    return VerifiedFolder(entries, metadata, before)

def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "duplicate key in version metadata")
        result[k] = v
    return result

def check_version(folder, schema, exe, exe_sha, hexname, hex_sha):
    require(folder.metadata is not None, "missing release version metadata")
    try:
        meta = json.loads(folder.metadata.decode("utf-8-sig"), object_pairs_hook=unique_pairs)
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise VerificationError("invalid release version metadata") from None
    require(isinstance(meta, dict), "invalid version metadata object")
    require(meta.get("schema") == schema and meta.get("receiver_changed") is False,
            "unexpected schema or receiver target")
    require(meta.get("sensorlock") is False, "release metadata does not match known experiment")
    item = meta.get("mouse")
    artifacts = meta.get("artifacts")
    require(isinstance(item, dict) and isinstance(artifacts, dict), "missing mouse metadata")
    require(item.get("file") == exe and item.get("sha256") == exe_sha, "wrong mouse updater identity")
    require(item.get("app_usb_id") == "37B0:0042" and item.get("bootloader_usb_id") == "37B0:0043",
            "unexpected mouse USB target identifiers")
    require(item.get("images_in_order") == ["mouse"] and set(artifacts) == {"mouse"},
            "unexpected updater target/component inventory")
    payload = artifacts.get("mouse")
    require(isinstance(payload, dict) and payload.get("sha256") == hex_sha,
            "unexpected firmware payload SHA256 metadata")
    require(item.get("original_sha256") == FACTORY_SHA, "unexpected manufacturer fallback reference")
    require(folder.hashes.get(exe) == exe_sha and folder.hashes.get(hexname) == hex_sha,
            "release file identity differs from version metadata")
    # Embedded updater payload was checked at build time; here only pinned
    # updater file and separate HEX identity are checked, not payload extracted.

def cross_check(all_folders):
    current, recovery, previous, checker, panel = (all_folders[s.name] for s in SPECS)
    check_version(current, "0x0134", W134_EXE, W134_SHA, "W134-RELEASE.hex", W134_HEX)
    check_version(previous, "0x0131", W131_EXE, W131_SHA, "W131-RELEASE.hex", W131_HEX)
    require(recovery.hashes.get(W131_EXE) == W131_SHA, "recovery is not known W131 mouse updater")
    require(recovery.hashes.get("STOCK-mouse.exe") == FACTORY_SHA, "manufacturer fallback SHA256 differs")
    for name in (W131_EXE, "Read131.exe", "mock.bin", "detail.bin", "samples.bin"):
        require(name in previous.hashes and recovery.hashes.get(name) == previous.hashes[name],
                "W131 recovery reference differs: " + name)
    require(checker.hashes.get("OrcusCheck137.exe") == W137_SHA, "wrong W137 host checker version")
    require(panel.hashes.get("OrcusFactory140.exe") == W140_SHA, "wrong W140 host panel version")
    require(panel.hashes.get("OrcusFactory140.exe.config") == W140_CONFIG_SHA, "missing or wrong W140 companion config")

def verify_all(root, emit=print):
    root_check(root)
    verified = {}
    for spec in SPECS:
        try:
            verified[spec.name] = verify_folder(root, spec)
        except (OSError, VerificationError) as e:
            raise VerificationError(f"{spec.name}: {type(e).__name__}: {e}") from None
        emit(f"FILES MATCH: {spec.name} ({spec.count} files + pinned SHA256SUMS.txt)")
    cross_check(verified)
    root_check(root)
    # Also catch ordinary changes to the earlier folders while later ones
    # were being checked, without reading any unlisted file content.
    for spec in SPECS:
        require(inventory(root / spec.name) == verified[spec.name].directory_inventory,
                spec.name + ": directory changed during the multi-folder check")
    emit("VERSIONS MATCH: W134 mouse, W131 rollback + stock mouse fallback; W137 checker and W140 panel/config.")
    return sum(spec.count for spec in SPECS)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-root", type=Path, default=Path(__file__).absolute().parent.parent,
                        help="absolute local release parent directory containing all five exact package folders")
    args = parser.parse_args(argv)
    print("ORCUS W141 / known-release file integrity check (offline, read-only)")
    try:
        count = verify_all(args.release_root)
    except (OSError, VerificationError) as e:
        print("FAIL / DO NOT USE AS A VERIFIED FILE SET: " + str(e), file=sys.stderr)
        return 1
    print(f"PASS FILE SET: {count} packaged files + {len(SPECS)} pinned checksum manifests.")
    print("Not a hardware, authenticity, compatibility, flashing or brick-safety certification. No device accessed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
