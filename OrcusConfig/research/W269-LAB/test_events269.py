"""Compare actual timer publishers, not calls forced at one motion per loop."""
from test_timing269 import (Arm, S, B, HW, TIMER, SPIM, rx, start, stop, dynamic,
                            Clock, CHANNEL, SIZE, q, struct, remote, call, setpkt)
from unicorn import UC_HOOK_MEM_READ
import json
import tempfile
from pathlib import Path
import sys
sys.path.append(str(B.LAB.parent/'W266-LAB'))
import build266


def events(firmware, radio, scenario, beats=128):
    b,im=firmware
    with Arm(im,layout=S.LAYOUT) as m:
        sent=start(m,radio,worker=True)
        clock=Clock(m)
        pending=[0]
        def delayed(u,access,addr,size,data,user):
            if pending[0]:
                pending[0]-=1
                if not pending[0]:
                    m.put32(TIMER+0x554,clock.pending_time)
        m.add_hook(UC_HOOK_MEM_READ,delayed,begin=TIMER+0x554,end=TIMER+0x554)
        period=1997  # No external reference injected in this scheduler test.
        ready=0
        motion=[]
        expected=[]
        last=-1
        while True:
            phase=m.byte(HW+1)
            assert phase in range(4)
            ch=CHANNEL[phase]
            assert [m.u32(TIMER+0x1c0+4*i) for i in range(6)]==[
                0x80000000 if i==ch else 0 for i in range(6)]
            assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==SIZE[phase]
            cc=m.u32(TIMER+0x540+4*ch)
            assert 0<cc<period
            # A missed compare cannot run until the next timer period.
            tick=ready//period*period+cc
            if tick<ready:
                tick+=period
            if tick>=beats*period:
                break
            beat=tick//period
            assert tick>last
            if not phase:
                xy=(31 if beat%2 else -37,beat-60)
                expected.append(xy)
                motion.append(beat)
                m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,*xy))
                m.put32(TIMER+0x554,cc+137)
            elif phase==3:
                m.uc.mem_write(rx,bytes([190+(beat+bool(m.byte(HW+121)))%13]))
            service=tick+(137 if not phase else 57)+16
            late=phase==3 and m.byte(HW+121)
            if scenario=='wrap' and late:
                service=(beat+1)*period+60
            if scenario=='near' and late:
                service=(beat+1)*period-10
            if scenario=='sporadic' and late and beat%11==0:
                service=(beat+1)*period+34
            if last>=0 and last//period!=service//period:
                m.put32(TIMER+0x148,1)
            last=service
            clock.now=service%period
            if scenario in ('delay','timeout') and phase==2:
                # Emulate a cross-domain capture that lands on CC5 read 3
                # (or never). Don't update CC5 on the task write.
                clock.now=1616
                pending[0]=3 if scenario=='delay' else 0
                clock.pending_time=service%period
            else:
                pending[0]=0
            dynamic.end(m,b,SIZE[phase])
            if not phase:
                m.run(q.THREAD)
            assert m.u32(TIMER+0x548)==period
            ready=service+46  # synthetic time to publish after CAPTURE
        assert sent==expected
        assert len(motion)==len(set(motion))
        row=dict(radio=radio,scenario=scenario,beats=beats,reads=len(motion),
                 holes=beats-len(motion),wraps=m.u32(HW+100),
                 skips=m.u32(HW+80)>>16,votes=m.u32(HW+76)+m.u32(HW+116))
        stop(m)
        return row


def recovery(firmware,radio):
    b,im=firmware
    with Arm(im,layout=S.LAYOUT) as m:
        sent=start(m,radio,worker=True)
        clock=Clock(m)
        def move(status,x):
            m.put32(TIMER+0x554,169)
            m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,191,x,0))
            clock.now=510  # abandon first probe to isolate displacement
            dynamic.end(m,b,7)
            # W269: the abandoned probe no longer aborts the chain, so the
            # beat walks its remaining phases before the next move.
            for _ in range(8):
                ph=m.byte(HW+1)
                if not ph or ph>=4: break
                if ph==3: m.uc.mem_write(rx,bytes([191]))
                clock.now=(clock.now+73)%1997
                dynamic.end(m,b,SIZE[ph])
            assert not m.byte(HW+1)
            m.run(q.THREAD)
        move(164,19)
        move(172,-32768)
        move(164,17)
        move(164,-18)
        assert [v for v in sent if v!=(0,0)]==[(19,0),(17,0),(-18,0)],sent
        # A native reset claiming success must not hide an axis read failure.
        m.stub(0xe07f348,value=1)
        m.stub(0xe06db50,value=0)
        cmd=lambda: remote(m,15,True) if radio else call(m,setpkt(0x7f5f))
        assert cmd()[0]==163 and not m.byte(HW)
        assert not m.u32(0x2300df78) and not m.u32(TIMER+0x1c0)


if __name__=='__main__':
    rows=[]
    for version,lab in ((266,build266),(269,B)):
        firmware=lab.build()
        with tempfile.TemporaryDirectory() as tmp:
            rebuilt=Path(tmp)/f'W{version}.hex'
            firmware[0].write(rebuilt)
            assert rebuilt.read_bytes()==(lab.LAB/rebuilt.name).read_bytes()
        for radio in (0,1):
            if version==269:
                recovery(firmware,radio)
            for case in ('normal','delay','timeout','wrap','near','sporadic'):
                row=events(firmware,radio,case)
                row.update(version=version)
                print(row,flush=True)
                rows.append(row)
                if version==269:
                    assert not row['holes']
                    if case in ('normal','delay','near'):
                        assert row['votes']==126 and not row['skips']
                    if case=='timeout':
                        # W269: the sentinel no longer aborts; it is counted
                        # once per auxiliary boundary (two per beat) and the
                        # vote controller keeps running.
                        assert row['skips']==256 and row['votes']==126
                elif case=='timeout':
                    assert row['skips']==128 and not row['votes']
    (B.LAB/'events.json').write_text(json.dumps(rows,indent=2))
