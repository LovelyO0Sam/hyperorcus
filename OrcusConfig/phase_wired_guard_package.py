"""Build a standalone wired SOF freshness guard candidate from exact ZERO beta10.
Offline only: never launch updater or contact HID. Receivers remain unchanged.
"""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from phase_guard import ROOT, isolated_patch, run as check_guard
from phase_wired_guard_cost import run as check_cost
from phase_resource_audit_package import (
    E1_EXE_SHA, E1_HEX_SHA, E1_ZIP_SHA, E1_MANIFEST_SHA, E1_SUMS_SHA,
    BETA7_MANIFEST_SHA, BETA7_EXE_SHA, BETA7_HEX_SHA,
)

ID = "ORCUS-H20-8K-WIRED-SOF-GUARD-W1-MOUSE-ONLY"
DIR = "WIRED-SOF-GUARD-W1"
PINNED = {
    "phase_guard.py": "8790ab7bdc70466a680e852eca0dafa5dfa5558305ef0e472cdb320ffe35e795",
    "phase_wired_guard_cost.py": "6993bedd3bcd63da9f9d0f35e7b1c13f7cae4c6de8788059aac765c6e239c012",
    "release/beta10/installers.json": "969543168d72899aa51aa278c76668473fce52594908d51e20042d90a49295e6",
    "release/RESOURCE-AUDIT-E2/E2-manifest.json": "d6937f4aa160d2819e3af8b6992f5e2569795937dfb03f6c0ae1e8f550a938c5",
    "release/RESOURCE-AUDIT-E2/SHA256SUMS.txt": "0e3ddb77999b8d8d3948fb829ea5d3c3cbc2549d2cdfd4ca477949bd1bbdec58",
    "release/ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY.zip": "f78d787f2620081c60a143de98a375adf2c75a3416bdb77771f0cbd42bf046ce",
    "release/MOTION-OBS-E1/E1-manifest.json": E1_MANIFEST_SHA,
    "release/MOTION-OBS-E1/SHA256SUMS.txt": E1_SUMS_SHA,
    "release/ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.zip": E1_ZIP_SHA,
    "release/beta7/installers.json": BETA7_MANIFEST_SHA,
}
E2_EXE_SHA = "ea9c2d359520bdeed9dd3089cb45b8ea29cce9f403ca0730a59c3a7366e77a00"
E2_HEX_SHA = "460ac574dda86aba2da5c6f88b70c486b8de853ad99c6c535654829f3b9c753d"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verify_gui_protocol(image, tmp):
    """Compile the project's existing C# protocol tests in EMULATE mode only.
    Use a private pipe and Unicorn memory, not real HID, and a private exe.
    Same packet/recipe regression as verify_release.py, using the W1 image.
    """
    from ORCUS import mouse as M, sensor
    from superlamzu.emulation import Arm
    from superlamzu.verify import request
    csc = Path(os.environ["WINDIR"])/"Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    driver_path = tmp/"w1-protocol-emulate.exe"
    sources = [ROOT/n for n in ("Orcus.cs","Advanced.cs","Timings.cs","ProtocolTest.cs","WiredProtocol.cs")]
    result=subprocess.run([str(csc),"/nologo","/define:EMULATE",f"/out:{driver_path}",
                           *map(str,sources)],cwd=tmp,capture_output=True,timeout=45)
    if result.returncode:
        raise ValueError("EMULATE compile failed: "+result.stdout.decode(errors="replace"))
    requests=0
    with Arm(image,layout=sensor.LAYOUT) as arm:
        regs={(0,16):16}; page=0; rec=bytearray(16)
        def wr(cpu):
            nonlocal page
            register,value=cpu.reg("r0")&255,cpu.reg("r1")&255
            if register==127:page=value
            else:regs[page,register]=value
            return 1
        def rd(cpu):
            cpu.uc.mem_write(cpu.reg("r1"),bytes([regs.get((page,cpu.reg("r0")&255),0)]))
            return 1
        def transfer(cpu,write):
            if write:rec[:]=cpu.uc.mem_read(cpu.reg("r1"),16)
            else:cpu.uc.mem_write(cpu.reg("r1"),bytes(rec))
            return 0
        arm.stub(M.NVM_WRITE,effect=lambda cpu:transfer(cpu,True))
        arm.stub(M.NVM_READ,effect=lambda cpu:transfer(cpu,False))
        arm.stub(M.SCHEDULE_SAVE);arm.stub(M.RELOAD_DB)
        arm.uc.mem_map(M.TIMER,4096)
        arm.stub(0x0E084544,value=0xFFFFFFEA);arm.stub(M.SET_SENSOR_MODE)
        for delay in sensor.LAYOUT.delays:arm.stub(delay,value=1)
        arm.stub(sensor.WRITE,effect=wr);arm.stub(sensor.READ,effect=rd)
        arm.uc.mem_write(M.SENSOR_MODE,bytes([4]))
        arm.uc.mem_write(M.TICKS,bytes([8]))
        arm.stub(M.SENSOR_POST,value=0)
        arm.uc.mem_write(M.SENSOR_READY,bytes([1]))
        assert request(arm,0x16,(0,5,50,1,1),target=M)[0]==0xa0
        with subprocess.Popen([str(driver_path)],cwd=tmp,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)) as driver:
            try:
                for line in driver.stdout:
                    report=base64.b64decode(line)
                    assert len(report)==65 and report[0]==0 and report[5]==1
                    cmd=report[6];data=report[7:7+report[4]]
                    code,payload=request(arm,cmd,data,target=M)
                    assert code==0xa0
                    requests+=1
                    if cmd==0x16 and data[1] in (2,5,48):
                        arm.run(arm.u32(M.RECIPE_PTR)&~1,4,2)
                    if cmd==0x16 and data[1]==49:
                        arm.uc.mem_write(sensor.LAYOUT.stack+4,(11).to_bytes(4,"little"))
                        arm.ends.add(0x0E07F4F0);arm.run(0x0E07F3DE);arm.ends.remove(0x0E07F4F0)
                        assert rec[6]==255 and rec[8:11]==bytes([50,1,1])
                        assert (regs[7,66],regs[6,83],regs[6,98])==(50,1,1)
                    reply=bytes([0,0xa1,0,0,len(payload),1,cmd])+payload
                    driver.stdin.write(base64.b64encode(reply.ljust(65,bytes(1)))+bytes([10]))
                    driver.stdin.flush()
                assert driver.wait(timeout=15)==0
            finally:
                if driver.poll() is None:driver.kill()
        ratios=0
        for mode in (2,3,4,6,7):
            for variant in (1,2,3):
                for ticks in (1,2,4,8):
                    arm.uc.mem_write(M.TICKS,bytes([ticks]));arm.uc.mem_write(M.SENSOR_MODE,bytes([mode]))
                    for ratio in (1,2):
                        assert request(arm,0x16,(0,2,37+ratio),target=M)[0]==0xa0
                        assert request(arm,0x16,(0,48,88,39),target=M)[0]==0xa0
                        regs.clear()
                        arm.run(arm.u32(M.RECIPE_PTR)&~1,mode,variant,count=200000)
                        mult=32//ticks//ratio
                        assert (regs[7,66],regs[6,83],regs[6,98])==(25,mult,mult)
                        assert (regs[6,107],regs[12,77],regs[24,84],regs[5,68],page)==(16,39,39,4+(mode==2 or variant==1),0)
                        assert request(arm,0x96,(0,48),target=M)[1][2:]==bytes([23,88,39])
                        ratios+=1
    assert requests>100 and ratios==120
    return dict(emulate_only=True,physical_hid_access=False,protocol_requests=requests,ratio_recipe_cases=ratios)


def prepare():
    if not __debug__:raise RuntimeError("Do not disable verification assertions")
    root=ROOT.resolve()
    assert root==Path(r"D:\code\ViperV4Pro-OpenConfig\OrcusConfig")
    sys.path.insert(0,str(root/"bin/source"))
    from ORCUS import target as T,build,package as P
    from superlamzu.common import Builder
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    assert T.RELEASE=="ZERO-beta10"
    release=(root/"release").resolve()
    binroot=(root/"bin").resolve()
    assert release.parent==binroot.parent==root
    out=release/DIR;bundle=release/(ID+".zip");checksum=release/(bundle.name+".sha256")
    assert not any(p.exists() for p in (out,bundle,checksum)), "Never overwrite a release"
    protected={root/name:digest for name,digest in PINNED.items()}
    def verify_protected():
        for p,digest in protected.items():assert sha(p)==digest,f"Protected input changed: {p}"
    verify_protected()
    beta=release/"beta10"
    original=json.loads((beta/"installers.json").read_text(encoding="utf8"))
    for role,meta in original["installers"].items():
        protected[beta/meta["file"]]=meta["sha256"]
    for role,meta in original["firmware"].items():
        protected[build.OUTPUT/build.FILENAMES[role]]=meta["sha256"]
    # Pin every original diagnostic release file, including the readers.
    for folder,label in ((release/"RESOURCE-AUDIT-E2","E2"),(release/"MOTION-OBS-E1","E1")):
        for line in (folder/"SHA256SUMS.txt").read_text(encoding="utf8").splitlines():
            digest,name=line.split("  ",1)
            path=(folder/Path(name)).resolve()
            assert path.is_relative_to(folder.resolve())
            protected[path]=digest
    rev=json.loads((release/"beta7/installers.json").read_text(encoding="utf8"))
    recover_beta7=release/"beta7"/rev["installers"]["mouse"]["file"]
    assert rev["installers"]["mouse"]["sha256"]==BETA7_EXE_SHA
    assert rev["firmware"]["mouse"]["sha256"]==BETA7_HEX_SHA
    protected[recover_beta7]=BETA7_EXE_SHA
    verify_protected()
    recoveries={}
    for sub,exe,hexdigest,title,exedigest in (
        ("e2",release/"RESOURCE-AUDIT-E2"/"ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY.exe",
         E2_HEX_SHA,"ORCUS H20 8K RESOURCE AUDIT E2 - MOUSE ONLY LAB",E2_EXE_SHA),
        ("e1",release/"MOTION-OBS-E1"/"ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.exe",
         E1_HEX_SHA,"ORCUS H20 8K MOTION OBS E1 - MOUSE ONLY LAB",E1_EXE_SHA),
        ("beta7",recover_beta7,BETA7_HEX_SHA,"SuperLamzu ORCUS H20 8K Mouse ZERO beta7",BETA7_EXE_SHA),
    ):
        assert protected[exe]==exedigest
        recoveries[sub]=(exe,hexdigest,title,exedigest)
    stock=(root/"bin/stock").resolve();assert stock.parent.parent==root
    candidates=[p for p in stock.glob("*.exe") if sha(p)==P.PACKAGES["mouse"]["stock_sha256"]]
    assert len(candidates)==1
    source=candidates[0];protected[source]=P.PACKAGES["mouse"]["stock_sha256"]
    seven=Path(r"C:\Program Files\7-Zip\7z.exe");assert seven.is_file()
    spec=dict(P.PACKAGES["mouse"],name=ID+".exe",title="ORCUS H20 8K WIRED SOF GUARD W1 - MOUSE ONLY LAB")

    loader=unittest.TestLoader()
    suite=unittest.TestSuite([loader.discover(str(root),pattern="test_phase*.py"),
                             loader.discover(str(root),pattern="test_obs_e2_reader.py")])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite)
    assert tests.wasSuccessful() and tests.testsRun>=78
    report_guard=check_guard();report_cost=check_cost()
    assert report_guard["cases"]==288 and report_guard["unchanged_cases"]==128
    assert report_guard["ambiguous_cases_rejected"]==160 and report_guard["legacy_false_accepts"]==128
    assert report_cost["default_off_and_wireless_unchanged"] and len(report_cost["results"])==32
    assert report_guard["proven_flash_pool_remaining_bytes"]==30
    assert report_guard["largest_contiguous_free_bytes"]==14
    # Independently rebuild the single verified transformation; no other
    # resource experiments or diagnostic variants are installed.
    baselines={role:Image(build.OUTPUT/name) for role,name in build.FILENAMES.items()}
    plain,_=build._candidate()
    for role,b in plain.items():
        assert patched_image(b).mem==baselines[role].mem and b.image.entry==baselines[role].entry
    with isolated_patch(Builder) as hits:
        builders,report=build._candidate()
    assert hits==["zero_sof_trim"] and report["verification"]==report_guard["existing_verification"]
    mouse=builders["mouse"];im=patched_image(mouse)
    for role in ("receiver_cpuapp","receiver_cpurad"):
        assert patched_image(builders[role]).mem==baselines[role].mem
        assert builders[role].image.entry==baselines[role].entry
    assert im.mem.keys()==baselines["mouse"].mem.keys() and im.entry==baselines["mouse"].entry
    changed=sum(im.mem[a]!=v for a,v in baselines["mouse"].mem.items())
    assert changed>0
    # The only change to logical source is the isolated transform. Builder
    # may relocate later hooks inside its registered verified pools.
    changed_allocations=[
        dict(name=a["name"],baseline=old["address"],candidate=a["address"],
             baseline_bytes=old["bytes"],candidate_bytes=a["bytes"])
        for old,a in zip(plain["mouse"].allocations,mouse.allocations) if old!=a]
    assert [a["name"] for a in plain["mouse"].allocations]==[a["name"] for a in mouse.allocations]
    assert any(a["name"]=="zero_sof_trim" for a in changed_allocations)
    with tempfile.TemporaryDirectory(dir=binroot,prefix="wired-w1-pack-") as p:
        tmp=Path(p).resolve();assert tmp.parent==binroot
        preview=tmp/"preview";preview.mkdir()
        encoded=preview/"W1_MOUSE.hex";mouse.write(encoded)
        exported=Image(encoded)
        assert exported.mem==im.mem and exported.entry==im.entry
        gui=verify_gui_protocol(exported,tmp)
        artifact=dict(file=encoded.name,sha256=sha(encoded),changed_bytes=len(mouse.changes),
                      stock_sha256=T.IMAGES["mouse"].sha256,bytes_different_from_beta10=changed)
        report=dict(report,artifacts={"mouse":artifact})
        # Check every recovery's embedded HEX, explicit manual config, original
        # SFX/updater bytes and archive integrity, without running any updater.
        for exe,digest,title,_ in recoveries.values():
            files=P._payload(P._run(seven,"x","-so",str(exe),P.PAYLOAD,cwd=tmp),
                             {*P.SUPPORT_FILES,T.IMAGES["mouse"].filename})
            assert P._sha256(files[T.IMAGES["mouse"].filename])==digest
            P._config(files[P.CONFIG],dict(P.PACKAGES["mouse"],title=title),manual=True)
            assert P._sha256(P._run(seven,"x","-so",str(exe),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            assert P._sfx_prefix(exe.read_bytes())==P._sfx_prefix(source.read_bytes())
            P._run(seven,"t",str(exe),cwd=tmp)
        result=P._package(source,P._sfx_prefix(source.read_bytes()),spec,preview,report,seven,tmp)
        installer=tmp/spec["name"]
        assert sha(installer)==result["sha256"] and result["images_in_order"]==["mouse"]
        verify_protected()
        stage=tmp/DIR;stage.mkdir()
        shutil.copyfile(installer,stage/installer.name)
        recovery={}
        for sub,(exe,hexdigest,_,exedigest) in recoveries.items():
            folder=stage/("recovery-"+sub);folder.mkdir()
            removed=folder/exe.name;shutil.copyfile(exe,removed)
            assert sha(removed)==exedigest
            recovery[sub]=dict(file=removed.relative_to(stage).as_posix(),sha256=exedigest,
                               embedded_hex_sha256=hexdigest,archive_test=True,
                               manual_update_config_verified=True,actual_downgrade_from_w1_tested=False)
        shutil.copyfile(root/"WIRED-SOF-GUARD-W1-README.md",stage/"README-READ-FIRST.md")
        for name in ("LICENSE","NOTICE.md"):
            support=Path("D:/SuperLamzu")/name
            if support.exists():shutil.copyfile(support,stage/("SuperLamzu-"+name))
        reproducibility={n:sha(root/n) for n in ("phase_guard.py","phase_wired_guard_cost.py",
                                                Path(__file__).name,"WIRED-SOF-GUARD-W1-README.md")}
        manifest=dict(release="ZERO-WIRED-SOF-GUARD-W1",experimental=True,mouse_only=True,
                      manual_update_mode=True,automatic_update_or_flash=False,hardware_flash_tested=False,
                      measured_latency=False,ordinary_beta10_functionality=True,
                      original_default_wired_sync_off=True,existing_saved_settings_not_forcibly_reset=True,
                      e1_e2_experimental_get_not_present=True,native_sensorlock=False,
                      no_new_hardware_resources=True,wireless_instruction_counts_unchanged=True,
                      installer=result,firmware=report["artifacts"],recovery=recovery,
                      baseline_beta10_unchanged={role:meta["sha256"] for role,meta in original["firmware"].items()},
                      protected_sha256_count=len(protected),vendor_updater_sha256=P.UPDATER_HASH,
                      changed_allocations=changed_allocations,unit_test_count=tests.testsRun,
                      guard_verification=report_guard,cost_verification=report_cost,gui_protocol_verification=gui,
                      source_reproduction=reproducibility)
        (stage/"W1-manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
        files=sorted(p for p in stage.rglob("*") if p.is_file())
        (stage/"SHA256SUMS.txt").write_text("\n".join(sha(p)+"  "+p.relative_to(stage).as_posix()
                                                        for p in files)+"\n",encoding="ascii")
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
        verify_protected()
        assert not any(p.exists() for p in (out,bundle,checksum))
        shutil.copytree(stage,out)
        with bundle.open("xb") as f:f.write(ziptmp.read_bytes())
        assert sha(bundle)==sha(ziptmp)
        for file in stage.rglob("*"):
            if file.is_file():assert sha(out/file.relative_to(stage))==sha(file)
        with checksum.open("x",encoding="ascii") as f:f.write(sha(bundle)+"  "+bundle.name+"\n")
    verify_protected()
    return dict(folder=str(out),installer=installer.name,installer_sha256=result["sha256"],
                embedded_hex_sha256=artifact["sha256"],bundle=str(bundle),bundle_size=bundle.stat().st_size,
                bundle_sha256=sha(bundle),unit_test_count=tests.testsRun,
                guard_cases=report_guard["cases"],cost_cases=len(report_cost["results"]),
                beta10_functionality_verified=True,gui_protocol=gui,recoveries=recovery,
                new_resource_capture=False,hardware_flash_tested=False,receiver_images_unchanged=True)


if __name__=="__main__":
    print(json.dumps(prepare(),indent=2))

