"""Bound the gate window using the actual Thumb compare choices.
A fit requires first data ready by burst start AND second exposure not
started by the pause. Intervals are assumptions, not sensor calibration.
"""
from test_gate243 import *

def sweep(b,im):
    points=[]
    for u in range(80,106):
        with Arm(im, layout=S.LAYOUT) as m:
            start(m,0,20,u,0)
            hold,release,_=gate_cycle(m,b,164)
            stop(m)
            # CC2=1997 +/-6 ticks. Sweep unverified clear cost 0..3 ticks.
            # Both short transfers occupy 57 ticks. Overhead is not optics.
            points.append((u,1991/16+2-release-57/16,2006/16+hold-release))
    assert len(set(p[1] for p in points))==26
    out=[]
    for first,interval,lead in [(49,50,8),(72,55,8),(72,55,30),(84,55,8),(104,50,8)]:
        for gain in (0,1,4):
            feasible=[]
            for u,read,window in points:
                # Strong motion can shorten the release delay by gain.
                # Bound both base and boosted trajectories, with +/-2 us
                # first-ready jitter and +/-3% free-running period drift.
                latest=first+2
                next_start=first-2+interval*.97-lead
                slack=min(read-latest,next_start-window-min(gain,u-80))
                if slack>0: feasible.append((u,round(slack,3)))
            best=max(feasible,key=lambda p:p[1],default=None)
            out.append(dict(first_us=first,interval_us=interval,lead_us=lead,
                            gain=gain,valid_u=[p[0] for p in feasible],best_u_margin_us=best))
    assert out[3]['valid_u'] and not out[-1]['valid_u']
    (B.LAB/'windows243.json').write_text(json.dumps(out,indent=2))
    for row in out: print(row['first_us'],row['lead_us'],row['gain'],row['best_u_margin_us'])

if __name__=='__main__': sweep(*B.build())
