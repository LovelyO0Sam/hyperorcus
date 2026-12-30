"""Ordinary fixed HID record initialization on exact W3/R2 baselines.

Pure offline tests; never opens a physical device. No sensor, RF, protocol,
security, bootloader, hardware-resource or M2 changes. No firmware files
written by this verifier. Only local stack initialization is replaced.
"""
import copy,hashlib,itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent if '__file__' in globals() and __file__!='<stdin>' else Path.cwd()
sys.path.insert(0,str(ROOT/'bin/source'))
from ORCUS import build,receiver as R,sensor as S,target as T,mouse as M,receiver_abs as RX
from superlamzu.common import Builder,assemble
from superlamzu.verify import patched_image
from superlamzu.hexfile import Image
from superlamzu.emulation import Arm
from phase_guard import isolated_patch
from phase_mouse_motion_candidate import isolated_mouse_motion
from phase_wired_stack_candidate import isolated_stack
from phase_usb_submit_copy_candidate import candidate as w3_copy
from phase_receiver_idle_guard import isolated_receiver_guard
from phase_receiver_usb_guard import isolated_usb_guard
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
SPECS={
'mouse':dict(role='mouse',layout=S.LAYOUT,translate=S.flash_source,entry=0x23002a18,site=0x23002af4,
 preimage='0f2200210df1010003f03cff',push=0x0e06e9a8,queue=0x2300bbbc+640,siblings=(0x2300bbbc+5*640,),typ=3,
 rate=M.TICKS,rates=(1,2,4,8),memset=0xe08864a,digest='534a40507df67215e38158fd59486abc66f844b83787b8248f99dead9b5aecf3'),
'receiver':dict(role='receiver_cpurad',layout=R.LAYOUT,translate=R.flash_source,entry=0x230018bc,site=0x23001958,
 preimage='0f2200210df1010001f0eaff',push=0x23001bc0,queue=0x23006b18+2*640,siblings=(0x23006b18+4*640,),typ=2,
 rate=0x23004443,rates=(16,32,64,128),memset=0xe0c2814,digest='2009eafe029fe5763f7d2677af13ec0477a2583c44da8692795490f48240707f')
}
D=0x23020080
def render_image(im,fact):
    # Reproduce normal source Intel HEX rendering entirely in memory.
    rows=[];upper=0
    for line in fact.path.read_bytes().splitlines(keepends=True):
        body=line.rstrip(b'\r\n');term=line[len(body):];r=bytearray.fromhex(body[1:].decode());n=r[0];a=int.from_bytes(r[1:3],'big');t=r[3]
        if t==4:upper=int.from_bytes(r[4:-1],'big')<<16
        if t==2:upper=int.from_bytes(r[4:-1],'big')<<4
        if t==0:
            new=bytes(im.mem[upper+a+i] for i in range(n))
            if new!=bytes(r[4:-1]):
                r[4:-1]=new;r[-1]=-sum(r[:-1])&255;s=r.hex();line=b':'+(s.upper() if body==body.upper() else s).encode()+term
        rows.append(line)
    return b''.join(rows)

def hash_image(im,fact):
    return hashlib.sha256(render_image(im,fact)).hexdigest()

def baselines():
    rxbase=Image(build.OUTPUT/build.FILENAMES['receiver_cpurad'])
    with isolated_patch(Builder),isolated_mouse_motion(),isolated_stack(Builder),isolated_receiver_guard(rxbase),isolated_usb_guard():
        builders,report=build._candidate()
    images={'mouse':w3_copy(patched_image(builders['mouse'])),'receiver':patched_image(builders['receiver_cpurad'])}
    for label,im in images.items():
        p=SPECS[label];assert hash_image(im,T.IMAGES[p['role']])==p['digest']
    return images,report

def candidate(im,p):
    a=p['site'];f=p['translate'](a);assert im.get(f,12)==bytes.fromhex(p['preimage'])
    # Native enters with ABI aligned stack, 9 saved registers and 20-byte
    # local frame. Four aligned stores initialize exactly the 16B local
    # record, leaving the reserved last 4B of that frame untouched.
    data=assemble(['movs r3,#0','str r3,[sp]','str r3,[sp,#4]','str r3,[sp,#8]','str r3,[sp,#12]','nop'],a)
    assert len(data)==12
    out=copy.copy(im);out.mem=dict(im.mem);out.mem.update({f+i:v for i,v in enumerate(data)})
    out.data=bytes(out.mem.get(v,255) for v in range(out.base,out.end))
    assert out.mem.keys()==im.mem.keys() and out.entry==im.entry
    return out

def static(im,n,p,*,span=12):
    a=p['site'];b=a+span;f=p['translate'](a);ch={x for x,v in im.mem.items() if n.mem[x]!=v}
    assert ch and ch<=set(range(f,f+span))
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    # The two existing compiled functions use a 56B total stack frame.
    entry=p['entry'];ins=list(md.disasm(im.get(p['translate'](entry),22),entry))
    assert ins[0].mnemonic=='push.w' and len(ins[0].op_str.strip('{}').split(','))==9
    assert any(i.mnemonic=='sub' and i.op_str=='sp, #0x14' for i in ins)
    # Pin genuine case table; the intended branch enters at the first
    # instruction, not interior instructions.
    table=0x23002a2e if p['typ']==3 else 0x230018dc
    jump=2*int.from_bytes(im.get(p['translate'](table+(2 if p['typ']==3 else 0)),2 if p['typ']==3 else 1),'little')
    assert table+jump==a
    refs=[]
    for base,data in [(im.base,im.data)]+[(dst,im.get(src,size)) for src,dst,size in p['layout'].copies]:
        for i in range(0,len(data)-3,2):
            h=int.from_bytes(data[i:i+2],'little')
            if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
            ins=next(md.disasm(data[i:i+4],base+i,count=1),None)
            if not ins or not ins.mnemonic.startswith(('b','cb')) or '#' not in ins.op_str:continue
            try:dest=int(ins.op_str.split('#')[-1],0)&~1
            except ValueError:continue
            for lo,hi in ((a,b),(f,f+span)):
                if lo<dest<hi and not lo<=ins.address<hi:refs.append((hex(ins.address),hex(dest)))
        for lo,hi in ((a,b),(f,f+span)):
            for x in range(lo+2,hi,2):
                for v in (x,x|1):
                    assert data.find(v.to_bytes(4,'little'))<0,(hex(base),hex(v),'interior pointer')
    assert not refs,refs
    return dict(address=hex(f),runtime=hex(a),changed_bytes=len(ch),original=im.get(f,span).hex(),candidate=n.get(f,span).hex(),no_direct_interior_entry=True,stack_bytes=56,local_record_bytes=16)

def reset_queue(c,q,n,start,cap,lastkind):
    # Valid ring metadata and arbitrary prior records, all wrapped indexes.
    c.uc.mem_write(q-4,b'\xcc'*4+bytes([int(n==25),int(n==0),(start+n)%25,start,25,cap])+bytes(634)+b'\xdd'*4)
    for i in range(n):
        p=q+12+25*((start+i)%25)
        c.uc.mem_write(p,bytes([16,0,lastkind,0])+bytes([(i*7+j)&255 for j in range(8)])+bytes(11))
def matrix(im,p):
    mouse=p['typ']==3;q=p['queue'];stack=p['layout'].stack;rows=[]
    cases=list(itertools.product(p['rates'],(0,1,24,25),(0,24),(0,16,17,25),(0,0x40,0x80),(3,7),(0,1,2)))
    with Arm(im,layout=p['layout']) as c:
        trace=[];writes=[];records=[];notify=[]
        def hook(u,pc,n,d):
            trace.append(pc)
            if pc==p['push']:
                a=c.reg('r1')
                if c.reg('r2')==16:
                    assert a%8==0 and stack-0x80<=a<=stack-16
                    records.append((c.reg('r0'),bytes(c.uc.mem_read(a,16))))
        def write(u,access,a,n,v,d):
            if not stack-0x200<=a<stack:writes.append((a,n,v))
            elif a+n>stack:raise AssertionError(('stack overflow',a,n))
        c.add_hook(UC_HOOK_CODE,hook);c.add_hook(UC_HOOK_MEM_WRITE,write)
        if not mouse:c.stub(0x23003980,effect=lambda a:notify.append('wakeup') or 0)
        for rate,n,start,cap,pri,kind,pattern in cases:
            reset_queue(c,q,n,start,cap,kind)
            for other in p['siblings']:reset_queue(c,other,0,0,25,kind)
            payload=bytes([0xff]*8) if pattern==0 else bytes(range(8)) if pattern==1 else bytes([0x80,0x7f,0,0xff,0xff,0x7f,0x80,0x01])
            c.uc.mem_write(D,payload+bytes(24));c.uc.mem_write(stack-0x100,b'\xa5'*0x100);c.uc.mem_write(p['rate'],bytes([rate]))
            if mouse:c.uc.mem_write(0x2300e1f7,bytes([pattern]));c.uc.mem_write(M.native_lock.TRANSPORT,b'\x00')
            c.uc.reg_write(UC_ARM_REG_BASEPRI,pri);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)
            saved={f'r{i}':0xcafe0000+i for i in range(4,12)}
            for r,v in saved.items():c.setreg(r,v)
            trace.clear();writes.clear();records.clear();notify.clear()
            ret=c.run(p['entry'],p['typ'],D,8)
            assert c.reg('sp')==stack and all(c.reg(r)==v for r,v in saved.items())
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and c.uc.reg_read(UC_ARM_REG_PRIMASK)==0
            assert len(records)==1
            raw=records[0][1]
            expected=bytes([3,0,pattern])+payload[1:8]+bytes(4)+bytes([10,0]) if mouse else bytes([3,0])+payload+bytes(4)+bytes([10,0])
            assert raw==expected,(raw.hex(),expected.hex())
            assert bytes(c.uc.mem_read(D,8))==payload
            rows.append((ret,bytes(c.uc.mem_read(q-4,648)),tuple(writes),tuple(records),tuple(notify),len(trace),sum(p['memset']<=x<p['memset']+16 for x in trace)))
        # A neighboring variable-size control path is untouched; its byte
        # clear remains stock. Real queue, no scheduler or hardware action.
        controls=[]
        for typ in ((2,4,5,6,7,8,9,10) if mouse else (3,4,5,6,7)):
            for other in p['siblings']:reset_queue(c,other,0,0,25,3)
            reset_queue(c,q,0,0,25,3)
            c.uc.mem_write(D,bytes(range(32)));trace.clear();writes.clear();records.clear();notify.clear()
            ret=c.run(p['entry'],typ,D,8)
            controls.append((typ,ret,tuple(writes),tuple(records),tuple(notify),tuple(trace)))
    return rows,controls

def mouse_life(im,p):
    from phase_usb_submit_lifecycle import Fixture,FIRST,COMPLETE
    from phase_usb_submit_copy_candidate import BUSY,Q
    rows=[]
    with Arm(im,layout=p['layout']) as c:
        f=Fixture(c)
        for rate,start,speed,failure in itertools.product(p['rates'],(0,24),(0,1),('allocfail','enqueuefail')):
            f.reset(0,0,2,start,speed,failure)
            c.uc.mem_write(p['rate'],bytes([rate]));c.uc.mem_write(0x2300e1f7,b'\x05')
            chain=[]
            for j in range(2):
                c.uc.mem_write(D,bytes([j,1,2,3,4,5,6,7]))
                chain.append(f.capture(c.run(p['entry'],3,D,8)))
            chain.append(f.capture(c.run(FIRST)));assert not f.pending
            f.result='ok';chain.append(f.capture(c.run(FIRST)));assert f.pending
            chain.append(f.capture(f.lifecycle(1)));assert not f.pending
            chain.append(f.capture(f.lifecycle(5)))
            chain.append(f.capture(c.run(FIRST)));assert f.pending
            chain.append(f.capture(f.consume()));assert f.pending
            chain.append(f.capture(f.consume()));assert not f.pending and c.byte(Q+1)==1 and c.u32(BUSY)==0
            rows.append(chain)
    return rows

def receiver_life(im,p):
    # Execute native ABS adapter and native queue peek/submit/completion.
    # Underlying USB class endpoint is an explicit stub accepting or refusing
    # the same native 8-byte persistent data; no physical bus involved.
    rows=[];q=p['queue'];BUSY=0x23007a7c;DATA=0x23006b10;PEEK=0x23008b39
    with Arm(im,layout=p['layout']) as c:
        events=[];result=[0]
        c.stub(0x23003980,value=0)
        def submit(a):
            assert a.reg('r1')==8
            events.append(bytes(a.uc.mem_read(a.reg('r2'),8)))
            return result[0]
        c.stub(0x230039a0,effect=submit)
        for rate,start,kind in itertools.product(p['rates'],(0,24),(0,8,24)):
            reset_queue(c,q,0,start,25,3);c.uc.mem_write(p['rate'],bytes([rate]));c.uc.mem_write(RX.BASELINE,b'\x08')
            c.uc.mem_write(RX.X,b'\xfe\xff');c.uc.mem_write(RX.Y,b'\x00\x00')
            c.put32(BUSY,0);c.uc.mem_write(0x23008b7d,b'\x00');c.uc.mem_write(0x23008b04,bytes(24));events.clear()
            ss=[]
            for i in range(2):
                c.uc.mem_write(D,bytes([1,0,2+i,0,0xfc-i,0xff,0,0,kind]))
                ret=c.run(0x23003814,2,D,8)
                ss.append((ret,bytes(c.uc.mem_read(q,640)),c.byte(RX.BASELINE),c.u32(BUSY)))
            # Native queue peek plus persistent report; first failure, retry
            # the same data, then native complete pops and immediately
            # offers next head. No change to base firmware lifecycle.
            assert c.run(0x23001c50,2,PEEK)==1
            c.uc.mem_write(DATA,bytes(c.uc.mem_read(PEEK+4,8)))
            for fail in (1,0):
                result[0]=fail;ret=c.run(0x23001e9c,DATA,8)
                ss.append((ret,bytes(c.uc.mem_read(q,640)),c.u32(BUSY),tuple(events)))
            assert events[-1]==events[-2]
            result[0]=0
            for _ in range(2):
                ret=c.run(0x23001838)
                ss.append((ret,bytes(c.uc.mem_read(q,640)),c.u32(BUSY),tuple(events)))
            assert c.byte(q+1)==1
            rows.append(ss)
    return rows

def interleave(im,p,modern):
    # Independent nested stack frames and a native queue; explicitly selected
    # unmasked instruction boundaries, not a physical interrupt simulation.
    rows=[];q=p['queue'];stack=p['layout'].stack
    calls=((p['entry'],(p['typ'],D,8)),(p['entry'],(p['typ'],D+64,8)))
    with Arm(im,layout=p['layout']) as c:
        if p['typ']==2:c.stub(0x23003980,value=0)
        for n,start,rate,at in itertools.product((0,1,23,24),(0,24),p['rates'],(p['site'],p['site']+12,p['site']+4 if modern else p['memset']+10)):
            reset_queue(c,q,n,start,25,3);c.uc.mem_write(p['rate'],bytes([rate]))
            c.uc.mem_write(D,bytes(range(8)));c.uc.mem_write(D+64,bytes(range(8,16)))
            if p['typ']==3:c.uc.mem_write(0x2300e1f7,b'\x01');c.uc.mem_write(M.native_lock.TRANSPORT,b'\x00')
            c.uc.reg_write(UC_ARM_REG_BASEPRI,0);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)
            assert c.preempt(calls[0],calls[1],at)
            assert c.reg('sp')==stack and c.uc.reg_read(UC_ARM_REG_BASEPRI)==0
            rows.append((c.reg('r0'),bytes(c.uc.mem_read(q,640))))
    return rows

def receiver_route(im):
    # Reproduce the unmodified native rate decision and the actual relative /
    # ABS delivery hooks. Lower divisor routes enter the stock motion ring;
    # the direct USB adapter is exercised only on the native zero-divider
    # branch, never by forcing a timer or radio correction.
    rows=[];q=SPECS['receiver']['queue']
    with Arm(im,layout=R.LAYOUT) as c:
        c.stub(0x23003980,value=0)
        for rate,kind in itertools.product((16,32,64,128),(0,8,24)):
            reset_queue(c,q,0,24,25,3)
            c.uc.mem_write(0x23008b7f,bytes(0x85));c.uc.mem_write(RX.BASELINE,b'\x08');c.uc.mem_write(RX.X,b'\xfe\xff');c.uc.mem_write(RX.Y,b'\x00\x00')
            c.uc.mem_write(0x23004443,bytes([rate]));ring=bool(c.run(0x23001cd4));assert ring==(rate!=128)
            c.uc.mem_write(D,bytes([1,0,2,0,0xfc,0xff,0,0,kind]))
            if ring:c.run(0x23003810,D)
            else:c.run(0x23003814,2,D,8)
            rows.append((rate,kind,ring,bytes(c.uc.mem_read(q,640)),bytes(c.uc.mem_read(0x23008b7f,0x83)),c.byte(RX.BASELINE),
                         bytes(c.uc.mem_read(RX.X,2)),bytes(c.uc.mem_read(RX.Y,2))))
    return rows

def main():
    old,report=baselines();stats={}
    for name,p in SPECS.items():
        a=old[name];b=candidate(a,p);s=static(a,b,p)
        x,cx=matrix(a,p);y,cy=matrix(b,p)
        assert len(x)==len(y) and all(i[:5]==j[:5] for i,j in zip(x,y))
        assert cx==cy
        deltas=sorted(set(i[5]-j[5] for i,j in zip(x,y)))
        assert deltas==[64],deltas
        assert all(i[6]==65 and j[6]==0 for i,j in zip(x,y))
        life=mouse_life if name=='mouse' else receiver_life
        u=life(a,p);v=life(b,p);assert u==v
        q1=interleave(a,p,False);q2=interleave(b,p,True);assert q1==q2
        routes=0
        if name=='receiver':
            rr=receiver_route(a);assert rr==receiver_route(b);routes=len(rr)
        stats[name]=dict(static=s,exact_baseline_sha256=p['digest'],cases_each=len(x),instructions_saved=deltas,
                         old_instruction_range=[min(z[5] for z in x),max(z[5] for z in x)],new_instruction_range=[min(z[5] for z in y),max(z[5] for z in y)],lifecycle_cases_each=len(u),
                         instruction_interleavings_each=len(q1),actual_rate_routes_compared=routes,
                         neighboring_control_routes=[list(z[:2]) for z in cx],candidate_hex_sha256=hash_image(b,T.IMAGES[p['role']]))
        print(json.dumps(stats[name],indent=2),flush=True)
    print('all compared payloads, queue states, masks, outside stack writes, and fixture lifecycle states identical; physical latency unmeasured.')
if __name__=='__main__':main()
