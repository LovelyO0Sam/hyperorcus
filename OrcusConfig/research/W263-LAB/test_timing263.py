"""Inject real END and separate software-capture times. USB/RF sinks are stubs."""
import json
import sys
from unicorn import UC_HOOK_MEM_WRITE
from fixture263 import *

sys.path.append(str(B.LAB.parent / "W262-LAB"))
import build262

CHANNEL = (0, 1, 4, 3)
SIZE = (7, 2, 1, 1)
CHAIN = (0, 2, 3, 1, 2, 3, 2, 3)
TICKS = (32, 448, 672, 808, 952, 1176, 1312, 1536)
POISON = {f"r{i}": 0xA5A50000+i for i in range(7,12)}


class Clock:
    def __init__(self, m):
        self.m = m
        self.cs = []
        self.now = 0
        m.add_hook(UC_HOOK_MEM_WRITE, self.capture, begin=TIMER+84, end=TIMER+84)
        m.add_hook(UC_HOOK_MEM_WRITE, self.edge, begin=0x5f938004, end=0x5f938008)

    def capture(self, u, access, addr, size, value, data):
        assert value == 1
        self.m.put32(TIMER+0x554, self.now)

    def edge(self, u, access, addr, size, value, data):
        if value == 128:
            self.cs.append(addr & 15)

    def complete(self, b, phase, now, xy=(5,-3), marker=192):
        m = self.m
        self.cs.clear()
        self.now = now
        if not phase:
            m.uc.mem_write(rx, struct.pack("<BBBhh",255,164,191,*xy))
            m.put32(TIMER+0x554,169)
        elif phase == 3:
            m.uc.mem_write(rx,bytes([marker]))
        for reg,value in POISON.items():
            m.setreg(reg,value)
        dynamic.end(m,b,SIZE[phase])
        for reg,value in POISON.items():
            assert m.reg(reg)==value, reg
        if not phase:
            assert m.u32(HW+56)==169 and m.u32(HW+60)==now
            m.run(q.THREAD)
        return m.byte(HW+1)


def regression():
    b,im=build262.build()
    for rf in (0,1):
        for late in (False,True):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,rf,worker=True)
                clock=Clock(m)
                phase=clock.complete(b,0,169 if late else 400)
                if late:
                    assert phase==2 and clock.complete(b,2,570)==0
                    assert clock.cs==[8]  # no CS high between address and burst
                else:
                    assert phase==3  # dummy with no preceding address
                stop(m)


def boundaries(b,im):
    count=0
    for rf in (0,1):
        for cut in range(7):
            for remaining in (49,48,47,0,-1):
                with Arm(im,layout=S.LAYOUT) as m:
                    sent=start(m,rf,worker=True)
                    clock=Clock(m)
                    m.uc.mem_write(HW+82,b'\xff\xff')
                    for j,phase in enumerate(CHAIN):
                        assert m.byte(HW+1)==phase
                        assert m.u32(TIMER+0x540+4*CHANNEL[phase])==TICKS[j]
                        now=TICKS[j]+(153 if phase==0 else 73)
                        if j==cut:
                            now=TICKS[j+1]-remaining
                        nxt=clock.complete(b,phase,now)
                        if j==cut and remaining<48:
                            assert nxt==0 and clock.cs[-2:]==[4,8]
                            assert not m.u32(HW+40) and not m.u32(HW+64)
                            assert m.byte(HW+80)==0 and m.byte(HW+81)==91
                            break
                        assert nxt==CHAIN[(j+1)%8]
                        assert clock.cs==([8] if phase==2 else [4,8])
                    assert m.u32(HW+80)>>16==(65535 if remaining>=48 else 0)
                    assert descriptor(m,0,0,b'\x16'+bytes(6))==32
                    # Complete another poll and check retry of the same U.
                    for j,phase in enumerate(CHAIN):
                        if j==3 and remaining>=48:
                            continue  # same U already committed
                        assert m.byte(HW+1)==phase
                        if phase==1:
                            assert descriptor(m,1,1,bytes([194,90]))==808
                        clock.complete(b,phase,TICKS[j]+(153 if not phase else 73))
                    assert sent==[(5,-3)]*2
                    assert not m.u32(HW+76) and not m.u32(HW+116)
                    stop(m)
                    count+=1
    return count


def replay(b,im,rf,profile,n=512):
    with Arm(im,layout=S.LAYOUT) as m:
        sent=start(m,rf,worker=True)
        clock=Clock(m)
        expected=[]
        probes=writes=misses=0
        for k in range(n):
            xy=(1+k%29,-2-k%13)
            expected.append(xy)
            assert descriptor(m,0,0,b'\x16'+bytes(6))==32
            previous=None
            for j in range(8):
                phase=m.byte(HW+1)
                tick=m.u32(TIMER+0x540+4*CHANNEL[phase])
                assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==SIZE[phase]
                assert (phase==3)==(previous==2)
                if phase==3:
                    probes+=1
                if phase==1:
                    writes+=1
                now=tick+(153 if not phase else 73)
                if profile=="late_motion" and not phase:
                    now=400
                if profile=="contention" and k%5==0 and j==k//5%6:
                    now+=230
                nxt=clock.complete(b,phase,now,xy,190+(k+int(m.byte(HW+121)==2))%13)
                if not nxt:
                    # 1991 is the shortest allowed wrap. Budget another 48 ticks.
                    assert now+48<1991+32
                    if phase!=3:
                        misses+=1
                    assert clock.cs[-2:]==[4,8]
                    break
                assert now+48<=m.u32(TIMER+0x540+4*CHANNEL[nxt])
                previous=phase
            else:
                raise AssertionError("motion not rearmed")
        assert sent==expected
        assert m.u32(HW+4)==m.u32(HW+52)==m.u32(HW+108)==n
        reply=remote(m,8) if rf else call(m,getpkt(8))
        skips=int.from_bytes(reply[50:52],"little")
        assert skips==m.u32(HW+80)>>16 and skips>=misses
        assert (skips>0)==(profile=="contention")
        if not skips:
            assert probes==3*n
        votes=m.u32(HW+76)+m.u32(HW+116)
        assert votes and writes
        stop(m)
        return dict(radio=rf,profile=profile,reads=n,submitted=len(sent),
                    markers=probes,votes=votes,writes=writes,skips=skips)


def other_modes(b,im):
    for rf in (0,1):
        with Arm(im,layout=S.LAYOUT) as m:
            sent=start(m,rf,base=90,worker=True)
            clock=Clock(m)
            assert clock.complete(b,0,401)==0   # dropped pause, no partial gate
            assert not m.u32(HW+76) and m.byte(HW+80)==90
            for now,release in ((548,596),(549,597),(776,824),(1808,1856),(1809,596)):
                assert clock.complete(b,0,400)==2
                assert descriptor(m,2,4,bytes([192,65]))==448
                clock.now=now
                dynamic.end(m,b,2)
                assert descriptor(m,3,3,bytes([192,64]))==release
                if now==1809:  # no room left, release at next compare
                    m.put32(TIMER+0x148,1)
                dynamic.end(m,b,2)
                assert descriptor(m,0,0,b'\x16'+bytes(6))==32
            assert sent==[(5,-3)]*6 and m.u32(HW+76)==5
            stop(m)
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            m.uc.mem_write(e1.TRANSPORT,bytes([rf]))
            m.uc.mem_write(0x2300e707,bytes([rf]))
            assert (remote(m,10,True) if rf else call(m,setpkt(0x7f5a)))[0]==160
            sent=install_worker(m,rf)
            clock=Clock(m)
            assert clock.complete(b,0,753)==0 and not m.byte(HW+80)
            assert clock.complete(b,0,752)==1
            assert descriptor(m,1,1,bytes([194,90]))==800
            dynamic.end(m,b,2)
            assert clock.complete(b,0,185)==0
            assert sent==[(5,-3)]*3
            stop(m)
    print("PASS late classic pause/release and continuous U retry")


if __name__=="__main__":
    regression()
    b,im=B.build()
    print("PASS W262 reproduction and",boundaries(b,im),"W263 boundary paths")
    other_modes(b,im)
    rows=[replay(b,im,rf,p) for rf in (0,1) for p in ("normal","late_motion","contention")]
    print(rows)
    (B.LAB/"timing.json").write_text(json.dumps(rows,indent=2))
