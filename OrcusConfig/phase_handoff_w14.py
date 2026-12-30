"""W14/R13. Wireless byte dequeue and inline USB busy handoff."""
import itertools
import json
import phase_dispatch_w13 as prev
import phase_queue_w12 as queue
from phase_queue_w12 import spi, rf, hid, T, assemble, replace, check_entries, md, MF, RF
from phase_timing_w9 import SUBMIT, BUSY

BASE=('5a5d9ddf0ef5fc5ae7836c05a4ac6dd37f12e4f9b082f28d4ce6e37581bc5b4b',
      '5c5f217b92b0171f50c339ea0fbf1b64465ce5794943bd343bc89bea7e17b8c1')
COPY=0x23004ce4
HELPER=0x23004394
ENDPOINT=0x230039a0


def mouse(im):
    # W13 jumps over a gap in the frame packer. Let the four-byte
    # motion copy fall through into queue advance. Byte records are buttons or wheel, including releases.
    assert im.get(MF(queue.TX),80)==queue.tx_code()
    jump=next(md.disasm(im.get(MF(HELPER-4),4),HELPER-4))
    assert jump.mnemonic=='b' and jump.op_str=='#0x230043a8'
    # Keep all transfer widths and the original post-copy queue update.
    hot=assemble(['cmp r2,#4','beq word','b.w #0x23004394',
                  'word:','ldr.w r3,[r1]','str r3,[r0]'],COPY)
    fast=assemble(['cmp r2,#1','bne other','ldrb r3,[r1]','strb r3,[r0]',
                   'b.w #0x23004cf2','other:','bl #0x23006860','b.w #0x23004cf2'],HELPER)
    assert len(hot)==14 and HELPER+len(fast)==0x230043a8
    return prev.checked(im,spi.S.LAYOUT,MF,[(COPY,hot),(HELPER,fast)])


def receiver(im):
    # Keep both acquire/release pairs. Inline the second exchange to
    # avoid a veneer and a nested call. r0 holds the report pointer
    # until the class call, r6 the length. No change to endpoint ownership.
    assert im.u32(RF(0x23001ef8))==BUSY
    target=im.u32(RF(0x23003944))&~1
    assert target==0xe0bcf9c
    load=im.get(RF(0x23001ea8),4)
    store=im.get(RF(0x23001eae),4)
    code=assemble(['push {r4,r5,r6,lr}','mov r6,r1','cbz r0,#0x23001ef0',
                   'movs r1,#1','ldr r5,[pc,#0x50]'],SUBMIT)
    code+=load+assemble(['cbnz r3,#0x23001ef4'],0x23001eaa)+store
    code+=assemble(['cmp r2,#0','bne #0x23001ea6'],0x23001eb0)
    code+=load+store+assemble(['cmp r2,#0','bne #0x23001eb4',
                               'ldr r3,[pc,#0x38]','mov r2,r0'],0x23001ebc)
    assert len(code)==40
    ins=list(md.disasm(code,SUBMIT))
    assert [(i.mnemonic,i.op_str) for i in ins if i.mnemonic in ('ldaex','stlex')]==[
        ('ldaex','r3, [r5]'),('stlex','r2, r1, [r5]')]*2
    assert [i.op_str for i in ins if i.mnemonic=='bne']==['#0x23001ea6','#0x23001eb4']
    # The two rejection branches share the same original exits.
    return prev.checked(im,rf.R.LAYOUT,RF,[(SUBMIT,code)])


def reports(image):
    rows=[]
    with spi.Arm(image,layout=spi.S.LAYOUT) as c:
        trace=[]
        c.add_hook(spi.UC_HOOK_CODE,lambda u,p,z,d:trace.append(p))
        for n,buttons,wheel,absolute,start in itertools.product(
                (0,1,2),(None,0,1,31),(None,1,255),(0,1),(0,22,23)):
            c.uc.mem_write(spi.M.STATE,bytes(spi.M.STATE_BYTES))
            c.uc.mem_write(spi.M.STATE+spi.M.ABS,bytes([absolute]))
            c.uc.mem_write(0x23007d0b,b'\0')
            for ring,v in enumerate((buttons,wheel)):
                queue.seed_tx(c,ring,start,[] if v is None else [bytes([v])])
            queue.seed_tx(c,2,start,[bytes.fromhex('0080ff7f'),bytes.fromhex('ff7f0080')][:n])
            c.uc.mem_write(queue.FRAME,bytes(32))
            trace.clear()
            ret=c.run(0x23004260,queue.FRAME,1)
            rows.append((ret,bytes(c.uc.mem_read(queue.FRAME,32)),
                bytes(c.uc.mem_read(queue.TXQ,298*3)),
                bytes(c.uc.mem_read(spi.M.STATE,spi.M.STATE_BYTES)),len(trace)))
    return rows


def handoff(image,inline):
    # Force the first STLEX attempt to fail in either or both loops,
    # restoring its input value and assigning the architectural status.
    sites=(0x23001eb0,0x23001ebc) if inline else (0x23001eb2,0xe0bcfa4)
    rows=[]
    with spi.Arm(image,layout=rf.R.LAYOUT) as c:
        seen,offers,trace=[],[],[]
        def hook(u,p,z,d):
            trace.append(p)
            if p in sites and p not in seen:
                seen.append(p)
                index=sites.index(p)
                if retry&(1<<index):
                    c.put32(BUSY,index)
                    c.setreg('r2',1)
        def submit(cpu):
            offers.append((cpu.reg('r0'),cpu.reg('r1'),cpu.reg('r2'),cpu.u32(BUSY)))
            return rc
        c.add_hook(spi.UC_HOOK_CODE,hook)
        c.stub(ENDPOINT,effect=submit)
        for ptr,busy,rc,retry,n in itertools.product((0,0x23006b10),(0,1,2,255),
                (0,1,255),range(4),(0,8,16,65537)):
            trace.clear()
            offers.clear()
            seen.clear()
            c.put32(BUSY,busy)
            saved={f'r{i}':0xabcd0000+i for i in range(4,12)}
            for k,v in saved.items():
                c.setreg(k,v)
            ret=c.run(SUBMIT,ptr,n)
            assert c.reg('sp')==rf.R.LAYOUT.stack and all(c.reg(k)==v for k,v in saved.items())
            assert ret==(255 if not ptr else 254 if busy else rc)
            assert c.u32(BUSY)==(busy or int(bool(ptr and not rc)))
            assert len(offers)==int(bool(ptr and not busy))
            if offers:
                assert offers[0][1:]==(n&65535,ptr,1)
                for j,site in enumerate(sites):
                    assert trace[:trace.index(ENDPOINT)].count(site)==1+((retry>>j)&1)
            rows.append((ret,c.u32(BUSY),tuple(offers),trace.index(ENDPOINT) if offers else None))
    return rows


def nested(image,inline):
    points=(0x23001ea6,0x23001eb0,0x23001eb4,0x23001ebc,0x23001ec8) if inline else (
            0x23001ea8,0x23001eb2,0xe0bcf9c,0xe0bcfa4,0x23001ec8)
    rows=[]
    with spi.Arm(image,layout=rf.R.LAYOUT) as c:
        offers=[]
        c.stub(ENDPOINT,effect=lambda cpu: offers.append(cpu.reg('r2')) or 0)
        for i,pc in enumerate(points):
            c.put32(BUSY,0)
            offers.clear()
            assert c.preempt((SUBMIT,(0x23006b10,8)),(SUBMIT,(0x23020100,8)),pc)
            assert offers==[0x23020100 if not i else 0x23006b10]
            assert c.u32(BUSY)==1 and c.reg('r0')==(0 if i else 254)
            rows.append(tuple(offers))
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
    builder=builders['mouse']
    assert prev.slot_trace(m,builder)==prev.slot_trace(w,builder)
    assert queue.old.slot_checks(m,builder,True)==queue.old.slot_checks(w,builder,True)
    assert queue.old.check_lock(builder,w)==26
    assert spi.matrix(m)==spi.matrix(w) and spi.lifecycle(m)==spi.lifecycle(w)
    assert queue.old.last.usb.explore(m,True)==queue.old.last.usb.explore(w,True)
    a,b=queue.queues(m,True),queue.queues(w,True)
    assert len(a)==len(b)==5760
    for x,y in zip(a,b):
        assert x[:-1]==y[:-1]
        assert x[-1]-y[-1]==({1:6,4:1}.get(x[1],-4) if x[0] else 0)
    frames=reports(m)
    updated=reports(w)
    assert len(frames)==len(updated)==216
    assert all(x[:-1]==y[:-1] and x[-1]>=y[-1] for x,y in zip(frames,updated))
    result['mouse'].update(queue_cases=len(a),report_cases=len(frames),
        instructions_saved_by_length={'1':6,'4':1,'other_nonempty':-4})
    a,b=handoff(r,False),handoff(rx,True)
    assert len(a)==len(b)==384
    for x,y in zip(a,b):
        assert x[:3]==y[:3]
        if x[-1] is not None:
            assert x[-1]-y[-1]==5
    assert nested(r,False)==nested(rx,True)
    assert prev.decode_cases(r)==prev.decode_cases(rx)
    assert prev.pop_cases(r)==prev.pop_cases(rx)
    before,after=queue.old.endpoint_tests(r),queue.old.endpoint_tests(rx)
    assert len(before)==len(after)==150
    assert all(x[:-1]==y[:-1] and x[-1]-y[-1]==5 for x,y in zip(before,after))
    assert hid.receiver_life(r,hid.SPECS['receiver'])==hid.receiver_life(rx,hid.SPECS['receiver'])
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver'].update(handoff_cases=len(a),nested_cases=5,rf_cases=len(flow),
        endpoint_cases=len(before),instructions_saved_before_endpoint=5)
    base=queue.pipeline(m,r)
    assert len(base)==48
    for wm,rr in ((w,r),(m,rx),(w,rx)):
        rows=queue.pipeline(wm,rr)
        assert len(rows)==len(base)
        for x,y in zip(base,rows):
            assert x[:-2]==y[:-2]
            assert x[-2]-y[-2]==(6+x[0] if wm is w else 0)
            assert x[-1]-y[-1]==(5 if rr is rx else 0)
    result['pipeline']=dict(cases_per_pair=len(base),pairs=4,
        simulated_boundaries=['air transfer','scheduler notification','USB class endpoint'],
        tx_with_button_saved=[7,8],rx_saved=[5,5])
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))
