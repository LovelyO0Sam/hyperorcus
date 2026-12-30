"""W3 independent mouse-only manual candidate from the exact shipped W2.
Only normal mouse HID submission staging; no M2, sensor or RF protocol change.
Never opens a device or invokes an updater; never overwrites old package files.
"""
import hashlib,json,shutil,sys,tempfile,unittest,zipfile
from pathlib import Path
from contextlib import contextmanager
from phase_usb_submit_copy_candidate import (ROOT,old_image,candidate,explore,W2_EXE,W2_HEX)
from phase_usb_submit_lifecycle import validate
from phase_low_latency_package import full_mouse_irq
from phase_rf_ack_lifecycle import compare as rf_compare
from phase_guard import isolated_patch,probe
from phase_mouse_motion_candidate import isolated_mouse_motion
from phase_wired_stack_candidate import isolated_stack,cost
DIR='LOW-LATENCY-W1-M1-W2-W3';EXE='ORCUS-H20-8K-W1-M1-W2-W3-MOUSE-ONLY.exe'
TITLE='ORCUS H20 8K W1 M1 W2 W3 - MOUSE ONLY LAB'
R2_EXE='3ec7ec750979f73c045c5207855a510f385112ae73a567071a6e7f798eec5e88'
R2_HEX='2009eafe029fe5763f7d2677af13ec0477a2583c44da8692795490f48240707f'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

@contextmanager
def isolated_submit(mouse,S,old,new):
    install=mouse.install;hits=[]
    def apply(builder):
        result=install(builder)
        for a,e in ((0x0e06e0ee,0x0e06e100),(0x23002c84,0x23002c9e)):
            p=S.flash_source(a);assert builder.image.get(p,e-a)==old.get(p,e-a)
            assert not any(x in builder.changes for x in range(p,p+e-a))
            builder.edit(a,new.get(p,e-a),'W3 normal USB submit local-to-persistent snapshot')
            hits.append(p)
        return result
    mouse.install=apply
    try:yield hits
    finally:mouse.install=install

def prepare():
    assert __debug__;sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import target as T,build,package as P,receiver as R,sensor as S,mouse as M,wired as W
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from superlamzu.emulation import Arm
    from superlamzu.common import Builder
    assert ROOT.resolve()==Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig') and T.RELEASE=='ZERO-beta10'
    release=(ROOT/'release').resolve();binroot=(ROOT/'bin').resolve();assert release.parent==binroot.parent==ROOT
    out=release/DIR;bundle=release/(DIR+'.zip');checksum=release/(bundle.name+'.sha256')
    assert not any(p.exists() for p in (out,bundle,checksum))
    seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
    w2dir=release/'LOW-LATENCY-W1-M1-W2';r2dir=release/'USB-QUEUE-GUARD-R2'
    previous=w2dir/'ORCUS-H20-8K-W1-M1-W2-MOUSE-ONLY.exe';r2=r2dir/'CRYSTAL-8K-R2-RECEIVER-ONLY.exe'
    assert sha(previous)==W2_EXE and sha(r2)==R2_EXE
    assert sha(w2dir/'W2-manifest.json')=='3a2a0cf01b134dd1b1c6c26ca4443156b3666933f31cd3a9f4727c3532b5d6ef'
    manifest=json.loads((w2dir/'W2-manifest.json').read_text(encoding='utf8'))
    protected={}
    for folder in (w2dir,r2dir,release/'LOW-LATENCY-W1-M1-R1',release/'WIRED-SOF-GUARD-W1',release/'MOTION-OBS-E1',release/'RESOURCE-AUDIT-E2'):
        for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
            digest,rel=line.split('  ',1);f=(folder/rel).resolve();assert f.is_relative_to(folder.resolve());protected[f]=digest
        protected[folder/'SHA256SUMS.txt']=sha(folder/'SHA256SUMS.txt')
    for ver in ('beta7','beta10'):
        mf=json.loads((release/ver/'installers.json').read_text(encoding='utf8'))
        for item in mf['installers'].values():protected[release/ver/item['file']]=item['sha256']
        if ver=='beta10':
            for role,fact in mf['firmware'].items():protected[build.OUTPUT/build.FILENAMES[role]]=fact['sha256']
    for fact in T.IMAGES.values():protected[fact.path]=fact.sha256
    source=[p for p in (binroot/'stock').glob('*.exe') if sha(p)==P.PACKAGES['mouse']['stock_sha256']]
    assert len(source)==1;source=source[0];protected[source]=P.PACKAGES['mouse']['stock_sha256']
    def check():
        for p,h in protected.items():assert sha(p)==h,f'Protected input changed: {p}'
    check()
    old=old_image();new=candidate(old)
    simple=explore(old,new);deep=validate(old,new)
    assert simple['cases_each']==160 and simple['instruction_and_write_byte_savings']==[(4,8)]
    loader=unittest.TestLoader();suite=unittest.TestSuite([loader.discover(str(ROOT),pattern='test_phase*.py'),loader.discover(str(ROOT),pattern='test_obs_e2_reader.py')])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite)
    assert tests.wasSuccessful() and tests.testsRun>=78
    with isolated_patch(Builder),isolated_mouse_motion(),isolated_stack(Builder) as stackhits,isolated_submit(M,S,old,new) as hits:
        builders,report=build._candidate()
    assert stackhits==['zero_sof_stamp','zero_spi_stamp','zero_sof_trim'] and hits==[0x0e06e0ee,0x0e08b59c]
    after=patched_image(builders['mouse']);assert after.mem==new.mem and after.entry==new.entry
    # Prior W1/M1/W2 functional paths retained on the actual new image.
    cases=[(ticks,x,y,ds,dp,True,0) for ticks in (1,2,4,8) for x,y in ((0,0),(65535,65535),(65534,65535),(0,65535)) for ds in (0,1,2,7) for dp in (0,1,2,7)]
    cases += [(ticks,65535,65535,ds,dp,enable,transport) for ticks in (1,2,4,8) for ds,dp in ((1,1),(2,1),(1,2),(0,0)) for enable,transport in ((False,0),(True,1))]
    assert probe(old,cases,M,W,S,Arm)==probe(after,cases,M,W,S,Arm)
    stack=cost(old,after,M,W,S,Arm)
    assert all(s['instruction_savings_per_three']==[0,0] and s['stack_bytes_avoided_per_three']==[0,0] for s in stack['counts'].values())
    irq=full_mouse_irq(old,after,S,M,Arm)
    with tempfile.TemporaryDirectory(dir=binroot,prefix='w3-usb-pack-') as path:
        tmp=Path(path).resolve();assert tmp.parent==binroot;stage=tmp/DIR;stage.mkdir();preview=tmp/'preview';preview.mkdir()
        spec=dict(P.PACKAGES['mouse'],name=EXE,title=TITLE)
        def read(exe,role,expected,title):
            item=P.PACKAGES[role]
            names={*P.SUPPORT_FILES,*(T.IMAGES[r].filename for r in item['roles'])}
            data=P._payload(P._run(seven,'x','-so',str(exe),P.PAYLOAD,cwd=tmp),names)
            for r,h in expected.items():assert P._sha256(data[T.IMAGES[r].filename])==h
            P._config(data[P.CONFIG],dict(item,title=title),manual=True)
            assert P._sha256(P._run(seven,'x','-so',str(exe),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,'t',str(exe),cwd=tmp)
            return data
        md=read(previous,'mouse',{'mouse':W2_HEX},'ORCUS H20 8K W1 M1 W2 - MOUSE ONLY LAB')
        f=tmp/'old-w2.hex';f.write_bytes(md[T.IMAGES['mouse'].filename]);im=Image(f)
        assert im.mem==old.mem and im.entry==old.entry
        rd=read(r2,'receiver',{'receiver_cpurad':R2_HEX,'receiver_cpuapp':T.IMAGES['receiver_cpuapp'].sha256},'CRYSTAL 8K R2 USB QUEUE GUARD - RECEIVER ONLY LAB')
        f=tmp/'r2.hex';f.write_bytes(rd[T.IMAGES['receiver_cpurad'].filename]);rx=Image(f)
        rf=rf_compare(rx,old,rx,after,R,S,Arm)
        rec=[('w2',previous,W2_HEX,'ORCUS H20 8K W1 M1 W2 - MOUSE ONLY LAB')]
        titles={'m1':'ORCUS H20 8K W1 M1 - MOUSE ONLY LAB','beta10':'SuperLamzu ORCUS H20 8K Mouse ZERO beta10','beta7':'SuperLamzu ORCUS H20 8K Mouse ZERO beta7','e1':'ORCUS H20 8K MOTION OBS E1 - MOUSE ONLY LAB','e2':'ORCUS H20 8K RESOURCE AUDIT E2 - MOUSE ONLY LAB','w1':'ORCUS H20 8K WIRED SOF GUARD W1 - MOUSE ONLY LAB'}
        for label,title in titles.items():
            d=manifest['recoveries'][label];f=w2dir/d['file']
            assert sha(f)==d['sha256'];rec.append((label,f,d['embedded_hex_sha256'],title))
        recmeta={}
        for label,f,h,title in rec:
            read(f,'mouse',{'mouse':h},title)
            assert P._sfx_prefix(f.read_bytes())==P._sfx_prefix(source.read_bytes())
            dest=stage/('recovery-'+label);dest.mkdir();dest=dest/f.name;shutil.copyfile(f,dest)
            assert sha(dest)==sha(f)
            recmeta[label]=dict(file=dest.relative_to(stage).as_posix(),sha256=sha(dest),embedded_hex_sha256=h,actual_downgrade_tested=False)
        path=preview/'MOUSE.hex';builders['mouse'].write(path);im=Image(path)
        assert im.mem==after.mem and im.entry==after.entry
        artifacts={'mouse':dict(file=path.name,sha256=sha(path),changed_bytes=len(builders['mouse'].changes),stock_sha256=T.IMAGES['mouse'].sha256)}
        item=P._package(source,P._sfx_prefix(source.read_bytes()),spec,preview,dict(artifacts=artifacts),seven,tmp)
        f=tmp/item['file'];assert sha(f)==item['sha256'];shutil.copyfile(f,stage/f.name)
        nd=read(stage/f.name,'mouse',{'mouse':artifacts['mouse']['sha256']},TITLE)
        assert nd[T.IMAGES['mouse'].filename]==path.read_bytes()
        shutil.copyfile(ROOT/'LOW-LATENCY-W1-M1-W2-W3-README.md',stage/'README-READ-FIRST.md')
        for name in ('LICENSE','NOTICE.md'):
            f=Path('D:/SuperLamzu')/name
            if f.is_file():shutil.copyfile(f,stage/('SuperLamzu-'+name))
        meta=dict(release=DIR,experimental=True,mouse_only=True,manual_update_only=True,hardware_flash_tested=False,
                  physical_latency_measured=False,native_sensorlock=False,protocol_changed=False,no_new_hardware_resources=True,
                  m2_included=False,receiver_unchanged=True,installer=item,firmware=artifacts,recoveries=recmeta,
                  validation=dict(simple=simple,lifecycle=deep,beta10=report['verification'],w1_freshness_cases=len(cases),w2_hooks_unchanged=stack),
                  full_mouse_irq=irq,ordinary_ack_r2=rf,unit_tests=tests.testsRun,protected_files=len(protected),
                  source={name:sha(ROOT/name) for name in ('phase_usb_submit_copy_candidate.py','phase_usb_submit_lifecycle.py',Path(__file__).name)})
        (stage/'W3-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        files=sorted(p for p in stage.rglob('*') if p.is_file())
        (stage/'SHA256SUMS.txt').write_text('\n'.join(sha(f)+'  '+f.relative_to(stage).as_posix() for f in files)+'\n',encoding='ascii')
        ztmp=tmp/bundle.name
        with zipfile.ZipFile(ztmp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for f in stage.rglob('*'):
                if f.is_file():z.write(f,arcname=DIR+'/'+f.relative_to(stage).as_posix())
        with zipfile.ZipFile(ztmp) as z:
            assert z.testzip() is None and all(hashlib.sha256(z.read(DIR+'/'+f.relative_to(stage).as_posix())).hexdigest()==sha(f) for f in stage.rglob('*') if f.is_file())
        check();assert not any(p.exists() for p in (out,bundle,checksum));shutil.copytree(stage,out)
        with bundle.open('xb') as f:f.write(ztmp.read_bytes())
        with checksum.open('x',encoding='ascii') as f:f.write(sha(bundle)+'  '+bundle.name+'\n')
        assert sha(bundle)==sha(ztmp)
        for f in stage.rglob('*'):
            if f.is_file():assert sha(out/f.relative_to(stage))==sha(f)
    check();return dict(directory=str(out),bundle=str(bundle),bundle_sha256=sha(bundle),bundle_size=bundle.stat().st_size,**meta)
if __name__=='__main__':print(json.dumps(prepare(),indent=2,ensure_ascii=False))

