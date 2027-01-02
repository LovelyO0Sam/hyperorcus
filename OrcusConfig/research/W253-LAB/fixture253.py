"""W253 offline fixtures. No physical HID or bootloader access."""
import build253
import sys
sys.path.append(str(build253.LAB.parent/'W252-LAB'))
import test_gate252 as old
from test_gate252 import (Arm, S, HW, TIMER, SPIM, rx, q, e1, struct, descriptor,
                          dynamic, init_hw, remote, call, setpkt, getpkt, stop, frame,
                          gate_cycle, drain, crystal, relay)
B=build253
W268=False  # W268 base-suite flag: gate-only walks the plain controller


def start(m,rf,phase=20,base=219,gain=2,run=24,worker=False):
    old.start(m,rf,phase,base,gain,run)
    assert m.fake_sensor.regs[0,91]==64 and m.fake_sensor.bank==7
    assert m.fake_sensor.regs[7,66]==(base-128 if base>=128 else 25)
    if not worker:
        return
    return install_worker(m,rf)


def install_worker(m,rf):
    # The old plant stubbed the producer, hiding the dispatch counter
    # collision at HW+108. Exercise the actual queue and dispatch instead.
    m.stubs.pop(0xe07ef18,None)
    q.init(m,(4,8))
    q.configure(m,rf,0,8)
    for fn in (0xe07d320,0xe07d360):
        m.run(fn)
    m.ends.add(0xe07efbe)
    sent=[]
    def capture(c):
        sent.append(struct.unpack('<hh',c.uc.mem_read(c.reg('r1')+(4 if rf else 8),4)))
        return rf
    if rf:
        m.stub(0xe06fff0,value=1)
        m.stub(0xe088888,value=0)
        m.stub(0xe0888a8,effect=capture)
        m.stub(0xe06d69c,value=0)
        m.stub(0xe06ecac,value=1)
    else:
        for addr,val in ((0x2300e708,1),(0x2300e6f8,2),(0x2300bb8c,0)):
            m.uc.mem_write(addr,bytes([val]))
        # Consume USB records immediately. Reuse a single 24-byte allocation.
        m.stub(0xe07eaa0,value=0x23022080)
        m.stub(0xe08583c,effect=capture)
    return sent


def cycle(m,b,status=164,xy=(5,-3),gate=191,markers=(199,199),worker=False):
    assert descriptor(m,0,0,b'\x16'+bytes(6))==32
    # Compare the published descriptors against independent protocol constants.
    write,early,late,lead=(272,400,1376,36) if 'edge254' in b.symbols else (320,512,1512,24)
    protected='deadline256' in b.symbols
    dual='edge264' in b.symbols
    triple=protected or 'edge255' in b.symbols
    if triple:
        write,early,late,lead=272,400,1424,32
        if not dual and not callable(markers) and len(markers)==2:
            markers=(markers[0],*markers)
    if protected:
        write,early,late,lead=720,352,1440,32
        if 'abort263' in b.symbols:
            write,early=808,448
        if dual: write,early=904,400
        # A peripheral model must refresh the CC5 service capture. For
        # phase zero retain explicit END / delayed-service test stamps.
        if m.u32(TIMER+0x554)==1616:
            m.put32(TIMER+0x554,169)
    acquiring=triple and m.u32(HW+4)<16
    prev=m.byte(HW+80)
    m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,gate,*xy))
    dynamic.end(m,b,7)
    u,c=m.byte(HW+80),m.byte(HW+81)
    assert 80<=u<=105 and 80<=c<=105
    if worker:
        before=m.u32(HW+64)
        count=m.u32(HW+108)
        m.run(q.THREAD)
        assert m.u32(HW+64)==before and m.u32(HW+108)==count+1
    # W267 writes U on even END counts only; keep earlier fixtures unchanged.
    if prev!=u and not protected and not (globals().get('W267',False) and (m.u32(HW+4)&1)):
        assert descriptor(m,1,1,bytes([194,u]))==write
        dynamic.end(m,b,2)
    bias=max(-8,min(7,prev+u-2*c)) if prev else 0
    last=1280 if acquiring else late-lead*bias
    addresses=(early,800,last) if triple else (early,last)
    if protected:
        addresses=(early,864,1296 if acquiring else late-lead*max(-4,min(3,bias)))
    if 'abort263' in b.symbols:
        addresses=(448,952,1312 if acquiring else 1472-32*max(-4,min(3,bias)))
    if dual: addresses=(400,1376-36*max(-5,min(5,bias)))
    for i,expected in enumerate(addresses):
        a=descriptor(m,2,4,b'\x07')
        assert a==expected
        m.uc.mem_write(rx,b'\xff')
        if protected: m.put32(TIMER+0x554,a+57)
        dynamic.end(m,b,1)
        dummy=a+(252 if dual else 224 if protected else 160)
        assert descriptor(m,3,3,b'\0')==dummy
        value=markers(a/16) if callable(markers) else markers[i]
        m.uc.mem_write(rx,bytes([value]))
        if protected: m.put32(TIMER+0x554,dummy+57)
        dynamic.end(m,b,1)
        if protected and not i and prev!=u and not (globals().get('W267',False) and (m.u32(HW+4)&1)):
            assert descriptor(m,1,1,bytes([194,u]))==write
            m.put32(TIMER+0x554,write+57)
            dynamic.end(m,b,2)
    if protected: m.put32(TIMER+0x554,1616)
    assert descriptor(m,0,0,b'\x16'+bytes(6))==32
    return u,c,m.u32(TIMER+0x548)

