"""Read-only in-memory experiment on exact shipped W2; NOT a flash package.
Existing wired USB submission staging only, unrelated to M2 or sensor queue.
Hypothesis: pass native caller's aligned local snapshot to synchronous
0x0E06EA84; it copies to persistent 0x2300E221 before actual driver submission.
Avoid double copying into shared intermediate 0x2300E208. Do not ship because
full asynchronous ownership/reconnect and real bus transfer are unverified.
"""
import copy,hashlib,io,itertools,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'bin/source'))
from ORCUS import target as T,build,sensor as S,package as P
from superlamzu.hexfile import Image
from superlamzu.common import assemble
from superlamzu.emulation import Arm
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
W2_EXE='e0906444930801c6449e586c651afccb6e388f2afcf130d299bf78d4a2361c7d'
W2_HEX='c6f141ceb81aa97757bdd8f74fa304e91259ecc22d2e437252e54f628c8fba57'
FIRST=0x0e06e0d8;DONE=0x23002c5c;Q=0x2300bbbc+640;BUSY=0x2300d398
SCRATCH=0x2300e208;STABLE=0x2300e221;SUBMIT=0x0e082718

def old_image():
    exe=ROOT/'release/LOW-LATENCY-W1-M1-W2/ORCUS-H20-8K-W1-M1-W2-MOUSE-ONLY.exe'
    assert hashlib.sha256(exe.read_bytes()).hexdigest()==W2_EXE
    raw=subprocess.run([r'C:\Program Files\7-Zip\7z.exe','x','-so',str(exe),P.PAYLOAD],capture_output=True,check=True).stdout
    with zipfile.ZipFile(io.BytesIO(raw)) as z:hexdata=z.read(T.IMAGES['mouse'].filename,pwd=P.PAYLOAD_PASSWORD)
    assert hashlib.sha256(hexdata).hexdigest()==W2_HEX
    im=Image(build.OUTPUT/build.FILENAMES['mouse']);mem={};upper=0
    for line in hexdata.splitlines():
        b=bytes.fromhex(line[1:].decode());assert line.startswith(b':') and sum(b)&255==0 and b[0]+5==len(b)
        a=int.from_bytes(b[1:3],'big');t=b[3];d=b[4:-1]
        if t==4:upper=int.from_bytes(d,'big')<<16
        elif t==0:mem.update({upper+a+i:v for i,v in enumerate(d)})
        elif t==5:assert int.from_bytes(d,'big')==im.entry
    assert mem.keys()==im.mem.keys();im.mem=mem;im.data=bytes(mem.get(a,255) for a in range(im.base,im.end));return im

def candidate(old):
    A,E=0x0e06e0ee,0x0e06e100;B,F=0x23002c84,0x23002c9e
    # Exact previously inspected native instruction preimages, same original
    # helper and continuation. No new peripheral access, no queue changes.
    assert old.u32(0x0e06e10c)==SCRATCH and old.u32(S.flash_source(0x23002cb8))==SCRATCH
    p1=assemble(['add r0,sp,#8','movs r1,#8','bl #0x0e06ea84','b.w #0x0e06e100'],A)
    p2=assemble(['ldr r0,[pc,#0x2c]','movs r1,#0','bl #0x23006960','movs r1,#8','add r0,sp,#8','bl #0x230068c0','b.w #0x23002c9e'],B)
    im=copy.copy(old);im.mem=dict(old.mem)
    for a,e,p in ((A,E,p1),(B,F,p2)):
        data=p+b'\x00\xbf'*((e-a-len(p))//2);assert len(data)==e-a;phys=S.flash_source(a);im.mem.update({phys+i:v for i,v in enumerate(data)})
    im.data=bytes(im.mem.get(a,255) for a in range(im.base,im.end));return im

def setup(c,busy,n,mode,start=0):
    c.uc.mem_write(Q,bytes(640));c.uc.mem_write(Q,bytes([int(n==25),int(n==0),(start+n)%25,start,25,25]))
    c.uc.mem_write(0x2300e6fd,bytes([mode]));c.put32(BUSY,busy);c.put32(0x23006db4,0x23020000)
    c.uc.mem_write(SCRATCH,b'\xa5'*8);c.uc.mem_write(STABLE,b'\x55'*8)
    for i in range(n):
        c.uc.mem_write(Q+12+((start+i)%25)*25,bytes([16,0])+bytes([3,0])+bytes([(i*8+j)&255 for j in range(8)])+bytes(6))

def explore(old,new):
    results=[];chains=[]
    for image,modern in ((old,False),(new,True)):
        rows=[]
        with Arm(image,layout=S.LAYOUT) as c:
            out=[];trace=[];scratch=[];sources=[];rc=0
            def submit(a):
                assert a.reg('r2')==STABLE and a.reg('r1')==8
                out.append((a.reg('r0'),bytes(a.uc.mem_read(STABLE,8)),rc));return rc
            def hook(u,p,n,d):
                trace.append(p)
                if p==0x0e06ea84:
                    a=c.reg('r0');sources.append(a)
                    if modern:assert a%8==0 and S.LAYOUT.stack-128 <= a < S.LAYOUT.stack
                    else:assert a==SCRATCH
            c.stub(SUBMIT,effect=submit);c.add_hook(UC_HOOK_CODE,hook)
            c.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,n,v,d:scratch.append((p,n,v)),begin=SCRATCH,end=SCRATCH+7)
            for entry,busy,n,rc,mode,start in itertools.product((FIRST,DONE),(0,1),(0,1,2,3,25),(0,0xff),(0,2),(0,23)):
                setup(c,busy,n,mode,start);out.clear();trace.clear();scratch.clear();sources.clear();c.run(entry)
                rows.append(dict(case=(entry,busy,n,rc,mode,start),ret=c.reg('r0'),status=c.u32(BUSY),q=bytes(c.uc.mem_read(Q,640)),
                    usb=bytes(c.uc.mem_read(STABLE,8)),out=list(out),cost=len(trace),scratch=sum(r[1] for r in scratch)))
            # Repeated initial failure, success, completion/next failure,
            # retry same head, then immediate completion-chain drain; index wrap.
            setup(c,0,3,2,23);out.clear();sources.clear();chain=[]
            for entry,rc in ((FIRST,0xff),(FIRST,0),(DONE,0xff),(FIRST,0),(DONE,0),(DONE,0)):
                c.run(entry);chain.append((entry,rc,c.u32(BUSY),bytes(c.uc.mem_read(Q,6)),list(out)))
            assert [x[1] for x in out]==[bytes(range(i*8,i*8+8)) for i in (0,0,1,1,2)]
            assert c.u32(BUSY)==0 and c.byte(Q+1)==1
            chains.append(chain)
        results.append(rows)
    delta=[]
    for a,b in zip(*results):
        assert all(a[k]==b[k] for k in ('case','ret','status','q','usb','out')),(a,b)
        assert b['scratch']==0
        if a['scratch']:delta.append((a['cost']-b['cost'],a['scratch']))
    assert chains[0]==chains[1]
    return dict(cases_each=len(results[0]),changed_hot_path_cases=len(delta),instruction_and_write_byte_savings=sorted(set(delta)),
                sequential_completion_failure_retry_wrap_identical=True,aligned_local_source_and_persistent_target_verified=True,
                physical_USB_and_asynchronous_reconnect_not_verified=True,firmware_written=False)

if __name__=='__main__':
    old=old_image();new=candidate(old);print(json.dumps(explore(old,new),indent=2))