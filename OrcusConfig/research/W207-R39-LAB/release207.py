"""Package R39 receiver-only CRCOK hardware RF capture experiment."""
import sys,json,tempfile,hashlib,shutil
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB))
from receiver39 import *
from ORCUS import package as P
import pair
LAB=Path(__file__).resolve().parent
ROOT=pair.ROOT; T=pair.T; SEVEN=pair.SEVEN; hid=pair.hid; Image=pair.Image
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    old,new,layout=build39()
    fact=T.IMAGES['receiver_cpurad']
    assert sha(fact.path)==fact.sha256
    dst=ROOT/'release/R39-CRCOK-RECEIVER-EXPERIMENTAL'
    files={}
    with tempfile.TemporaryDirectory(dir=LAB) as td:
        tmp=Path(td)
        hexp=tmp/fact.filename
        hexp.write_bytes(hid.render_image(new,fact))
        parsed=Image(hexp);stock=Image(fact.path)
        assert parsed.mem==new.mem and parsed.entry==stock.entry
        files['Receiver/R39-CPURAD.hex']=hexp.read_bytes()
        fact_app=T.IMAGES['receiver_cpuapp']; assert sha(fact_app.path)==fact_app.sha256
        app=tmp/fact_app.filename; shutil.copy2(fact_app.path,app)
        report=dict(artifacts={'receiver_cpurad':dict(file=fact.filename,sha256=sha(hexp)),'receiver_cpuapp':dict(file=fact_app.filename,sha256=sha(app))},automatic_flash=False,hardware_tested=False,model_only=True,receiver_layout=layout)
        spec=dict(P.PACKAGES['receiver'],name='CRYSTAL-8K-R39-RECEIVER-ONLY.exe',title='CRYSTAL-8K-R39 CRCOK EXPERIMENT')
        orig,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        report['receiver']=P._package(orig,P._sfx_prefix(orig.read_bytes()),spec,tmp,report,SEVEN,tmp)
        files['Receiver/CRYSTAL-8K-R39-RECEIVER-ONLY.exe']=(tmp/'CRYSTAL-8K-R39-RECEIVER-ONLY.exe').read_bytes()
    r38=ROOT/'release/W166-R38-EXPERIMENTAL/Receiver'
    for name in ('CRYSTAL-8K-R38-RECEIVER-ONLY.exe','R38-CPURAD.hex'):
        files['Recovery/'+name]=(r38/name).read_bytes()
    files['Recovery/STOCK-receiver.exe']=(ROOT/'release/W166-R38-EXPERIMENTAL/Recovery/STOCK-receiver.exe').read_bytes()
    files['Recovery/README.md']=(LAB/'R39-Recovery.md').read_bytes()
    files['README.md']=(LAB/'R39-README.md').read_bytes()
    files['Evidence/test39.txt']=(LAB/'test39.txt').read_bytes()
    files['Evidence/updaters.json']=json.dumps(report,indent=2).encode()
    manifest=dict(receiver='R39',based_on='R38',hardware_rf_capture='CRCOK->DPPIC020 ch3->TIMER020 SUBSCRIBE_CAPTURE[7]/CC7',fallback='none (setup failure stops feedback)',hardware_tested=False,model_only=True,receiver_layout=layout,
                  sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()})
    files['manifest.json']=json.dumps(manifest,indent=2).encode()
    files['SHA256SUMS.txt']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(files.items())).encode()
    for f,data in files.items():
        p=dst/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    assert all(sha(dst/f)==hashlib.sha256(v).hexdigest() for f,v in files.items())
    print('PASS',dst,len(files))
if __name__=='__main__':main()
