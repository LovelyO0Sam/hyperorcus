"""W1+M1+W2 mouse only manual installer. W2 ordinary existing hook cleanup.
No M2 code, new hardware resource, device I/O, GUI changes or shared output.
"""
import hashlib,json,shutil,sys,tempfile,unittest,zipfile
from pathlib import Path
from phase_wired_stack_candidate import ROOT,build_verified
from phase_low_latency_package import full_mouse_irq
from phase_rf_ack_lifecycle import compare as rf_compare
DIR='LOW-LATENCY-W1-M1-W2';EXE='ORCUS-H20-8K-W1-M1-W2-MOUSE-ONLY.exe'
M1_EXE='df671571708cf0d0d0b1d99bad8566cbe3f178aebc105a64f7d856f398dfff3a'
M1_HEX='37caa6b862adab1e47f8f74a66178356a7cc54c3eb01bcdb49aaaafd3242c617'
R2_EXE='3ec7ec750979f73c045c5207855a510f385112ae73a567071a6e7f798eec5e88'
R2_HEX='2009eafe029fe5763f7d2677af13ec0477a2583c44da8692795490f48240707f'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
    assert __debug__;sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import target as T,build,package as P,receiver as R,sensor as S,mouse as M
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from superlamzu.emulation import Arm
    assert ROOT.resolve()==Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig') and T.RELEASE=='ZERO-beta10'
    release=(ROOT/'release').resolve();binroot=(ROOT/'bin').resolve();assert release.parent==binroot.parent==ROOT
    out=release/DIR;bundle=release/(DIR+'.zip');checksum=release/(bundle.name+'.sha256');assert not any(p.exists() for p in (out,bundle,checksum))
    seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
    olddir=release/'LOW-LATENCY-W1-M1-R1';r2dir=release/'USB-QUEUE-GUARD-R2'
    old=olddir/'ORCUS-H20-8K-W1-M1-MOUSE-ONLY.exe';r2=r2dir/'CRYSTAL-8K-R2-RECEIVER-ONLY.exe'
    assert sha(old)==M1_EXE and sha(r2)==R2_EXE
    manifest=json.loads((olddir/'M1-R1-manifest.json').read_text(encoding='utf8'))
    assert sha(olddir/'M1-R1-manifest.json')=='ebb1d0e7882e4303431ee75ec608ac7af9970538be13c4b834c054549730b255'
    protected={}
    for folder in (olddir,r2dir,release/'WIRED-SOF-GUARD-W1',release/'MOTION-OBS-E1',release/'RESOURCE-AUDIT-E2'):
        for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
            digest,rel=line.split('  ',1);f=(folder/rel).resolve();assert f.is_relative_to(folder.resolve());protected[f]=digest
        protected[folder/'SHA256SUMS.txt']=sha(folder/'SHA256SUMS.txt')
    for ver in ('beta7','beta10'):
        mf=json.loads((release/ver/'installers.json').read_text(encoding='utf8'))
        for item in mf['installers'].values():protected[release/ver/item['file']]=item['sha256']
        if ver=='beta10':
            for role,fact in mf['firmware'].items():protected[build.OUTPUT/build.FILENAMES[role]]=fact['sha256']
    for fact in T.IMAGES.values():protected[fact.path]=fact.sha256
    source=[p for p in (binroot/'stock').glob('*.exe') if sha(p)==P.PACKAGES['mouse']['stock_sha256']];assert len(source)==1;source=source[0];protected[source]=P.PACKAGES['mouse']['stock_sha256']
    def check():
        for p,h in protected.items():assert sha(p)==h,f'Protected input changed: {p}'
    check()
    # Only the existing test suite; no M2 candidate or live diagnostic runs.
    loader=unittest.TestLoader();suite=unittest.TestSuite([loader.discover(str(ROOT),pattern='test_phase*.py'),loader.discover(str(ROOT),pattern='test_obs_e2_reader.py')])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite);assert tests.wasSuccessful() and tests.testsRun>=78
    b,n,summary=build_verified();before,after=patched_image(b['mouse']),patched_image(n['mouse'])
    changed=[a for a in before.mem if before.mem[a]!=after.mem[a]]
    assert len(changed)==404 and all(a==0x0e06dd08 or 0x0e0876c8<=a<0x0e0878cc for a in changed)
    assert b['mouse'].symbols['orcus_resume_saved']==n['mouse'].symbols['orcus_resume_saved']
    irq=full_mouse_irq(before,after,S,M,Arm)
    with tempfile.TemporaryDirectory(dir=binroot,prefix='w2-hook-pack-') as path:
        tmp=Path(path).resolve();assert tmp.parent==binroot;stage=tmp/DIR;stage.mkdir();preview=tmp/'preview';preview.mkdir()
        spec=dict(P.PACKAGES['mouse'],name=EXE,title='ORCUS H20 8K W1 M1 W2 - MOUSE ONLY LAB')
        def read(exe,role,expected,title):
            assert exe.is_file();item=P.PACKAGES[role]
            names={*P.SUPPORT_FILES,*(T.IMAGES[r].filename for r in item['roles'])}
            data=P._payload(P._run(seven,'x','-so',str(exe),P.PAYLOAD,cwd=tmp),names)
            for r,h in expected.items():assert P._sha256(data[T.IMAGES[r].filename])==h
            P._config(data[P.CONFIG],dict(item,title=title),manual=True)
            assert P._sha256(P._run(seven,'x','-so',str(exe),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,'t',str(exe),cwd=tmp)
            return data
        # Confirm old in-memory rebuild byte-for-byte with shipped M1 image.
        md=read(old,'mouse',{'mouse':M1_HEX},'ORCUS H20 8K W1 M1 - MOUSE ONLY LAB');f=tmp/'old-m1.hex';f.write_bytes(md[T.IMAGES['mouse'].filename]);im=Image(f);assert im.mem==before.mem and im.entry==before.entry
        # Radio compatibility against actual already packaged R2 (receiver stock CPUAPP).
        rd=read(r2,'receiver',{'receiver_cpurad':R2_HEX,'receiver_cpuapp':T.IMAGES['receiver_cpuapp'].sha256},'CRYSTAL 8K R2 USB QUEUE GUARD - RECEIVER ONLY LAB')
        f=tmp/'r2.hex';f.write_bytes(rd[T.IMAGES['receiver_cpurad'].filename]);rx=Image(f)
        rf=rf_compare(rx,before,rx,after,R,S,Arm)
        re=[('m1',old,M1_HEX,'ORCUS H20 8K W1 M1 - MOUSE ONLY LAB')]
        titles={'beta10':'SuperLamzu ORCUS H20 8K Mouse ZERO beta10','beta7':'SuperLamzu ORCUS H20 8K Mouse ZERO beta7','e1':'ORCUS H20 8K MOTION OBS E1 - MOUSE ONLY LAB','e2':'ORCUS H20 8K RESOURCE AUDIT E2 - MOUSE ONLY LAB','w1':'ORCUS H20 8K WIRED SOF GUARD W1 - MOUSE ONLY LAB'}
        for label,title in titles.items():
            d=manifest['recoveries'][label+'/mouse'];f=olddir/d['file'];assert sha(f)==d['sha256'];re.append((label,f,d['embedded_hex_sha256']['mouse'],title))
        recmeta={}
        for label,f,h,title in re:
            read(f,'mouse',{'mouse':h},title);assert P._sfx_prefix(f.read_bytes())==P._sfx_prefix(source.read_bytes())
            dest=stage/('recovery-'+label);dest.mkdir();dest=dest/f.name;shutil.copyfile(f,dest);assert sha(dest)==sha(f)
            recmeta[label]=dict(file=dest.relative_to(stage).as_posix(),sha256=sha(dest),embedded_hex_sha256=h,actual_downgrade_tested=False)
        path=preview/'MOUSE.hex';n['mouse'].write(path);im=Image(path);assert im.mem==after.mem and im.entry==after.entry
        artifacts={'mouse':dict(file=path.name,sha256=sha(path),changed_bytes=len(n['mouse'].changes),stock_sha256=T.IMAGES['mouse'].sha256)}
        item=P._package(source,P._sfx_prefix(source.read_bytes()),spec,preview,dict(artifacts=artifacts),seven,tmp)
        f=tmp/item['file'];assert sha(f)==item['sha256'];shutil.copyfile(f,stage/f.name)
        shutil.copyfile(ROOT/'LOW-LATENCY-W1-M1-W2-README.md',stage/'README-READ-FIRST.md')
        for name in ('LICENSE','NOTICE.md'):
            f=Path('D:/SuperLamzu')/name
            if f.is_file():shutil.copyfile(f,stage/('SuperLamzu-'+name))
        meta=dict(release=DIR,experimental=True,mouse_only=True,manual_update_only=True,hardware_flash_tested=False,
                 physical_latency_measured=False,native_sensorlock=False,protocol_changed=False,no_new_hardware_resources=True,
                 m2_included=False,receiver_unchanged=True,installer=item,firmware=artifacts,recoveries=recmeta,
                 validation=summary,full_mouse_irq=irq,ordinary_ack_r2=rf,unit_tests=tests.testsRun,protected_files=len(protected),
                 source={name:sha(ROOT/name) for name in ('phase_wired_stack_candidate.py',Path(__file__).name)})
        (stage/'W2-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        files=sorted(p for p in stage.rglob('*') if p.is_file());(stage/'SHA256SUMS.txt').write_text('\n'.join(sha(f)+'  '+f.relative_to(stage).as_posix() for f in files)+'\n',encoding='ascii')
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