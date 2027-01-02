"""Extract the ORCUS / Crystal 1.10 stock firmware from the official installers.

The 1.10 installers use a PE RCDATA resource (HSTXVI01) containing an XVIH
host blob. The blob contains an XVIZ-wrapped ZIP, which in turn contains
XVI1-wrapped firmware files. All layers are authenticated with HMAC-SHA256
and encrypted with AES-256-CBC. This script implements the updater's own
format from the decompiled XviCrypto.XviProtect class and never runs either
installer.

Reads are limited to the two official installers. Writes are limited to
this v1.10 directory: plaintext HEX/BIN inputs, package metadata, and
evidence/extraction.json.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import base64
import configparser
import hashlib
import hmac
import io
import json
import struct
import sys
import zlib
import zipfile

import pefile
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


HERE = Path(__file__).resolve().parent
ORCUS = HERE.parents[2]
INPUTS = HERE / "inputs"
METADATA = INPUTS / "metadata"
EVIDENCE = HERE / "evidence"
DEFAULT_SOURCE = Path(r"D:\Orcus\1.10")

# Constants from the decompiled 1.10 updater's XviProtect static constructor.
# The XOR result is the updater's 32-byte master secret.
SECRET_A = bytes(
    [
        229, 34, 121, 184, 13, 100, 193, 154, 71, 243, 22, 140, 208, 59, 85, 162,
        136, 14, 246, 49, 203, 116, 25, 90, 160, 77, 226, 103, 19, 188, 41, 127,
    ]
)
SECRET_B = bytes(
    [
        58, 145, 196, 7, 110, 178, 88, 29, 240, 68, 169, 115, 44, 134, 225, 91,
        25, 215, 8, 190, 98, 79, 195, 144, 53, 170, 125, 18, 232, 38, 159, 65,
    ]
)
MASTER_SECRET = bytes(a ^ b for a, b in zip(SECRET_A, SECRET_B))

MAGIC_HOST = b"XVIH"
MAGIC_WRAP = b"XVIZ"
MAGIC_FILE = b"XVI1"
MAGIC_DEFLATE = b"HSZ1"
RESOURCE_NAME = "HSTXVI01"
FOOTER_MAGIC = b"HSTXVI01"
LEGACY_ZIP_PASSWORD = "@@88$$"

# Pinned updater code/data and stock image hashes for this exact release.
UPDATER_TEXT_SHA256 = "d2ec3df6ef3cd0fa7de5b8a779b72324a1af988fe6a8cc00e6d08e5b770d852e"
UPDATER_SDATA_SHA256 = "4560bda7c8514e8d84af680714c7b9f9257cdd5dcdeabe793c9720fe72ddd8c3"

PACKAGES = {
    "mouse": {
        "installer": (
            "LAMZU ORCUS H20 8K Mouse 00.00.01.10 Fac 37B0 0042 "
            "37B0 0043 1 20261207_14_16_16.exe"
        ),
        "installer_sha256": "a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f",
        "title_suffix": "ORCUS H20 8K Mouse",
        "fw_version": "00.00.01.10",
        "chip": "00052840",
        "expected_fwfile": "1.hex",
        "expected_fwfile2": "",
        "meta_model": "LAMZU ORCUS H20 8K",
        "meta_fw": "00.00.01.10",
        "firmware": {
            "1.hex": {
                "role": "mouse_cpurad",
                "output": "mouse_cpurad.hex",
                "sha256": "1fc5cfc8803edb9d79aa001f13b43ff52ffb90067386a07d0c4fd5468a972244",
                "hex_bytes": 495249,
            },
        },
    },
    "receiver": {
        "installer": (
            "LAMZU Crystal 8K Receiver 00.00.01.10 Fac 37B0 0036 "
            "37B0 0037 2 20261207_14_17_42.exe"
        ),
        "installer_sha256": "5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f",
        "title_suffix": "Crystal 8K Receiver",
        "fw_version": "00.00.01.10",
        "chip": "00052840",
        "expected_fwfile": "1.hex",
        "expected_fwfile2": "2.hex",
        "meta_model": "LAMZU Crystal 8K",
        "meta_fw": "00.00.01.10",
        "firmware": {
            "1.hex": {
                "role": "receiver_cpuapp",
                "output": "receiver_cpuapp.hex",
                "sha256": "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1",
                "hex_bytes": 121267,
            },
            "2.hex": {
                "role": "receiver_cpurad",
                "output": "receiver_cpurad.hex",
                "sha256": "c174d9113ed525d817dd82282fb9d02282babfd1f259f374b8f1df4ff6e9b53a",
                "hex_bytes": 263337,
            },
        },
    },
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hmac_sha256(key: bytes, data: bytes) -> bytes:
    return hmac.new(key, data, hashlib.sha256).digest()


def aes_decrypt(key: bytes, iv: bytes, ciphertext: bytes) -> bytes:
    decryptor = Cipher(
        algorithms.AES(key), modes.CBC(iv), backend=default_backend()
    ).decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    if not padded:
        raise ValueError("empty decrypted payload")
    pad = padded[-1]
    if pad < 1 or pad > 16 or padded[-pad:] != bytes([pad]) * pad:
        raise ValueError("invalid PKCS#7 padding")
    return padded[:-pad]


def inflate_if_needed(data: bytes) -> bytes:
    if data.startswith(MAGIC_DEFLATE):
        return zlib.decompress(data[4:], -15)
    return data


def read_resource(exe: Path, resource_name: str) -> bytes:
    pe = pefile.PE(str(exe))
    found = []

    def walk(entries, prefix=""):
        for entry in entries:
            name = entry.name.string.decode("utf-8", "replace") if entry.name else str(entry.id)
            path = prefix + "/" + name
            if hasattr(entry, "directory"):
                yield from walk(entry.directory.entries, path)
            else:
                data_entry = entry.data.struct
                offset = pe.get_offset_from_rva(data_entry.OffsetToData)
                yield path, pe.__data__[offset : offset + data_entry.Size]

    for path, data in walk(pe.DIRECTORY_ENTRY_RESOURCE.entries):
        if resource_name in [part for part in path.split("/") if part]:
            found.append((path, data))
    if len(found) != 1:
        raise ValueError(f"{exe.name}: expected one {resource_name} resource, got {len(found)}")
    return found[0][1]


def parse_serialized_files(data: bytes) -> list[tuple[str, bytes]]:
    offset = 0
    count = struct.unpack_from("<i", data, offset)[0]
    offset += 4
    if count < 0 or count > 256:
        raise ValueError(f"unexpected host file count: {count}")
    files = []
    for _ in range(count):
        name_len = struct.unpack_from("<i", data, offset)[0]
        offset += 4
        if name_len <= 0 or name_len > 512:
            raise ValueError(f"invalid host file name length: {name_len}")
        name = data[offset : offset + name_len].decode("utf-8")
        offset += name_len
        value_len = struct.unpack_from("<i", data, offset)[0]
        offset += 4
        if value_len < 0 or value_len > len(data):
            raise ValueError(f"invalid host file length for {name}: {value_len}")
        value = data[offset : offset + value_len]
        offset += value_len
        parts = [part for part in name.replace("\\", "/").split("/") if part and part not in (".", "..")]
        if not parts:
            raise ValueError(f"invalid host file name: {name!r}")
        files.append(("/".join(parts), value))
    if offset != len(data):
        raise ValueError(f"host file table has {len(data) - offset} trailing bytes")
    return files


def derive_host_keys(salt_hex: str) -> tuple[bytes, bytes]:
    base = hmac_sha256(MASTER_SECRET, b"xvi-host-v1")
    base = hmac_sha256(base, ("host|" + salt_hex.lower()).encode("utf-8"))
    return hmac_sha256(base, b"enc"), hmac_sha256(base, b"mac")


def decrypt_host_blob(blob: bytes) -> dict:
    if len(blob) < 81 or blob[-8:] != FOOTER_MAGIC:
        raise ValueError("invalid HSTXVI01 footer")
    ciphertext_len = struct.unpack_from("<I", blob, len(blob) - 28)[0]
    if ciphertext_len < 53 or ciphertext_len + 28 != len(blob):
        raise ValueError("invalid HSTXVI01 payload length")
    salt = blob[-24:-8]
    salt_hex = salt.hex()
    payload = blob[:ciphertext_len]
    if payload[:4] != MAGIC_HOST or payload[4] != 1:
        raise ValueError("invalid host magic/version")
    key, mac_key = derive_host_keys(salt_hex)
    iv = payload[5:21]
    mac = payload[21:53]
    ciphertext = payload[53:]
    computed_mac = hmac_sha256(mac_key, iv + ciphertext)
    if not hmac.compare_digest(mac, computed_mac):
        raise ValueError("host blob MAC mismatch")
    plaintext = aes_decrypt(key, iv, ciphertext)
    inflated = inflate_if_needed(plaintext)
    files = parse_serialized_files(inflated)
    return {
        "salt": salt_hex,
        "mac": mac.hex(),
        "mac_ok": True,
        "host_blob_sha256": sha256(blob),
        "encrypted_host_payload_sha256": sha256(payload),
        "inflated_size": len(inflated),
        "files": files,
    }


def parse_meta(raw: bytes) -> dict:
    text = raw.decode("utf-8-sig")
    meta = {}
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"invalid XVI.meta line: {line!r}")
        key, value = line.split("=", 1)
        meta[key] = value
    return meta


def derive_wrap_keys(salt_hex: str) -> tuple[bytes, bytes]:
    base = hmac_sha256(MASTER_SECRET, b"xvi-wrap-v1")
    base = hmac_sha256(base, ("wrap|" + salt_hex.lower()).encode("utf-8"))
    return hmac_sha256(base, b"enc"), hmac_sha256(base, b"mac")


def unwrap_zip(meta: dict, sealed_zip: bytes) -> tuple[bytes, str]:
    if sealed_zip[:4] != MAGIC_WRAP or sealed_zip[4] != 2:
        raise ValueError("invalid XVIZ magic/version")
    salt = meta["salt"].lower()
    key, mac_key = derive_wrap_keys(salt)
    iv = sealed_zip[5:21]
    mac = sealed_zip[21:53]
    ciphertext = sealed_zip[53:]
    context = f"v2-wrap|{meta['model']}|{meta['fw']}".encode("utf-8")
    computed_mac = hmac_sha256(mac_key, context + iv + ciphertext)
    if not hmac.compare_digest(mac, computed_mac):
        raise ValueError("XVIZ MAC mismatch")
    zip_bytes = aes_decrypt(key, iv, ciphertext)
    if not zip_bytes.startswith(b"PK\x03\x04"):
        raise ValueError("unwrapped XVI.zip is not a ZIP")
    base = hmac_sha256(MASTER_SECRET, b"xvi-zip-v1")
    zip_password = base64.b64encode(
        hmac_sha256(
            base,
            f"v1|{meta['model']}|{meta['fw']}|{salt}".encode("utf-8"),
        )
    ).decode("ascii")
    return zip_bytes, zip_password


def derive_file_keys(file_name: str, salt_hex: str) -> tuple[bytes, bytes]:
    base = hmac_sha256(MASTER_SECRET, b"xvi-file-v1")
    base = hmac_sha256(
        base, f"hex|{file_name}|{salt_hex.lower()}".encode("utf-8")
    )
    return hmac_sha256(base, b"enc"), hmac_sha256(base, b"mac")


def decrypt_firmware_file(
    encrypted: bytes, meta: dict, file_name: str
) -> tuple[bytes, dict]:
    if encrypted[:4] != MAGIC_FILE or encrypted[4] != 2:
        raise ValueError(f"{file_name}: invalid XVI1 magic/version")
    key, mac_key = derive_file_keys(file_name, meta["salt"])
    iv = encrypted[5:21]
    mac = encrypted[21:53]
    ciphertext = encrypted[53:]
    context = f"v2|{meta['model']}|{meta['fw']}|{file_name}".encode("utf-8")
    computed_mac = hmac_sha256(mac_key, context + iv + ciphertext)
    if not hmac.compare_digest(mac, computed_mac):
        raise ValueError(f"{file_name}: XVI1 MAC mismatch")
    plaintext = aes_decrypt(key, iv, ciphertext)
    if not plaintext.startswith(b":") or b"\r\n" not in plaintext:
        raise ValueError(f"{file_name}: decrypted data is not ASCII Intel HEX")
    return plaintext, {
        "xvi_magic": MAGIC_FILE.decode("ascii"),
        "xvi_version": 2,
        "mac": mac.hex(),
        "mac_ok": True,
        "encrypted_sha256": sha256(encrypted),
        "encrypted_bytes": len(encrypted),
    }


def parse_nordic_config(raw: bytes, package: dict) -> dict:
    parser = configparser.ConfigParser(interpolation=None, strict=True)
    parser.read_string(raw.decode("ascii"))
    nordic = parser["Nordic"]
    if nordic["ChipName"] != package["chip"]:
        raise ValueError("unexpected Nordic ChipName")
    if nordic["FwVersion"] != package["fw_version"]:
        raise ValueError("unexpected Nordic FwVersion")
    if nordic["FWFile"].strip() != package["expected_fwfile"]:
        raise ValueError("unexpected FWFile")
    if nordic["FWFile2"].strip() != package["expected_fwfile2"]:
        raise ValueError("unexpected FWFile2")
    if package["title_suffix"] not in parser["App"]["Title"]:
        raise ValueError("unexpected Title")
    return {
        "title": parser["App"]["Title"],
        "chip": nordic["ChipName"],
        "fw_version": nordic["FwVersion"],
        "fwfile": nordic["FWFile"].strip(),
        "fwfile2": nordic["FWFile2"].strip(),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    args = ap.parse_args()
    if not args.source.is_dir():
        raise FileNotFoundError(args.source)

    # Import the repository's existing strict Intel HEX reader after writing
    # the decrypted files. It also provides the canonical raw binary bytes.
    sys.path.insert(0, str(ORCUS / "bin" / "source"))
    from superlamzu.hexfile import Image  # noqa: E402

    INPUTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    METADATA.mkdir(parents=True, exist_ok=True)
    result = {
        "schema": 1,
        "scope": "ORCUS H20 8K Mouse / Crystal 8K Receiver stock 1.10 installers",
        "extraction": (
            "PE RCDATA HSTXVI01 -> XVIH host blob -> XVIZ-wrapped ZIP -> "
            "XVI1-wrapped Intel HEX; all HMACs verified; AES-256-CBC decrypted"
        ),
        "source_directory": str(args.source),
        "master_secret_sha256": sha256(MASTER_SECRET),
        "updater_text_sha256": UPDATER_TEXT_SHA256,
        "updater_sdata_sha256": UPDATER_SDATA_SHA256,
        "packages": {},
    }
    role_facts = {}

    for key, package in PACKAGES.items():
        installer = args.source / package["installer"]
        if not installer.is_file():
            raise FileNotFoundError(installer)
        installer_bytes = installer.read_bytes()
        actual_installer_sha = sha256(installer_bytes)
        if actual_installer_sha != package["installer_sha256"]:
            raise ValueError(f"{key}: installer SHA mismatch")
        pe = pefile.PE(str(installer))
        sections = [section for section in pe.sections]
        text_hash = sha256(sections[0].get_data())
        sdata_hash = sha256(sections[1].get_data())
        if text_hash != UPDATER_TEXT_SHA256 or sdata_hash != UPDATER_SDATA_SHA256:
            raise ValueError(f"{key}: updater code/data sections differ from pinned 1.10")

        resource = read_resource(installer, RESOURCE_NAME)
        host = decrypt_host_blob(resource)
        host_files = dict(host.pop("files"))
        expected_host_files = {
            "HidSharp.dll",
            "ICSharpCode.SharpZipLib.dll",
            "INIFileParser.dll",
            "SmoothProgressBar.dll",
            "XVI.meta",
            "XVI.zip",
        }
        if set(host_files) != expected_host_files:
            raise ValueError(f"{key}: unexpected host file set: {sorted(host_files)}")

        meta = parse_meta(host_files["XVI.meta"])
        if meta.get("ver") != "2":
            raise ValueError(f"{key}: unexpected XVI.meta version")
        if meta.get("model") != package["meta_model"]:
            raise ValueError(f"{key}: unexpected model")
        if meta.get("fw") != package["meta_fw"]:
            raise ValueError(f"{key}: unexpected fw")
        if meta.get("salt", "").lower() != host["salt"]:
            raise ValueError(f"{key}: host/meta salt mismatch")
        expected_names = "|".join(sorted(package["firmware"]))
        if meta.get("files") != expected_names:
            raise ValueError(f"{key}: unexpected files list {meta.get('files')!r}")

        zip_bytes, zip_password = unwrap_zip(meta, host_files["XVI.zip"])
        evidence_firmware = []
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
            member_names = archive.namelist()
            expected_zip_members = ["Config.ini", "logo.ico", *sorted(package["firmware"]), "XVI.meta"]
            if sorted(member_names) != sorted(expected_zip_members):
                raise ValueError(f"{key}: unexpected ZIP members: {member_names}")
            config_raw = archive.read("Config.ini", pwd=zip_password.encode("ascii"))
            config_facts = parse_nordic_config(config_raw, package)
            zip_meta = parse_meta(archive.read("XVI.meta", pwd=zip_password.encode("ascii")))
            if zip_meta != meta:
                raise ValueError(f"{key}: host meta differs from ZIP meta")
            for member, expected in package["firmware"].items():
                encrypted = archive.read(member, pwd=zip_password.encode("ascii"))
                plaintext, record = decrypt_firmware_file(encrypted, meta, member)
                if len(plaintext) != expected["hex_bytes"]:
                    raise ValueError(f"{key}/{member}: plaintext size mismatch")
                plain_sha = sha256(plaintext)
                if plain_sha != expected["sha256"]:
                    raise ValueError(f"{key}/{member}: plaintext SHA mismatch")
                output_hex = INPUTS / expected["output"]
                output_bin = INPUTS / expected["output"].replace(".hex", ".bin")
                output_hex.write_bytes(plaintext)
                image = Image(output_hex)
                output_bin.write_bytes(image.data)
                role_facts[expected["role"]] = {
                    "hex": output_hex.as_posix(),
                    "bin": output_bin.as_posix(),
                    "sha256": plain_sha,
                    "hex_bytes": len(plaintext),
                    "base": hex(image.base),
                    "end_exclusive": hex(image.end),
                    "span_bytes": image.end - image.base,
                    "raw_bytes": len(image.data),
                }
                evidence_firmware.append(
                    {
                        "zip_member": member,
                        "role": expected["role"],
                        "output": output_hex.relative_to(HERE).as_posix(),
                        "raw_output": output_bin.relative_to(HERE).as_posix(),
                        "plaintext_bytes": len(plaintext),
                        "sha256": plain_sha,
                        "base": hex(image.base),
                        "end_exclusive": hex(image.end),
                        "span_bytes": image.end - image.base,
                        "raw_bytes": len(image.data),
                        **record,
                    }
                )

        (METADATA / f"{key}.Config.ini").write_bytes(config_raw)
        (METADATA / f"{key}.XVI.meta").write_bytes(host_files["XVI.meta"])
        result["packages"][key] = {
            "installer": {
                "path": installer.as_posix(),
                "bytes": len(installer_bytes),
                "sha256": actual_installer_sha,
                "format": "Windows PE resource container (not an SFX archive)",
                "executed": False,
            },
            "updater_sections": {
                ".text_sha256": text_hash,
                ".sdata_sha256": sdata_hash,
            },
            "resource": {
                "name": RESOURCE_NAME,
                "bytes": len(resource),
                "sha256": sha256(resource),
            },
            "host_blob": {
                "magic": MAGIC_HOST.decode("ascii"),
                "version": 1,
                "compression": "raw DEFLATE inside HSZ1 wrapper",
                **host,
            },
            "host_files": {
                name: {"bytes": len(data), "sha256": sha256(data)}
                for name, data in host_files.items()
            },
            "meta": meta,
            "zip": {
                "sealed_magic": MAGIC_WRAP.decode("ascii"),
                "sealed_version": 2,
                "sealed_sha256": sha256(host_files["XVI.zip"]),
                "unwrapped_bytes": len(zip_bytes),
                "unwrapped_sha256": sha256(zip_bytes),
                "derived_password": zip_password,
                "members": member_names,
            },
            "firmware": evidence_firmware,
            "config": config_facts,
        }
        print(
            f"{key}: installer={actual_installer_sha[:12]}… resource={len(resource)} B "
            f"firmware={[(row['role'], row['plaintext_bytes']) for row in evidence_firmware]}"
        )

    result["roles"] = role_facts
    (EVIDENCE / "extraction.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("wrote", (EVIDENCE / "extraction.json").as_posix())


if __name__ == "__main__":
    main()
