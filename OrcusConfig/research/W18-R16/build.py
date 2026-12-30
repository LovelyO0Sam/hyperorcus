from pair import *
import shutil,subprocess,zipfile
from mouse18 import mouse
from replay import verify
from routes import transport
from phase_timing_w9 import check_entries

def control(tmp):
 csc=Path('C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe')
 inputs=[HERE/'Control.cs',ROOT/'control-studio-v3/OrcusTransport.cs',ROOT/'control-studio-v3/NativeProtocol.cs',ROOT/'Advanced.cs',ROOT/'Timings.cs',ROOT/'WiredProtocol.cs']
 def run(*args):
    subprocess.run(list(map(str,args)),cwd=tmp,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 run(csc,'/nologo','/define:EMULATE','/main:OrcusConfig.Mock','/out:Mock.exe',HERE/'Mock.cs',*inputs)
 run(tmp/'Mock.exe')
 run(csc,'/nologo','/optimize+','/out:W18-Control.exe',*inputs)
 return tmp/'W18-Control.exe'

def archive(folder):
 dest=folder.with_suffix('.zip')
 with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(folder.iterdir()):z.write(p,p.name)
 with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    for p in folder.iterdir():assert z.read(p.name)==p.read_bytes()
 print(dest,sha(dest))

def build():
 if not __debug__:raise RuntimeError('assertions required')
 old=baseline()
 check_entries(old,R.LAYOUT,[(R.CALLBACK,R.CALLBACK_END),(R.CALLBACK_RAM,R.CALLBACK_RAM+208),(IDLE,IDLE+4)],
               relocated_edges=[(R.IRQ_PATCH,0xe0c57c8)])
 check_entries(Image(T.IMAGES['mouse'].path),S.LAYOUT,[(0x23003856,0x23003860),(0x23004440,0x23004448),(M.SLOT,M.SLOT+8)])
 r=receiver(old)
 candidate=mouse();b,m,fn,_=candidate
 tests=verify(candidate,r)
 tests['routes']=transport(m,r,old)
 tests['recipes']=S.verify(b)
 out=ROOT/'release/W18-R16-PHASE-LAB'
 recovery=ROOT/'release/W18-R16-RECOVERY'
 for p in [out,recovery]:assert not p.exists() and not p.with_suffix('.zip').exists()
 with tempfile.TemporaryDirectory(dir=HERE) as d:
    tmp=Path(d);pub=tmp/'test';back=tmp/'recovery';pub.mkdir();back.mkdir()
    shutil.copy2(control(tmp),pub)
    shutil.copy2(HERE/'README.md',pub)
    shutil.copy2(HERE/'RECOVERY.md',back)
    report=dict(artifacts={},hardware_tested=False,automatic_flash=False,enabled_by_default=False,
                time_reference='GRTC at SOF IRQ and idle ACK construction',exposure_verified=False)
    for role,image in [('mouse',m),('receiver_cpurad',r),('receiver_cpuapp',None)]:
        fact=T.IMAGES[role];assert sha(fact.path)==fact.sha256
        dest=tmp/fact.filename
        if role=='mouse':b.write(dest)
        elif image is None:shutil.copy2(fact.path,dest)
        else:dest.write_bytes(hid.render_image(image,fact))
        baseline_im=Image(fact.path);parsed=Image(dest)
        assert parsed.entry==baseline_im.entry and parsed.mem.keys()==baseline_im.mem.keys()
        assert parsed.mem==(image.mem if image is not None else baseline_im.mem)
        report['artifacts'][role]=dict(file=dest.name,sha256=sha(dest))
    assert sha(tmp/T.IMAGES['receiver_cpuapp'].filename)=='d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1'
    for key,name in [('mouse','ORCUS-H20-W18-MOUSE-ONLY'),('receiver','CRYSTAL-8K-R16-RECEIVER-ONLY')]:
        spec=dict(P.PACKAGES[key],name=name+'.exe',title=name+' EXPERIMENT')
        stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        report[key]=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
        shutil.copy2(tmp/spec['name'],pub)
        shutil.copy2(stock,back/('STOCK-'+key+'.exe'))
    for p,h in [(PREV/'CRYSTAL-8K-R15-RECEIVER-ONLY.exe','c9d3e90f5e712c2e91d3fe38858a7028881501b6beb57ba1b39c67ff0023d61e'),
                (PREV/'ORCUS-H20-W17-MOUSE-ONLY.exe','07021aa2277571b512beec35a2e79107249a3467d3638998a745d7468f68c010'),
                (ROOT/'release/W16B-FRAMESYNC-EXPERIMENT-WIRED/ORCUS-H20-W16B-FRAMESYNC-EXPERIMENT-MOUSE-ONLY.exe','10f3b75d15bd87aa9ddea4591c708017deb9bdac253aaa14bb35c7ee6c5ed527'),
                (LAB/'W16-Control.exe','cd68175bacf4eeeb2330f4c9b04b0d4cff4cad855d7f1a34ad93923cf60ffaaa')]:
        assert sha(p)==h
        shutil.copy2(p,back)
    (pub/'offline.json').write_text(json.dumps(tests,indent=2))
    report['files']={p.name:sha(p) for p in pub.iterdir()}
    (pub/'manifest.json').write_text(json.dumps(report,indent=2))
    for f in (pub,back):
        (f/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(f.iterdir())))
    for src,dest in [(back,recovery),(pub,out)]:
        shutil.copytree(src,dest);archive(dest)
if __name__=='__main__':build()
