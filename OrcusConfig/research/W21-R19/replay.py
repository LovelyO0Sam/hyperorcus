from mouse21 import *
from worker_handoff_replay import Sensor
from split_timer_replay import setup_case,trigger,complete,TIMER
from phase_rf_ack_lifecycle import ordinary
def byte(c,a,x):c.uc.mem_write(a,bytes([x]))
def command(m,fn,op=None,lead=None):
 q=bytearray(64);q[3:8]=bytes([2 if op is None else 3,1,0x96 if op is None else 0x16,0,85])
 if op is not None:q[8]=op
 if lead is not None:q[3]=4;q[9]=lead
 m.uc.mem_write(M.PACKET,bytes(q));m.run(fn['group'])
 return bytes(m.uc.mem_read(M.PACKET,56))

def init(m,im,fn,mode,lead=None):
 st=setup_case(m,im,period=115,active=0,wireless=int(mode not in (1,11,13,15)))
 m.uc.mem_write(FLAG,bytes(96));byte(m,M.DIVIDER,1);byte(m,M.SENSOR_READY,1)
 sensor=Sensor();m.stub(S.WRITE,effect=sensor.write);m.stub(S.READ,effect=sensor.read)
 def post(a):
    if a.reg('r0')!=M.SENSOR_QUEUE:st['samples'].append(bytes(a.uc.mem_read(0x2300e04e,6)))
    return 0
 m.stub(M.SENSOR_POST,effect=post)
 def capture(u,access,p,z,v,d):
    if v==1:m.put32(TIMER+0x54c,st['now'])
 m.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x4c,end=TIMER+0x4c)
 assert command(m,fn)[24]==21
 assert command(m,fn,2 if mode in (1,11,13,15) else 1)[0]==0xa2
 assert command(m,fn,mode,6)[0]==0xa2
 assert command(m,fn,mode,lead)[0]==0xa0
 m.run(fn['worker']);assert m.byte(FLAG)==1
 m.ends.add(M.SLOT+8)
 m.uc.mem_write(M.RADIO_STATE+1,bytes([1,1]));byte(m,M.RADIO_STATE+0x186,8)
 return st,sensor

def ref(m,st,fn,mode,i):
 st['now']=0 if mode==1 or not m.byte(FLAG+34) else st.get('slot',3)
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

def peripherals(d):
 for base in (R_TIMER,DPPI,RADIO):d.uc.mem_map(base,4096)
 d.put32(R_TIMER+0x510,5);d.put32(R_TIMER+0x200,8);d.put32(R_TIMER+0x304,0xe0000)
 def chen(u,access,p,z,v,data):
    d.put32(DPPI+0x500,d.u32(DPPI+0x500)|v)
 def clear(u,access,p,z,v,data):
    d.put32(DPPI+0x500,d.u32(DPPI+0x500)&~v)
 d.uc.hook_add(UC_HOOK_MEM_WRITE,clear,begin=DPPI+0x508,end=DPPI+0x508)
 d.uc.hook_add(UC_HOOK_MEM_WRITE,chen,begin=DPPI+0x504,end=DPPI+0x504)

def motion_packet(m,n):
 # Use real packet encoder. Only seed the queue header and two records,
 # never overwrite live state at the tail of queue 2.
 for k in (0,1,2):
    count=n if k==2 else 0
    m.uc.mem_write(M.QUEUE+k*298,bytes([0,int(count==0),count,0,8 if k==2 else 24,12,0,0,0,0])+bytes.fromhex('0500f9ff')+bytes(8)+bytes.fromhex('0a00f5ff'))
 m.uc.mem_write(PACKET,bytes(16))
 assert m.run(0x23004260,PACKET,1)==1
 up=bytes(m.uc.mem_read(PACKET,12))
 assert up[0]==3+n*4 and up[4:4+n*4]==bytes.fromhex('0500f9ff0a00f5ff')[:n*4],up.hex()
 return up

def link(r,im,fn,mode,offset,drift=0,steps=400,hardware=False):
 h=NativeHarness(r,im,R,S,Arm);d,m=h.d,h.m
 try:
    st,sensor=init(m,im,fn,mode)
    d.uc.mem_map(GRTC&~4095,4096);d.setreg('r4',RX_STATE)
    byte(d,0x23004443,128)
    if hardware:
        peripherals(d)
        d.run(0xe0b1a80)
        assert not d.byte(STAMP+17) and d.u32(FREE)==0xffffffff
        def now(u,access,p,z,v,data):
            d.put32(R_TIMER+0x558,elapsed)
        d.uc.hook_add(UC_HOOK_MEM_WRITE,now,begin=R_TIMER+0x58,end=R_TIMER+0x58)
    elapsed=0
    def sof(t,invalid=0):
        d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,invalid)
        frame=(t//125)&16383
        d.run(CAP if hardware else SERVICE,0,0,0x23021000,frame)
        assert bytes(d.uc.mem_read(0x23021368,2))==struct.pack('<H',frame)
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
        n=1+i%2;up=motion_packet(m,n)
        assert up[2]==0xe2,up.hex()
        d.uc.mem_write(RX_STATE+0x109,up)
        t=start+125*(i+1);sof(t)
        delay=0
        if hardware:
            delay=3+(i%9)
            # Synthetic DPPI delivery after the stock ADDRESS clear.
            latch=16+n*5
            # Route model checks the programmed endpoints and enable bit.
            pub=d.u32(RADIO+0x32c)
            if pub==d.u32(R_TIMER+0xdc) and pub>>31 and d.u32(DPPI+0x500)&(1<<(pub&31)):
                d.put32(R_TIMER+0x55c,latch)
            elapsed=latch+delay
        pkt=send(t+round(phase)%125+delay)
        if pkt[0]==6:
            assert pkt[2:5]==bytes([168,215 if hardware else 214,round(phase)%125]),pkt
            if hardware:
                assert d.u32(R_TIMER+0x55c)==0
                assert send(t+round(phase)%125+delay)[0]==2
            events+=1
            if i%17==0:continue
            change=apply(pkt)
            assert not apply(pkt)
            if change:changes.append((i,change))
            phase+=change
        phase+=drift
    status=command(m,fn)
    assert status[3]==50 and status[25]==min(mode,3) and status[42]==target and m.u32(FLAG+64)>0,(events,status.hex())
    assert status[43]==1+int(hardware) and events>=steps//5
    assert len(st['samples'])==steps
    assert all(y[0]-x[0]>=24 for x,y in zip(changes,changes[1:]))
    if mode==2:assert not changes
    else:
        assert changes and changes[0][1]==(1 if offset<target else -1),(changes,phase,status.hex())
        assert abs(phase-target)<4,(changes,phase)
    assert m.u32(FLAG+68)+m.u32(FLAG+72)==len(changes)
    # Verify invalid length, tag, phase, stale stamp and ordinary-data priority.
    before=m.u32(FLAG+64)
    for pos,v in [(0,2),(3,0),(4,125),(6,0)]:
        corrupt=bytearray([6,0,168,214,50,17,92]);corrupt[pos]=v
        assert not apply(bytes(corrupt)) and before==m.u32(FLAG+64)
    # Outlier across a fresh stamp must not retune the timer.
    byte(m,FLAG+63,4);byte(m,FLAG+77,1)
    spike=bytes([6,0,168,215 if hardware else 214,(m.byte(FLAG+76)+35)%125,
                 (m.byte(FLAG+60)+31)%256,92])
    assert not apply(spike) and m.byte(FLAG+83)==1
    h.enqueue_ordinary()
    assert send(t+50)[2]==5
    d.stub(0xe0b17a8,value=1);d.stub(0x2300229c,value=0)
    if hardware:
        assert d.byte(STAMP+17)==8
        for k in range(1,17):sof(t+125*k)
        assert not d.byte(STAMP+17) and d.u32(FREE)==0xffffffff
        assert d.u32(RADIO+0x32c)==d.u32(R_TIMER+0xdc)==0 and not(d.u32(DPPI+0x500)&8)
    assert d.run(0xe0b1e50)==1
    sof(0,0xc0000000);assert send(20)[0]==2
    d.uc.mem_write(RX_STATE+0x109,bytes(12))
    for j in range(18):ref(m,st,fn,mode,j+1);cycle(m,st,fn)
    assert not m.byte(FLAG+77)
    stop(m,fn,sensor)
    assert apply(pkt)==0 and motion_packet(m,1)[2]==2
    m.run(0x23004440,PACKET)
    assert bytes(m.uc.mem_read(PACKET+2,4))!=bytes.fromhex('a85bd620')
    return dict(hardware_model=hardware,start=offset,drift=drift,mode=mode,slots=steps,acks=events,corrections=len(changes),end=round(phase,2))
 finally:h.close()

def guards(crc):
 from unicorn.arm_const import UC_ARM_REG_PRIMASK
 cases=[(FREE,0xfffffff7),(DPPI+0x500,8),(RADIO+0x32c,0x80000002),
        (R_TIMER+0xdc,CH),(R_TIMER+0xd8,1),(R_TIMER+0x304,0x400000),
        (R_TIMER+0x304,0x800000),(R_TIMER+0x200,0),(R_TIMER+0x510,4),
        (R_TIMER+0x1d8,1),(R_TIMER+0x1dc,1)]
 for idx,(a,v) in enumerate(cases):
    with Arm(crc,layout=R.LAYOUT) as d:
        peripherals(d);d.put32(a,v)
        d.uc.reg_write(UC_ARM_REG_PRIMASK,idx%2)
        writes=[]
        d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,z,p,n,v,d:writes.append(p),begin=0x53000000,end=0x53030000)
        free=d.u32(FREE);byte(d,STAMP+18,16);d.run(SERVICE,0,STAMP,0x8000)
        assert not writes and not d.byte(STAMP+17) and d.u32(FREE)==free
        assert d.uc.reg_read(UC_ARM_REG_PRIMASK)==idx%2
 with Arm(crc,layout=R.LAYOUT) as d:
    peripherals(d);byte(d,STAMP+18,16);d.run(SERVICE,0,STAMP,0x8000)
    d.run(0xe0b1a80)
    assert d.u32(RADIO+0x30c)==d.u32(R_TIMER+0xc0)==d.u32(R_TIMER+0x8c)==0x80000002
    assert d.u32(RADIO+0x32c)==d.u32(R_TIMER+0xdc)==CH
    assert d.u32(DPPI+0x500)&8
    d.run(0x23002280)
    assert d.u32(FREE)==0xffffffff and not d.byte(STAMP+17) and not d.u32(RADIO+0x32c)
    byte(d,STAMP+18,16);d.run(SERVICE,0,STAMP,0x8000)
    assert d.u32(FREE)==0xfffffff7
    d.put32(RADIO+0x32c,CH+1);d.run(SERVICE,0,STAMP,0)
    assert d.u32(RADIO+0x32c)==CH+1 and d.u32(FREE)==0xfffffff7 and not d.byte(STAMP+17)
 for jump in (0,2):
    with Arm(crc,layout=R.LAYOUT) as d:
        peripherals(d);d.uc.mem_map(GRTC&~4095,4096)
        for t,f in [(1000,16383),(1125,0),(1250,jump)]:
            if t==1125:byte(d,STAMP+18,16)
            d.put32(GRTC,t);d.run(CAP,0,0,0x23021000,f)
            assert d.byte(STAMP+17)==(8 if t==1125 else 0)
        assert d.u32(FREE)==0xffffffff
        byte(d,STAMP+18,16);d.run(SERVICE,0,STAMP,0x8000)
        d.put32(FREE,0xffffffff);d.run(SERVICE,0,STAMP,0)
        assert d.u32(RADIO+0x32c)==CH and not d.byte(STAMP+17)
 return len(cases)

def verify(candidate,r,crc):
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
 for mode in (11,12):
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096)
        st,sensor=init(m,im,fn,mode)
        for i in range(4):
            ref(m,st,fn,mode-10,i+1)
            m.put32(0x5f93800c,(i>>1)<<8)
            for t,e,n in ((46,48,2),(50,52,2),(91,92,1),(96,104,8)):
                trigger(m,fn['irq'],st,t);complete(m,st,e,n)
            m.put32(0x5f93800c,(i&1)<<8);trigger(m,fn['irq'],st,106)
            st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
        status=command(m,fn)
        assert status[47:]==bytes([1])+bytes([1,0])*4,status.hex()
        stop(m,fn,sensor)
 settle=[]
 for lead in range(6):
    with Arm(im,layout=S.LAYOUT) as m:
        st,sensor=init(m,im,fn,64,lead)
        assert command(m,fn)[46]==lead
        error=0
        for i in range(48):
            st['slot']=error
            ref(m,st,fn,3,i+1);cycle(m,st,fn)
            error+=125-m.u32(TIMER+0x540)
        assert error==lead,(lead,error)
        settle.append(error)
        stop(m,fn,sensor)
 runs=[link(r,im,fn,2,56),link(r,im,fn,3,56),link(r,im,fn,3,72),link(r,im,fn,3,60,-0.015,600),link(r,im,fn,3,68,0.015,600),link(r,im,fn,40,48),link(r,im,fn,96,88)]
 runs.extend(link(crc,im,fn,3,x,hardware=True) for x in (56,72))
 from worker_handoff_replay import main
 safety=main(candidate[:3],opcode=85,reply_size=50)
 return dict(lead_settled=settle,conflicts=guards(crc),wired_cycles=8,radio_faults=['transport','lost_slots','late_compare'],runs=runs,ordinary=ordinary(r,im,R,S,Arm),safety=safety)
if __name__=='__main__':print(verify(mouse(),receiver(baseline()),receiver(baseline(),True)))


