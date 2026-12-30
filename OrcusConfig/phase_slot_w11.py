"""Offline W11 split-slot follow-up and R10 fixed USB queue snapshot."""
import itertools
import json
import phase_timing_w10 as last
from phase_timing_w9 import spi, rf, hid, T, assemble, replace, check_entries
from phase_timing_w9 import check_lock, slot_test, submit_test
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

BASE=('9a0f46730405f33187aa114866c403cbeb1bc2ed31dec3e4d38bd7817e4f3acf',
      '875158d37216e6917ada8f0d1426a1e0faa57d77cb90cfe65eac9cdd5929735c')
STABLE=0xe08719e
PEEK=0x23001c50
END=0x23001c98
QUEUE=0x23006b18
flash=rf.R.flash_source
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)


def mouse(im):
    # After clearing PENDING_VALID, reuse the native countdown stores.
    # r2 holds the absolute wrapped error, already checked to be below 8.
    assert im.get(STABLE-8,4)==assemble(['movs r0,#8','strb r0,[r4,#6]'],STABLE-8)
    code=im.get(STABLE,6)+assemble(['cmp r2,#4','bhs #0xe087196',
                                    'movs r0,#32','b #0xe087198'],STABLE+6)
    assert len(code)==14
    ins=list(md.disasm(code,STABLE))
    assert ins[-3].op_str=='#0xe087196' and ins[-1].op_str=='#0xe087198'
    return replace(im,[(STABLE,code)])


def receiver(im):
    # The adjacent pop routine uses the same queue base. Check all
    # PC-relative literal users before reclaiming the duplicate word.
    assert im.u32(flash(END-4))==im.u32(flash(0x23001cd0))==QUEUE
    for addr in (END-4,flash(END-4)):
        refs=[]
        for pc in range(addr-4096,addr+4096,2):
            raw=im.get(flash(pc),4)
            if len(raw)<4: continue
            if raw[1]&0xf8!=0x48 and raw[:2] not in (b'\xdf\xf8',b'\x5f\xf8'):
                continue
            i=next(md.disasm(raw,pc),None)
            if i and '[pc,' in i.op_str:
                offset=int(i.op_str.split('#')[-1].split(']')[0],0)
                if ((pc+4)&~3)+offset==addr:
                    refs.append(pc)
        assert refs==[addr-0x36],refs
    # Preserve the two independent head-index reads. Only the 16-byte
    # path uses word transfers, never LDM/STM on unaligned records.
    code=assemble([
        'push {r3,r4,r5,lr}', 'mov.w r2,#640','ldr r5,[pc,#0x78]',
        'mla r5,r2,r0,r5','cbz r1,empty','ldrb r2,[r5,#1]','cbnz r2,empty',
        'movs r2,#25','ldrb r3,[r5,#3]','muls r3,r2','add r3,r5',
        'ldrb r3,[r3,#12]','strb r3,[r1]','adds r0,r1,#2',
        'ldrb r3,[r5,#3]','mla r1,r3,r2,r5','ldrb r2,[r1,#12]','adds r1,#14',
        'cmp r2,#16','bne slow','movs r3,#0','loop:','ldr r4,[r1,r3]',
        'str r4,[r0,r3]','adds r3,#4','cmp r3,#16','blo loop','b ok',
        'slow:','bl #0x230039c0','ok:','movs r0,#1','pop {r3,r4,r5,pc}',
        'empty:','movs r0,#0','pop {r3,r4,r5,pc}'],PEEK)
    assert len(code)==END-PEEK,len(code)
    return replace(im,[(flash(PEEK),code)])


def slot_checks(im,builder,adaptive,*,graded=False,rapid=False):
    M=spi.M
    ctrl=M.STATE+M.native_lock.CONTROLLER
    with spi.Arm(im,layout=spi.S.LAYOUT) as c:
        c.uc.mem_map(M.TIMER,4096)
        captures=[]
        def capture(u,access,p,z,v,d):
            captures.append(p-M.TIMER)
            c.put32(p+0x500,stamp)
        c.add_hook(spi.UC_HOOK_MEM_WRITE,capture,begin=M.TIMER+0x48,end=M.TIMER+0x4c)
        def slot(cpu):
            cpu.uc.mem_write(M.RADIO_STATE+0x186,bytes([4]))
            return 0x81
        c.stub(builder.symbols['orcus_slot_original'],effect=slot)
        for p in (M.STATE+2,M.TIMER_READY,M.native_lock.TRANSPORT,M.RADIO_STATE+1,M.RADIO_STATE+2):
            c.uc.mem_write(p,bytes([1]))
        c.uc.mem_write(M.QUEUE2+1,bytes([0]))
        def run(error):
            nonlocal stamp
            stamp=(origin+error)%period
            captures.clear()
            c.uc.mem_write(M.RADIO_STATE+0x186,bytes([8]))
            assert c.run(M.SLOT,0)==0x81
            return c.byte(ctrl+6),c.byte(ctrl+7),list(captures)
        def reset(flags):
            c.uc.mem_write(ctrl,period.to_bytes(2,'little')+origin.to_bytes(2,'little')+bytes([0,0,0,flags]))
            c.put32(M.TIMER+0x140,0)
            c.put32(M.TIMER+0x144,0)
        stamp=0
        tests=0
        for period,origin,error in itertools.product((125,250,500,1000),(2,30),range(-24,25)):
            reset(3)
            delay,flags,hits=run(error)
            if abs(error)<8:
                expected=(8 if adaptive and abs(error)>=4 else 32)
                if graded:
                    expected=(32,16,8,4)[abs(error)//2]
                if rapid: expected=32 >> abs(error)
                assert flags==3 and delay==expected
                assert hits==[72,76]
            elif abs(error)<=16:
                assert flags&24==24 and delay==0 and hits==[72,76,72]
            else:
                assert flags==7 and delay==8
                for _ in range(8):
                    assert not run(0)[2]
                assert run(0)[:2]==(32,3)
            tests+=1
        period,origin=125,30
        crossed=[]
        for sign in (1,-1):
            reset(3)
            for k in range(34):
                if run(sign*(5+min(4,k//3)))[1]&8:
                    crossed.append(k)
                    break
        assert crossed==([9,9] if adaptive else [33,33])
        near=[]
        for sign in (1,-1):
            reset(3)
            for k in range(34):
                if run(sign*(6 if k<3 else 9))[1]&8:
                    near.append(k)
                    break
        assert near==([3,3] if rapid else [5,5] if graded else [9,9] if adaptive else [33,33])
        return dict(boundary_cases=tests,first_action_callback_zero_based=crossed,
                    near_threshold_callback=near)


def peek_tests(im):
    rows=[]
    with spi.Arm(im,layout=rf.R.LAYOUT) as c:
        for ring,idx,align in itertools.product((2,4),range(25),range(4)):
            q=QUEUE+640*ring
            dst=0x23020010+align
            for n in (None,*range(24)):
                hid.reset_queue(c,q,int(n is not None),idx,25,3)
                if n is not None:
                    payload=bytes((idx*11+i*23+align)&255 for i in range(n))
                    c.uc.mem_write(q+12+25*idx,bytes([n,0])+payload)
                before=bytes(c.uc.mem_read(q,640))
                c.uc.mem_write(dst-4,b'\xa5'*36)
                ret=c.run(PEEK,ring,dst)
                assert ret==int(n is not None)
                assert c.reg('sp')==rf.R.LAYOUT.stack and bytes(c.uc.mem_read(q,640))==before
                out=bytes(c.uc.mem_read(dst-4,36))
                if n is not None:
                    assert out==b'\xa5'*4+bytes([n,165])+payload+b'\xa5'*(30-n)
                else:
                    assert out==b'\xa5'*36
                rows.append(out)
            assert c.run(PEEK,ring,0)==0
    return rows


def endpoint_tests(im):
    rows=[]
    with spi.Arm(im,layout=rf.R.LAYOUT) as c:
        trace=[]
        offers=[]
        def endpoint(cpu):
            p=cpu.reg('r2')
            offers.append((p,cpu.reg('r1'),bytes(cpu.uc.mem_read(p,8))))
            return rc
        c.stub(0x230039a0,effect=endpoint)
        c.add_hook(spi.UC_HOOK_CODE,lambda u,pc,n,d: trace.append(pc))
        c.ends.update([0x23001a32,0x2300188a])
        for first,rc,idx in itertools.product((True,False),(0,1,255),range(25)):
            q=QUEUE+1280
            hid.reset_queue(c,q,1 if first else 2,idx,25,3)
            c.put32(last.prev.BUSY,int(not first))
            c.uc.mem_write(0x23008b7d,b'\x00')
            c.setreg('r6',0x23008b52)
            trace.clear()
            offers.clear()
            assert c.run(0x23001a0c if first else last.prev.COMPLETE)==rc
            assert offers==[(0x23006b10,8,bytes(range(0 if first else 7,8 if first else 15)))]
            assert c.u32(last.prev.BUSY)==int(not rc)
            rows.append((first,rc,idx,tuple(offers),bytes(c.uc.mem_read(q,640)),trace.index(0x230039a0)))
    return rows

def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    builders,(m,r),_=last.verify()
    roles=(('mouse','mouse'),('receiver','receiver_cpurad'))
    result={}
    for (key,role),im,digest in zip(roles,(m,r),BASE):
        assert hid.hash_image(im,T.IMAGES[role])==digest
        result[key]=dict(baseline_sha256=digest)
    check_entries(m,spi.S.LAYOUT,[(STABLE,STABLE+14)])
    check_entries(r,rf.R.LAYOUT,[(PEEK,END),(flash(PEEK),flash(END))])
    assert r.u32(flash(0x23001b84))==0x23008b52
    w,rx=mouse(m),receiver(r)
    for (key,role),old,new in zip(roles,(m,r),(w,rx)):
        result[key].update(hex_sha256=hid.hash_image(new,T.IMAGES[role]),
                           changed_bytes=sum(new.mem[k]!=v for k,v in old.mem.items()))
    b=builders['mouse']
    result['mouse'].update(before=slot_checks(m,b,False),after=slot_checks(w,b,True),
        stable_slot_spacing=slot_test(w,b,32),native_lock_checks=check_lock(b,w))
    assert last.trim_checks(w)==9375
    assert spi.matrix(m)==spi.matrix(w)
    assert spi.interleavings(m,True)==spi.interleavings(w,True)
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert last.usb.explore(m,True)==last.usb.explore(w,True)
    for t in (1,2,4,8):
        assert last.compare_timing.wired(m,t)==last.compare_timing.wired(w,t)
    rows=peek_tests(r)
    assert rows==peek_tests(rx)
    a,b=endpoint_tests(r),endpoint_tests(rx)
    assert len(a)==len(b)==150 and all(x[:-1]==y[:-1] for x,y in zip(a,b))
    costs={}
    for label,first in [('initial',True),('chained',False)]:
        values={(x[-1],y[-1]) for x,y in zip(a,b) if x[0]==first}
        # The ring-wrap case adds one native instruction in both versions.
        assert {x-y for x,y in values}=={53}
        costs[label]=dict(before_after=sorted(values),saved=53)
    assert submit_test(r,True)==submit_test(rx,True)
    life=hid.receiver_life(r,hid.SPECS['receiver'])
    assert life==hid.receiver_life(rx,hid.SPECS['receiver'])
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver'].update(peek_cases=len(rows),endpoint_cases=len(a),
                              instructions=costs,lifecycle=len(life),rf_cases=len(flow))
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))
