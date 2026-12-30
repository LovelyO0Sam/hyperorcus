"""W9/R8 offline timing experiments on pinned W8/R7 images."""
import copy
import itertools
import json
import phase_transport_w8 as prev
from phase_transport_w8 import spi, rf, hid, T, assemble, replace
from ORCUS import advanced_checks
import compare_timing
from phase_guard import probe

BASE = ('0039fbea571ce23308fe338a6e99d5e61ae2a1e0cea0e827df970290ac231f70',
        '2da66a79833813b7af9256b3e1fa1e7ed13a5fcc24936e003797559067d5ade5')
TRIM, RELOAD = 0xe08783e, 0xe0871a4
BUSY, SUBMIT, COMPLETE = 0x23007a7c, 0x23001e9c, 0x23001838


def mouse(im):
    # Signed half-error toward zero, retaining the one-tick dead band,
    # SSAT limits and original late-write cutoff.
    assert im.get(TRIM,8)==assemble(['adds r1,r0,#1','cmp r1,#2','it ls','movls r0,#0'],TRIM)
    code=assemble(['add.w r0,r0,r0,lsr #31','asr.w r0,r0,#1'],TRIM)
    assert len(code)==8
    assert im.get(RELOAD,4)==assemble(['movs r0,#64','strb r0,[r4,#6]'],RELOAD)
    return replace(im,[(TRIM,code),(RELOAD,assemble(['movs r0,#32'],RELOAD))])


def receiver(im):
    # Keep the original exclusive load and both release stores. Branch
    # directly to the existing busy return. Retry on STLEX failure.
    f=rf.R.flash_source
    a=SUBMIT+16
    md=spi.Cs(spi.CS_ARCH_ARM,spi.CS_MODE_THUMB|spi.CS_MODE_MCLASS)
    code=assemble(['cbnz r3,#0x23001ef4'],a)+im.get(f(a+4),4)
    code+=assemble(['cmp.w r2,#0'],a+6)+spi.bne(a+10,a-4)
    ins=list(md.disasm(code,a))
    assert len(code)==14 and [i.mnemonic for i in ins]==['cbnz','stlex','cmp.w','bne.w']
    assert ins[0].op_str=='r3, #0x23001ef4' and ins[-1].op_str=='#0x23001ea8'
    assert ins[1].op_str=='r2, r1, [r5]'
    # STRH truncates the completion counter itself, even on wrap.
    b=COMPLETE+6
    assert im.get(f(b),4)==assemble(['adds r3,#1','uxth r3,r3'],b)
    inc=assemble(['adds.w r3,r3,#1'],b)
    assert len(inc)==4
    return replace(im,[(f(a),code),(f(b),inc)])


def check_lock(builder,image):
    b=copy.copy(builder)
    b.changes={k:v for k,v in image.mem.items() if b.image.mem[k]!=v}
    assert spi.patched_image(b).mem==image.mem
    return advanced_checks._native_lock_checks(b)


def slot_test(image,builder,reload):
    M=spi.M
    ctrl=M.STATE+M.native_lock.CONTROLLER
    with spi.Arm(image,layout=spi.S.LAYOUT) as c:
        c.uc.mem_map(M.TIMER,4096)
        hits=[]
        def capture(u,access,p,z,v,d):
            hits.append(p)
            c.put32(p+0x500,20)
        c.add_hook(spi.UC_HOOK_MEM_WRITE,capture,begin=M.TIMER+0x48,end=M.TIMER+0x4c)
        def slot(cpu):
            cpu.uc.mem_write(M.RADIO_STATE+0x186,bytes([4]))
            return 0x81
        c.stub(builder.symbols['orcus_slot_original'],effect=slot)
        for p in (M.STATE+2,M.TIMER_READY,M.native_lock.TRANSPORT,M.RADIO_STATE+1,M.RADIO_STATE+2):
            c.uc.mem_write(p,bytes([1]))
        c.uc.mem_write(M.QUEUE2+1,bytes([0]))
        c.uc.mem_write(ctrl,bytes([125,0,20,0,0,0,0,3]))
        for k in range(reload+2):
            c.uc.mem_write(M.RADIO_STATE+0x186,bytes([8]))
            assert c.run(M.SLOT,0)==0x81
            assert c.byte(ctrl+6)==reload-k%(reload+1)
            assert len(hits)==(2 if k<=reload else 4)
    return reload+1


def submit_test(image,new):
    rows=[]
    with spi.Arm(image,layout=rf.R.LAYOUT) as c:
        events,trace=[],[]
        def endpoint(cpu):
            events.append((cpu.reg('r0'),cpu.reg('r1'),cpu.reg('r2'),cpu.u32(BUSY)))
            return rc
        c.stub(0x230039a0,effect=endpoint)
        def step(u,pc,n,d):
            trace.append(pc)
            # Simulate a failed exclusive store by forcing the failure
            # status before its test, restoring the pre-store memory.
            if retry and pc==(0x23001eb2 if new else 0x23001eb4) and trace.count(pc)==1:
                c.put32(BUSY,0)
                c.setreg('r2',1)
        c.add_hook(spi.UC_HOOK_CODE,step)
        for ptr,busy,rc,retry,n in itertools.product((0,0x23006b10),(0,1,2,255),(0,1,255),(0,1),(0,8,16)):
            trace.clear()
            events.clear()
            c.put32(BUSY,busy)
            ret=c.run(SUBMIT,ptr,n)
            assert len(events)==int(bool(ptr and not busy))
            assert ret==(255 if not ptr else 254 if busy else rc)
            assert c.u32(BUSY)==(busy or int(bool(ptr and not rc)))
            assert c.reg('sp')==rf.R.LAYOUT.stack
            rows.append((ret,c.u32(BUSY),tuple(events),trace.index(0x230039a0) if events else None))
        for count in (0,1,65534,65535):
            p=c.u32(0x230018a4)+10
            c.uc.mem_write(p,count.to_bytes(2,'little'))
            c.put32(BUSY,0)
            c.run(COMPLETE)
            assert int.from_bytes(c.uc.mem_read(p,2),'little')==(count+1)%65536
    return rows


def check_entries(image,layout,spans,*,relocated_edges=()):
    md=spi.Cs(spi.CS_ARCH_ARM,spi.CS_MODE_THUMB|spi.CS_MODE_MCLASS)
    for base,data in [(image.base,image.data)]+[(d,image.get(s,n)) for s,d,n in layout.copies]:
        for lo,hi in spans:
            for addr in range(lo+2,hi):
                assert addr.to_bytes(4,'little') not in data, hex(addr)
        for off in range(0,len(data)-3,2):
            h=int.from_bytes(data[off:off+2],'little')
            if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:
                continue
            i=next(md.disasm(data[off:off+4],base+off,count=1),None)
            if i and i.mnemonic.startswith(('b','cb')) and '#' in i.op_str:
                try:
                    target=int(i.op_str.split('#')[-1],0)&~1
                except ValueError:
                    continue
                if (i.address,target) in relocated_edges: continue
                assert not any(lo<target<hi and not lo<=i.address<hi for lo,hi in spans),(hex(i.address),hex(target))


def check_trim(image):
    with spi.Arm(image,layout=spi.S.LAYOUT) as c:
        c.ends.add(TRIM+12)
        for error in range(-500,501):
            value=c.run(TRIM,error&0xffffffff)
            assert value==(min(7,max(-8,int(error/2)))&0xffffffff)


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    builders,(m,r),_=prev.verify()
    result={}
    for k,role,im,digest in zip(('mouse','receiver'),('mouse','receiver_cpurad'),(m,r),BASE):
        assert hid.hash_image(im,T.IMAGES[role])==digest
        result[k]=dict(baseline_sha256=digest)
    check_entries(m,spi.S.LAYOUT,[(TRIM,TRIM+8)])
    spans=[(SUBMIT+16,SUBMIT+30),(COMPLETE+6,COMPLETE+10)]
    check_entries(r,rf.R.LAYOUT,spans+[(rf.R.flash_source(a),rf.R.flash_source(b)) for a,b in spans])
    w,rx=mouse(m),receiver(r)
    check_trim(w)
    for k,role,old,new in (('mouse','mouse',m,w),('receiver','receiver_cpurad',r,rx)):
        result[k].update(hex_sha256=hid.hash_image(new,T.IMAGES[role]),
                         changed_bytes=sum(new.mem[p]!=v for p,v in old.mem.items()))
    b=builders['mouse']
    period=[slot_test(im,b,n) for im,n in ((m,64),(w,32))]
    result['mouse'].update(native_lock_checks=check_lock(b,w),stable_slot_spacing=period)
    cases=list(itertools.product((1,2,4,8),(0,65535),(0,65535),(0,1,2),(0,1,2),(0,1),(0,1)))
    guards=[probe(i,cases,spi.M,spi.W,spi.S,spi.Arm) for i in (m,w)]
    for case,x,y in zip(cases,*guards):
        if case[3:]!=(1,1,1,0):
            assert x==y
    result['mouse']['guard_cases']=len(cases)
    assert spi.matrix(m)==spi.matrix(w)
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert spi.interleavings(m,True)==spi.interleavings(w,True)
    assert prev.usb.explore(m,True)==prev.usb.explore(w,True)
    result['mouse']['synthetic_us']={t:[compare_timing.wired(i,t) for i in (m,w)] for t in (1,2,4,8)}
    rows=submit_test(r,False)
    other=submit_test(rx,True)
    assert len(rows)==len(other)
    for x,y in zip(rows,other):
        assert x[:3]==y[:3]
        if x[-1] is not None:
            assert x[-1]-y[-1] in (2,3)
    life=hid.receiver_life(r,hid.SPECS['receiver'])
    assert life==hid.receiver_life(rx,hid.SPECS['receiver'])
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver'].update(submit_cases=len(rows),lifecycle=len(life),rf_cases=len(flow))
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))

