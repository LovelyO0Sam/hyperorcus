"""Timer-driven spill regression. No hardware access. Explicit timing inputs,
real Thumb IRQ and queue. The final USB/RF endpoints are capture stubs.
"""
import json
from model262 import B, image
import model255
from fixture262 import *
from unicorn import UC_HOOK_MEM_WRITE


def replay(version,radio,profile,n=256):
    b,im=image() if version==262 else model255.image()
    with Arm(im,layout=S.LAYOUT) as m:
        sent=start(m,radio,20,219,2,24,worker=True)
        service=0
        def capture(u,access,addr,size,value,data):
            if value==1: m.put32(TIMER+0x554,service)
        m.add_hook(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x54,end=TIMER+0x54)
        periods=probes=writes=0
        expected=[]
        for k in range(n):
            assert descriptor(m,0,0,b'\x16'+bytes(6))==32
            xy=(5+k%19,-7-k%13)
            expected.append(xy)
            m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,*xy))
            m.put32(TIMER+0x554,169)
            m.put32(e1.GRTC,10000+125*periods+12)
            periods+=1
            idx=0
            for slot in range(8):
                phase=m.byte(HW+1)
                ch=(0,1,4,3)[phase]
                tick=m.u32(TIMER+0x540+4*ch)
                size=(7,2,1,1)[phase]
                assert m.u32(SPIM+0x708)==m.u32(SPIM+0x740)==size
                if phase==3:
                    m.uc.mem_write(rx,bytes([190+(k+int(idx==2))%12]))
                    probes+=1
                    idx+=1
                if phase==1: writes+=1
                # Same END-to-service cost for both images. Explicitly
                # model late publication: a past compare waits for CLEAR.
                delay=16
                if phase==2 and profile=='slow_address': delay=112
                if profile=='contention' and k%5==0 and slot==1+k//5%5: delay=230
                service=tick+(137 if not phase else 57)+delay
                dynamic.end(m,b,size)
                if not phase:
                    m.run(q.THREAD)
                next_phase=m.byte(HW+1)
                next_ch=(0,1,4,3)[next_phase]
                assert [m.u32(TIMER+0x1c0+4*i) for i in range(6)]==[0x80000000 if i==next_ch else 0 for i in range(6)]
                next_tick=m.u32(TIMER+0x540+4*next_ch)
                if not next_phase:
                    assert service+16 < m.u32(TIMER+0x548)+32
                    break
                if service+16>=next_tick:
                    periods+=1
                    m.put32(TIMER+0x148,1)
            else: raise AssertionError('no next burst')
        assert sent==expected,(sent[:3],expected[:3])
        assert m.u32(HW+4)==m.u32(HW+52)==m.u32(HW+108)==n
        skips=m.u32(HW+80)>>16 if version==262 else None
        if version==262:
            assert periods==n and writes and probes
            assert (skips>0)==(profile=='contention')
            reply=remote(m,8) if radio else call(m,getpkt(8))
            assert int.from_bytes(reply[50:52],'little')==skips
        if version==255 and profile=='slow_address':
            assert periods==4*n
        stop(m)
        return dict(version=version,radio=radio,profile=profile,periods=periods,
                    reads=n,submitted=len(sent),sim_hz=round(8000*len(sent)/periods,1),
                    markers=probes,writes=writes,skips=skips)

def check_deadlines():
    # W262 skip-advance boundary semantics on a poll with a write:
    # remaining >= 48 arms the next phase directly; a missed window
    # ADVANCES to the next phase (chain skips the missed entry) and only
    # a missed phase 3 (no phase 4 window) restarts the tick at phase 0.
    # Delivery continues on both sides of the boundary.
    b,im=image()
    chain=(0,2,3,1,2,3,2,3)
    starts=(32,352,576,720,864,1088,1296,1520)
    for rf in (0,1):
        for cut in range(7):
            for remaining in (49,48,47,-1):
                with Arm(im,layout=S.LAYOUT) as m:
                    sent=start(m,rf,worker=True)
                    m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,5,-3))
                    missed=chain[cut+1]
                    abandon = remaining<48 and missed==3
                    skip_one = remaining<48 and missed!=3
                    j=0
                    while j<len(chain):
                        phase=chain[j]
                        assert m.byte(HW+1)==phase
                        tick=starts[j]+(137 if not phase else 57)
                        if j==cut: tick=starts[j+1]-remaining
                        m.put32(TIMER+0x554,tick)
                        if phase==3: m.uc.mem_write(rx,bytes([199]))
                        dynamic.end(m,b,(7,2,1,1)[phase])
                        if not phase: m.run(q.THREAD)
                        if j==cut and abandon:
                            break   # tick restarted at phase 0
                        if j==cut and skip_one:
                            j+=2   # the guard armed chain[j+2] directly
                            continue
                        j+=1
                    assert m.u32(HW+80)>>16==int(abandon)
                    assert descriptor(m,0,0,b'\x16'+bytes(6))==32
                    m.put32(TIMER+0x554,169)
                    cycle(m,b,markers=(201,201,202),worker=True)
                    assert sent==[(5,-3),(5,-3)]
                    assert m.u32(HW+76)==m.u32(HW+116)==0
                    stop(m)
    print('PASS 42 publication boundaries, retry and delivery')

if __name__=='__main__':
    check_deadlines()
    rows=[]
    for rf in (0,1):
        for profile in ('normal','slow_address','contention'):
            for v in (255,262):
                row=replay(v,rf,profile)
                print(row,flush=True)
                rows.append(row)
    (B.LAB/'rate262.json').write_text(json.dumps(rows,indent=2))
