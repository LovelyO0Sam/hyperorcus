"""Exercise actual DMA descriptors, CS edges, vote direction and recovery."""
from fixture263 import *
from unicorn import UC_HOOK_MEM_WRITE

def main():
    b,im=B.build()
    cases=0
    for rf in (0,1):
        for base in range(80,106):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,rf,124,128+base,0)
                for i in range(12):
                    assert cycle(m,b,36,xy=(0,0),markers=(190+i,191+i))[:2]==(base,base)
                assert m.u32(HW+76)==10 and m.u32(HW+116)==0
                stop(m)
                cases+=1
        for gain,n in ((1,8),(2,40),(3,64),(4,248)):
            for sign in (-1,1):
                with Arm(im,layout=S.LAYOUT) as m:
                    start(m,rf,20,218,gain,n)
                    for i in range(2+5+(n-5+3)//4):
                        v=190+i%12
                        pair=(v,190+(i+1)%12) if sign>0 else (v,v)
                        status,xy=[(36,(0,0)),(164,(1,-1)),(164,(40,-9))][i%3]
                        u,c,cc=cycle(m,b,status,xy=xy,markers=pair)
                        votes=max(i-1,0)
                        total=votes+3*max(0,votes-5)
                        assert c==90+sign*(total>=n),(i,c,n)
                        assert struct.unpack('<hb',m.uc.mem_read(HW+64,3))==(
                            sign*(total if total<n else 0),sign*min(6,votes))
                        assert u==(89 if i<3 else c+sign*max(1,gain-int(votes<=2)))
                    assert m.u32(HW+(76 if sign>0 else 116))==votes
                    for xy,gate,status in [((0,0),191,172),((3,1),0,164)]:
                        assert cycle(m,b,status,xy,gate,(191,192))[0]==c
                        assert not m.u32(HW+64) and not m.byte(HW+40)
                    stop(m)
                    cases+=1
        with Arm(im,layout=S.LAYOUT) as m:
            start(m,rf,20,218,1,8)
            cs=[]
            def trace(u,a,addr,size,value,d):
                if value==128: cs.append(addr&15)
            m.add_hook(UC_HOOK_MEM_WRITE,trace,begin=0x5f938004,end=0x5f938008)
            for i in range(42):
                v=(0,255,192,193,194,195)[i%6]
                # Two changes or no reliable endpoint: no vote.
                cs.clear()
                assert cycle(m,b,164,markers=(200,v))[0]==(89 if i<3 else 90)
                assert cs==[4,8,8,4,8]+([4,8] if i in (0,3) else [])+[8,4,8,8,4,8],cs
            assert not m.u32(HW+76) and not m.u32(HW+116)
            stop(m)
        with Arm(im,layout=S.LAYOUT) as m:
            start(m,rf,20,218)
            cycle(m,b,164,markers=(198,199))
            cycle(m,b,164,markers=(199,200))
            def inject_wrap(u,access,addr,size,value,data):
                if addr==TIMER+0x1cc and value==0x80000000:
                    m.put32(TIMER+0x148,1)
            m.add_hook(UC_HOOK_MEM_WRITE,inject_wrap,begin=TIMER+0x1cc,end=TIMER+0x1cc)
            cycle(m,b,164,markers=(200,201))
            assert m.u32(HW+100)==3 and m.byte(HW+40)==0
            assert cycle(m,b,164,markers=(201,202))[0]==90
            assert m.u32(HW+76)==1 and m.u32(HW+64)==0
            stop(m)
        for phase in range(8):
            for corrupt in (False,True):
                with Arm(im,layout=S.LAYOUT) as m:
                    start(m,rf,20,218)
                    m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,2,-3))
                    for size,tick in list(zip((7,1,1,2,1,1,1,1),(169,505,729,865,1009,1233,1369,1593)))[:phase]:
                        m.put32(TIMER+0x554,tick)
                        dynamic.end(m,b,size)
                    if corrupt:
                        dynamic.end(m,b,0)
                        assert descriptor(m,5,0,bytes([255,7]))==32
                        dynamic.end(m,b,2)
                        assert not m.u32(HW+80)
                        assert cycle(m,b,164)[:2]==(89,90)
                    stop(m)
                    cases+=1
        # Continuous same-direction evidence must saturate without
        # winding the center past the user-accessible range.
        for base,sign in ((80,-1),(105,1)):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,rf,20,128+base,4,8)
                for i in range(100):
                    v=190+i%12
                    pair=(v,190+(i+1)%12) if sign>0 else (v,v)
                    assert cycle(m,b,markers=pair)[:2]==(max(80,base-1) if i<3 else base,base)
                stop(m)
        with Arm(im,layout=S.LAYOUT) as m:
            start(m,rf)
            for i in range(12):
                cycle(m,b,markers=(190+i,191+i))
            for i in range(20):
                cycle(m,b,36 if i else 172,markers=(199-i,198-i))
                assert not m.u32(HW+64) and not m.byte(HW+40)
            cycle(m,b,164,markers=(190,191))
            assert not m.u32(HW+64)
            stop(m)
    print('PASS',cases,'settings and interruption cases plus CS and ambiguous samples')

if __name__=='__main__': main()

