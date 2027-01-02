"""Build community experimental W225/R43 1.10 updater EXEs offline.

The two official 1.10 updater assemblies contain their own XVI payload
packaging implementation. This builder calls those methods to create new
authenticated XVI1/XVIZ/XVIH containers, then replaces only the HSTXVI01 PE
resource in a copy of the official updater. The generated EXEs are never run.
"""
from __future__ import annotations

import argparse
import configparser
import ctypes
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from ctypes import wintypes
from pathlib import Path


LAB = Path(__file__).resolve().parent
ORCUS = LAB.parents[1]
RESEARCH = LAB.parent
V110 = RESEARCH / "DEEPSEEK-STOCK-LAB" / "v1.10"
# The W225 tree has no separate OFFLINE release; R43 and CPUAPP are cross-checked
# against the already published W223/R43 OFFLINE package.
OFFLINE = ORCUS / "release" / "W223-R43-1.10-OFFLINE"
OUTPUT = ORCUS / "release" / "W225-R43-1.10-CUSTOM-UPDATER"
OFFICIAL_DIR = Path(r"D:\Orcus\1.10")
CSC = Path(r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe")

sys.path.insert(0, str(V110))
import extract_v110 as xvi  # noqa: E402


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha256(path.read_bytes())


OFFICIAL_MOUSE = (
    "LAMZU ORCUS H20 8K Mouse 00.00.01.10 Fac 37B0 0042 37B0 0043 1 "
    "20261207_14_16_16.exe"
)
OFFICIAL_RECEIVER = (
    "LAMZU Crystal 8K Receiver 00.00.01.10 Fac 37B0 0036 37B0 0037 2 "
    "20261207_14_17_42.exe"
)

SPECS = {
    "mouse": {
        "official": OFFICIAL_MOUSE,
        "official_sha256": "a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f",
        "model": "LAMZU ORCUS H20 8K",
        "fw": "00.00.01.10",
        "title": "LAMZU ORCUS H20 8K Mouse W225 SET-DOWN SMOOTHING EXPERIMENTAL UPDATER",
        "output": "ORCUS-H20-W225-MOUSE-ONLY.exe",
        "images": [
            (
                "1.hex",
                LAB / "W225.hex",
                "W225-CPURAD",
                "3c1c1cbe729f370144f89eab90b32cd73d04eb5fdf317f9a89fe50948160ee85",
                None,
            )
        ],
        "role": "mouse",
    },
    "receiver": {
        "official": OFFICIAL_RECEIVER,
        "official_sha256": "5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f",
        "model": "LAMZU Crystal 8K",
        "fw": "00.00.01.10",
        "title": "LAMZU Crystal 8K Receiver R43 WIRELESS 8K EXPERIMENTAL UPDATER",
        "output": "CRYSTAL-8K-R43-RECEIVER-ONLY.exe",
        "images": [
            (
                "1.hex",
                V110 / "inputs" / "receiver_cpuapp.hex",
                "CPUAPP-1.10",
                "d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1",
                OFFLINE / "Receiver" / "CPUAPP-1.10.hex",
            ),
            (
                "2.hex",
                LAB / "rx" / "R43.hex",
                "R43-CPURAD",
                "ba0ee0be213b96f7b00527fb2e0563df88ce337ea84c4f19b76246147513fe43",
                OFFLINE / "Receiver" / "R43-CPURAD.hex",
            ),
        ],
        "role": "receiver",
    },
}

HOST_NAMES = [
    "HidSharp.dll",
    "ICSharpCode.SharpZipLib.dll",
    "INIFileParser.dll",
    "SmoothProgressBar.dll",
    "XVI.meta",
    "XVI.zip",
]


def read_official(spec: dict) -> dict:
    source = OFFICIAL_DIR / spec["official"]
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


def candidate_facts(spec: dict) -> dict:
    images = []
    for name, source, role, expected_sha, release_copy in spec["images"]:
        if not source.is_file():
            raise FileNotFoundError(source)
        actual = file_sha(source)
        if actual != expected_sha:
            raise ValueError(f"{role}: candidate hash changed: {actual}")
        if release_copy is not None:
            if not release_copy.is_file():
                raise FileNotFoundError(release_copy)
            if file_sha(release_copy) != expected_sha:
                raise ValueError(f"{role}: release copy differs from source")
        images.append(
            {
                "member": name,
                "role": role,
                "path": source,
                "sha256": actual,
                "bytes": source.stat().st_size,
                "release_copy": str(release_copy) if release_copy is not None else None,
            }
        )
    return images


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


def compile_packager(tool: Path, official: dict) -> Path:
    if not CSC.is_file():
        raise FileNotFoundError(CSC)
    tool.mkdir(parents=True, exist_ok=True)
    shutil.copy2(official["source"], tool / "FirmwareUpdate.exe")
    for name in HOST_NAMES[:4]:
        (tool / name).write_bytes(official["host_files"][name])
    source = LAB / "UpdaterPackager.cs"
    shutil.copy2(source, tool / "UpdaterPackager.cs")
    executable = tool / "UpdaterPackager.exe"
    subprocess.run(
        [
            str(CSC),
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
            if plaintext != image["path"].read_bytes():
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
            raise ValueError("official launcher section changed: " + name)
    if authenticode_signed(exe):
        raise ValueError("unexpected Authenticode signature on generated updater")

    # Exercise the original updater's own extraction path without running it.
    vendor_extract = work / (
        "vendor-extract-" + spec["role"] + "-" + hashlib.sha256(generated).hexdigest()[:8]
    )
    result = subprocess.run(
        [str(tool / "UpdaterPackager.exe"), "extract", str(exe), str(vendor_extract)],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.stdout.strip() != "extract=true":
        raise ValueError("vendor extraction did not succeed: " + result.stdout + result.stderr)
    for name in HOST_NAMES:
        extracted = vendor_extract / name
        expected = host_files[name]
        if not extracted.is_file() or extracted.read_bytes() != expected:
            raise ValueError("vendor-extracted host file mismatch: " + name)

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
        (stage / image["member"]).write_bytes(image["path"].read_bytes())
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
    result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=180)
    host_blob = blob_path.read_bytes()
    if xvi.decrypt_host_blob(host_blob)["salt"] == original["meta"]["salt"]:
        raise ValueError("new package reused the official salt")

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


def write_readme(out: Path, reports: dict) -> None:
    lines = [
        "# W225 / R43 1.10 固件更新器（社区实验构建）",
        "",
        "> 两份更新器以官方 1.10 更新器为母本，使用该更新器内置的打包组件封装本地候选固件。"
        "原厂安装器未修改；生成的副本没有 Authenticode 数字签名，本轮也没有连接硬件测试。"
        "请在可恢复的实验环境中评估兼容性。",
        "",
        "## 文件",
        "",
        "| 文件 | 目标 | 载荷 |",
        "|---|---|---|",
        f"| [`{reports['mouse']['file']}`]({reports['mouse']['file']}) | ORCUS H20 8K Mouse，VID:PID 37B0:0042 | W225 CPURAD（1.hex） |",
        f"| [`{reports['receiver']['file']}`]({reports['receiver']['file']}) | Crystal 8K Receiver，VID:PID 37B0:0036 | CPUAPP-1.10（1.hex）+ R43 CPURAD（2.hex） |",
        "",
        "鼠标更新器只包含 CPURAD；官方 1.10 鼠标安装器同样未提供独立 CPUAPP 镜像。接收器更新器包含 "
        "CPUAPP-1.10 与当前 R43 CPURAD，R43 放在第二个写入槽位。",
        "",
        "W225 以 W223/R43 为基线，加入 set-down 平滑模式：配置页 8（GET/SET 魔数 0x7f58）的 flags bits5-6 "
        "选择原厂或 reduced 模式。reduced 模式在 arm 时写 `0C:4D=0x02`、`18:54=0x02`，并逐项读回校验；"
        "不修改 `0D:4F`（Ripple_Control）。W225 的 `cfg_get8` 删除 w3/w4 返回字段，驱动不应依赖残留回复缓冲。"
        "其余参数沿用 W223/W222：320 MHz 启动时钟、无线参考闭环、传输切换、五相 SensorLock 与私有配置页 8。"
        "接收器使用当前 R43 CPURAD，与 W223/R43 包逐字节相同；候选说明见 "
        "[W225-LAB README](../../research/W225-LAB/README.md)。",
        "",
        "## 构建方式",
        "",
        "- 更新器以官方 1.10 的 `FirmwareUpdate.exe` 为母本；`.text`、`.sdata`、`.reloc` 逐字节保留，只替换内嵌的 `HSTXVI01` 载荷资源。",
        "- 内嵌 Config 使用 `IsFactoryProduceMode=0`（Lab 模式）：界面显示 Experimental，启动后需用户显式点击更新，不会自动开始。",
        "- 固件槽位、VID/PID、传输和校验设置沿用官方 1.10。载荷为本地实验候选。",
        "- 构建和校验过程不运行生成的更新器、不连接设备；实际设备兼容性需在目标硬件上单独确认。",
        "",
        "## 验证",
        "",
        "每个 EXE 已用两条路径验证：",
        "",
        "1. Python 侧再次解析生成后的 `HSTXVI01`，核对各层 HMAC、ZIP 成员与 XVI1 载荷，并确认解出的 HEX 与候选文件逐字节一致；",
        "2. 调用官方 1.10 程序集内置的 `XviProtect.TryExtractHostPayload`（不启动界面）重新提取并核对六个主机文件。",
        "",
        f"- 鼠标 EXE SHA-256：`{reports['mouse']['sha256']}`",
        f"- 接收器 EXE SHA-256：`{reports['receiver']['sha256']}`",
        "- 文件哈希见 [`SHA256SUMS.txt`](SHA256SUMS.txt)，载荷与容器详情见 [`manifest.json`](manifest.json)。",
        "- 载荷副本保存在 [`Firmware`](Firmware)。",
        "",
        "## 重建脚本",
        "",
        "本目录附有 [`Build-W225-R43-Updater.ps1`](Build-W225-R43-Updater.ps1)。在仓库环境中运行：",
        "",
        "```powershell",
        "cd D:\\code\\ViperV4Pro-OpenConfig\\OrcusConfig\\release\\W225-R43-1.10-CUSTOM-UPDATER",
        ".\\Build-W225-R43-Updater.ps1 -Replace",
        "```",
        "",
        "脚本会调用 [W225-LAB 构建脚本](../../research/W225-LAB/build_updater_1.10.py)，"
        "依赖 [UpdaterPackager.cs](../../research/W225-LAB/UpdaterPackager.cs)、官方 1.10 安装器、W225/R43 候选源以及本机 Python/.NET Framework 4.x。"
        "`-Help` 可查看用法；不传 `-Replace` 时不会覆盖已经存在的输出目录。",
        "",
        "官方打包组件在每次重建时生成新的 salt 和 AES IV，所以 EXE 的 SHA-256 会变化，但解出的固件明文应保持一致。"
        "更完整的容器结构、前置条件和故障排查见 [1.10 打包教程](../../research/W215-LAB/UPDATER-PACKAGING.md)。",
        "",
    ]
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def write_checksums(out: Path) -> None:
    manifest = out / "SHA256SUMS.txt"
    lines = []
    for path in sorted((p for p in out.rglob("*") if p.is_file() and p != manifest), key=lambda p: p.relative_to(out).as_posix()):
        lines.append(f"{file_sha(path)}  {path.relative_to(out).as_posix()}")
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace", action="store_true", help="replace an existing output directory")
    args = parser.parse_args()
    if OUTPUT.exists() and not args.replace:
        print(f"error: {OUTPUT} already exists; pass --replace", file=sys.stderr)
        return 1
    if not OFFICIAL_DIR.is_dir():
        print(f"error: official folder missing: {OFFICIAL_DIR}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="orcus-w225-updater-") as temp:
        work = Path(temp)
        out = work / "out"
        out.mkdir()
        (out / "Firmware").mkdir()
        official = {role: read_official(spec) for role, spec in SPECS.items()}
        images = {role: candidate_facts(spec) for role, spec in SPECS.items()}
        tool = work / "tool"
        compile_packager(tool, official["mouse"])
        reports = {}
        for role, spec in SPECS.items():
            for image in images[role]:
                shutil.copy2(image["path"], out / "Firmware" / image["path"].name)
            reports[role] = build_package(
                spec, official[role], images[role], tool, work, out
            )
        document = {
            "schema": 1,
            "target": "ORCUS H20 8K Mouse W225 set-down smoothing candidate / Crystal 8K Receiver R43",
            "base_stock": "official ORCUS/Crystal 1.10",
            "build_type": "community experimental",
            "provenance": "local build using the upstream 1.10 updater's own packaging components and local firmware candidates",
            "source_installers_modified": False,
            "updater_copies_modified": True,
            "authenticode_signed": False,
            "hardware_validation": "not performed in this build",
            "device_compatibility": "requires validation on target hardware",
            "automatic_flash": False,
            "build_hash": "changes between rebuilds because the upstream packer generates fresh salt and IV",
            "updater_engine": "upstream 1.10 FirmwareUpdate 5.0.0.9 assembly; .text/.sdata/.reloc unchanged",
            "packaging_implementation": "upstream XviProtect + ZipHelper invoked by UpdaterPackager.cs; HSTXVI01 replaced via Win32 UpdateResourceW",
            "packages": reports,
            "not_included": [
                "mouse CPUAPP binary (not present in the upstream 1.10 mouse installer)",
                "hardware validation results",
            ],
        }
        (out / "manifest.json").write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        write_readme(out, reports)
        shutil.copy2(
            LAB / "Build-W225-R43-Updater.ps1",
            out / "Build-W225-R43-Updater.ps1",
        )
        write_checksums(out)

        if OUTPUT.exists():
            shutil.rmtree(OUTPUT)
        shutil.copytree(out, OUTPUT)
        if {p.relative_to(OUTPUT) for p in OUTPUT.rglob("*") if p.is_file()} != {
            p.relative_to(out) for p in out.rglob("*") if p.is_file()
        }:
            raise RuntimeError("published file list differs from staged output")
        for role, report in reports.items():
            if file_sha(OUTPUT / report["file"]) != report["sha256"]:
                raise RuntimeError("published updater hash mismatch")
        for line in (OUTPUT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            digest, name = line.split("  ", 1)
            if file_sha(OUTPUT / name) != digest:
                raise RuntimeError("published checksum mismatch: " + name)

    print(json.dumps({
        "output": str(OUTPUT),
        "packages": {
            role: {
                "file": report["file"],
                "sha256": report["sha256"],
                "bytes": report["bytes"],
                "payloads": report["payloads"],
                "factory_mode": report["factory_mode"],
                "source_extractor_verified": report["source_extractor_verified"],
            }
            for role, report in reports.items()
        },
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
