"""Check controller settings, reset paths and nominal timer deadlines."""
from test_gate251 import *

def main():
    b,im=B.build()
    cases=0
    for radio in (0,1):
        for u in range(80,106):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,124,128|u,0)
                for status in (164,36,36,164):
                    pause,release,cc=cycle(m,b,status)
                    assert release==304+210-2*u
                    assert cc+32-release-57>=1597
                assert m.u32(HW+68)==2
                stop(m)
                cases+=1
        for gain,n in ((1,8),(2,40),(3,64),(4,248)):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,0,218,gain,n)
                for _ in range(n): cycle(m,b,164)
                assert m.byte(HW+80)==77
                cycle(m,b,164)
                assert m.byte(HW+80)==77-4*gain
                cycle(m,b,36)
                assert m.byte(HW+80)==m.byte(HW+83)==77
                assert m.byte(HW+82)==(32 if gain==1 else 16)
                cycle(m,b,164,xy=(1,-1))
                assert not m.byte(HW+81)
                for width in (86,107,77):
                    cycle(m,b,36)
                    assert m.byte(HW+80)==width
                assert m.byte(HW+82)==1
                for _ in range(n): cycle(m,b,164)
                assert m.byte(HW+80)==77-4*gain
                for _ in range(7): cycle(m,b,164)
                assert m.byte(HW+80)==77-4*gain
                cycle(m,b,164)
                assert m.byte(HW+80)==77-8*gain
                cycle(m,b,172)
                assert not m.byte(HW+81)
                stop(m)
                cases+=1
        for gain in range(1,5):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,20,218,gain,8)
                for expected in (77,86,107):
                    cycle(m,b,36)
                    assert m.byte(HW+80)==expected
                groups=8
                assert m.byte(HW+82)==groups
                for _ in range(8*groups-1): cycle(m,b,164)
                assert m.byte(HW+80)==107
                cycle(m,b,164)
                assert m.byte(HW+80)==107-4*gain
                cycle(m,b,36)
                assert m.byte(HW+80)==107 and m.byte(HW+82)==8
                # A miss at the saved maximum must not restart the long hold.
                cycle(m,b,36)
                assert m.byte(HW+80)==107 and m.byte(HW+82)==1
                for _ in range(4): cycle(m,b,164)
                cycle(m,b,164,gate=0)
                assert not m.byte(HW+81)
                stop(m)
                cases+=1
        for step in range(3):
            for corrupt in (False,True):
                with Arm(im,layout=S.LAYOUT) as m:
                    start(m,radio,20,218)
                    m.uc.mem_write(rx,struct.pack("<BBBhh",255,164,191,5,-3))
                    if step: dynamic.end(m,b,7)
                    if step==2: dynamic.end(m,b,2)
                    if corrupt:
                        dynamic.end(m,b,1)
                        assert descriptor(m,5,0,bytes([255,7]))==32
                        dynamic.end(m,b,2)
                        cycle(m,b,164)
                        assert m.byte(HW+80)==77 and m.u32(HW+76)==1
                    stop(m)
                    cases+=1
        # Learn maximum, then stop moving. Check first probe on resumption
        # through page 8 as well as the actual release/pause interval.
        for gain in range(1,5):
            for n in (8,40,248):
                with Arm(im,layout=S.LAYOUT) as m:
                    start(m,radio,20,128|105,gain,n)
                    for _ in range(12): cycle(m,b,36)
                    for _ in range(n-1): cycle(m,b,164)
                    w=remote(m,8) if radio else call(m,getpkt(8))
                    assert w[48:52]==bytes([107,n-1,1,107])
                    pause,release,_=cycle(m,b,164)
                    assert release==304+4*gain
                    cycle(m,b,36)
                    assert m.byte(HW+80)==107 and m.byte(HW+82)==8
                    stop(m)
                    cases+=1
    print('PASS',cases,'adaptive cases')

if __name__=='__main__': main()

