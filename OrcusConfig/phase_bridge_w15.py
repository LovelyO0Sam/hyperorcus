"""W15 local radio-phase supervision, R14 fixed-record transfer."""
import json
import phase_handoff_w14 as parent
import phase_slot_w11 as slots
import phase_queue_w12 as queues
from phase_queue_w12 import spi,rf,hid,T,assemble,replace,check_entries,md,RF
import phase_rf_ack_lifecycle as ack

BASE=('bc2daec47d02ce85eb9e19f4111d86c55cc5ccc5d0c2e5d575c3f81bc785d71a',
      'd1af262dee04deb412b5b992c69bedbfa76761c4f3d88d95940bb6f69830b707')
PUSH_COPY=0x23001c04
PEEK_COPY=0x23001c7a


def mouse(im):
    # The stable arm has cleared PENDING_VALID. r2 is |wrapped error|
    # in [0,7]. Keep the original countdown store and exit.
    a=slots.STABLE+6
    code=assemble(['movs r0,#32','lsrs r2,r2,#1','lsrs r0,r2','b #0xe087198'],a)
    assert len(code)==8 and list(md.disasm(code,a))[-1].op_str=='#0xe087198'
    check_entries(im,spi.S.LAYOUT,[(a,a+8)])
    return replace(im,[(a,code)])


def receiver(im):
    # Share the two 16-byte loops' space. The first half dispatches
    # nonstandard lengths to the existing native byte-copy function.
    # Both callers already save LR. No stack or buffer ownership change.
    tail=assemble(['bl #0x23001c80','b #0x23001c1a',
                   'ldr r3,[r1,#8]','str r3,[r0,#8]',
                   'ldr r3,[r1,#12]','str r3,[r0,#12]','bx lr',
                   'b.w #0x230039c0','nop'],PUSH_COPY)
    head=assemble(['bl #0x23001c80','b #0x23001c90',
                   'cmp r2,#16','bne #0x23001c14',
                   'ldr r3,[r1]','str r3,[r0]',
                   'ldr r3,[r1,#4]','str r3,[r0,#4]',
                   'b #0x23001c0a','nop'],PEEK_COPY)
    assert len(head)==len(tail)==22
    return parent.prev.checked(im,rf.R.LAYOUT,RF,[(PUSH_COPY,tail),(PEEK_COPY,head)])


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    from ORCUS.schedule_checks import sof_startup
    from phase_direct_shadow import simulate
    builders,(m,r),_=parent.verify()
    result={}
    roles=(('mouse','mouse'),('receiver','receiver_cpurad'))
    for (key,role),im,digest in zip(roles,(m,r),BASE):
        assert hid.hash_image(im,T.IMAGES[role])==digest
        result[key]=dict(baseline_sha256=digest)
    w,rx=mouse(m),receiver(r)
    for (key,role),source,new in zip(roles,(m,r),(w,rx)):
        result[key].update(hex_sha256=hid.hash_image(new,T.IMAGES[role]),
                           changed_bytes=sum(new.mem[k]!=v for k,v in source.mem.items()))
    builder=builders['mouse']
    result['mouse'].update(before=slots.slot_checks(m,builder,True),
        after=slots.slot_checks(w,builder,True,graded=True),
        native_lock_checks=slots.check_lock(builder,w))
    assert parent.reports(m)==parent.reports(w)
    assert spi.matrix(m)==spi.matrix(w)
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert slots.last.usb.explore(m,True)==slots.last.usb.explore(w,True)
    before,after=queues.queues(r,False),queues.queues(rx,False)
    assert len(before)==len(after)==5400
    for x,y in zip(before,after):
        assert x[:-1]==y[:-1]
        assert x[-1]-y[-1]==(0 if not x[0] else 10 if x[1]==16 else -2)
    peeks=slots.peek_tests(r)
    assert peeks==slots.peek_tests(rx)
    a,b=slots.endpoint_tests(r),slots.endpoint_tests(rx)
    assert len(a)==len(b)==150
    assert all(x[:-1]==y[:-1] and x[-1]-y[-1]==10 for x,y in zip(a,b))
    assert parent.handoff(r,True)==parent.handoff(rx,True)
    assert parent.nested(r,True)==parent.nested(rx,True)
    assert parent.prev.decode_cases(r)==parent.prev.decode_cases(rx)
    assert parent.prev.pop_cases(r)==parent.prev.pop_cases(rx)
    spec=hid.SPECS['receiver']
    assert hid.receiver_life(r,spec)==hid.receiver_life(rx,spec)
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    assert hid.interleave(r,spec,True)==hid.interleave(rx,spec,True)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver'].update(enqueue_cases=len(before),peek_cases=len(peeks),
        rf_cases=len(flow),endpoint_cases=len(a),queued_submit_instructions_saved=10)
    with spi.Arm(rx,layout=rf.R.LAYOUT) as c:
        startup=sof_startup(c)
    result['port_audit']=dict(sof=startup,ack=ack.compare(r,m,rx,w,rf.R,spi.S,spi.Arm),
        direct_usb_active=False,cross_device_pll_active=False,offline_ideal_pll=simulate())
    base=queues.pipeline(m,r)
    assert len(base)==48
    for wm,rr in ((w,r),(m,rx),(w,rx)):
        rows=queues.pipeline(wm,rr)
        assert len(rows)==len(base)
        for x,y in zip(base,rows):
            assert x[:-1]==y[:-1]
            assert x[-1]-y[-1]==(10*(1+x[0]) if rr is rx else 0)
    result['pipeline']=dict(cases_per_pair=len(base),pairs=4,
        simulated_boundaries=['air transfer','scheduler notification','USB class endpoint'],
        rx_saved=[20,30])
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))
