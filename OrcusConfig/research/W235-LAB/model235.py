"""条件模型。连续运动，每个完成帧都置位。新 U 在下一次帧边界生效。"""
from test235 import *
import statistics

def simulate(b,im,unit,base=90,count=16000):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.setreg('r4',HW)
        m.uc.mem_write(HW+126,bytes([base]))
        u=base
        next_frame=-12.
        age=[]
        empty=multi=writes=0
        for k in range(count):
            read=k*125
            n=0
            while next_frame<=read:
                n+=1
                last=next_frame
                next_frame+=unit*u
            m.uc.mem_write(rx,bytes([255,164 if n else 36,191,1,0,0,0]))
            m.run(b.symbols['control235'])
            if m.reg('r3'):
                u=m.byte(tx+9)
                assert 80<=u<=105
                writes+=1
            if k>=count//2:
                empty+=int(n==0)
                multi+=int(n>1)
                if n:age.append(read-last)
        assert writes>0 and age and m.u32(HW+68)+m.u32(HW+72)==count
        return dict(unit_us=unit,base=base,reads=count-count//2,empty=empty,multi=multi,
                    mean_age_us=round(statistics.mean(age),2),p90_us=round(sorted(age)[len(age)*9//10],2))
if __name__=='__main__':
    b,im=B.build()
    results=[simulate(b,im,u,x) for u,x in [(127.9/92,90),(1.36,90),(1.36,92),(1.395,90)]]
    print(results)
    (B.LAB/'model235.json').write_text(json.dumps(results,indent=2))
