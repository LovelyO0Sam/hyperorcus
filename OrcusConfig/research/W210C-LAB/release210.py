"""Build, regress and package in isolation. No device I/O or updater execution."""
from pathlib import Path
import hashlib,json,subprocess,sys,os,shutil,tempfile
from firmware import build,Image
import pair
from ORCUS import package as P

lab=Path(__file__).resolve().parent
radio=lab.parent/'R41-LAB'
root=pair.ROOT
release=root/'release'
dst=release/'W210C-R41-EXPERIMENTAL'
rollback=release/'ORCUS-W206-R39-RECOVERY-VERIFIED'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2),encoding='utf8')
def run(cwd,cmd):
    print('Running',cmd,flush=True)
    return subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=180,check=True).stdout
def verify(folder):
    for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        assert sha(folder/line[66:])==line[:64],line
def main():
    assert __debug__
    verify(rollback)
    logs={}
    for directory,tests in [(lab,['firmware','test210','test_compare']),(radio,['test41','native_expiry','usb41']),(lab,['test_extra','test_diag'])]:
        for name in tests:
            logs[name]=run(directory,[sys.executable,'-B',name+'.py'])
    run(lab,[sys.executable,'-s','-m','PyInstaller','--onefile','--windowed','--noconfirm','--name','Orcus210C','panel210.py'])
    panel=lab/'dist/Orcus210C.exe'
    run(lab,[str(panel),'--smoke'])
    b,image=build()
    mouse=lab/'W210.hex';rx=radio/'R41.hex'
    assert Image(mouse).mem==image.mem
    loop=json.loads((lab/'loop.json').read_text())
    assert loop['mouse']==json.loads((lab/'test210.json').read_text())['sha256']==hashlib.sha256(b.output_image()).hexdigest()
    assert loop['receiver']==sha(rx)==json.loads((radio/'pair.json').read_text())['sha256']
    facts=pair.T.IMAGES
    assert all(sha(f.path)==f.sha256 for f in facts.values())
    report=dict(artifacts={},automatic_flash=False,hardware_tested=False)
    with tempfile.TemporaryDirectory(dir=lab) as name:
        stage=Path(name);out=stage/'out'
        for d in ['Mouse','Receiver','Panel','Evidence','Tools']:(out/d).mkdir(parents=True)
        shutil.copytree(rollback,out/'Recovery')
        verify(out/'Recovery')
        prev=release/'W210B-R41-EXPERIMENTAL'
        verify(prev)
        for sub in ('Mouse','Receiver','Panel'):shutil.copytree(prev/sub,out/'Previous'/sub)
        shutil.copy2(lab/'before.json',out/'Evidence/before.json')
        for src,rel in [(mouse,'Mouse/W210C-CPURAD.hex'),(rx,'Receiver/R41-CPURAD.hex'),(panel,'Panel/Orcus210C.exe'),(lab/'README.md','README.md')]:
            shutil.copy2(src,out/rel)
        for n in ['panel210.py','w167_diag.py','live210.py','pipeline.py']:shutil.copy2(lab/n,out/'Tools')
        for p in [lab/'test210.json',lab/'loop.json',lab/'extra.json',radio/'pair.json',radio/'native-expiry.json',radio/'usb41.json']:
            shutil.copy2(p,out/'Evidence')
        for k,v in logs.items():(out/'Evidence'/(k+'.log')).write_bytes(v)
        save(out/'Evidence/layout.json',dict(symbols=b.symbols,allocations=b.allocations,remaining=[z-a for a,z in b.pools]))
        for k,p in dict(mouse=mouse,receiver_cpurad=rx,receiver_cpuapp=facts['receiver_cpuapp'].path).items():
            shutil.copy2(p,stage/facts[k].filename)
            report['artifacts'][k]=dict(file=facts[k].filename,sha256=sha(p))
        for role,title in [('mouse','ORCUS-H20-W210C'),('receiver','CRYSTAL-8K-R41')]:
            spec=dict(P.PACKAGES[role],name=title+'-'+role.upper()+'-ONLY.exe',title=title+' EXPERIMENT')
            stock,=[p for p in (root/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
            report[role]=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,stage,report,pair.SEVEN,stage)
            exe=out/role.title()/spec['name']
            shutil.copy2(stage/spec['name'],exe)
            assert sha(exe)==report[role]['sha256']
            names={*P.SUPPORT_FILES,*(facts[k].filename for k in spec['roles'])}
            files=P._payload(P._run(pair.SEVEN,'x','-so',str(exe),P.PAYLOAD,cwd=stage),names)
            assert b'IsFactoryProduceMode =0' in files[P.CONFIG].splitlines()
            for k in spec['roles']:assert files[facts[k].filename]==(stage/facts[k].filename).read_bytes()
        save(out/'Evidence/updaters.json',report)
        save(out/'manifest.json',dict(mouse='W210C',receiver='R41',physical_tested=False,exposure_lock_verified=False,
            automatic_flash=False,receiver_default_feedback=True,mouse_auto_feed=True,sha256={p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}))
        (out/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n' for p in sorted(out.rglob('*')) if p.is_file()),encoding='utf8')
        verify(out)
        if dst.exists():
            verify(dst)
            assert {p.relative_to(dst) for p in dst.rglob('*') if p.is_file()}=={p.relative_to(out) for p in out.rglob('*') if p.is_file()}
        shutil.copytree(out,dst,dirs_exist_ok=True)
        verify(dst);verify(dst/'Recovery')
        print('Verified',dst)
if __name__=='__main__':
    try:main()
    except subprocess.CalledProcessError as e:
        print(e.stdout[-2000:]);raise
