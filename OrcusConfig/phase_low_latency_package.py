"""Independent W1+M1 mouse / R1 receiver manual installers.
Build from pinned beta10 and verify independent changes and mixed pair.
No real HID, updater execution, bootloader code, or production overwrite.
"""
import hashlib,json,shutil,sys,tempfile,unittest,zipfile
from pathlib import Path
from phase_wired_guard_package import ROOT,PINNED,sha,verify_gui_protocol,E2_EXE_SHA,E2_HEX_SHA
from phase_resource_audit_package import E1_EXE_SHA,E1_HEX_SHA,BETA7_EXE_SHA,BETA7_HEX_SHA
from phase_guard import isolated_patch,probe as wired_probe
from phase_mouse_motion_candidate import isolated_mouse_motion,static as motion_static,test_decode,SITE,END
from phase_receiver_idle_guard import (isolated_receiver_guard,check_static_space,direct_cases,lifecycle,
                                   HELPER,END as RX_END)
from phase_rf_ack_lifecycle import compare as rf_compare

DIR="LOW-LATENCY-W1-M1-R1"
MOUSE="ORCUS-H20-8K-W1-M1-MOUSE-ONLY"
RX="CRYSTAL-8K-R1-RECEIVER-ONLY"
PINS=dict(PINNED)
PINS.update({
 "phase_receiver_idle_guard.py":"4a2c9a8c3013c875a3a18f3ad255bc6d979213ee8ef2dada76dca5b8e53c7fc9",
 "phase_mouse_motion_candidate.py":"a2ca9aefbf8afad82da97afc808dff18ebe747da0d8fbe7ccd10cef46365c436",
 "phase_rf_ack_lifecycle.py":"11e86998f17953d043a56ff03bfc5762c1756b806318a70daf300b98d13db3b4",
 "release/WIRED-SOF-GUARD-W1/W1-manifest.json":"569ed2f1ec192a3393ce23b2e173407f7e34efc608d650eb200db0dbb2c88f61",
 "release/WIRED-SOF-GUARD-W1/SHA256SUMS.txt":"727879e4d5bd73c9b67fbeee5636a449f607f9d9b8eb27e265c7578488593d22",
 "release/ORCUS-H20-8K-WIRED-SOF-GUARD-W1-MOUSE-ONLY.zip":"d35a1f582bf7896a560d4c694f7e7d2b31fdfea75465ac922aca350920c64011",
})
W1_EXE="56fa4b095deddf892ec55ab32603639fc6eed15b8a3e3e794c4e40fc6ffddbb6"
W1_HEX="5ec501908e1b0db3949b0949f637dc1f201f07c0a726bba9c0cc18a7035b1c34"

def full_mouse_irq(old,new,sensor,M,Arm):
    """Actual native END IRQ to full decoder, direct/fallback and busy clear.
    Hardware MMIO/events and unrelated scheduling callbacks are synthetic.
    """
    from ORCUS import motion
    spi=0x5f9a5000;buf=0x23022000;conf=0x23022100
    results=[]
    for im in (old,new):
        with Arm(im,layout=sensor.LAYOUT) as c:
            c.uc.mem_map(spi,4096)
            c.put32(0x23006d04,spi);c.put32(0x2300bb78,buf)
            c.put32(0x2300d390,conf);c.put32(conf+0x47,SITE|1)
            c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1)
            c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
            c.uc.mem_write(0x2300f382,b"\x01")
            c.uc.mem_write(0x2300e1f0,b"\x06")
            log=[]
            def motion_callback(arm):
                assert arm.byte(0x2300e1f1)==1
                log.append(("direct",bytes(arm.uc.mem_read(arm.reg("r0"),6))))
                return 0
            def native_queue(arm):
                assert arm.byte(0x2300e1f1)==1
                log.append(("thread",bytes(arm.uc.mem_read(0x2300e04e,6))))
                return 0
            def done(arm):
                assert arm.byte(0x2300e1f1)==0
                log.append(("busy_cleared",arm.reg("r0"),arm.reg("r1")))
                return 0
            c.stub(motion.NATIVE_CALLBACK,effect=motion_callback)
            c.stub(0xe087d84,effect=native_queue)
            c.stub(0xe087d88,value=0)
            c.stub(0xe080412,value=0);c.stub(0xe08046e,effect=done)
            c.stub(0xe075858,value=0);c.stub(0xe075398,value=0);c.stub(0xe07d750,value=0)
            paths=[]
            for rate in (1,2,4,8):
                c.uc.mem_write(M.TICKS,bytes([rate]))
                for transport in (0,1):
                    for direct in (0,1):
                        for end,busy in ((1,1),(1,0),(0,1)):
                            c.uc.mem_write(motion.TRANSPORT,bytes([transport]))
                            c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]))
                            c.uc.mem_write(0x2300e1f1,bytes([busy]))
                            c.put32(spi+0x108,end)
                            payload=bytes([0xab,0x88,0xa5,0x01,0x80,0xff,0x7f])
                            c.uc.mem_write(buf,payload);c.uc.mem_write(0x2300e04e,b"\x55"*6)
                            log.clear();c.calls.clear()
                            c.run(0xe06d7a0)
                            assert bytes(c.uc.mem_read(buf,len(payload)))==payload
                            assert c.reg("sp")==sensor.LAYOUT.stack
                            if end and busy:
                                expect=bytes([1,1,1,0x80,0xff,0x7f])
                                wanted="direct" if transport and direct else "thread"
                                assert log==[(wanted,expect),("busy_cleared",0x2300bb84,1)]
                                assert c.byte(0x2300e1f1)==0 and c.u32(spi+0x108)==0
                            else:assert not log and c.byte(0x2300e1f1)==busy
                            # Actual branch function addresses are pinned; only
                            # return-address of the inner BL was relocated.
                            paths.append((list(log),list(c.calls),c.byte(0x2300e1f1),c.u32(spi+0x108),
                                          bytes(c.uc.mem_read(0x2300e04e,6))))
            results.append(paths)
    assert results[0]==results[1] and len(results[0])==48
    return dict(cases=48,rates=[1,2,4,8],transport_modes=2,direct_thread=True,
                irq_completion_and_busy_clear_same=True,hardware_events_stubbed=True)

def prepare():
    assert __debug__
    root=ROOT.resolve();assert root==Path(r"D:\code\ViperV4Pro-OpenConfig\OrcusConfig")
    sys.path.insert(0,str(root/"bin/source"))
    from ORCUS import build,target as T,receiver,sensor,mouse as M,wired as W,package as P
    from superlamzu.common import Builder
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from superlamzu.emulation import Arm
    from phase_rf_closedloop import exercise as aa_model
    assert T.RELEASE=="ZERO-beta10"
    release=(root/"release").resolve();binroot=(root/"bin").resolve()
    assert release.parent==binroot.parent==root
    out=release/DIR;bundle=release/(DIR+".zip");checksum=release/(bundle.name+".sha256")
    assert not any(p.exists() for p in (out,bundle,checksum))
    protected={root/k:v for k,v in PINS.items()}
    def verify_protected():
        for p,digest in protected.items():assert sha(p)==digest,f"Protected input changed: {p}"
    verify_protected()
    old=json.loads((release/"beta10/installers.json").read_text(encoding="utf8"))
    beta7=json.loads((release/"beta7/installers.json").read_text(encoding="utf8"))
    for version,meta in (("beta10",old),("beta7",beta7)):
        for info in meta["installers"].values():protected[release/version/info["file"]]=info["sha256"]
    for role,info in old["firmware"].items():protected[build.OUTPUT/build.FILENAMES[role]]=info["sha256"]
    for name in ("RESOURCE-AUDIT-E2","MOTION-OBS-E1","WIRED-SOF-GUARD-W1"):
        folder=release/name
        for line in (folder/"SHA256SUMS.txt").read_text(encoding="utf8").splitlines():
            digest,rel=line.split("  ",1)
            dest=(folder/Path(rel)).resolve();assert dest.is_relative_to(folder.resolve())
            protected[dest]=digest
    verify_protected()
    stock=(root/"bin/stock").resolve();assert stock.parent.parent==root
    original={}
    for role,spec in P.PACKAGES.items():
        c=[p for p in stock.glob("*.exe") if sha(p)==spec["stock_sha256"]];assert len(c)==1
        original[role]=c[0];protected[c[0]]=spec["stock_sha256"]
    seven=Path(r"C:\Program Files\7-Zip\7z.exe");assert seven.is_file()
    specs={
        "mouse":dict(P.PACKAGES["mouse"],name=MOUSE+".exe",title="ORCUS H20 8K W1 M1 - MOUSE ONLY LAB"),
        "receiver":dict(P.PACKAGES["receiver"],name=RX+".exe",title="CRYSTAL 8K SOF R1 - RECEIVER ONLY LAB"),
    }
    recovery=[]
    for version,meta in (("beta10",old),("beta7",beta7)):
        for role,spec in P.PACKAGES.items():
            install=meta["installers"][role]
            exe=release/version/install["file"]
            title=(f"SuperLamzu ORCUS H20 8K Mouse ZERO {version}" if role=="mouse" else
                   P.PACKAGES["receiver"]["title"])
            recovery.append((version,role,exe,title,{r:meta["firmware"][r]["sha256"] for r in spec["roles"]}))
    for label,folder,name,exe_sha,hex_sha,title in (
        ("e1","MOTION-OBS-E1","ORCUS-H20-8K-MOTION-OBS-E1-MOUSE-ONLY.exe",E1_EXE_SHA,E1_HEX_SHA,"ORCUS H20 8K MOTION OBS E1 - MOUSE ONLY LAB"),
        ("e2","RESOURCE-AUDIT-E2","ORCUS-H20-8K-RESOURCE-AUDIT-E2-MOUSE-ONLY.exe",E2_EXE_SHA,E2_HEX_SHA,"ORCUS H20 8K RESOURCE AUDIT E2 - MOUSE ONLY LAB"),
        ("w1","WIRED-SOF-GUARD-W1","ORCUS-H20-8K-WIRED-SOF-GUARD-W1-MOUSE-ONLY.exe",W1_EXE,W1_HEX,"ORCUS H20 8K WIRED SOF GUARD W1 - MOUSE ONLY LAB")):
        exe=release/folder/name;assert protected[exe]==exe_sha
        recovery.append((label,"mouse",exe,title,{"mouse":hex_sha}))
    loader=unittest.TestLoader()
    suite=unittest.TestSuite([loader.discover(str(root),pattern="test_phase*.py"),
                             loader.discover(str(root),pattern="test_obs_e2_reader.py")])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite)
    assert tests.wasSuccessful() and tests.testsRun>=78
    base={r:Image(build.OUTPUT/n) for r,n in build.FILENAMES.items()}
    plain,_=build._candidate()
    for role,b in plain.items():assert patched_image(b).mem==base[role].mem and b.image.entry==base[role].entry
    static_r=check_static_space(base["receiver_cpurad"],receiver)
    static_m=motion_static(plain["mouse"].image)
    # Match previous W1 alone without adding M1, then build the mixed pair.
    with isolated_patch(Builder) as only_w1:w1builders,_=build._candidate()
    assert only_w1==["zero_sof_trim"]
    with isolated_patch(Builder) as w1,isolated_mouse_motion() as m1, \
            isolated_receiver_guard(base["receiver_cpurad"]) as r1:
        builders,report=build._candidate()
    assert w1==["zero_sof_trim"] and m1==[SITE] and r1==[HELPER]
    image={r:patched_image(b) for r,b in builders.items()}
    w1img=patched_image(w1builders["mouse"])
    for r in image:assert image[r].entry==base[r].entry and image[r].mem.keys()==base[r].mem.keys()
    assert image["receiver_cpuapp"].mem==base["receiver_cpuapp"].mem
    mm=[a for a,v in w1img.mem.items() if image["mouse"].mem[a]!=v]
    rr=[a for a,v in base["receiver_cpurad"].mem.items() if image["receiver_cpurad"].mem[a]!=v]
    assert len(mm)==58 and all(SITE<=a<END for a in mm)
    assert len(rr)==30 and all(HELPER<=a<RX_END for a in rr)
    cases=[(ticks,x,y,ds,dp,True,0)
           for ticks in (1,2,4,8) for x,y in ((0,0),(65535,65535),(65534,65535),(0,65535))
           for ds in (0,1,2,7) for dp in (0,1,2,7)]
    cases += [(ticks,65535,65535,ds,dp,enable,transport)
              for ticks in (1,2,4,8) for ds,dp in ((1,1),(2,1),(1,2),(0,0))
              for enable,transport in ((False,0),(True,1))]
    assert len(cases)==288 and wired_probe(w1img,cases,M,W,sensor,Arm)==wired_probe(image["mouse"],cases,M,W,sensor,Arm)
    mcheck=test_decode(w1img,image["mouse"],sensor,Arm)
    irqcheck=full_mouse_irq(w1img,image["mouse"],sensor,M,Arm)
    rcheck=direct_cases(base["receiver_cpurad"],image["receiver_cpurad"],receiver,Arm)
    rlife=lifecycle(base["receiver_cpurad"],image["receiver_cpurad"],receiver,Arm)
    # Both mixed configurations demonstrate compatibility because no packet
    # encoding, control command, RF timings or receiver CPUAPP changed.
    rf=rf_compare(base["receiver_cpurad"],base["mouse"],image["receiver_cpurad"],image["mouse"],receiver,sensor,Arm)
    only_m=rf_compare(base["receiver_cpurad"],base["mouse"],base["receiver_cpurad"],image["mouse"],receiver,sensor,Arm)
    only_r=rf_compare(base["receiver_cpurad"],base["mouse"],image["receiver_cpurad"],base["mouse"],receiver,sensor,Arm)
    aa=aa_model(image["receiver_cpurad"],image["mouse"],receiver,sensor,Arm)
    assert aa["stock_pending_reapplies_and_consumes_unsent_queue"]
    with tempfile.TemporaryDirectory(dir=binroot,prefix="w1-m1-r1-pack-") as p:
        tmp=Path(p).resolve();assert tmp.parent==binroot
        preview=tmp/"preview";preview.mkdir()
        artifacts={}
        for role,b in builders.items():
            path=preview/(role.upper()+".hex")
            b.write(path);exported=Image(path)
            assert exported.mem==image[role].mem and exported.entry==image[role].entry
            artifacts[role]=dict(file=path.name,sha256=sha(path),changed_bytes=len(b.changes),
                                  stock_sha256=T.IMAGES[role].sha256)
        assert artifacts["receiver_cpuapp"]["sha256"]==T.IMAGES["receiver_cpuapp"].sha256
        gui=verify_gui_protocol(Image(preview/artifacts["mouse"]["file"]),tmp)
        report=dict(report,artifacts=artifacts)
        recmeta={}
        stage=tmp/DIR;stage.mkdir()
        for label,role,exe,title,hmark in recovery:
            spec=dict(P.PACKAGES[role],title=title)
            payload=P._run(seven,"x","-so",str(exe),P.PAYLOAD,cwd=tmp)
            data=P._payload(payload,{*P.SUPPORT_FILES,*(T.IMAGES[r].filename for r in spec["roles"])})
            for r,digest in hmark.items():assert P._sha256(data[T.IMAGES[r].filename])==digest
            P._config(data[P.CONFIG],spec,manual=True)
            assert P._sfx_prefix(exe.read_bytes())==P._sfx_prefix(original[role].read_bytes())
            assert P._sha256(P._run(seven,"x","-so",str(exe),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,"t",str(exe),cwd=tmp)
            if label=="w1":
                raw=tmp/"previous-w1.hex";raw.write_bytes(data[T.IMAGES["mouse"].filename])
                prev=Image(raw);assert prev.mem==w1img.mem and prev.entry==w1img.entry
            folder=stage/("recovery-"+label);folder.mkdir(exist_ok=True)
            path=folder/exe.name;assert not path.exists();shutil.copyfile(exe,path)
            assert sha(path)==protected[exe]
            recmeta[label+"/"+role]=dict(file=path.relative_to(stage).as_posix(),sha256=sha(path),
                         embedded_hex_sha256=hmark,archive_test=True,actual_downgrade_tested=False)
        installers={}
        for role,spec in specs.items():
            item=P._package(original[role],P._sfx_prefix(original[role].read_bytes()),spec,preview,report,seven,tmp)
            path=tmp/item["file"];assert sha(path)==item["sha256"] and item["images_in_order"]==list(spec["roles"])
            shutil.copyfile(path,stage/path.name);assert sha(stage/path.name)==item["sha256"]
            installers[role]=item
        shutil.copyfile(root/"LOW-LATENCY-W1-M1-R1-README.md",stage/"README-READ-FIRST.md")
        for name in ("LICENSE","NOTICE.md"):
            src=Path("D:/SuperLamzu")/name
            if src.exists():shutil.copyfile(src,stage/("SuperLamzu-"+name))
        verify_protected()
        meta=dict(release=DIR,experimental=True,protocol_changed=False,pair_required=False,
                  manual_update_only=True,hardware_flash_tested=False,physical_latency_measured=False,
                  native_sensorlock=False,new_resources=False,aa_producer_enabled=False,aa_owner_bug_fixed=False,
                  diagnostic_e1_e2_get_not_in_mouse=True,existing_beta10_wired_default_off=True,
                  installers=installers,firmware=artifacts,recoveries=recmeta,unit_test_count=tests.testsRun,
                  mouse_delta_from_w1=len(mm),receiver_delta_from_beta10=len(rr),receiver_cpuapp_stock=True,
                  beta10_verification=report["verification"],wired_unchanged_vs_w1_cases=len(cases),
                  mouse_native_static=static_m,mouse_motion_checks=mcheck,mouse_full_irq=irqcheck,
                  receiver_static=static_r,receiver_irq=rcheck,receiver_phase_lifecycle=rlife,
                  ordinary_ack_compatibility=dict(both=rf,mouse_only=only_m,receiver_only=only_r),
                  dormant_aa_model_diagnostic=aa,gui_protocol=gui,protected_files_count=len(protected),
                  source_reproduction={n:sha(root/n) for n in ("phase_guard.py","phase_mouse_motion_candidate.py",
                   "phase_receiver_idle_guard.py","phase_rf_ack_lifecycle.py",Path(__file__).name)})
        (stage/"M1-R1-manifest.json").write_text(json.dumps(meta,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
        files=sorted(p for p in stage.rglob("*") if p.is_file())
        (stage/"SHA256SUMS.txt").write_text("\n".join(sha(p)+"  "+p.relative_to(stage).as_posix() for p in files)+"\n",encoding="ascii")
        ztmp=tmp/bundle.name
        with zipfile.ZipFile(ztmp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for file in sorted(stage.rglob("*")):
                if file.is_file():z.write(file,arcname=DIR+"/"+file.relative_to(stage).as_posix())
        with zipfile.ZipFile(ztmp) as z:
            assert z.testzip() is None
            expected={DIR+"/"+f.relative_to(stage).as_posix() for f in stage.rglob("*") if f.is_file()}
            assert len(z.infolist())==len(expected) and set(z.namelist())==expected
            for f in stage.rglob("*"):
                if f.is_file():
                    assert hashlib.sha256(z.read(DIR+"/"+f.relative_to(stage).as_posix())).hexdigest()==sha(f)
        verify_protected()
        assert not any(p.exists() for p in (out,bundle,checksum))
        shutil.copytree(stage,out)
        with bundle.open("xb") as f:f.write(ztmp.read_bytes())
        assert sha(bundle)==sha(ztmp)
        for f in stage.rglob("*"):
            if f.is_file():assert sha(out/f.relative_to(stage))==sha(f)
        with checksum.open("x",encoding="ascii") as f:f.write(sha(bundle)+"  "+bundle.name+"\n")
    verify_protected()
    return dict(directory=str(out),bundle=str(bundle),bundle_size=bundle.stat().st_size,bundle_sha256=sha(bundle),
                installers=installers,firmware=artifacts,mouse_motion=mcheck,mouse_irq=irqcheck,receiver_irq=rcheck,
                receiver_lifecycle=rlife,gui_protocol=gui,rf_ack_cases_each=rf["scenarios"],
                recovery_count=len(recmeta),unit_test_count=tests.testsRun,real_device_accessed=False)

if __name__=="__main__":print(json.dumps(prepare(),indent=2))

