"""Independent receiver RF private record initialization; R3 baseline.

Offline real Thumb, native allocator/FIFO/USB adapters, no device I/O.
No new hardware resources, protocol, queue policy or clock changes.
"""
import copy,hashlib,itertools,json,sys,struct
from pathlib import Path
from contextlib import contextmanager
from phase_hid_record_init_candidate import ROOT,SPECS,hash_image,reset_queue,matrix as report_matrix,receiver_life,receiver_route,interleave as report_interleave
from phase_hid_record_init_package import all_edits,HEX
from phase_guard import isolated_patch
from phase_mouse_motion_candidate import isolated_mouse_motion
from phase_wired_stack_candidate import isolated_stack
from phase_receiver_idle_guard import isolated_receiver_guard,direct_cases as r1_direct
from phase_receiver_usb_guard import isolated_usb_guard
from ORCUS import build,receiver as R,receiver_abs as RX,target as T,mouse as M,sensor as S
from superlamzu.common import Builder,assemble
from superlamzu.verify import patched_image
from superlamzu.hexfile import Image
from superlamzu.emulation import Arm
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
A=0x230017a0
E=0x230017dc
TAIL=0x230017e6
BLOCK='f8b5074615460e4609b90020f8bd002afbd0182002f0ecf804460028f5d0831d18461222002102f0b7f8102d2a46314628bf10222571677102f0f2f8'
H=0x23005764
FIFO=0x230058a4
D=0x23020080
Q=SPECS['receiver']['queue']

def candidate(im):
    changes=[
        (A,bytes.fromhex(BLOCK),assemble(['push {r3,r4,r5,r6,r7,lr}','mov r7,r0','mov r5,r2','mov r6,r1','cbz r1,fail','cbz r2,fail','movs r0,#24','bl #0x23003990','cbz r0,fail','mov r4,r0','movs r2,#0','strh r2,[r4,#6]','str r2,[r4,#8]','str r2,[r4,#12]','str r2,[r4,#16]','str r2,[r4,#20]','adds r0,r4,#6','cmp r5,#16','mov r2,r5','mov r1,r6','it hs','movhs r2,#16','strb r5,[r4,#4]','strb r7,[r4,#5]','bl #0x230039c0','b #0x230017dc','fail:','movs r0,#0','pop {r3,r4,r5,r6,r7,pc}'],A)),
        (TAIL,bytes.fromhex('e1e7'),assemble(['pop {r3,r4,r5,r6,r7,pc}'],TAIL))]
    out=copy.copy(im);out.mem=dict(im.mem)
    for addr,old,new in changes:
        f=R.flash_source(addr);assert im.get(f,len(old))==old and len(old)==len(new)
        out.mem.update({f+i:v for i,v in enumerate(new)})
    out.data=bytes(out.mem.get(v,255) for v in range(out.base,out.end))
    assert out.mem.keys()==im.mem.keys() and out.entry==im.entry
    return out

def baselines():
    rxbase=Image(build.OUTPUT/build.FILENAMES['receiver_cpurad'])
    with isolated_patch(Builder),isolated_mouse_motion(),isolated_stack(Builder),isolated_receiver_guard(rxbase),isolated_usb_guard(),all_edits():
        builders,report=build._candidate()
    m=patched_image(builders['mouse']);r=patched_image(builders['receiver_cpurad'])
    assert hash_image(m,T.IMAGES['mouse'])==HEX['mouse']
    assert hash_image(r,T.IMAGES['receiver_cpurad'])==HEX['receiver_cpurad']
    return builders,m,r,report

def static(im,out):
    f=R.flash_source(A);end=R.flash_source(TAIL)+2
    changed={x for x,v in im.mem.items() if out.mem[x]!=v}
    assert changed and changed<=set(range(f,R.flash_source(E)))|{end-2,end-1}
    assert im.get(R.flash_source(E),TAIL-E)==out.get(R.flash_source(E),TAIL-E)
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    refs=[]
    for base,data in [(im.base,im.data)]+[(dst,im.get(src,size)) for src,dst,size in R.LAYOUT.copies]:
        for i in range(0,len(data)-3,2):
            h=int.from_bytes(data[i:i+2],'little')
            if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
            ins=next(md.disasm(data[i:i+4],base+i,count=1),None)
            if not ins or not ins.mnemonic.startswith(('b','cb')) or '#' not in ins.op_str:continue
            try:dest=int(ins.op_str.split('#')[-1],0)&~1
            except ValueError:continue
            for lo,hi in ((A,TAIL+2),(f,end)):
                if lo<dest<hi and not lo<=ins.address<hi:refs.append((hex(ins.address),hex(dest)))
        for lo,hi in ((A,TAIL+2),(f,end)):
            for x in range(lo+2,hi,2):
                for v in (x,x|1):
                    assert data.find(v.to_bytes(4,'little'))<0,(hex(base),hex(v),'interior pointer')
    assert not refs,refs
    return dict(runtime=hex(A),changed_bytes=len(changed),unchanged_publish_hook=hex(E),external_interior_entries=0,
                record_size=24,cleared_offsets=[6,24],before=im.get(f,TAIL+2-A).hex(),after=out.get(f,TAIL+2-A).hex())

def fresh(c):
    base,size=c.u32(H+4),c.u32(H+8)
    c.uc.mem_write(base,b'\xa5'*size)
    c.run(0xe0c1f08,H,base,size)
    c.run(0xe0c2144,FIFO)
    c.uc.reg_write(UC_ARM_REG_BASEPRI,0);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)
    return base,size

def pop(c):
    p=c.run(0x23003960,FIFO,0,0,0)
    if p:
        assert p%8==0
        raw=bytes(c.uc.mem_read(p,24));c.run(0x23003970,p)
        return p,raw
    return 0,None

def state(c,base,size):
    return (bytes(c.uc.mem_read(H,0x18)),bytes(c.uc.mem_read(FIFO,20)),hashlib.sha256(c.uc.mem_read(base,size)).hexdigest())

def matrix(im):
    rows=[];costs=[]
    with Arm(im,layout=R.LAYOUT) as c:
        base,size=fresh(c)
        trace=[];pub=[]
        def hook(u,pc,n,d):
            trace.append(pc)
            if pc==0x23003930:
                p=c.reg('r1');assert p%8==0
                pub.append((c.reg('r0'),p,bytes(c.uc.mem_read(p,24))))
        c.add_hook(UC_HOOK_CODE,hook)
        for rate,typ,n,tag,prior,pri,pattern in itertools.product((16,32,64,128),(0,2,7,255),(0,1,2,7,8,15,16,17,255),(0,8,24),(0,2),(0,64),(0,1)):
            # Native FIFO setup with valid prior queued records and deterministic
            # dirty allocation contents. Only radio and USB IO are absent.
            base,size=fresh(c)
            c.uc.mem_write(0x23004443,bytes([rate]))
            payload=bytes((i*17+0xA0*pattern)&255 for i in range(256))
            c.uc.mem_write(D,payload)
            for i in range(prior):
                c.setreg('r8',0)
                assert c.run(A,2,D,i+1)==1
            pub.clear();trace.clear()
            saved={f'r{i}':0xcafe0000+i for i in range(4,12)}
            saved['r8']=tag
            for r,v in saved.items():c.setreg(r,v)
            c.uc.reg_write(UC_ARM_REG_BASEPRI,pri)
            ret=c.run(A,typ,D,n)
            assert c.reg('sp')==R.LAYOUT.stack and all(c.reg(k)==v for k,v in saved.items())
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and c.uc.reg_read(UC_ARM_REG_PRIMASK)==0
            assert ret==bool(n) and len(pub)==bool(n)
            if n:
                # First word is native FIFO ownership, not initialized here.
                expected=bytearray([n,typ])+bytearray(payload[:min(16,n)].ljust(18,b'\x00'));expected[10]=tag
                assert pub[0][2][4:]==expected, (n,typ,tag,pub[0][2].hex(),expected.hex())
            assert bytes(c.uc.mem_read(D,256))==payload
            costs.append((len(trace),bool(n)))
            snap=state(c,base,size)
            c.uc.reg_write(UC_ARM_REG_BASEPRI,0)
            objs=tuple(pop(c) for _ in range(prior+bool(n)));assert pop(c)==(0,None)
            rows.append((ret,tuple(pub),snap,objs,state(c,base,size)))
        # Null source must reject without allocating or publishing.
        base,size=fresh(c);s=state(c,base,size)
        assert c.run(A,2,0,8)==0 and state(c,base,size)==s
    return rows,costs

def exhaustion(im):
    with Arm(im,layout=R.LAYOUT) as c:
        base,size=fresh(c);allocated=[]
        while True:
            p=c.run(0x23003990,24)
            if not p:break
            assert len(allocated)<size//24 and p%8==0
            allocated.append(p)
        assert len(allocated)>100 and len(set(allocated))==len(allocated)
        c.uc.mem_write(D,bytes(range(16)));c.setreg('r8',8)
        snap=state(c,base,size)
        assert c.run(A,2,D,8)==0
        assert state(c,base,size)==snap and pop(c)==(0,None)
        c.run(0x23003970,allocated[-1]);assert c.run(A,2,D,8)==1
        p,raw=pop(c);assert p==allocated[-1]
        for v in allocated[:-1]:c.run(0x23003970,v)
        assert c.run(A,2,D,8)==1
        return len(allocated),p,raw,pop(c),state(c,base,size)

def interleave(im,new):
    rows=[]
    with Arm(im,layout=R.LAYOUT) as c:
        md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
        ins=list(md.disasm(im.get(R.flash_source(A),E-A),A))
        point=next(i.address for i in ins if i.mnemonic=='strh') if new else 0xe0c281e
        for at,tag,n1,n2,priors in itertools.product((point,E),(0,8,24),(1,8,16),(2,15),(0,3)):
            base,size=fresh(c);c.setreg('r8',tag)
            c.uc.mem_write(D,bytes(range(32)));c.uc.mem_write(D+64,bytes(range(64,96)))
            for i in range(priors):assert c.run(A,2,D,8)==1
            assert c.preempt((A,(2,D,n1)),(A,(7,D+64,n2)),at)
            assert c.reg('sp')==R.LAYOUT.stack and c.reg('r0')==1
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==0 and c.uc.reg_read(UC_ARM_REG_PRIMASK)==0
            snap=state(c,base,size)
            objs=tuple(pop(c) for _ in range(priors+2))
            assert objs[-2][1][5]==7 and objs[-1][1][5]==2 and pop(c)==(0,None)
            rows.append((snap,objs,state(c,base,size)))
    return rows

def rf_flow(im,mouse):
    rows=[]
    with Arm(im,layout=R.LAYOUT) as c,Arm(mouse,layout=S.LAYOUT) as tx:
        tx_frame=0x23021000;frame=bytes(12);tx_queue=0x23004cc8
        def transfer(arm):
            node=arm.u32(arm.reg('r0'))
            arm.uc.mem_write(node,bytes([frame[0]-1])+frame[2:])
            return 1
        c.stub(0x23002974,effect=transfer) # physical RF input boundary only
        c.stub(0x23003980,value=0) # scheduler notification boundary only
        c.uc.mem_write(0x23008c0a,b'\x01')
        for rate,start in itertools.product((16,32,64,128),(0,24)):
            base,size=fresh(c)
            reset_queue(c,Q,0,start,25,3)
            c.uc.mem_write(0x23008b7f,bytes(0x85))
            c.uc.mem_write(RX.BASELINE,b'\x00');c.uc.mem_write(RX.X,b'\0\0');c.uc.mem_write(RX.Y,b'\0\0')
            c.uc.mem_write(0x23004443,bytes([rate]));ring=bool(c.run(0x23001cd4));assert ring==(rate!=128)
            tx.uc.mem_write(M.STATE,bytes(M.STATE_BYTES));tx.uc.mem_write(M.STATE+M.ABS,b'\0')
            seqs=[([(5,-7),(10,-11)],False,True,False),
                  ([(10,-20),(33,-44)],True,True,False), ([(2,1)],True,True,False),
                  ([],True,True,False),([(-100,200)],False,True,False),
                  ([(1,2),(-2,-3)],True,True,False), ([(77,45)],True,False,False),
                  ([(8,-9)],True,True,True), ([(0x4000,1)],True,True,True),
                  ([(-32768,32767)],False,True,False)]
            for samples,absolute,deliver,retry in seqs:
                remaining=iter(samples)
                def get(arm):
                    idx=arm.reg('r0')
                    if idx==0:arm.uc.mem_write(arm.reg('r1'),b'\x01');return 1
                    sample=next(remaining,None) if idx==2 else None
                    if sample is None:return 0
                    arm.uc.mem_write(arm.reg('r1'),struct.pack('<hh',*sample));return 1
                tx.stub(tx_queue,effect=get);tx.uc.mem_write(M.STATE+M.ABS,bytes([absolute]))
                tx.uc.mem_write(tx_frame,bytes(32));assert tx.run(0x23004260,tx_frame,1)==1
                frame=bytes(tx.uc.mem_read(tx_frame,12));tx.uc.mem_write(0x23007d0b,b'\0')
                if not deliver:continue
                for replay in range(2 if retry else 1):
                    c.run(RX.FRAME)
                    reports=[]
                    while (p:=c.run(0x23003960,FIFO,0,0,0)):
                        assert p%8==0 and len(reports)<3
                        reports.append(bytes(c.uc.mem_read(p,24)))
                        if ring:c.run(0x23003810,p+6)
                        else:c.run(0x23003814,2,p+6,8)
                        c.run(0x23003970,p)
                    assert reports
                    rows.append((rate,start,ring,frame,replay,reports,state(c,base,size),
                        bytes(c.uc.mem_read(Q,640)),bytes(c.uc.mem_read(0x23008b7f,0x85)),
                        c.byte(RX.BASELINE),bytes(c.uc.mem_read(RX.X,2)),bytes(c.uc.mem_read(RX.Y,2))))
    return rows

@contextmanager
def isolated_r4():
    original=RX.install;hits=[]
    def install(builder):
        result=original(builder)
        old=patched_image(builder);new=candidate(old)
        for a,e in ((A,E),(TAIL,TAIL+2)):
            f=R.flash_source(a)
            assert not any(i in builder.changes for i in range(f,f+e-a))
            builder.edit(a,new.get(f,e-a),'R4 private RF report record initialization; fixed aligned stores')
        hits.append(1)
        return result
    RX.install=install
    try:yield hits
    finally:RX.install=original

def verify():
    import unittest
    from phase_rf_ack_lifecycle import compare as rf_compare
    assert ROOT.resolve()==Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig') and __debug__
    _,m,old,_=baselines();new=candidate(old);st=static(old,new)
    x,cx=matrix(old);y,cy=matrix(new)
    assert x==y
    saved=sorted(set(a[0]-b[0] for a,b in zip(cx,cy) if a[1]))
    assert saved==[78]
    z=exhaustion(old);assert z==exhaustion(new)
    ints=interleave(old,False);assert ints==interleave(new,True)
    f=rf_flow(old,m);assert f==rf_flow(new,m)
    print('R4 native allocator/FIFO cases',len(x),'savings',saved,'exhaustion',z[0],
          'interleavings',len(ints),'real RF parser/lower USB routes',len(f),flush=True)
    # Build through the existing project candidate entry with all existing
    # firmware verification; do not overwrite the actual beta10 build.
    rxbase=Image(build.OUTPUT/build.FILENAMES['receiver_cpurad'])
    with isolated_patch(Builder),isolated_mouse_motion(),isolated_stack(Builder),isolated_receiver_guard(rxbase),isolated_usb_guard(),all_edits(),isolated_r4() as hits:
        builders,report=build._candidate()
    assert hits==[1] and patched_image(builders['receiver_cpurad']).mem==new.mem
    assert patched_image(builders['mouse']).mem==m.mem and not builders['receiver_cpuapp'].changes
    digest=hash_image(new,T.IMAGES['receiver_cpurad'])
    assert digest=='62587d6ccdd8dc207bea00d638dc69ad48c29d613a5785040a7f821d60c2e342'
    # Downstream native direct report, retry, completion, alternate ring path,
    # and ordinary reliable RF ACK are unchanged.
    p=SPECS['receiver'];a,ca=report_matrix(old,p);b,cb=report_matrix(new,p)
    assert a==b and ca==cb and len(a)==2304
    life=receiver_life(old,p);assert life==receiver_life(new,p)
    ri=report_interleave(old,p,True);assert ri==report_interleave(new,p,True)
    routes=receiver_route(old);assert routes==receiver_route(new)
    r1=r1_direct(rxbase,new,R,Arm)
    rf=rf_compare(old,m,new,m,R,S,Arm)
    loader=unittest.TestLoader()
    suite=unittest.TestSuite([loader.discover(str(ROOT),pattern='test_phase*.py'),loader.discover(str(ROOT),pattern='test_obs_e2_reader.py')])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite)
    assert tests.wasSuccessful() and tests.testsRun>=78
    validation=dict(static=st,candidate_hex_sha256=digest,exact_base=HEX['receiver_cpurad'],
        native_record_cases_each=len(x),instructions_saved_per_success=saved[0],
        instructions_old_range=[min(i[0] for i in cx if i[1]),max(i[0] for i in cx if i[1])],
        instructions_new_range=[min(i[0] for i in cy if i[1]),max(i[0] for i in cy if i[1])],
        native_allocator_exhaustion=z[0],native_allocator_recovery_equal=True,
        native_record_interleavings=len(ints),motion_rf_parser_cases_each=len(f),
        native_direct_report_cases_each=len(a),usb_failure_completion_cases_each=len(life),
        native_direct_report_interleavings_each=len(ri),native_rate_routes_each=len(routes),
        native_r1_guard=r1,rf_ordinary=rf,unit_tests=tests.testsRun,existing_full_firmware=report['verification'],
        mouse_W4_unchanged=True,receiver_cpuapp_stock=True,hardware_measured=False,physical_flash_tested=False)
    return builders,validation

if __name__=='__main__':
    _,validation=verify()
    print(json.dumps(validation,indent=2))

