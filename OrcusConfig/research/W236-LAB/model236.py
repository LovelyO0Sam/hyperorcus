"""Same 125 us reader and one-frame latch model for both real Thumb controllers.
Injected motion blanks suppress the flag only. They do not delay optical frames."""
from test236 import *
from random import Random
from statistics import mean

def simulate(b,im,version,unit,base,noise,count=16000):
    rand=Random(236)
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.setreg('r4',HW)
        m.uc.mem_write(HW+126,bytes([base]))
        u=base
        next_frame=-12.
        age=[]
        scheduled=[]
        empty=multi=writes=0
        for k in range(count):
            read=k*125
            n=0
            while next_frame<=read:
                n+=1
                last=next_frame
                next_frame+=unit*u
            blank=rand.random()<noise
            m.uc.mem_write(rx,bytes([255,164,191,n*5,0,0,0]) if n and not blank else bytes([255,36,191,0,0,0,0]))
            m.run(b.symbols['control'+str(version)])
            if m.reg('r3'):
                u=m.byte(tx+9)
                assert 80<=u<=105
                writes+=1
            if k>=count//2:
                empty+=int(n==0)
                multi+=int(n>1)
                scheduled.append(u)
                if n:age.append(read-last)
        assert writes>0 and age and m.u32(HW+72)>0
        return dict(version=version,unit_us=unit,base=base,noise=noise,reads=count-count//2,empty=empty,multi=multi,
                    mean_u=round(mean(scheduled),4),mean_age_us=round(mean(age),2),p90_us=round(sorted(age)[len(age)*9//10],2))
if __name__=='__main__':
    results=[]
    for version in (235,236):
        b,im=B.firmware87.build(extended=version)
        for u,x,noise in [(127.9/92,90,0),(127.9/92,90,.03),(1.36,90,0),(1.36,92,0),(1.395,90,0)]:
            row=simulate(b,im,version,u,x,noise)
            print(row)
            results.append(row)
    (B.LAB/'model236.json').write_text(json.dumps(results,indent=2))
