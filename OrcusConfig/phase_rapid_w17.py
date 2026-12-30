"""W17 local phase tracking and R15 queue publication. No device I/O."""
import json
import phase_bridge_w15 as base
from phase_bridge_w15 import slots,queues,spi,rf,hid,T,assemble,replace,md,RF,parent
from phase_rf_ack_lifecycle import compare

def verify():
    if not __debug__: raise RuntimeError("assertions required")
    builders,(m,r),_=base.verify()
    a=slots.STABLE+6
    assert m.get(a,8)==assemble(['movs r0,#32','lsrs r2,r2,#1','lsrs r0,r2','b #0xe087198'],a)
    w=replace(m,[(a,assemble(['movs r0,#32','lsrs r0,r2','nop','b #0xe087198'],a))])
    # Save the slot base in callee-saved r4 while BASEPRI protects the queue.
    # Keep the R14 shared copy and memcpy fallback, then publish to that slot.
    start=0x23001bfe
    code=assemble(['mla r4,r7,r0,r5','add.w r0,r4,#14',
                   'bl #0x23001c80','b #0x23001c20',
                   'ldr r3,[r1,#8]','str r3,[r0,#8]',
                   'ldr r3,[r1,#12]','str r3,[r0,#12]','bx lr',
                   'b.w #0x230039c0','nop','nop','nop','strb r6,[r4,#12]'],start)
    assert len(code)==0x23001c22-start,len(code)
    head=assemble(['cmp r2,#16','bne #0x23001c16','ldr r3,[r1]','str r3,[r0]',
                   'ldr r3,[r1,#4]','str r3,[r0,#4]','b #0x23001c0c'],0x23001c80)
    # Validate both old shared-copy edges before relocating their targets.
    assert r.get(RF(0x23001c82),2)==assemble(['bne #0x23001c14'],0x23001c82)
    assert r.get(RF(0x23001c8c),2)==assemble(['b #0x23001c0a'],0x23001c8c)
    spans=[(start,start+len(code)),(0x23001c80,0x23001c80+len(head))]
    edges=[(0x23001c82,0x23001c14),(0x23001c8c,0x23001c0a)]
    base.check_entries(r,rf.R.LAYOUT,spans+[(RF(a),RF(b)) for a,b in spans],
                       relocated_edges=edges+[(RF(a),RF(b)) for a,b in edges])
    rx=replace(r,[(RF(start),code),(RF(0x23001c80),head)])
    builder=builders['mouse']
    report=dict(phase=slots.slot_checks(w,builder,True,rapid=True),lock=slots.check_lock(builder,w))
    assert parent.reports(m)==parent.reports(w) and spi.matrix(m)==spi.matrix(w)
    assert spi.lifecycle(m)==spi.lifecycle(w)
    before,after=queues.queues(r,False),queues.queues(rx,False)
    assert len(before)==len(after)==5400
    for x,y in zip(before,after):
        assert x[:-1]==y[:-1] and x[-1]-y[-1]==2*x[0]
    assert slots.peek_tests(r)==slots.peek_tests(rx)
    assert slots.endpoint_tests(r)==slots.endpoint_tests(rx)
    assert parent.handoff(r,True)==parent.handoff(rx,True)
    assert parent.nested(r,True)==parent.nested(rx,True)
    assert rf.rf_flow(r,m)==rf.rf_flow(rx,w)
    report['ack']=compare(r,m,rx,w,rf.R,spi.S,spi.Arm)
    orig=queues.pipeline(m,r)
    assert len(orig)==48
    for wm,rr in ((w,r),(m,rx),(w,rx)):
        rows=queues.pipeline(wm,rr)
        assert len(rows)==48
        for x,y in zip(orig,rows):
            assert x[:-1]==y[:-1] and x[-1]-y[-1]==(2*x[0] if rr is rx else 0)
    report.update(queue_cases=len(before),pipeline_cases=192,hardware_tested=False,cross_device_pll=False)
    return w,rx,report

if __name__=='__main__': print(json.dumps(verify()[2],indent=2))
