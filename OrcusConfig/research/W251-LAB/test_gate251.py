"""Gate-specific transport, control, recovery and stop tests."""
from test_wireless251 import *

def start(m,radio,phase,base=90,gain=1,run=8):
    init_hw(m)
    m.stub(0xe07ef18,value=0)
    m.uc.mem_write(e1.TRANSPORT,bytes([radio]))
    m.uc.mem_write(0x2300e707,bytes([radio]))
    data=bytes([128|phase,base,gain|(0 if run==40 else run),0,0])
    if radio:
        assert remote(m,8,True,data,16)[0]==160 and remote(m,10,True)[0]==160
    else:
        cfg=bytearray(setpkt(0x7f58))
        cfg[14:19]=data
        assert call(m,bytes(cfg))[0]==160 and call(m,setpkt(0x7f5a))[0]==160

def stop(m):
    assert call(m,setpkt(0x7f59))[0]==160
    assert m.fake_sensor.bank==0 and not m.byte(HW)
    assert not any(m.u32(TIMER+0x1c0+4*i) for i in range(6))
    assert not m.u32(SPIM+0x80) and not m.u32(0x2300df78)

def report_path(b,im,adaptive=False):
    # Exercise the stock decode/queue thread. Endpoint submits are counted
    # via a stub and cannot establish USB host receipt.
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        q.init(m,(4,8))
        q.configure(m,0,0,8)
        for fn in (0xe07d320,0xe07d360): m.run(fn)
        for addr,value in ((0x2300e708,1),(0x2300e6f8,2),(0x2300bb8c,0)):
            m.uc.mem_write(addr,bytes([value]))
        sent=[]
        m.stub(0xe08583c,effect=lambda c:sent.append(c.reg('r1')) or 0)
        cfg=bytearray(setpkt(0x7f58))
        cfg[14:19]=bytes([148,218 if adaptive else 90,1,0,0])
        assert call(m,bytes(cfg))[0]==160 and call(m,setpkt(0x7f5a))[0]==160
        m.ends.add(0xe07efbe)
        for i in range(64):
            (cycle if adaptive else gate_cycle)(m,b,160 if not i else 128,xy=(i+1,-i))
            m.run(q.THREAD,count=2000000)
            assert len(sent)==m.u32(HW+76)==m.u32(HW+52)==i+1
        stop(m)

def test(b,im):
    report_path(b,im)
    report_path(b,im,True)
    cases=0
    for radio in (0,1):
        for phase in (0,20,124):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,phase)
                for i in range(5):
                    m.put32(e1.GRTC,10000+(phase+7)%125+i*125)
                    m.put32(TIMER+0x554,169)
                    if not i:
                        m.put32(HW+20,10000)
                        m.put32(HW+24,10000)
                        m.uc.mem_write(HW+37,bytes([radio+1]*2))
                    cc=gate_cycle(m,b,164)[2]
                    assert cc==(1991 if i<(4 if radio else 1) else 1997),(radio,phase,i,cc)
                assert m.u32(HW+96)==1 and m.u32(HW+76)==5
                stop(m)
                cases+=1
        for gain,base,run in ((0,90,8),(1,90,40),(4,80,8),(4,105,248)):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,20,base,gain,run)
                for _ in range(run-1): gate_cycle(m,b,164)
                gate_cycle(m,b,36)
                assert gate_cycle(m,b,164)[1]==304+2*(base-80)
                for _ in range(run-1): gate_cycle(m,b,164)
                gate_cycle(m,b,36)
                for _ in range(14): assert gate_cycle(m,b,164)[1]==304+2*max(0,base-gain-80)
                assert gate_cycle(m,b,164)[1]==304+2*(base-80)
                stop(m)
                cases+=1
        for step in range(3):
            for abort in (True,False):
                with Arm(im,layout=S.LAYOUT) as m:
                    start(m,radio,20)
                    m.uc.mem_write(rx,struct.pack("<BBBhh",255,164,191,5,-3))
                    if step>=1: dynamic.end(m,b,7)
                    if step==2: dynamic.end(m,b,2)
                    if not abort:
                        dynamic.end(m,b,1)
                        assert descriptor(m,5,0,bytes([255,7]))==32
                        dynamic.end(m,b,2)
                        assert m.u32(HW+8)==1 and not m.u32(HW+76)
                        gate_cycle(m,b,164)
                        assert m.u32(HW+76)==1
                    stop(m)
                    cases+=1
    return cases

if __name__=='__main__':
    print('PASS',test(*B.build()),'gate cases')

