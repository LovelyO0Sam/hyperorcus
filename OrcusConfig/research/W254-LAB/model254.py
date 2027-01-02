"""8 kHz synthetic frame clock, driven by the actual mouse Thumb ISR.
An optical frame completion here is a model event, not a motion bit, an
exposure capture, or proof that a USB packet was received by the host.
"""
import json, random, statistics
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from fixture254 import *
from pathlib import Path
import tempfile
import fixture253 as previous


@lru_cache(None)
def image(version):
    lab=B if version==254 else previous.B
    b,im=lab.build()
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/f'W{version}.hex'
        b.write(target)
        assert target.read_bytes()==(lab.LAB/target.name).read_bytes()
    return b,im


def case(rf,step,seed,threshold=24,gain=2,delay=2,drop=.28,n=1200,
         version=254,extra=False,base=91,step_after=None,stale=16,firmware=None):
    b,im=firmware or image(version)
    rng=random.Random(seed)
    t=0.
    edge=seed
    mark=200
    last=-1
    ages=[]
    slips=[]
    pending=[base]*(delay+1)
    since=0
    def advance(point):
        nonlocal since,last,edge,mark
        while edge<=t+point:
            since+=1
            last=edge
            period=step_after if step_after is not None and k>=500 else step
            period+=.006*(2*k/n-1) if extra else 0
            jitter=.45 if extra else .25
            edge+=pending[0]*period+rng.uniform(-jitter,jitter)
            # Force a stale marker for the requested interval while the frame clock changes.
            if rng.random()>=drop and not (step_after is not None and 500<=k<500+stale):
                mark=190+(mark-189)%15
        return mark

    with Arm(im,layout=S.LAYOUT) as m:
        sent=start(m,rf,20,128+base,gain,threshold,worker=True)
        m.ends.update((0x230038ae,0x230039a0))
        for k in range(n):
            advance(2)
            if k>=400:
                ages.append(t+2-last)
            if not k:
                initial_frames=since  # no complete inter-read interval yet
            elif since!=1:
                slips.append((k,since))
            since=0
            sof=10000+125*k
            m.put32(TIMER+0x554,169)
            if not rf or (k%4==0 and k%32):
                if extra:
                    # Independent suite: invoke actual SOF or ACK ingress
                    # including wrap, a lost group and occasional retransmit.
                    m.put32(e1.GRTC,sof+(k%9 if rf else 0))
                    if rf:
                        pkt=0x23020000
                        m.uc.mem_write(pkt+0x146,bytes([5,0,168,225,k%9,k%256,0]))
                        for _ in range(1+(k%20==0)):
                            m.setreg('r4',pkt)
                            m.run(0x23003998)
                    else:
                        m.run(b.symbols['sof208'])
                else:
                    m.put32(HW+20,sof)
                    m.put32(HW+24,sof)
                    m.uc.mem_write(HW+37,bytes([rf+1]*2))
            m.put32(e1.GRTC,10000+round(t+26))
            status=164 if k%6 else 36
            # Use the address time from each live DMA descriptor.
            latch=(1,5,9)[seed%3] if extra else 4
            u,center,cc=cycle(m,b,status,markers=lambda a:advance(a+latch),worker=True)
            pending=pending[1:]+[u]
            t+=(125+(cc-1997)/16)*(1.0005 if extra else 1.0002)
        refs=m.u32(HW+96)
        assert refs==(n if not rf else n//4-(n+31)//32)-int(extra),refs
        assert m.u32(HW+52)==n and len(sent)==n-(n+5)//6,(len(sent),n)
        assert m.u32(HW+108)==n
        stop(m)
    counts=[x for k,x in slips if k>=400]
    cold=[x for k,x in slips if k<400]
    return dict(version=version,worker=True,radio=rf,step=step,seed=seed,threshold=threshold,
                base=base,gain=gain,delay=delay,drop=drop,extra=extra,latch=latch,references=refs,
                step_after=step_after,stale=stale,slips=slips,initial_frames=initial_frames,warm_samples=399,
                warm_empty=cold.count(0),warm_multi=sum(x>1 for x in cold),
                samples=len(ages),empty=counts.count(0),multi=sum(x>1 for x in counts),
                last_slip=slips[-1][0] if slips else None,center=center,
                age_median=round(statistics.median(ages),2),age_sd=round(statistics.pstdev(ages),2))


def run(args):
    return case(**args)


def main():
    stress=[dict(rf=r,step=s,seed=p) for r in (0,1) for s in (1.33,1.36,1.39,1.42) for p in (5,61,112)]
    nominal=[dict(rf=r,step=s,delay=d,seed=37,drop=.14) for r in (0,1)
             for s,d in ((1.36,0),(1.39,1),(1.33,1),(1.42,2))]
    extra=[dict(rf=r,step=s,delay=d,seed=p,drop=.32,extra=True)
           for r in (0,1) for s in (1.325,1.348,1.373,1.405,1.425)
           for d,p in enumerate((13,47,87,119))]
    transient=[dict(rf=r,step=s,step_after=end,seed=p)
               for r in (0,1) for s,end in ((1.36,1.39),(1.39,1.36),
                                             (1.33,1.42),(1.42,1.33))
               for p in (5,61,112)]
    suites=dict(stress24=stress,stress40=[dict(a,threshold=40) for a in stress],
                nominal=nominal,fixed=[dict(a,gain=0) for a in nominal],
                independent=extra,transient=transient,
                abrupt=[dict(a,stale=0) for a in transient])
    rng=random.Random(5031)
    suites['mixed']=[]
    for i in range(48):
        freq=rng.uniform(1.323,1.427)
        # Use the same plant for both transports. Cross all four write
        # delays with each stale duration and with the no-step control.
        seed=rng.randrange(1,125)
        drop=rng.uniform(.10,.35)
        for rf in (0,1):
            suites['mixed'].append(dict(rf=rf,step=freq,seed=seed,
                step_after=2.75-freq if i>=16 else None,extra=True,delay=i%4,
                drop=drop,stale=(0,4,12,20)[i//4%4]))
    with ProcessPoolExecutor(max_workers=6) as pool:
        for name,args in suites.items():
            for version in (254,253):
                rows=list(pool.map(run,[dict(a,version=version) for a in args]))
                filename=name+'.json'
                if version==253 and (previous.B.LAB/filename).exists():
                    baseline=json.loads((previous.B.LAB/filename).read_text())
                    for x,y in zip(rows,baseline,strict=True):
                        assert all(x[key]==val for key,val in y.items()),(x,y)
                else:
                    path=B.LAB/(filename if version==254 else 'baseline_'+filename)
                    path.write_text(json.dumps(rows,indent=2))
                print(version,name,{key:sum(r[key] for r in rows)
                      for key in ['warm_samples','warm_empty','warm_multi','samples','empty','multi']},
                      'worst age sd',max(r['age_sd'] for r in rows),flush=True)
                if version==254:
                    current=rows
                elif name!='fixed':
                    for rf in (0,1):
                        for key in ('warm_empty','warm_multi','empty','multi'):
                            def total(items):
                                return sum(r[key] for r in items if r['radio']==rf)
                            assert total(current)<=total(rows),(rf,name,key,total(current),total(rows))
                else:
                    for a,b in zip(current,rows,strict=True):
                        assert a['slips']==b['slips'] and a['center']==b['center']==91
                if version==254 and name in ('stress24','stress40','nominal','independent'):
                    assert all(r['empty']==r['multi']==0 for r in rows)
                if version==254 and name in ('transient','abrupt','mixed'):
                    assert all((r['last_slip'] or 0)<800 for r in rows)

if __name__=='__main__':
    main()
