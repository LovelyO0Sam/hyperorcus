"""Build manual W17/R15 packages only after replay and image round-trip."""
import tempfile,hashlib,json,shutil,zipfile
from pathlib import Path
from phase_rapid_w17 import verify,hid,T
from ORCUS import package as P
from superlamzu.hexfile import Image
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build():
    w,r,report=verify()
    out=root/'release'/'W17-R15-RADIO-LAB'
    old=root/'release'/'LOW-LATENCY-W15-R14'
    prev=json.loads((old/'W15-R14-manifest.json').read_text())
    seven=Path(r'C:\Program Files\7-Zip\7z.exe')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)
        pub=stage/'publish'
        pub.mkdir()
        report['artifacts']={}
        for role,im in [('mouse',w),('receiver_cpurad',r),('receiver_cpuapp',None)]:
            fact=T.IMAGES[role]
            assert sha(fact.path)==fact.sha256
            dest=stage/fact.filename
            if im is None:
                shutil.copy2(fact.path,dest)
                assert sha(dest)==prev['firmware'][role]['sha256']
            else:
                dest.write_bytes(hid.render_image(im,fact))
                parsed=Image(dest)
                assert parsed.mem==im.mem and parsed.entry==im.entry
            report['artifacts'][role]=dict(file=dest.name,sha256=sha(dest))
        for key,name,prior in [('mouse','ORCUS-H20-W17-MOUSE-ONLY','ORCUS-H20-8K-W15-MOUSE-ONLY.exe'),
                               ('receiver','CRYSTAL-8K-R15-RECEIVER-ONLY','CRYSTAL-8K-R14-RECEIVER-ONLY.exe')]:
            spec=dict(P.PACKAGES[key],name=name+'.exe',title=name+' EXPERIMENT')
            stock,=[p for p in (root/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
            report[key]=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,stage,report,seven,stage)
            shutil.copy2(stage/spec['name'],pub)
            assert sha(old/prior)==prev[key+'_installer']['sha256']
            shutil.copy2(old/prior,pub/('RECOVERY-'+prior))
            shutil.copy2(stock,pub/('RECOVERY-STOCK-'+key+'.exe'))
        shutil.copy2(root/'W17-R15.md',pub/'README.md')
        report['files']={p.name:sha(p) for p in pub.iterdir()}
        (pub/'manifest.json').write_text(json.dumps(report,indent=2))
        shutil.copytree(pub,out)
    with zipfile.ZipFile(out.with_suffix('.zip'),'x',zipfile.ZIP_DEFLATED) as z:
        for p in out.iterdir():z.write(p,p.name)
    print(sha(out.with_suffix('.zip')))
if __name__=='__main__':build()
