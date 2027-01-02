"""Event model. Thumb selects every transfer and compare. No optical feedback
exists on this board in the model: exposure times are independent assumptions.
All time values in us unless explicitly TIMER ticks.
"""
from test_wireless243 import *
import random

def run(b,im,radio,base,latency,period,exposure_lead,extra_ticks,cycles=640,target=20):
    rng=random.Random(243)
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        m.uc.mem_write(e1.TRANSPORT,bytes([radio]))
        m.uc.mem_write(0x2300e707,bytes([radio]))
        cfg=bytearray(setpkt(0x7f58))
        cfg[14:19]=bytes([128|target,base,1,0,0])
        assert call(m,bytes(cfg))[0]==160
        assert call(m,setpkt(0x7f5a))[0]==160
        # 137/57 ticks: W225 timing model, no measured IRQ latency.
        read_end=(32+137)/16
        last_release=None
        t=10000+47-read_end
        sof=10000
        seq=0
        stats=dict(empty=0,multiple=0,one=0,extra_exposure_starts=0,late=0)
        phase_errors=[]
        for i in range(cycles):
            end=t+read_end
            while sof+(4 if radio else 0)<=end:
                if not radio or (seq%4==0 and seq%68!=32):
                    m.put32(e1.GRTC,sof+(4 if radio else 0))
                    if radio: m.run(b.symbols['ref208'],1,seq%256,4)
                    else: m.run(b.symbols['sof208'])
                sof+=125
                seq+=1
            m.put32(e1.GRTC,round(end))
            m.put32(TIMER+0x554,169)
            ready=[] if last_release is None else [last_release+latency+rng.uniform(-2,2)]
            if ready:
                while ready[-1]<t+125: ready.append(ready[-1]+period)
            # Require frame ready by the start of burst, not by END.
            available=sum(r<=t+2 for r in ready)
            hold,release,cc=gate_cycle(m,b,164 if available else 36)
            stop=t+hold+57/16
            if i>=cycles//2:
                completed=sum(r<stop for r in ready)
                started=sum(r-exposure_lead<stop for r in ready)
                stats['empty' if completed==0 else 'one' if completed==1 else 'multiple']+=1
                stats['extra_exposure_starts']+=int(started>1)
                stats['late']+=int(completed>0 and not available)
                phase_errors.append(abs((end-target+62.5)%125-62.5))
            last_release=t+release+57/16
            t+=(cc+extra_ticks)/16
        assert m.u32(HW+76)==cycles and m.u32(HW+4)==cycles
        assert call(m,setpkt(0x7f59))[0]==160
        return dict(radio=bool(radio),base=base,first_ready=latency,interval=period,
                    exposure_lead=exposure_lead,extra_ticks=extra_ticks,window=len(phase_errors),
                    worst_end_error_us=round(max(phase_errors),3),**stats)

def main():
    b,im=B.build()
    rows=[]
    for radio in (0,1):
        for params in [(90,72,55,8,0),(90,72,55,8,3),(90,72,55,30,3),
                       (90,104,50,8,3),(90,49,50,8,3),(105,49,50,8,3),
                       (80,84,55,8,3),(105,84,55,8,3)]:
            row=run(b,im,radio,*params)
            print(row,flush=True)
            rows.append(row)
    for k in (0,8):
        good,nominal,hidden,slow,fast,tuned,early,late=rows[k:k+8]
        for r in (good,nominal,tuned,early):
            assert not r['extra_exposure_starts'] and r['one']==r['window'] and not r['late'] and r['worst_end_error_us']<5
        assert hidden['extra_exposure_starts'] and slow['empty'] and fast['multiple'] and late['late']
    (B.LAB/'model243.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__': main()
