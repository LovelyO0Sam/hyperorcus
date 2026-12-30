from mouse18 import *
from worker_handoff_replay import Sensor
from split_timer_replay import setup_case,trigger,complete,TIMER
from phase_rf_ack_lifecycle import ordinary
def byte(c,a,x):c.uc.mem_write(a,bytes([x]))
def command(m,fn,op=None):
 q=bytearray(64);q[3:8]=bytes([2 if op is None else 3,1,0x96 if op is None else 0x16,0,82])
 if op is not None:q[8]=op
 m.uc.mem_write(M.PACKET,bytes(q));m.run(fn['group'])
 return bytes(m.uc.mem_read(M.PACKET,43))

def init(m,im,fn,mode):
 st=setup_case(m,im,period=115,active=0,wireless=int(mode>1))
 m.uc.mem_write(FLAG,bytes(84));byte(m,M.DIVIDER,1);byte(m,M.SENSOR_READY,1)
 sensor=Sensor();m.stub(S.WRITE,effect=sensor.write);m.stub(S.READ,effect=sensor.read)
 def post(a):
    if a.reg('r0')!=M.SENSOR_QUEUE:st['samples'].append(bytes(a.uc.mem_read(0x2300e04e,6)))
    return 0
 m.stub(M.SENSOR_POST,effect=post)
 def capture(u,access,p,z,v,d):
    if v==1:m.put32(TIMER+0x54c,st['now'])
 m.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x4c,end=TIMER+0x4c)
 assert command(m,fn)[24]==18
 assert command(m,fn,2 if mode==1 else 1)[0]==0xa2
 assert command(m,fn,mode)[0]==0xa0
 m.run(fn['worker']);assert m.byte(FLAG)==1
 m.ends.add(M.SLOT+8)
 m.uc.mem_write(M.RADIO_STATE+1,bytes([1,1]));byte(m,M.RADIO_STATE+0x186,8)
 return st,sensor

def ref(m,st,fn,mode,i):
 st['now']=0
 if mode==1:m.run(fn['sof'],i)
 else:
    m.run(M.SLOT,123)
    assert m.reg('pc')==M.SLOT+8 and m.reg('r0')==123
 assert m.byte(FLAG+12)==1 and not m.byte(FLAG+16),bytes(m.uc.mem_read(FLAG,64)).hex()

def cycle(m,st,fn):
 for t,e,n in ((46,48,2),(50,52,2),(91,92,1),(96,104,8)):
    trigger(m,fn['irq'],st,t);complete(m,st,e,n)
 trigger(m,fn['irq'],st,106)
 assert st['starts'][-4:]==['c041','c040','16','ff'*8],st['starts'][-4:]
 st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)

def stop(m,fn,sensor):
 assert command(m,fn,0)[0]==0xa0
 m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
 assert sensor.reg==sensor.initial and m.byte(FLAG+2)==0 and m.u32(TIMER+0x540)==115

def link(r,im,fn,mode,offset,drift=0,steps=400):
 h=NativeHarness(r,im,R,S,Arm);d,m=h.d,h.m
 try:
    st,sensor=init(m,im,fn,mode)
    d.uc.mem_map(GRTC&~4095,4096);d.setreg('r4',RX_STATE)
    byte(d,0x23004443,128)
    def sof(t,invalid=0):
        d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,invalid)
        d.setreg('r4',RX_STATE);d.run(CAP)
        assert d.reg('r3')==5
    def send(t):
        d.put32(GRTC,t&0xffffffff);d.setreg('r2',m.byte(M_SEQ)<<1)
        d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r8',R_SEQ+1)
        d.run(h.start)
        return bytes(d.uc.mem_read(RX_ACK,7))
    def apply(packet):
        m.uc.mem_write(PACKET+0x146,packet);m.setreg('r4',PACKET);m.run(h.apply)
        delta=m.u32(R_TIMER+0x54c)-125
        assert abs(delta)<=1 and m.byte(M_SEQ)==0
        m.run(h.restore);assert m.u32(R_TIMER+0x54c)==125
        return delta
    start=0xfffff000
    sof(start-125);sof(start)
    assert send(start+50)[0]==2
    target=mode if mode>=40 else 64;phase=offset;changes=[];events=0
    for i in range(steps):
        ref(m,st,fn,mode,i+1)
        cycle(m,st,fn)
        # Couple the feedback to the following synthetic slot.
        m.run(0x23004440,PACKET)
        up=bytes(m.uc.mem_read(PACKET,8))
        assert up[2:6]==bytes.fromhex('a85bd618'),up
        d.uc.mem_write(RX_STATE+0x109,up)
        t=start+125*(i+1);sof(t)
        pkt=send(t+round(phase)%125)
        if pkt[0]==6:
            assert pkt[2:5]==bytes([168,214,round(phase)%125]),pkt
            events+=1
            if i%17==0:continue
            change=apply(pkt)
            assert not apply(pkt)
            if change:changes.append((i,change))
            phase+=change
        phase+=drift
    status=command(m,fn)
    assert status[3]==37 and status[25]==min(mode,3) and status[42]==target and m.u32(FLAG+64)>0,(events,status.hex())
    assert len(st['samples'])==steps
    assert all(y[0]-x[0]>=32 for x,y in zip(changes,changes[1:]))
    if mode==2:assert not changes
    else:
        assert changes and changes[0][1]==(1 if offset<target else -1),(changes,phase,status.hex())
        assert abs(phase-target)<4,(changes,phase)
    assert m.u32(FLAG+68)+m.u32(FLAG+72)==len(changes)
    # Verify invalid length, tag, phase, stale stamp and ordinary-data priority.
    before=m.u32(FLAG+64)
    for pos,v in [(0,2),(3,0),(4,125),(6,0)]:
        corrupt=bytearray([6,0,168,214,50,17,91]);corrupt[pos]=v
        assert not apply(bytes(corrupt)) and before==m.u32(FLAG+64)
    h.enqueue_ordinary()
    assert send(t+50)[2]==5
    d.stub(0xe0b17a8,value=1);d.stub(0x2300229c,value=0)
    assert d.byte(LEASE) and d.run(0xe0b1e50)==1
    assert d.byte(LEASE)==0 and bytes(d.uc.mem_read(STAMP,2))==bytes(2)
    sof(0,0xc0000000);assert send(20)[0]==2
    d.uc.mem_write(RX_STATE+0x109,bytes(8))
    byte(d,LEASE,255)
    for j in range(1,255):sof(j*125)
    assert d.byte(LEASE)==1
    sof(255*125)
    assert not d.byte(LEASE)
    for j in range(18):ref(m,st,fn,mode,j+1);cycle(m,st,fn)
    assert not m.byte(FLAG+77)
    stop(m,fn,sensor)
    assert apply(pkt)==0
    m.run(0x23004440,PACKET)
    assert bytes(m.uc.mem_read(PACKET+2,4))!=bytes.fromhex('a85bd618')
    return dict(start=offset,drift=drift,mode=mode,slots=steps,acks=events,corrections=len(changes),end=round(phase,2))
 finally:h.close()

def verify(candidate,r):
 b,im,fn,_=candidate
 with Arm(im,layout=S.LAYOUT) as m:
    st,sensor=init(m,im,fn,1)
    for i in range(8):ref(m,st,fn,1,i+1);cycle(m,st,fn)
    assert len(st['samples'])==8;stop(m,fn,sensor)
 # Fault a live radio session through the actual timer IRQ and drain restore.
 for fault in ('transport','lost_slots','late_compare'):
    with Arm(im,layout=S.LAYOUT) as m:
        st,sensor=init(m,im,fn,3)
        ref(m,st,fn,3,1)
        if fault=='transport':
            byte(m,motion.TRANSPORT,0);trigger(m,fn['irq'],st,46)
        elif fault=='lost_slots':
            for i in range(3):cycle(m,st,fn)
        else:
            trigger(m,fn['irq'],st,49)
        assert m.byte(FLAG+16)==1 and not m.byte(FLAG+12)
        m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
 runs=[link(r,im,fn,2,56),link(r,im,fn,3,56),link(r,im,fn,3,72),link(r,im,fn,3,60,-0.015,600),link(r,im,fn,3,68,0.015,600),link(r,im,fn,40,48),link(r,im,fn,96,88)]
 from worker_handoff_replay import main
 safety=main(candidate[:3],opcode=82,reply_size=37)
 return dict(wired_cycles=8,radio_faults=['transport','lost_slots','late_compare'],runs=runs,ordinary=ordinary(r,im,R,S,Arm),safety=safety)
if __name__=='__main__':print(verify(mouse(),receiver(baseline())))
