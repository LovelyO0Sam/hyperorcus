"""Exercise real Thumb transitions with a sensor that cannot complete a
frame while paused. No host timing or sensor physics are emulated."""
from test_gate251 import *

def main():
    b,im=B.build()
    for radio in (0,1):
        for adaptive in (False,True):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,20,218 if adaptive else 90)
                regs=m.fake_sensor.regs
                assert [regs[6,i] for i in (83,98)]==[1,1]
                assert regs[7,64]==64 and regs[7,66]==25
                saved=m.u32(HW+124)
                for status,gate in [(36,191),(172,191),(164,0)]:
                    # Simulate valid DMA even when the sensor has stopped
                    # tracking. It must not be paused again during recovery.
                    for i in range(64):
                        assert cycle(m,b,status,gate=gate,xy=(0,0))[0] is None
                    w=struct.unpack('<12I',remote(m,8)[16:] if radio else call(m,getpkt(8))[16:])
                    assert w[4]==4 and w[0]==saved
                    for i in range(4):
                        assert cycle(m,b,164)[0] is None
                    assert cycle(m,b,164)[0]==216
                hits=m.u32(HW+72)
                # Worst case: every pulse loses the next sample.
                for i in range(600):
                    pause,release,period=cycle(m,b,36 if i%6==0 else 164)
                    assert (pause is not None)==(i%6==5)
                    assert period==1997 and period+32-release-57>=1597
                assert m.u32(HW+72)-hits==500
                assert m.u32(HW+124)==saved
                stop(m)
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            m.stub(0xe07ef18,value=0)
            m.uc.mem_write(e1.TRANSPORT,bytes([radio]))
            m.uc.mem_write(0x2300e707,bytes([radio]))
            assert (remote(m,10,True) if radio else call(m,setpkt(0x7f5a)))[0]==160
            assert [m.fake_sensor.regs[6,i] for i in (83,98)]==[1,1]
            for i in range(1024):
                assert frame(m,b,164)==(90 if i==0 else None)
                assert m.u32(TIMER+0x548)==1997
            assert m.u32(HW+4)==m.u32(HW+52)==m.u32(HW+72)==1024
            stop(m)
    print('PASS free run, stalled bursts and continuous delivery on both transports')

if __name__=='__main__': main()
