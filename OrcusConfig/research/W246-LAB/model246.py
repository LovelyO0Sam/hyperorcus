"""Closed-loop test of compiled ISR and assumed optics. Sensor never
supplies latency, exposure time, frame count or ground truth to controller.
"""
from test_gate246 import *
import random

def run(b,im,radio,latency,period,lead,base=90,gain=1,threshold=40,retain=True,
        cycles=1200,extra=0,seed=244,step=None,change_at=None):
    initial=(latency,period,lead)
    rng=random.Random(seed)
    with Arm(im,layout=S.LAYOUT) as m:
        start(m,radio,20,128|base,gain,threshold)
        t=10000+47-169/16
        sof=10000
        seq=0
        frames=0
        trace=[]
        for i in range(cycles):
            end=t+169/16
            while sof+(4 if radio else 0)<=end:
                if not radio or (seq%4==0 and seq%68!=32):
                    m.put32(e1.GRTC,sof+(4 if radio else 0))
                    if radio: m.run(b.symbols['ref208'],1,seq%256,4)
                    else: m.run(b.symbols['sof208'])
                sof+=125
                seq+=1
            m.put32(e1.GRTC,round(end))
            m.put32(TIMER+0x554,169)
            release,pause,cc=cycle(m,b,164 if frames and retain else 36)
            if step and i==(cycles//2 if change_at is None else change_at): latency,period,lead=step
            # Both short transfers are modeled at 57 ticks. Pause cancels
            # incomplete work. A completed frame must survive until CC0.
            window=(pause-release)/16
            ready=latency+rng.uniform(-2,2)
            interval=period*rng.uniform(.97,1.03)
            frames=0
            while ready<window:
                frames+=1
                ready+=interval
            started=frames+int(ready-lead<window)
            next_cc0=cc+extra+32
            assert pause+57<next_cc0
            trace.append((window,int(not frames or not retain),int(frames>1),
                          int(started>1),abs((end-20+62.5)%125-62.5),next_cc0-pause-57))
            t+=(cc+extra)/16
        assert m.u32(HW+76)==m.u32(HW+4)==cycles
        stop(m)
    def summary(rows):
        cols=list(zip(*rows))
        return dict(n=len(rows),empty=sum(cols[1]),multi=sum(cols[2]),extra_start=sum(cols[3]),
                    max_end_error_us=max(cols[4]),min_pause_to_read_ticks=min(cols[5]))
    return dict(radio=radio,base=base,gain=gain,run_min=threshold,retained=retain,
                initial=initial,step=step,seed=seed,clear_ticks=extra,
                all_cycles=summary(trace),last_320=summary(trace[-320:]),
                changes=[(i,row[0]) for i,row in enumerate(trace) if not i or row[0]!=trace[i-1][0]])

def scenarios():
    for timing in [(104,50,8),(104,50,30),(72,55,30),(49,50,8),(84,55,8)]:
        yield timing,{}
    yield (104,50,30),dict(base=105,gain=0,extra=3)
    yield (104,50,8),dict(retain=False)
    yield (109,50,8),{}
    yield (72,55,30),dict(step=(104,50,30))
    yield (104,50,30),dict(step=(72,55,30))
    yield (72,55,30),dict(base=105,gain=0)
    yield (104,50,30),dict(step=(72,55,30),gain=2)
    for gain in (1,2,3,4):
        yield (104,50,30),dict(step=(49,45,20),gain=gain)
        yield (49,45,20),dict(base=105,gain=gain)
        yield (80,40,24),dict(gain=gain)
        yield (72,55,30),dict(gain=gain,seed=481)
        yield (49,45,20),dict(step=(104,50,25),gain=gain)
        yield (104,50,30),dict(step=(72,55,30),gain=gain,seed=123)

def main():
    import sys
    versions=(245,246)
    def totals(row):
        return [row['all_cycles'][key] for key in ('empty','multi','extra_start')]
    for radio in ([int(sys.argv[1])] if len(sys.argv)>1 else [0,1]):
        out=[]
        for v in versions:
            b,im=B.firmware87.build(extended=v)
            for i,(timing,kw) in enumerate(scenarios()):
                if v==245:
                    out.append([run(b,im,radio,*timing,**kw)])
                else:
                    row=run(b,im,radio,*timing,**kw)
                    out[i].append(row)
                    print(radio,i,totals(out[i][0]),totals(row),row['changes'][:5],flush=True)
        # Fixed windows must remain exactly unchanged. Keep failure controls.
        for i in (5,10): assert out[i][0]==out[i][1]
        for i in (6,7): assert totals(out[i][1])[0]==1200
        assert all(pair[1]['last_320']['max_end_error_us']<5 for pair in out)
        for i in (9,11,12,18,24,30):
            assert totals(out[i][1])[2]<totals(out[i][0])[2]
        for metric in range(3):
            sums=[sum(totals(pair[v])[metric] for i,pair in enumerate(out)
                      if i not in (5,6,7,10)) for v in range(2)]
            print(metric,sums)
            assert sums[1]<sums[0]
        (B.LAB/f'comparison{radio}.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__': main()
