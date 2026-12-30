"""R2 receiver-only independent manual installer, no device I/O.
Rebuild verified R1+one-byte exception fix from exact original images. Preserve
all existing releases. Do not build/modify GUI or write shared build output.
"""
import hashlib,json,shutil,sys,tempfile,unittest,zipfile
from pathlib import Path
from phase_receiver_usb_guard import ROOT,FLASH,GOOD,patch,isolated_usb_guard,direct,adapter
from phase_receiver_idle_guard import isolated_receiver_guard,HELPER
from phase_rf_ack_lifecycle import compare as rf_compare
DIR='USB-QUEUE-GUARD-R2'
EXE='CRYSTAL-8K-R2-RECEIVER-ONLY.exe'
R1='6251035ece376fc52c6983bae7a270a52bab152f8f254ac54a5b9236bc458666'
R1RAD='55edfb3506537730747db1944e36799dc01e043eed85f459b2ad669516ef1b3f'
M1='df671571708cf0d0d0b1d99bad8566cbe3f178aebc105a64f7d856f398dfff3a'
M1HEX='37caa6b862adab1e47f8f74a66178356a7cc54c3eb01bcdb49aaaafd3242c617'
B10='943a44e9629175f98107659fe5bf2c315e11bb70d076e477bd82c6de234c4405'
B7='950291975b020c2b3b1acba97217a47b7b9262d921ae81ff6f2586887e87834d'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import target as T,build,package as P,receiver as R,sensor
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from superlamzu.emulation import Arm
    assert __debug__ and ROOT.resolve()==Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig') and T.RELEASE=='ZERO-beta10'
    release=(ROOT/'release').resolve();binroot=(ROOT/'bin').resolve();assert release.parent==binroot.parent==ROOT
    out=release/DIR;bundle=release/(DIR+'.zip');checksum=release/(bundle.name+'.sha256')
    assert not any(p.exists() for p in (out,bundle,checksum))
    seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
    prev=release/'LOW-LATENCY-W1-M1-R1';prior=json.loads((prev/'M1-R1-manifest.json').read_text(encoding='utf8'))
    assert sha(prev/'M1-R1-manifest.json')=='ebb1d0e7882e4303431ee75ec608ac7af9970538be13c4b834c054549730b255'
    m1=prev/'ORCUS-H20-8K-W1-M1-MOUSE-ONLY.exe';r1=prev/'CRYSTAL-8K-R1-RECEIVER-ONLY.exe'
    assert sha(m1)==M1 and sha(r1)==R1
    protected={}
    # Read-only protection of all previously shipped package contents; GUI
    # sources are intentionally outside this set so independent work can proceed.
    for folder in (prev,release/'WIRED-SOF-GUARD-W1',release/'MOTION-OBS-E1',release/'RESOURCE-AUDIT-E2'):
        for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
            digest,rel=line.split('  ',1);f=(folder/rel).resolve();assert f.is_relative_to(folder.resolve());protected[f]=digest
        protected[folder/'SHA256SUMS.txt']=sha(folder/'SHA256SUMS.txt')
    old={}
    for ver in ('beta7','beta10'):
        old[ver]=json.loads((release/ver/'installers.json').read_text(encoding='utf8'))
        for item in old[ver]['installers'].values():protected[release/ver/item['file']]=item['sha256']
    base={role:Image(build.OUTPUT/build.FILENAMES[role]) for role in build.FILENAMES}
    for role,im in base.items():protected[im.path]=old['beta10']['firmware'][role]['sha256']
    for fact in T.IMAGES.values():protected[fact.path]=fact.sha256
    original=[p for p in (binroot/'stock').glob('*.exe') if sha(p)==P.PACKAGES['receiver']['stock_sha256']];assert len(original)==1
    original=original[0];protected[original]=P.PACKAGES['receiver']['stock_sha256']
    def check():
        for p,h in protected.items():assert sha(p)==h,f'Protected input changed: {p}'
    check()
    loader=unittest.TestLoader();suite=unittest.TestSuite([loader.discover(str(ROOT),pattern='test_phase*.py'),loader.discover(str(ROOT),pattern='test_obs_e2_reader.py')])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite);assert tests.wasSuccessful() and tests.testsRun>=78
    # Patch only RAM-copied CPURAD function. Run complete beta10 checks with
    # R1 warm-path guard context and R2 applied at the normal install stage.
    with isolated_receiver_guard(base['receiver_cpurad']) as r1hits, isolated_usb_guard() as r2hits:
        builders,report=build._candidate()
    assert r1hits==[HELPER] and r2hits==[FLASH]
    new={role:patched_image(b) for role,b in builders.items()}
    for role in ('mouse','receiver_cpuapp'):assert new[role].mem==base[role].mem and new[role].entry==base[role].entry
    spec=dict(P.PACKAGES['receiver'],name=EXE,title='CRYSTAL 8K R2 USB QUEUE GUARD - RECEIVER ONLY LAB')
    recover=[('r1',r1,'CRYSTAL 8K SOF R1 - RECEIVER ONLY LAB',{'receiver_cpuapp':T.IMAGES['receiver_cpuapp'].sha256,'receiver_cpurad':R1RAD})]
    for ver,pin in (('beta10',B10),('beta7',B7)):
        it=old[ver]['installers']['receiver'];f=release/ver/it['file'];assert sha(f)==pin
        recover.append((ver,f,'SuperLamzu Crystal 8K Receiver SUPER RC1',{role:old[ver]['firmware'][role]['sha256'] for role in spec['roles']}))
    with tempfile.TemporaryDirectory(dir=binroot,prefix='r2-queue-pack-') as p:
        tmp=Path(p).resolve();assert tmp.parent==binroot
        stage=tmp/DIR;stage.mkdir();preview=tmp/'preview';preview.mkdir()
        def read(exe,item,hashes,title):
            names={*P.SUPPORT_FILES,*(T.IMAGES[r].filename for r in item['roles'])}
            data=P._payload(P._run(seven,'x','-so',str(exe),P.PAYLOAD,cwd=tmp),names)
            for role,digest in hashes.items():assert P._sha256(data[T.IMAGES[role].filename])==digest
            P._config(data[P.CONFIG],dict(item,title=title),manual=True)
            assert P._sha256(P._run(seven,'x','-so',str(exe),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,'t',str(exe),cwd=tmp)
            return data
        recmeta={};prior_images={}
        for label,exe,title,hashes in recover:
            data=read(exe,P.PACKAGES['receiver'],hashes,title)
            assert P._sfx_prefix(exe.read_bytes())==P._sfx_prefix(original.read_bytes())
            folder=stage/('recovery-'+label);folder.mkdir();f=folder/exe.name;shutil.copyfile(exe,f);assert sha(f)==sha(exe)
            recmeta[label]=dict(file=f.relative_to(stage).as_posix(),sha256=sha(f),embedded_hex_sha256=hashes,actual_downgrade_tested=False)
            if label=='r1':
                for role in spec['roles']:
                    path=tmp/('old-'+role+'.hex');path.write_bytes(data[T.IMAGES[role].filename]);prior_images[role]=Image(path)
        # Exact single-byte delta versus the previously delivered R1 (including
        # vectors, sparse HEX addresses, and unchanged CPUAPP).
        previous=prior_images['receiver_cpurad'];cur=new['receiver_cpurad'];expect=patch(previous)
        assert cur.mem==expect.mem and cur.entry==previous.entry and cur.mem.keys()==previous.mem.keys()
        delta=[a for a in previous.mem if previous.mem[a]!=cur.mem[a]];assert delta==[FLASH]
        assert new['receiver_cpuapp'].mem==prior_images['receiver_cpuapp'].mem
        checks=direct(previous,cur,Arm,R);native=adapter(previous,cur,Arm,R)
        # Actual previously released M1 mouse with both R1 and R2. No change,
        # or replacement mouse updater, in this release.
        md=read(m1,P.PACKAGES['mouse'],{'mouse':M1HEX},'ORCUS H20 8K W1 M1 - MOUSE ONLY LAB')
        path=tmp/'m1.hex';path.write_bytes(md[T.IMAGES['mouse'].filename]);mouse=Image(path)
        rf=rf_compare(previous,mouse,cur,mouse,R,sensor,Arm)
        mixed=rf_compare(previous,base['mouse'],cur,base['mouse'],R,sensor,Arm)
        artifacts={}
        for role in spec['roles']:
            b=builders[role];p=preview/(role+'.hex');b.write(p);im=Image(p)
            assert im.mem==new[role].mem and im.entry==new[role].entry
            artifacts[role]=dict(file=p.name,sha256=sha(p),changed_bytes=len(b.changes),stock_sha256=T.IMAGES[role].sha256)
        assert artifacts['receiver_cpuapp']['sha256']==T.IMAGES['receiver_cpuapp'].sha256
        item=P._package(original,P._sfx_prefix(original.read_bytes()),spec,preview,dict(report,artifacts=artifacts),seven,tmp)
        f=tmp/item['file'];assert sha(f)==item['sha256'];shutil.copyfile(f,stage/f.name)
        shutil.copyfile(ROOT/'USB-QUEUE-GUARD-R2-README.md',stage/'README-READ-FIRST.md')
        for name in ('LICENSE','NOTICE.md'):
            src=Path('D:/SuperLamzu')/name
            if src.is_file():shutil.copyfile(src,stage/('SuperLamzu-'+name))
        meta=dict(release=DIR,experimental=True,receiver_only=True,manual_update_only=True,hardware_flash_tested=False,
            physical_latency_measured=False,native_sensorlock=False,aa_owner_bug_fixed=False,protocol_changed=False,
            no_new_resources=True,receiver_cpuapp_stock=True,bytes_changed_vs_r1=delta,installer=item,firmware=artifacts,
            recoveries=recmeta,direct_thumb=checks,actual_usb_adapter=native,ordinary_ack_m1=rf,ordinary_ack_beta10=mixed,
            beta10_verification=report['verification'],unit_tests=tests.testsRun,protected_files=len(protected),source={n:sha(ROOT/n) for n in ('phase_receiver_usb_guard.py','phase_receiver_idle_guard.py',Path(__file__).name)})
        (stage/'R2-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        files=sorted(p for p in stage.rglob('*') if p.is_file())
        (stage/'SHA256SUMS.txt').write_text('\n'.join(sha(f)+'  '+f.relative_to(stage).as_posix() for f in files)+'\n',encoding='ascii')
        ztmp=tmp/bundle.name
        with zipfile.ZipFile(ztmp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for f in stage.rglob('*'):
                if f.is_file():z.write(f,arcname=DIR+'/'+f.relative_to(stage).as_posix())
        with zipfile.ZipFile(ztmp) as z:
            assert z.testzip() is None
            assert all(hashlib.sha256(z.read(DIR+'/'+f.relative_to(stage).as_posix())).hexdigest()==sha(f) for f in stage.rglob('*') if f.is_file())
        check();assert not any(p.exists() for p in (out,bundle,checksum));shutil.copytree(stage,out)
        with bundle.open('xb') as f:f.write(ztmp.read_bytes())
        with checksum.open('x',encoding='ascii') as f:f.write(sha(bundle)+'  '+bundle.name+'\n')
        assert sha(bundle)==sha(ztmp)
        for f in stage.rglob('*'):
            if f.is_file():assert sha(out/f.relative_to(stage))==sha(f)
    check()
    return dict(directory=str(out),bundle=str(bundle),bundle_sha256=sha(bundle),bundle_size=bundle.stat().st_size,**meta)

if __name__=='__main__':print(json.dumps(prepare(),indent=2,ensure_ascii=False))