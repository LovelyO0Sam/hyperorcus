"""Build, regress and package W213/R41 candidate. No device I/O or flash."""
from pathlib import Path
import hashlib,json,subprocess,sys,shutil,tempfile
from firmware import build,Image
import pair
from ORCUS import package as P

lab=Path(__file__).resolve().parent
radio=lab/'rx'
root=pair.ROOT
release=root/'release'
dst=release/'W213-R41-EXPERIMENTAL'
rollback=release/'ORCUS-W206-R39-RECOVERY-VERIFIED'
prev=release/'W212-R41-EXPERIMENTAL'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,data):path.write_text(json.dumps(data,indent=2),encoding='utf8')
def run(cwd,cmd):
    print('Running',cmd,flush=True)
    return subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300,check=True).stdout
def verify(folder):
    for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        assert sha(folder/line[66:])==line[:64],line
def main():
    assert __debug__
    verify(rollback);verify(prev)
    logs={}
    suites=[(lab,['firmware','test210','test_compare','test_loop','test_extra','test_diag',
                  'test_early_publish','test_fast0_wrap','test_copy8','test_copy8_heap',
                  'test_host','test_wireless_ref']),
            (radio,['test41','native_expiry','usb41'])]
    for directory,tests in suites:
        for name in tests:logs[name]=run(directory,[sys.executable,'-B',name+'.py'])
    b,image=build()
    mouse=lab/'W210.hex';rx=radio/'R41.hex'
    assert Image(mouse).mem==image.mem
    assert sha(rx)==json.loads((radio/'pair.json').read_text())['sha256']
    assert sha(rx)==json.loads((prev/'manifest.json').read_text())['sha256']['Receiver/R41-CPURAD.hex']
    loop=json.loads((lab/'loop.json').read_text())
    assert loop['mouse']==hashlib.sha256(b.output_image()).hexdigest()
    assert loop['receiver']==sha(rx)
    facts=pair.T.IMAGES
    assert all(sha(f.path)==f.sha256 for f in facts.values())
    # Single-file panel (PyInstaller onefile; -s omits obsolete user-site enum34).
    run(lab,[sys.executable,'-s','-m','PyInstaller','--onefile','--windowed','--noconfirm',
             '--name','Orcus213','panel211.py'])
    panel=lab/'dist/Orcus213.exe'
    run(lab,[str(panel),'--smoke'])
    report=dict(artifacts={},automatic_flash=False,hardware_tested=False)
    with tempfile.TemporaryDirectory(dir=lab) as name:
        stage=Path(name);out=stage/'out'
        for d in ['Mouse','Receiver','Panel','Evidence','Tools']:
            (out/d).mkdir(parents=True)
        shutil.copytree(rollback,out/'Recovery');verify(out/'Recovery')
        for sub in ('Mouse','Receiver','Panel'):shutil.copytree(prev/sub,out/'Previous'/sub)
        for src,rel in [(mouse,'Mouse/W213-CPURAD.hex'),(rx,'Receiver/R41-CPURAD.hex'),
                        (panel,'Panel/Orcus213.exe'),(lab/'README.md','README.md')]:
            shutil.copy2(src,out/rel)
        for n in ['panel211.py','w167_diag.py','test_host.py','measure213.py']:shutil.copy2(lab/n,out/'Tools')
        shutil.copy2(lab/'LIVE-TEST-PROTOCOL.md',out/'LIVE-TEST-PROTOCOL.md')
        for n in ['test210.json','loop.json','extra.json','copy8.json','copy8_heap.json',
                  'early-publish.json','fast0-wrap.json']:
            shutil.copy2(lab/n,out/'Evidence')
        shutil.copy2(radio/'pair.json',out/'Evidence/pair.json')
        for k,v in logs.items():(out/'Evidence'/(k+'.log')).write_bytes(v)
        if (dst/'Evidence/Live').exists():
            shutil.copytree(dst/'Evidence/Live',out/'Evidence/Live',dirs_exist_ok=True)
        save(out/'Evidence/layout.json',dict(symbols=b.symbols,allocations=b.allocations,
                                             remaining=[z-a for a,z in b.pools]))
        for k,p in dict(mouse=mouse,receiver_cpurad=rx,receiver_cpuapp=facts['receiver_cpuapp'].path).items():
            shutil.copy2(p,stage/facts[k].filename)
            report['artifacts'][k]=dict(file=facts[k].filename,sha256=sha(p))
        for role,title in [('mouse','ORCUS-H20-W213'),('receiver','CRYSTAL-8K-R41')]:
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
        # Receiver firmware is byte-identical to W212; reuse the exact proven
        # receiver updater so no new receiver binary is introduced.
        prev_rx=prev/'Receiver/CRYSTAL-8K-R41-RECEIVER-ONLY.exe'
        assert sha(prev_rx)==json.loads((prev/'Evidence/updaters.json').read_text())['receiver']['sha256']
        shutil.copy2(prev_rx,out/'Receiver/CRYSTAL-8K-R41-RECEIVER-ONLY.exe')
        report['receiver']['sha256']=sha(prev_rx)
        save(out/'Evidence/updaters.json',report)
        save(out/'manifest.json',dict(mouse='W213',receiver='R41',physical_tested=False,
            exposure_lock_verified=False,automatic_flash=False,receiver_default_feedback=True,
            mouse_auto_feed=True,wireless_phase_loop_verified=False,
            sha256={p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}))
        (out/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.relative_to(out).as_posix()+'\n'
                                                  for p in sorted(out.rglob('*')) if p.is_file()),encoding='utf8')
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
        print(e.stdout[-3000:]);raise
