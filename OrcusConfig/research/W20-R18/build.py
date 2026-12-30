from pair import *
import shutil,subprocess,zipfile
from mouse20 import mouse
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
 run(csc,'/nologo','/optimize+','/out:W20-Control.exe',*inputs)
 return tmp/'W20-Control.exe'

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
 check_entries(old,R.LAYOUT,[(EARLY,EARLY+4),(0x23002280,0x2300229c),(0x2300371c,0x23003774),(0x230037f4,0x230037f8),(0x23003810,0x23003814),(0x23003814,0x23003868),(R.CALLBACK,R.CALLBACK_END),(R.CALLBACK_RAM,R.CALLBACK_RAM+208),(0x23002870,0x230028c0),(RF(0x23002870),RF(0x230028c0)),(SETUP,SETUP+148)],
               relocated_edges=[(0x23003836,0x2300373a),(R.IRQ_PATCH,0xe0c57c8)])
 check_entries(Image(T.IMAGES['mouse'].path),S.LAYOUT,[(0x23003856,0x23003860),(0x23004440,0x23004448),(M.SLOT,M.SLOT+8),(0x230043a8,0x230043b0)])
 r=receiver(old)
 candidate=mouse();b,m,fn,_=candidate
 crc=receiver(old,True)
 tests=verify(candidate,r,crc)
 tests['crc_routes']=transport(m,crc,old)
 from phase_rf_ack_lifecycle import ordinary
 assert tests['ordinary']==ordinary(crc,m,R,S,Arm)
 tests['routes']=transport(m,r,old)
 tests['recipes']=S.verify(b)
 out=ROOT/'release/W20-R18-PHASE-LAB'
 recovery=ROOT/'release/W20-R18-RECOVERY'
 lab=ROOT/'release/R18C-CRCOK-EXPERIMENT'
 for p in [out,recovery,lab]:assert not p.exists() and not p.with_suffix('.zip').exists()
 with tempfile.TemporaryDirectory(dir=HERE) as d:
    tmp=Path(d);pub=tmp/'test';back=tmp/'recovery';pub.mkdir();back.mkdir()
    shutil.copy2(control(tmp),pub)
    shutil.copy2(HERE/'README.md',pub)
    shutil.copy2(HERE/'RECOVERY.md',back)
    report=dict(artifacts={},hardware_tested=False,automatic_flash=False,enabled_by_default=False,
                time_reference='DSTS.SOFFN + GRTC at SOF IRQ and idle ACK construction',exposure_verified=False)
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
    for key,name in [('mouse','ORCUS-H20-W20-MOUSE-ONLY'),('receiver','CRYSTAL-8K-R18-RECEIVER-ONLY')]:
        spec=dict(P.PACKAGES[key],name=name+'.exe',title=name+' EXPERIMENT')
        stock,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        report[key]=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,report,SEVEN,tmp)
        shutil.copy2(tmp/spec['name'],pub)
        shutil.copy2(stock,back/('STOCK-'+key+'.exe'))
    import copy
    hw=tmp/'hardware';hw.mkdir()
    spec=dict(P.PACKAGES['receiver'],name='CRYSTAL-8K-R18C-CRCOK-RECEIVER-ONLY.exe',title='R18C CRCOK HARDWARE EXPERIMENT')
    assert sha(stock)==spec['stock_sha256']
    hwreport=copy.deepcopy(report)
    hwreport.pop('mouse');hwreport['artifacts'].pop('mouse')
    hwreport.update(enabled_by_default=False,time_reference='DSTS.SOFFN + IRQ GRTC, W20 requested CRCOK DPPI CH3 lease (16 SOFs), relative only')
    fact=T.IMAGES['receiver_cpurad'];dest=tmp/fact.filename
    dest.write_bytes(hid.render_image(crc,fact))
    check=Image(dest)
    assert check.mem==crc.mem and check.entry==crc.entry and check.mem.keys()==Image(fact.path).mem.keys()
    hwreport['artifacts']['receiver_cpurad']['sha256']=sha(dest)
    hwreport['receiver']=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,tmp,hwreport,SEVEN,tmp)
    shutil.copy2(tmp/spec['name'],hw)
    shutil.copy2(HERE/'CRCOK.md',hw)
    (hw/'manifest.json').write_text(json.dumps(hwreport,indent=2))
    prior=ROOT/'release/W19-R17-PHASE-LAB'
    for p,h in [(prior/'CRYSTAL-8K-R17-RECEIVER-ONLY.exe','161550bfc5ad69fdc620d048981ed5da9cda914664c321e856ec4aa58e5c6960'),
                (prior/'ORCUS-H20-W19-MOUSE-ONLY.exe','bcc629ec29b4786d23870b3fcf401edc56c0a6db4b855524be07fa727b8d77a4'),
                (prior/'W19-Control.exe','d4f011a059196585664b4b08459c606f689e496960ba7533ab1ef063b2bb15b0')]:
        assert sha(p)==h
        shutil.copy2(p,back)
    (pub/'offline.json').write_text(json.dumps(tests,indent=2))
    report['files']={p.name:sha(p) for p in pub.iterdir()}
    (pub/'manifest.json').write_text(json.dumps(report,indent=2))
    for f in (pub,back,hw):
        (f/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(f.iterdir())))
    for src,dest in [(back,recovery),(pub,out),(hw,lab)]:
        shutil.copytree(src,dest);archive(dest)
if __name__=='__main__':build()

