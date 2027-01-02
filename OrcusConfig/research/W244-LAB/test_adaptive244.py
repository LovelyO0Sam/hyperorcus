"""Check controller settings, reset paths and nominal timer deadlines."""
from test_gate244 import *

def main():
    b,im=B.build()
    cases=0
    for radio in (0,1):
        for u in range(80,106):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,radio,124,128|u,0)
                for status in (164,36,36,164):
                    release,pause,cc=cycle(m,b,status)
                    assert pause-release==16*(2*u-103)
                    assert release-169>=43 and cc+32-pause-57>=42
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
                assert m.byte(HW+80)==82
                cycle(m,b,164,xy=(1,-1))
                assert not m.byte(HW+81)
                for _ in range(3): cycle(m,b,36)
                assert m.byte(HW+80)==107
                cycle(m,b,36)
                assert not m.byte(HW+82)
                cycle(m,b,172)
                assert not m.byte(HW+81)
                stop(m)
                cases+=1
        for step in range(3):
            for corrupt in (False,True):
                with Arm(im,layout=S.LAYOUT) as m:
                    start(m,radio,20,218)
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
    print('PASS',cases,'adaptive cases')

if __name__=='__main__': main()
