"""W12 wireless TX dequeue and R11 USB enqueue. Offline, no hardware I/O."""
import itertools
import json
import phase_slot_w11 as old
from phase_slot_w11 import spi, rf, hid, T, assemble, replace, check_entries, md
from unicorn.arm_const import UC_ARM_REG_BASEPRI, UC_ARM_REG_PRIMASK

BASE=('24eba7366f7bd2918331a56e4de5fafe29f2a02f6079b33cadfbd7ce08d0a652',
      'aa5cc3ad23887c6db2cf5273bc6c6f74aa01ea3c4133a97a9ab94fc2420c9d50')
TX=0x23004cc8
PUSH=0x23001bc0
MF=spi.S.flash_source
RF=rf.R.flash_source

# Preserve head reads and the native post-copy ring update. Keep the same
# stack depth and ABI. Normal RAM only; no doubleword alignment assumed.
def tx_code():
    return assemble([
        'push {r3,r4,r5,r6,r7,lr}','movw r3,#298','ldr r4,[pc,#0x48]',
        'mla r4,r3,r0,r4','mov r0,r1','ldrb r1,[r4,#1]','cbnz r1,empty',
        'movs r3,#12','ldrb r1,[r4,#3]','mla r1,r3,r1,r4','adds r1,#10',
        'cmp r2,#4','bne slow','ldr r3,[r1]','str r3,[r0]','b advance',
        'slow:','bl #0x23006860','advance:',
        'ldrb r3,[r4,#3]','ldrb r2,[r4,#4]','adds r3,#1','uxtb r3,r3',
        'cmp r2,r3','it ls','movls r3,#0','ldrb r2,[r4,#2]','strb r3,[r4,#3]',
        'cmp r2,r3','itt eq','moveq r3,#1','strbeq r3,[r4,#1]',
        'movs r3,#0','movs r0,#1','strb r3,[r4]','pop {r3,r4,r5,r6,r7,pc}',
        'empty:','movs r0,#0','pop {r3,r4,r5,r6,r7,pc}'],TX)


def push_code():
    return assemble([
        'push.w {r3-r11,lr}','mov r6,r2','cbz r1,fail','cbz r2,fail',
        '.hword 0xf3ef,0x8811','movs r3,#0x60','.hword 0xf383,0x8812','isb',
        'mov.w r3,#640','ldr r5,[pc,#0x6c]','mla r5,r3,r0,r5',
        'ldrb r3,[r5]','cbz r3,size',
        'restore:','.hword 0xf388,0x8811','isb',
        'fail:','movs r0,#0','out:','pop.w {r3-r11,pc}',
        'size:','ldrb r3,[r5,#5]','cmp r3,r2','bls restore',
        'movs r7,#25','ldrb r0,[r5,#2]','mla r0,r7,r0,r5','adds r0,#14',
        'cmp r2,#16','bne slow','movs r3,#0','copy:','ldr r4,[r1,r3]',
        'str r4,[r0,r3]','adds r3,#4','cmp r3,#16','blo copy','b publish',
        'slow:','bl #0x230039c0','publish:',
        'ldrb r3,[r5,#2]','mla r3,r7,r3,r5','strb r6,[r3,#12]',
        'ldrb r3,[r5,#2]','ldrb r2,[r5,#4]','adds r3,#1','uxtb r3,r3',
        'cmp r2,r3','it ls','movls r3,#0','ldrb r2,[r5,#3]','strb r3,[r5,#2]',
        'cmp r2,r3','itt eq','moveq r3,#1','strbeq r3,[r5]',
        'movs r3,#0','strb r3,[r5,#1]','.hword 0xf388,0x8811','isb',
        'movs r0,#1','b out'],PUSH)


TXQ=0x2300eb3d
FRAME=0x23021000
DATA=0x23020010


def candidate(im,mouse):
    f,a,n,ptr,code,layout=((MF,TX,80,TXQ,tx_code(),spi.S.LAYOUT) if mouse else
                           (RF,PUSH,140,old.QUEUE,push_code(),rf.R.LAYOUT))
    assert len(code)==n and im.u32(f(a+n))==ptr
    literals=[i for i in md.disasm(code,a) if '[pc,' in i.op_str]
    assert len(literals)==1
    i=literals[0]
    assert ((i.address+4)&~3)+int(i.op_str.split('#')[1][:-1],0)==a+n
    check_entries(im,layout,[(a,a+n),(f(a),f(a)+n)])
    return replace(im,[(f(a),code)])


def seed_tx(c,ring,start,records):
    q=TXQ+298*ring
    c.uc.mem_write(q,bytes([int(len(records)==24),int(not records),
                             (start+len(records))%24,start,24,12])+bytes(292))
    for j,data in enumerate(records):
        c.uc.mem_write(q+10+12*((start+j)%24),data)


def queues(im,mouse):
    results=[]
    layout=spi.S.LAYOUT if mouse else rf.R.LAYOUT
    with spi.Arm(im,layout=layout) as c:
        trace=[]
        c.add_hook(spi.UC_HOOK_CODE,lambda u,p,z,d:trace.append(p))
        saved={f'r{i}':0xface0000+i for i in range(4,12)}
        cases=(itertools.product((0,1,2),range(24),range(4),(0,1,4,8,12),(0,1,2,24)) if mouse else
               itertools.product((2,4),range(25),range(4),(0,1,8,15,16,17,23,24,25),(0,24,25)))
        for ring,index,align,n,count in cases:
            p=DATA+align
            pri=(0,32,96,128)[align]
            pm=index%2
            data=bytes((index+j*17)&255 for j in range(32))
            if mouse:
                q=TXQ+298*ring
                seed_tx(c,ring,index,[data[:12]]*count)
                size=298
                buf=b'\xa5'*32
                ok=count>0
            else:
                q=old.QUEUE+640*ring
                hid.reset_queue(c,q,count,(index-count)%25,25,3)
                size=640
                buf=data
                ok=0<n<25 and count<25
            c.uc.mem_write(p-4,b'\xab'*4+buf+b'\xba'*4)
            for reg,value in saved.items():
                c.setreg(reg,value)
            c.uc.reg_write(UC_ARM_REG_BASEPRI,pri)
            c.uc.reg_write(UC_ARM_REG_PRIMASK,pm)
            trace.clear()
            ret=c.run(TX if mouse else PUSH,ring,p,n)
            assert ret==int(ok) and c.reg('sp')==layout.stack
            assert all(c.reg(k)==v for k,v in saved.items())
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and c.uc.reg_read(UC_ARM_REG_PRIMASK)==pm
            expected=data[:n]+buf[n:] if mouse and ok else buf
            assert bytes(c.uc.mem_read(p-4,40))==b'\xab'*4+expected+b'\xba'*4
            results.append((ret,n,bytes(c.uc.mem_read(q-4,size+8)),len(trace)))
        if not mouse:
            assert c.run(PUSH,2,0,16)==0
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri
    return results


def pipeline(m,r,*,prepare_tx=None):
    # Real dequeue, frame, RF decoder, FIFO, HID enqueue, peek, submission.
    # Air transfer, scheduler wake and physical endpoint are explicit stubs.
    with spi.Arm(m,layout=spi.S.LAYOUT) as tx, spi.Arm(r,layout=rf.R.LAYOUT) as c:
        def transfer(cpu):
            node=cpu.u32(cpu.reg('r0'))
            cpu.uc.mem_write(node,bytes([frame[0]-1])+frame[2:])
            return 1
        def endpoint(cpu):
            assert cpu.reg('r1')==8 and cpu.reg('r2')==0x23006b10
            events.append(bytes(cpu.uc.mem_read(cpu.reg('r2'),8)))
            return rc
        c.stub(0x23002974,effect=transfer)
        c.stub(0x23003980,value=0)
        c.stub(0x230039a0,effect=endpoint)
        c.ends.add(0x23001a32)
        c.uc.mem_write(0x23008c0a,b'\x01')
        c.uc.mem_write(0x23004443,b'\x80')
        assert not c.run(0x23001cd4)
        counts=[[],[]]
        tx.add_hook(spi.UC_HOOK_CODE,lambda u,p,z,d:counts[0].append(p))
        c.add_hook(spi.UC_HOOK_CODE,lambda u,p,z,d:counts[1].append(p))
        rows=[]
        for n,absolute,start,rc in itertools.product((1,2),(0,1),(0,1,22,23),(0,1,255)):
            events=[]
            rf.fresh(c)
            hid.reset_queue(c,rf.Q,0,24,25,3)
            c.put32(0x23007a7c,0)
            c.uc.mem_write(rf.RX.BASELINE,b'\0')
            tx.uc.mem_write(spi.M.STATE,bytes(spi.M.STATE_BYTES))
            tx.uc.mem_write(spi.M.STATE+spi.M.ABS,bytes([absolute]))
            tx.uc.mem_write(0x23007d0b,b'\0')
            seed_tx(tx,0,start,[b'\x01'])
            seed_tx(tx,1,start,[])
            seed_tx(tx,2,start,[bytes.fromhex('0500f9ff'),bytes.fromhex('0a00f5ff')][:n])
            tx.uc.mem_write(FRAME,bytes(32))
            for trace in counts:
                trace.clear()
            if prepare_tx is not None:prepare_tx(tx)
            assert tx.run(0x23004260,FRAME,1)==1
            frame=bytes(tx.uc.mem_read(FRAME,12))
            assert frame[0]==(7 if n==1 else 11),frame.hex()
            c.run(rf.RX.FRAME)
            while (p:=c.run(0x23003960,rf.FIFO,0,0,0)):
                c.run(0x23003814,2,p+6,8)
                c.run(0x23003970,p)
            c.setreg('r6',0x23008b52)
            assert c.run(0x23001a0c)==rc and len(events)==1
            rows.append((n,frame,events,bytes(c.uc.mem_read(rf.Q,640)),c.u32(0x23007a7c),
                         len(counts[0]),counts[1].index(0x230039a0)))
    return rows


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    builders,(m,r),_=old.verify()
    result={}
    for parent,key,role,digest in zip((m,r),('mouse','receiver'),('mouse','receiver_cpurad'),BASE):
        assert hid.hash_image(parent,T.IMAGES[role])==digest
        result[key]=dict(baseline_sha256=digest)
    w,rx=candidate(m,True),candidate(r,False)
    for key,role,parent,new,mouse in (('mouse','mouse',m,w,True),('receiver','receiver_cpurad',r,rx,False)):
        a,b=queues(parent,mouse),queues(new,mouse)
        assert len(a)==len(b) and all(x[:-1]==y[:-1] and x[-1]>=y[-1] for x,y in zip(a,b))
        saved={x[-1]-y[-1] for x,y in zip(a,b) if x[0] and x[1]==(4 if mouse else 16)}
        assert saved==({23} if mouse else {53})
        result[key].update(hex_sha256=hid.hash_image(new,T.IMAGES[role]),
            changed_bytes=sum(parent.mem[k]!=v for k,v in new.mem.items()),
            queue_cases=len(a),fixed_copy_instructions_saved=saved.pop())
    base=pipeline(m,r)
    assert len(base)==48
    for wm,rr in ((w,r),(m,rx),(w,rx)):
        rows=pipeline(wm,rr)
        assert len(rows)==len(base)
        for x,y in zip(base,rows):
            assert x[:-2]==y[:-2]
            assert x[-2]-y[-2]==((31 if x[0]==1 else 51) if wm is w else 0)
            assert x[-1]-y[-1]==(53*x[0] if rr is rx else 0)
    result['pipeline']=dict(cases_per_pair=len(base),pairs=4,
        simulated_boundaries=['RF transfer','scheduler notification','USB class endpoint'],
        tx_instructions_saved=[31,51],rx_instructions_saved=[53,106])
    builder=builders['mouse']
    assert old.slot_checks(w,builder,True)==old.slot_checks(m,builder,True)
    assert old.check_lock(builder,w)==26
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert spi.matrix(m)==spi.matrix(w)
    assert old.last.usb.explore(m,True)==old.last.usb.explore(w,True)
    assert old.endpoint_tests(r)==old.endpoint_tests(rx)
    assert old.submit_test(r,True)==old.submit_test(rx,True)
    spec=hid.SPECS['receiver']
    assert hid.receiver_life(r,spec)==hid.receiver_life(rx,spec)
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver']['rf_cases']=len(flow)
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))
