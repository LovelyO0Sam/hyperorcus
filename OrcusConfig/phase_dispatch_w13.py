"""W13/R12 offline wireless slot, frame and USB completion candidates."""
import itertools
import json
import phase_queue_w12 as prev
from phase_queue_w12 import spi, rf, hid, T, assemble, replace, check_entries, md, MF, RF

BASE=('1895a77e8b2ba550526aad8d8443cc45715db3d85e894327e4a9b4a49337b5fe',
      '567b0edc59c7ae88a76518df752a47af93cb70c674ca83529841c39f54b4b315')
SLOT=0xe087490
PACK=0x23004384
POP=0x23001c98


def slot_code():
    # On countdown-only slots, tail-call the original without a second
    # stack frame. Retain the existing guard order and timer capture sites.
    return assemble([
        'ldr r3,[pc,#0xcc]','ldrb r1,[r3,#2]','cmp r1,#0','beq #0xe08755c',
        'ldr r1,[pc,#0xc8]','ldrb r1,[r1]','cmp r1,#1','bne #0xe08755c',
        'adds r3,#88','ldr r2,[pc,#0xc8]','ldrb r2,[r2]','subs r2,#1','bne save',
        'ldrb r1,[r3,#7]','lsls r1,r1,#31','bpl save',
        'ldrb r1,[r3,#6]','cbz r1,save','subs r1,#1','strb r1,[r3,#6]',
        'b #0xe08755c','save:','push.w {r4-r8,lr}','mov r8,r0',
        'mov r7,r3','ldr r4,[pc,#0xa4]','cbnz r2,#0xe087540'],SLOT)


def pop_code():
    # r0 becomes the selected queue; r1-r3 are call-clobbered. Keep the
    # full/empty flag writes in order and retain 8-bit wrap semantics.
    return assemble([
        'mov.w r2,#640','ldr r3,[pc,#0x30]','mla r0,r2,r0,r3',
        'ldrb r3,[r0,#1]','cbnz r3,empty','ldrb r3,[r0,#3]','ldrb r2,[r0,#4]',
        'adds r3,#1','uxtb r3,r3','cmp r2,r3','it ls','movls r3,#0',
        'ldrb r2,[r0,#2]','strb r3,[r0,#3]','cmp r2,r3','itt eq',
        'moveq r3,#1','strbeq r3,[r0,#1]','movs r3,#0','strb r3,[r0]',
        'movs r0,#1','bx lr','empty:','movs r0,#0','bx lr'],POP)


def checked(im,layout,translate,updates):
    spans=[(a,a+len(code)) for a,code in updates]
    check_entries(im,layout,spans+[(translate(a),translate(a)+n-a) for a,n in spans if translate(a)!=a])
    return replace(im,[(translate(a),code) for a,code in updates])


def mouse(im):
    slot=slot_code()
    assert len(slot)==54
    assert [im.u32(0xe087560+i*4) for i in range(4)]==[
        spi.M.STATE,spi.M.TIMER_READY,spi.M.STATE,spi.M.native_lock.TRANSPORT]
    # Preserve both stack samples and the ABS hook at 0x230043a8.
    pack=assemble(['ldr r2,[sp,#4]','str.w r2,[sp,#13]',
                   'ldr r2,[sp,#8]','str.w r2,[sp,#17]','b #0x230043a8'],PACK)
    return checked(im,spi.S.LAYOUT,MF,[(SLOT,slot),(PACK,pack)])


def receiver(im):
    # Use only space reclaimed inside the decoded functions. No extra
    # stack, no new allocation. Preserve both BL sites: the ABS hook
    # distinguishes the two reports by LR. Non-8-byte requests tail-call
    # the original memcpy veneer. The new copy sees private RAM only.
    a=0x23001f74
    first=assemble(['ldr.w r3,[sp,#19]','str.w r3,[sp,#10]',
        'cmp r1,#0','beq #0x23001f58','movs r2,#8','movs r0,#2',
        'add r1,sp,#8','b #0x23001f90',
        'cmp r2,#8','beq #0x23001fa8','b.w #0x230039c0'],a)
    b=0x23001f98
    second=assemble(['movs r3,#0','strb.w r3,[sp,#9]',
        'ldr.w r3,[sp,#23]','str.w r3,[sp,#10]','b #0x23001fb0',
        'ldr r3,[r1]','str r3,[r0]','ldr r3,[r1,#4]','b #0x23001ccc',
        'movs r2,#8','movs r0,#2','add r1,sp,#8'],b)
    pop=pop_code()+assemble(['str r3,[r0,#4]','bx lr'],0x23001ccc)
    assert len(first)==28 and len(second)==30 and len(pop)==56
    assert im.u32(RF(POP+56))==prev.old.QUEUE
    assert im.get(RF(0x230017d2),4)==assemble(['bl #0x230039c0'],0x230017d2)
    # The prior button-only branch is the only outside entry into the
    # second block. Redirect it before scanning the remaining references.
    site=0x23001f56
    assert im.get(RF(site),2)==assemble(['cbnz r1,#0x23001fae'],site)
    redirected=replace(im,[(RF(site),assemble(['cbnz r1,#0x23001fb0'],site))])
    return checked(redirected,rf.R.LAYOUT,RF,[(POP,pop),(a,first),(b,second[:24]),(b+24,second[24:]),
        (0x230017d2,assemble(['bl #0x23001f88'],0x230017d2))])






def slot_trace(image,builder):
    M=spi.M
    rows=[]
    with spi.Arm(image,layout=spi.S.LAYOUT) as c:
        entry=builder.symbols['orcus_slot_original']
        seen,trace=[],[]
        def native(cpu):
            seen.append((cpu.reg('r0'),cpu.reg('sp'),len(trace)))
            cpu.uc.mem_write(M.RADIO_STATE+0x186,b'\x04')
            return 0x81
        c.stub(entry,effect=native)
        c.add_hook(spi.UC_HOOK_CODE,lambda u,p,z,d:trace.append(p))
        c.uc.mem_map(M.TIMER,4096)
        def capture(u,access,p,z,v,d):
            c.put32(p+0x500,20)
        c.add_hook(spi.UC_HOOK_MEM_WRITE,capture,begin=M.TIMER+0x48,end=M.TIMER+0x4c)
        ctrl=M.STATE+M.native_lock.CONTROLLER
        for enabled,ready,count,arg in itertools.product((0,1,2),(0,1,2),(0,1,8,32),(0,1,255)):
            c.uc.mem_write(M.STATE,bytes(M.STATE_BYTES))
            for p,v in ((M.STATE+2,enabled),(M.TIMER_READY,ready),(M.native_lock.TRANSPORT,1),
                        (M.RADIO_STATE+1,1),(M.RADIO_STATE+2,1),(M.RADIO_STATE+0x186,8),(M.QUEUE2+1,0)):
                c.uc.mem_write(p,bytes([v]))
            c.uc.mem_write(ctrl,bytes([125,0,20,0,0,0,count,3]))
            saved={f'r{i}':0xabcd0000+i for i in range(4,12)}
            for k,v in saved.items():
                c.setreg(k,v)
            seen.clear()
            trace.clear()
            assert c.run(M.SLOT,arg)==0x81
            assert len(seen)==1 and seen[0][0]==arg
            assert c.reg('sp')==spi.S.LAYOUT.stack and all(c.reg(k)==v for k,v in saved.items())
            rows.append(((enabled,ready,count,arg),bytes(c.uc.mem_read(M.STATE,M.STATE_BYTES)),
                         seen[0][2],len(trace),spi.S.LAYOUT.stack-seen[0][1]))
    return rows


def decode_cases(image):
    rows=[]
    with spi.Arm(image,layout=rf.R.LAYOUT) as c:
        def transfer(cpu):
            node=cpu.u32(cpu.reg('r0'))
            cpu.uc.mem_write(node,bytes([length,tag,flags])+bytes.fromhex('ff7f00800100ffff'))
            return 1
        c.stub(0x23002974,effect=transfer)
        rf.fresh(c)
        for length,tag,flags,enabled in itertools.product((2,6,10),(2,10,26),range(256),(0,1)):
            c.uc.mem_write(0x23008c0a,bytes([enabled]))
            result=c.run(rf.RX.FRAME)
            reports=[]
            while (p:=c.run(0x23003960,rf.FIFO,0,0,0)):
                assert len(reports)<2
                reports.append(bytes(c.uc.mem_read(p+4,20)))
                c.run(0x23003970,p)
            rows.append((result,reports))
    return rows


def pop_cases(image):
    rows=[]
    with spi.Arm(image,layout=rf.R.LAYOUT) as c:
        for ring,start,n in itertools.product((2,4),range(25),(0,1,2,24,25)):
            q=prev.old.QUEUE+640*ring
            hid.reset_queue(c,q,n,start,25,3)
            ret=c.run(POP,ring)
            assert ret==int(n>0)
            rows.append(bytes(c.uc.mem_read(q-4,648)))
    return rows


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    builders,(m,r),_=prev.verify()
    result={}
    roles=(('mouse','mouse'),('receiver','receiver_cpurad'))
    for (key,role),im,digest in zip(roles,(m,r),BASE):
        assert hid.hash_image(im,T.IMAGES[role])==digest
        result[key]=dict(baseline_sha256=digest)
    w,rx=mouse(m),receiver(r)
    for (key,role),parent,new in zip(roles,(m,r),(w,rx)):
        result[key].update(hex_sha256=hid.hash_image(new,T.IMAGES[role]),
            changed_bytes=sum(new.mem[k]!=v for k,v in parent.mem.items()))
    b=builders['mouse']
    old,new=[slot_trace(i,b) for i in (m,w)]
    assert len(old)==len(new)==108
    for x,y in zip(old,new):
        assert x[:2]==y[:2]
        enabled,ready,count,arg=x[0]
        if enabled and ready==1:
            assert x[2]-y[2]==(4 if count else -2)
            assert x[3]-y[3]==(7 if count else -2)
    result['mouse'].update(slot_cases=len(old),countdown_entry_saved=4,
        recheck_entry_added=2,slot_checks=prev.old.slot_checks(w,b,True),
        native_lock_checks=prev.old.check_lock(b,w))
    assert spi.matrix(m)==spi.matrix(w)
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert prev.old.last.usb.explore(m,True)==prev.old.last.usb.explore(w,True)
    decode=decode_cases(r)
    assert decode==decode_cases(rx)
    pops=pop_cases(r)
    assert pops==pop_cases(rx)
    records=rf.matrix(r)[0]
    assert records==rf.matrix(rx)[0]
    assert rf.exhaustion(r)==rf.exhaustion(rx)
    assert rf.interleave(r,True)==rf.interleave(rx,True)
    assert prev.old.submit_test(r,True)==prev.old.submit_test(rx,True)
    a,b=prev.old.endpoint_tests(r),prev.old.endpoint_tests(rx)
    assert len(a)==len(b)==150
    assert all(x[:-1]==y[:-1] and x[-1]-y[-1]==(0 if x[0] else 2) for x,y in zip(a,b))
    assert hid.receiver_life(r,hid.SPECS['receiver'])==hid.receiver_life(rx,hid.SPECS['receiver'])
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver'].update(decode_cases=len(decode),completion_cases=len(pops),
        allocation_cases=len(records),endpoint_cases=len(a),rf_cases=len(flow))
    base=prev.pipeline(m,r)
    assert len(base)==48
    for wm,rr in ((w,r),(m,rx),(w,rx)):
        rows=prev.pipeline(wm,rr)
        assert len(rows)==len(base)
        for x,y in zip(base,rows):
            assert x[:-2]==y[:-2]
            assert x[-2]-y[-2]==(4 if wm is w else 0)
            assert x[-1]-y[-1]==(32*x[0] if rr is rx else 0)
    result['pipeline']=dict(cases_per_pair=len(base),pairs=4,
        simulated_boundaries=['air transfer','scheduler notification','USB class endpoint'],
        tx_instructions_saved=[4,4],rx_instructions_saved=[32,64])
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))
