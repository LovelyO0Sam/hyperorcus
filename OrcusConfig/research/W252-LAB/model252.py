"""Synthetic free-running sensor driven by the actual W252 Thumb schedule.
No assertion about real SPI read validity, exposure or host delivery."""
from test_gate252 import *
import random,statistics

def case(b,im,radio,step,gain,threshold,seed=37,delay=1,drop=.14,n=1200,base=91):
    rng=random.Random(seed)
    with Arm(im,layout=S.LAYOUT) as m:
        start(m,radio,20,128+base,gain,threshold)
        t=0.; next_edge=seed; mark=200; last=-1; age=[]; counts=[]; periods=[]
        since=0
        pending=[base]*(delay+1)
        for k in range(n):
            marks=[]
            for point in (2,36,98.5):
                while next_edge<=t+point:
                    since+=1
                    last=next_edge
                    next_edge+=pending[0]*step+rng.uniform(-.25,.25)
                    if rng.random()>=drop: mark=190+(mark-189)%15
                if point==2:
                    if k>=400:
                        age.append(t+point-last)
                        counts.append(since)
                    since=0
                else: marks.append(mark)
            # Inject reconstructed reference times at the same interface as
            # the SOF and R45 callbacks. Skip one RF group out of eight.
            end=10000+round(t+26)
            m.put32(e1.GRTC,end)
            m.put32(TIMER+0x554,169)
            if not radio or (k%4==0 and k%32):
                sof=10000+125*k
                m.put32(HW+20,sof)
                m.put32(HW+24,sof)
                m.uc.mem_write(HW+37,bytes([radio+1]*2))
            u,center,cc=cycle(m,b,164 if k%6 else 36,markers=marks)
            periods.append(u)
            pending=pending[1:]+[u]
            # Model the empirically chosen 1997 as nominal + 200 ppm.
            t+=(125+(cc-1997)/16)*1.0002
        refs=m.u32(HW+96)
        assert refs==(n if not radio else n//4-(n+31)//32)
        stop(m)
    return dict(seed=seed,drop=drop,radio=radio,base=base,step=step,gain=gain,threshold=threshold,delay=delay,
        references=refs,samples=len(counts),empty=counts.count(0),multi=sum(c>1 for c in counts),
        age_median=round(statistics.median(age),2),age_sd=round(statistics.pstdev(age),2),
        u_range=[min(periods),max(periods)],last_center=center)

def main():
    b,im=B.build()
    rows=[]
    for radio in (0,1):
        for step,delay in ((1.36,0),(1.39,1),(1.33,1),(1.42,2)):
            for gain in (0,1,2):
                r=case(b,im,radio,step,gain,40,delay=delay)
                rows.append(r)
                print(r,flush=True)
    (B.LAB/'model252.json').write_text(json.dumps(rows,indent=2))
    assert all(x['samples']==800 for x in rows)
    assert sum(x['empty']+x['multi'] for x in rows if x['gain']==2)<sum(x['empty']+x['multi'] for x in rows if not x['gain'])
    stress=[case(b,im,rf,step,2,40,seed=seed,delay=2,drop=.28)
            for rf in (0,1) for step in (1.33,1.36,1.39,1.42) for seed in (5,61,112)]
    (B.LAB/'stress252.json').write_text(json.dumps(stress,indent=2))
if __name__=='__main__':main()
