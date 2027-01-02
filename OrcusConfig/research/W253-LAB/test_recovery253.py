"""W253 stale RF correction, recovery counter and scheduling regressions."""
from fixture253 import *
from unicorn import UC_HOOK_MEM_WRITE

def delayed_service(b,im):
    # Inject the later software capture separately from the END latch.
    # Only test phase reconstruction, not deadline compliance.
    count=0
    for rf in (0,1):
        for target in (0,20,124):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,rf,target,218)
                delay=0
                def capture(u,access,addr,size,value,data):
                    if value==1:
                        m.put32(TIMER+0x554,169+delay)
                m.add_hook(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x54,end=TIMER+0x54)
                for delay in (0,16,40,96,512,995):
                    for error in (-3,-2,0,2,3):
                        phase=(target+error)%125
                        base=0xfffffff0
                        m.put32(e1.GRTC,(base+phase+(delay+8)//16)&0xffffffff)
                        m.put32(TIMER+0x554,169)
                        m.put32(HW+20,base)
                        m.put32(HW+24,base)
                        m.uc.mem_write(HW+37,bytes([rf+1]*2))
                        if 'deadline256' in b.symbols and 169+delay+48>=352:
                            # A late service must still reconstruct phase, but
                            # must not wait a whole poll for the first marker.
                            m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,5,-3))
                            dynamic.end(m,b,7)
                            assert descriptor(m,0,0,b'\x16'+bytes(6))==32
                            cc=m.u32(TIMER+0x548)
                        else:
                            cc=cycle(m,b,164)[2]
                        assert m.byte(HW+39)==phase and cc==(2003 if error<-2 else 1991 if error>2 else 1997)
                        count+=1
                assert m.u32(HW+96)==30
                stop(m)
    print("PASS",count,"phase reconstruction cases with delayed service and clock rollover")

def main(B=B):
    b,im=B.build()
    delayed_service(b,im)
    for rf in (0,1):
        for adaptive in (False,True):
            step=cycle if adaptive else gate_cycle
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,rf,20,218 if adaptive else 90)
                events=[]
                def observe(u,access,addr,size,value,data):
                    if addr in (TIMER+0x1c4,TIMER+0x1d0) and value==0x80000000 and m.byte(HW+1)==0:
                        events.append("publish")
                    if addr==TIMER+0x548:
                        events.append("slew")
                m.add_hook(UC_HOOK_MEM_WRITE,observe,begin=TIMER,end=TIMER+0x548)
                m.put32(e1.GRTC,10027)
                m.put32(TIMER+0x554,169)
                m.put32(HW+20,10000)
                m.put32(HW+24,10000)
                m.uc.mem_write(HW+37,bytes([rf+1]*2))
                assert step(m,b,164)[2]==1991
                assert events==["publish","slew"]
                assert m.byte(HW+84)==3*rf
                assert step(m,b,172)[2]==1997 and not m.byte(HW+84)
                assert step(m,b,164)[2]==1997 and m.u32(HW+96)==1
                assert m.u32(HW+76)==(0 if adaptive else 3)
                dynamic.end(m,b,1)
                assert descriptor(m,5,0,bytes([255,7]))==32
                dynamic.end(m,b,2)
                assert not m.u32(HW+80) and not m.u32(HW+84)
                assert m.u32(HW+76)==(0 if adaptive else 3)
                step(m,b,164)
                assert m.u32(HW+76)==(0 if adaptive else 4) and m.u32(HW+4)==4
                stop(m)
                assert call(m,setpkt(0x7f5a))[0]==160
                assert not m.u32(HW+76)
                stop(m)
    print("PASS publish order, lift, recovery and rearm on both links and gates")

if __name__=="__main__": main()
