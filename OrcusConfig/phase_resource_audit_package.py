"""Independent, manual E2 mouse-only package creation; never run an updater.

The sole input is the verified resource_timed candidate. No device queries,
bootloader image, receiver package, or persistent test HEX. Original E1, beta7
and formal beta10 stay byte-identical. Each recovery archive is verified.
"""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from phase_resource_audit_candidate import build_verified
from phase_obs_firmware import ROOT
ID="ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY"
DIR="RESOURCE-AUDIT-E2"
E1_EXE_SHA="6dc8555387da150fe73eba14de7edde1052def209a00954030a1e7bbd4c9e013"
E1_HEX_SHA="6b84e0e3c83451490c3525e61a06640bfb8a4c99479bf77ea798a5b64069f412"
E1_ZIP_SHA="7dab7b753188b23c4713b320a20b924f7d1674bc4e69ceb3891ac1d285866f2a"
E1_MANIFEST_SHA="3b839901815000f6655a0487e5f5e4071cbe86d629ab52402ac0f9bf823c1369"
E1_SUMS_SHA="77201f4660aaa21969fad051a6b85817a6717a91289f499e74f818f62adc36d4"
BETA7_MANIFEST_SHA="fe99a610d00d1c178afb870645eec84cd8023b9c38a357b29e509034be5a1bc9"
BETA7_EXE_SHA="2cedb91912d54a46837ef5b8a3922e4151b4b081d23c12cdbf7b5cff59638067"
BETA7_HEX_SHA="9b87ffbd07ce7b37f07b723ed5810e5de4606c92f859a92185ddb742404ae7bf"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import target as T,build,package as P
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    root=ROOT.resolve()
    assert root==Path(r"D:\code\ViperV4Pro-OpenConfig\OrcusConfig")
    release=(root/"release").resolve()
    assert release.parent==root
    out=release/DIR
    bundle=release/(ID+".zip")
    checksum_path=release/(bundle.name+".sha256")
    if any(p.exists() for p in (out,bundle,checksum_path)):
        raise FileExistsError("E2 output already exists; never overwrite")
    stock=(root/"bin/stock").resolve()
    assert stock.parent.parent==root
    candidates=[p for p in stock.glob("*.exe") if sha(p)==P.PACKAGES["mouse"]["stock_sha256"]]
    if len(candidates)!=1:
        raise FileNotFoundError("exact stock mouse updater missing")
    source=candidates[0]
    seven=Path(r"C:\Program Files\7-Zip\7z.exe")
    assert seven.is_file()
    # Recoveries are pinned to exact old package and original manifest digests.
    e1root=release/"MOTION-OBS-E1"
    e1zip=release/"ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.zip"
    e1manifest=e1root/"E1-manifest.json"
    sums=e1root/"SHA256SUMS.txt"
    assert sha(e1zip)==E1_ZIP_SHA and sha(e1manifest)==E1_MANIFEST_SHA and sha(sums)==E1_SUMS_SHA
    e1meta=json.loads(e1manifest.read_text(encoding="utf8"))
    e1installer=e1root/e1meta["installer"]["file"]
    assert sha(e1installer)==e1meta["installer"]["sha256"]==E1_EXE_SHA
    assert e1meta["firmware"]["mouse"]["sha256"]==E1_HEX_SHA
    e1hashes=dict((name,digest) for digest,name in
                  (line.split("  ",1) for line in sums.read_text(encoding="utf8").splitlines()))
    e1tools=["obs_e1_reader.py","phase_gpio.py","phase_gpio_live.py","phase_obs_firmware.py"]
    for name in e1tools:
        assert sha(e1root/"read-only-tool"/name)==e1hashes["read-only-tool/"+name]
    for name in ("phase_gpio.py","phase_gpio_live.py"):
        assert sha(root/name)==e1hashes["read-only-tool/"+name]
    beta7=release/"beta7"
    revpath=beta7/"installers.json"
    assert sha(revpath)==BETA7_MANIFEST_SHA
    rev=json.loads(revpath.read_text(encoding="utf8"))
    rec=rev["installers"]["mouse"]
    recover=beta7/rec["file"]
    assert sha(recover)==rec["sha256"]==BETA7_EXE_SHA
    assert rev["firmware"]["mouse"]["sha256"]==BETA7_HEX_SHA
    spec_e1=dict(P.PACKAGES["mouse"],title="ORCUS H20 8K MOTION OBS E1 - MOUSE ONLY LAB")
    spec_beta7=dict(P.PACKAGES["mouse"],title="SuperLamzu ORCUS H20 8K Mouse ZERO beta7")
    spec=dict(P.PACKAGES["mouse"],name=ID+".exe",
              title="ORCUS H20 8K RESOURCE AUDIT E2 - MOUSE ONLY LAB")

    # No command below invokes a device or launches updater. All tests in
    # these suites are pure parser/model tests.
    loader=unittest.TestLoader()
    suite=unittest.TestSuite([loader.discover(str(root),pattern="test_phase*.py"),
                              loader.discover(str(root),pattern="test_obs_e2_reader.py")])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite)
    assert tests.wasSuccessful() and tests.testsRun>=66
    base_beta10={role:sha(build.OUTPUT/name) for role,name in build.FILENAMES.items()}
    protected={p:sha(p) for p in (e1zip,e1installer,e1manifest,sums,recover,revpath)}
    # Re-run the verified candidate and obtain only a mouse temporary HEX.
    builders,report,summary=build_verified()
    b=builders["mouse"]
    checks=summary["checks"]
    assert checks["cases"]==24 and checks["zero_mmio_writes"] and checks["max_direct_stack"]==48
    assert checks["ram_writes_only_packet_stack"] and not checks["e1_magic_preserved"]
    assert summary["normal_beta10_features_verified"] and summary["receiver_unchanged"]
    binroot=(root/"bin").resolve()
    assert binroot.parent==root
    with tempfile.TemporaryDirectory(dir=binroot,prefix="resource-e2-pack-") as tmp:
        tmp=Path(tmp).resolve()
        assert tmp.parent==binroot
        preview=tmp/"preview";preview.mkdir()
        encoded=preview/"E2_MOUSE.hex"
        b.write(encoded)
        assert Image(encoded).mem==patched_image(b).mem
        assert Image(encoded).entry==b.image.entry
        report=dict(report,artifacts={"mouse":dict(file=encoded.name,sha256=sha(encoded),
                    changed_bytes=len(b.changes),stock_sha256=T.IMAGES["mouse"].sha256)})
        # Inspect actual nested recovery archives, not just file names.
        for exe,expected_hex,recovery_spec in ((e1installer,E1_HEX_SHA,spec_e1),
                                               (recover,BETA7_HEX_SHA,spec_beta7)):
            raw=P._run(seven,"x","-so",str(exe),P.PAYLOAD,cwd=tmp)
            files=P._payload(raw,{*P.SUPPORT_FILES,T.IMAGES["mouse"].filename})
            assert P._sha256(files[T.IMAGES["mouse"].filename])==expected_hex
            P._config(files[P.CONFIG],recovery_spec,manual=True)
            assert P._sha256(P._run(seven,"x","-so",str(exe),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            assert P._sfx_prefix(exe.read_bytes())==P._sfx_prefix(source.read_bytes())
            P._run(seven,"t",str(exe),cwd=tmp)
        result=P._package(source,P._sfx_prefix(source.read_bytes()),spec,preview,report,seven,tmp)
        installer=tmp/spec["name"]
        assert sha(installer)==result["sha256"] and result["images_in_order"]==["mouse"]
        assert all(sha(build.OUTPUT/name)==base_beta10[role] for role,name in build.FILENAMES.items())
        assert all(sha(p)==digest for p,digest in protected.items())
        # Stage the full deliverable before publishing; do not publish a loose HEX.
        stage=tmp/DIR;stage.mkdir()
        e1recover=stage/"recovery-e1";e1recover.mkdir()
        beta7recover=stage/"recovery-beta7";beta7recover.mkdir()
        tools=stage/"read-only-tool";tools.mkdir()
        shutil.copyfile(installer,stage/installer.name)
        shutil.copyfile(e1installer,e1recover/e1installer.name)
        shutil.copyfile(e1manifest,e1recover/e1manifest.name)
        rtools=e1recover/"read-only-tool";rtools.mkdir()
        for name in e1tools:shutil.copyfile(e1root/"read-only-tool"/name,rtools/name)
        shutil.copyfile(recover,beta7recover/recover.name)
        for name in ("obs_e2_reader.py","phase_gpio_live.py","phase_gpio.py"):
            shutil.copyfile(root/name,tools/name)
        shutil.copyfile(root/"RESOURCE-AUDIT-E2-README.md",stage/"README-READ-FIRST.md")
        for name in ("LICENSE","NOTICE.md"):
            support=Path("D:/SuperLamzu")/name
            if support.exists():shutil.copyfile(support,stage/("SuperLamzu-"+name))
        meta=dict(release="ZERO-RESOURCE-AUDIT-E2",mouse_only=True,manual_update_mode=True,
            automatic_update_or_flash=False,hardware_flash_tested=False,ordinary_beta10_unchanged=True,
            e1_experimental_get_replaced=True,
            diagnostic=dict(group=1,command="0x96",op=51,magic="0x00d8",schema=2,
                            request_len=8,reply_len=46,peripheral_reads="E1 verified GPIO/GRTC only",
                            writes_mmio=False,resource_allocation=False,atomic_snapshot=False,
                            frame_clock_verified=False),
            installer=result,firmware=report["artifacts"],original_stock_updater=dict(
                file=source.name,sha256=sha(source),factory_mode_caution=True),
            recovery_e1=dict(file="recovery-e1/"+e1installer.name,sha256=E1_EXE_SHA,
                embedded_hex_sha256=E1_HEX_SHA,previous_e1_installed_and_one_get_confirmed=True,
                actual_downgrade_from_e2_verified=False,registered_manual_package_verified=True,archive_test=True),
            recovery_beta7=dict(file="recovery-beta7/"+recover.name,sha256=BETA7_EXE_SHA,
                embedded_hex_sha256=BETA7_HEX_SHA,actual_downgrade_from_e2_verified=False,
                registered_manual_package_verified=True,archive_test=True),
            baseline_beta10_unchanged=base_beta10,vendor_updater_sha256=P.UPDATER_HASH,
            offline_verification=summary,unit_test_count=tests.testsRun,
            important="Experimental resource audit only; current hardware not flashed; not SensorLock.")
        (stage/"E2-manifest.json").write_text(json.dumps(meta,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
        files=sorted(p for p in stage.rglob("*") if p.is_file())
        (stage/"SHA256SUMS.txt").write_text("\n".join(sha(p)+"  "+p.relative_to(stage).as_posix() for p in files)+"\n",
                                            encoding="utf8")
        ziptmp=tmp/bundle.name
        with zipfile.ZipFile(ziptmp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for file in sorted(stage.rglob("*")):
                if file.is_file():z.write(file,arcname=DIR+"/"+file.relative_to(stage).as_posix())
        with zipfile.ZipFile(ziptmp) as z:
            assert z.testzip() is None
            expected={DIR+"/"+p.relative_to(stage).as_posix() for p in stage.rglob("*") if p.is_file()}
            assert len(z.infolist())==len(expected) and set(z.namelist())==expected
            for file in stage.rglob("*"):
                if file.is_file():
                    assert hashlib.sha256(z.read(DIR+"/"+file.relative_to(stage).as_posix())).hexdigest()==sha(file)
        # Publish only verified, independent outputs; if concurrent change,
        # stop without overwriting. Both paths are within this project's release.
        if any(p.exists() for p in (out,bundle,checksum_path)):
            raise FileExistsError("E2 output appeared concurrently")
        shutil.copytree(stage,out)
        with bundle.open("xb") as f:
            f.write(ziptmp.read_bytes())
        assert sha(bundle)==sha(ziptmp)
        for file in stage.rglob("*"):
            if file.is_file():assert sha(out/file.relative_to(stage))==sha(file)
        assert sha(out/installer.name)==result["sha256"]
        assert sha(out/"recovery-e1"/e1installer.name)==E1_EXE_SHA
        assert sha(out/"recovery-beta7"/recover.name)==BETA7_EXE_SHA
        with checksum_path.open("x",encoding="ascii") as f:
            f.write(sha(bundle)+"  "+bundle.name+"\n")
    assert all(sha(p)==digest for p,digest in protected.items())
    assert all(sha(build.OUTPUT/name)==base_beta10[role] for role,name in build.FILENAMES.items())
    return dict(folder=str(out),installer=installer.name,installer_sha256=result["sha256"],
                embedded_hex_sha256=report["artifacts"]["mouse"]["sha256"],
                recovery_e1_sha256=E1_EXE_SHA,recovery_beta7_sha256=BETA7_EXE_SHA,
                bundle=str(bundle),bundle_size=bundle.stat().st_size,bundle_sha256=sha(bundle),
                unit_test_count=tests.testsRun,verification_cases=checks["cases"],
                bundled_receiver_count=0,approved_manual_update_only=True,hardware_flash_tested=False,
                baseline_beta10_unchanged=True)


if __name__=="__main__":
    print(json.dumps(prepare(),indent=2))