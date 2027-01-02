"""Closed-loop test of compiled ISR and assumed optics. Sensor never
supplies latency, exposure time, frame count or ground truth to controller.
"""
from test_gate245 import *
import random

def run(b,im,radio,latency,period,lead,base=90,gain=1,threshold=40,retain=True,
        cycles=1200,extra=0,seed=244,step=None):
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
            if step and i==cycles//2: latency,period,lead=step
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

def main():
    b,im=B.build()
    out=[]
    for radio in (0,1):
        for timing in [(104,50,8),(104,50,30),(72,55,30),(49,50,8),(84,55,8)]:
            row=run(b,im,radio,*timing)
            print(radio,timing,row['all_cycles'],row['last_320'],row['changes'][-3:],flush=True)
            out.append(row)
        out.append(run(b,im,radio,104,50,30,105,0,extra=3))
        out.append(run(b,im,radio,104,50,8,retain=False))
        out.append(run(b,im,radio,109,50,8))
        out.append(run(b,im,radio,72,55,30,step=(104,50,30)))
        out.append(run(b,im,radio,104,50,30,step=(72,55,30)))
        out.append(run(b,im,radio,72,55,30,105,0))
        # Explicit adverse controls: no retention, out-of-range latency,
        # hidden second exposure after speed-up, and fixed long window.
        rows=out[-11:]
        for r in rows[:6]+[rows[8]]:
            z=r['last_320']
            assert not (z['multi'] or z['extra_start'] or z['empty'])
            assert z['max_end_error_us']<5
        assert rows[0]['all_cycles']['empty']==2
        assert rows[5]['all_cycles']['empty']==0
        assert rows[6]['last_320']['empty']==320 and rows[7]['last_320']['empty']>0
        assert rows[9]['last_320']['extra_start']==rows[10]['last_320']['extra_start']==320
        track=run(b,im,radio,104,50,30,step=(72,55,30),gain=2)
        assert 0<track['all_cycles']['extra_start']<150 and track['last_320']['extra_start']==0
        out.append(track)
    (B.LAB/'model245.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
