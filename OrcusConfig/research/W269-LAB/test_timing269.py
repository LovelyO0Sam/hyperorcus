"""Inject real END and separate software-capture times. USB/RF sinks are stubs."""
import json
import sys
from unicorn import UC_HOOK_MEM_WRITE
from fixture269 import *
import fixture253
fixture253.W267 = True
fixture253.W267 = True
fixture253.W268 = True




CHANNEL = (0, 1, 4, 3)
SIZE = (7, 2, 1, 1)
CHAIN = (0, 2, 3, 1, 2, 3)
TICKS = (32, 400, 652, 904, 1376, 1628)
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


def boundaries(b,im):
    count=0
    for rf in (0,1):
        for cut in range(5):
            # Latest service time, in ticks, permitting a bounded slide.
            limit=(496,768,1024,1440,1696)[cut]
            for service in (TICKS[cut+1]-49,TICKS[cut+1]-48,TICKS[cut+1]-47,
                            limit-1,limit,limit+1,limit+48):
                with Arm(im,layout=S.LAYOUT) as m:
                    sent=start(m,rf,worker=True)
                    clock=Clock(m)
                    m.uc.mem_write(HW+82,b'\xff\xff')
                    expected=list(TICKS)
                    for j,phase in enumerate(CHAIN):
                        assert m.byte(HW+1)==phase
                        assert m.u32(TIMER+0x540+4*CHANNEL[phase])==expected[j], (cut,service,j,expected,m.u32(TIMER+0x540+4*CHANNEL[phase]))
                        now=expected[j]+(153 if phase==0 else 73)
                        if j==cut:
                            now=service
                        if j==0 and 352<now<=496:
                            expected[1:4]=[now+80,now+332,now+584]
                        if 0<j<5 and service<=limit and now+48>expected[j+1]:
                            expected[j+1]=now+64
                            if j==3:
                                expected[j+2]=now+316
                        nxt=clock.complete(b,phase,now)
                        if j==cut and service>limit:
                            assert nxt==0 and clock.cs[-2:]==[4,8]
                            assert m.u32(HW+40)==CHAIN[j+1]<<16 and not m.u32(HW+64)
                            reply=remote(m,4) if rf else call(m,getpkt(4))
                            record=struct.unpack_from("<12I",reply,16)
                            assert (record[6]>>16)&255==CHAIN[j+1]
                            assert ((record[7]>>8)&255)==(2 if j>=2 else 0)
                            assert m.byte(HW+80)==0 and m.byte(HW+81)==91
                            break
                        assert nxt==CHAIN[(j+1)%6]
                        assert clock.cs==([8] if phase==2 else [4,8])
                    assert m.u32(HW+80)>>16==(65535 if service<=limit else 0)
                    assert descriptor(m,0,0,b'\x16'+bytes(6))==32
                    # Complete another poll and check retry of the same U.
                    for j,phase in enumerate(CHAIN):
                        if j==3 and service<=limit:
                            continue  # same U already committed
                        assert m.byte(HW+1)==phase
                        if phase==1:
                            assert descriptor(m,1,1,bytes([194,91]))==904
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
                    now=465
                if profile=="contention" and k%5==0 and j==k//5%4:
                    now+=380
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
            assert probes==2*n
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



def busy(b,im):
    # Keep the original RF dispatch, carry, counter helper. Only the device
    # submit API is synthetic. Two busy slots force a merged third report.
    with Arm(im,layout=S.LAYOUT) as m:
        start(m,1,worker=True)
        m.stubs.pop(0xe06ecac)
        attempts=[]
        ok=[]
        def capture(c):
            assert c.reg("r0")==9
            xy=struct.unpack("<hh",c.uc.mem_read(c.reg("r1")+4,4))
            attempts.append(xy)
            if len(attempts)%8 in (1,2):
                return 6
            ok.append(xy)
            return 1
        m.stub(0xe0888a8,effect=capture)
        m.uc.mem_write(0x2300e02e,b"\xff"*4)
        for k in range(256):
            cycle(m,b,worker=True)
        assert attempts[:4]==[(5,-3),(10,-6),(15,-9),(5,-3)]
        assert tuple(map(sum,zip(*ok)))==(1280,-768)
        words=struct.unpack_from("<12I",remote(m,4),16)
        assert words[1:4]==(256,256,256)
        assert words[11]==(63<<16)+191 and len(ok)==192
        stop(m)
        return dict(attempts=len(attempts),accepted=len(ok),merged=ok.count((15,-9)),non1=64)


def blocked_decoder(b,im):
    # Delay the lower-priority TIMER130 consumer across a full poll.
    # The spare slot must retain the second burst and pend IRQ418 again.
    for radio in (0,1):
        with Arm(im,layout=S.LAYOUT) as m:
            sent=start(m,radio,worker=True)
            for xy in ((5,-3),(7,2)):
                m.uc.mem_write(rx,struct.pack("<BBBhh",255,164,191,*xy))
                for j in range(6):
                    phase=m.byte(HW+1)
                    t=m.u32(TIMER+0x540+4*CHANNEL[phase])
                    m.put32(TIMER+0x554,t+(137 if not phase else 57))
                    dynamic.end(m,b,SIZE[phase],service=False)
                    if not m.byte(HW+1): break
                assert m.byte(HW+104) and not m.byte(HW+1)
            drain(m,b)
            m.run(q.THREAD)
            assert sent==[(5,-3)] and m.byte(HW+104)==1
            drain(m,b)
            m.run(q.THREAD)
            reply=remote(m,4) if radio else call(m,getpkt(4))
            assert struct.unpack_from("<12I",reply,16)[1:4]==(2,2,2)
            assert sent==[(5,-3),(7,2)]
            stop(m)


def field_settings(b,im):
    rows=[]
    for radio in (0,1):
        for u,gain,run in ((91,2,24),(90,1,40)):
            with Arm(im,layout=S.LAYOUT) as m:
                sent=start(m,radio,20,128+u,gain,run,worker=True)
                clock=Clock(m)
                writes=[]
                for k in range(128):
                    for j in range(6):
                        phase=m.byte(HW+1)
                        tick=m.u32(TIMER+0x540+4*CHANNEL[phase])
                        if phase==1: writes.append(m.byte(0x2fc0e809))
                        now=tick+(137 if not phase else 57)+130
                        marker=190+(k+int(m.byte(HW+121)==2))%13
                        if not clock.complete(b,phase,now,marker=marker):
                            assert now+48<1991+32
                            break
                    else: raise AssertionError("incomplete chain")
                assert m.u32(HW+80)>>16==0 and m.u32(HW+76)==126
                # W269 halves the 07:42 write cadence while keeping the
                # proven vote/streak controller; fewer writes means fewer
                # write-induced double-period frame stalls.
                assert len(sent)==128 and writes and len(writes)<=8
                assert all(abs(writes[i+1]-writes[i])<=gain+2 for i in range(len(writes)-1))
                assert m.byte(HW+81)>u
                rows.append(dict(radio=radio,start=u,gain=gain,threshold=run,
                    votes=m.u32(HW+76),center=m.byte(HW+81),writes=len(writes)))
                stop(m)
    return rows


def compare(old,new):
    results=[]
    # A distribution of injected service times, NOT a measured delay trace.
    for rf in (0,1):
        for ver,(b,im) in [(265,old),(269,new)]:
            for delay in (0,90,130,160):
                with Arm(im,layout=S.LAYOUT) as m:
                    sent=start(m,rf,worker=True)
                    clock=Clock(m)
                    irqs=overruns=0
                    for k in range(128):
                        for j in range(8):
                            phase=m.byte(HW+1)
                            tick=m.u32(TIMER+0x540+4*CHANNEL[phase])
                            now=tick+(137 if not phase else 57)+delay
                            irqs+=1
                            nxt=clock.complete(b,phase,now,marker=190+(k+int(m.byte(HW+121)==2))%13)
                            if not nxt:
                                overruns+=int(now+48>=1991+32)
                                break
                        else: raise AssertionError("chain")
                    skips=m.u32(HW+80)>>16
                    if ver==269:
                        reply=remote(m,4) if rf else call(m,getpkt(4))
                        w=struct.unpack_from("<12I",reply,16)
                        assert w[1:4]==(128,128,128) and w[8:10]==(169,169+delay)
                        assert w[10]==m.u32(HW+124) and w[6]==m.u32(HW+40)
                    assert len(sent)==128
                    results.append(dict(radio=rf,version=ver,delay=delay,interrupts=irqs,
                        votes=m.u32(HW+76)+m.u32(HW+116),skips=skips,at_risk=overruns))
                    stop(m)
    for row in results:
        limit=160
        assert row['skips']==(0 if row['delay']<=limit else 128)
        assert row['votes']==(126 if row['delay']<=limit else 0)
    return results


if __name__=="__main__":
    sys.path.append(str(B.LAB.parent/"W266-LAB"))
    import build266
    b,im=B.build()
    print("PASS",boundaries(b,im),"boundary paths")
    other_modes(b,im)
    rows=[replay(b,im,rf,p) for rf in (0,1) for p in ("normal","late_motion","contention")]
    print(rows)
    (B.LAB/"timing.json").write_text(json.dumps(rows,indent=2))
    blocked_decoder(b,im)
    data=dict(settings=field_settings(b,im),busy=busy(b,im),profiles=compare(build266.build(),(b,im)))
    print(data)
    (B.LAB/"delivery.json").write_text(json.dumps(data,indent=2))

