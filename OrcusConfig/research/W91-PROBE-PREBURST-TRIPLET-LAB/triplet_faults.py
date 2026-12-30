from pathlib import Path
import sys,inspect,json
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W90-MOTION-PREBURST-LAB"))
import dual_preburst as previous
from triplet import make,fresh_init
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,stop,command
from gate_window import cycle
from unicorn import UC_HOOK_MEM_READ
b,im,fn,_=make(54)
out={}
for mode,close in ((11,54),(13,56)):
 with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,mode)
    reads=[];h=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(st["now"]),begin=0x5f93800c,end=0x5f93800f)
    for i in range(1,9):
        ref(m,st,fn,1,i)
        for t,e,n in ((46,48,2),(close,close+2,2),(91,92,1),(96,104,8)):
            m.put32(0x5f93800c,int(t==91 and i%2==0)<<8)
            trigger(m,fn["irq"],st,t);complete(m,st,e,n)
        m.put32(0x5f93800c,1<<8);trigger(m,fn["irq"],st,106)
        st["now"]=0;m.put32(TIMER+0x140,1);m.run(fn["irq"]);m.put32(TIMER+0x140,0)
    m.uc.hook_del(h);assert reads==[close,91]*8
    p=command(m,fn);assert [int.from_bytes(p[i:i+2],"little") for i in (48,50,52,54)]==[4,4,0,0]
    stop(m,fn,sensor);out[str(mode)+"_legacy_sense"]=True
for mode,close in ((15,54),(17,56)):
 for missing in (close,64,74,84,91):
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,mode)
        ref(m,st,fn,1,1)
        for t,e,n in ((46,48,2),(close,close+2,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1)):
            if t==missing:trigger(m,fn["irq"],st,t+3);break
            trigger(m,fn["irq"],st,t)
            if n:complete(m,st,e,n)
        assert m.byte(FLAG+16) and not m.byte(FLAG+12)
        m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and m.u32(TIMER+0x540)==115
        out[str(mode)+"_late_"+str(missing)]=True
with Arm(im,layout=S.LAYOUT) as m:
 m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,1)
 reads=[];h=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(st["now"]),begin=0x5f93800c,end=0x5f93800f)
 ref(m,st,fn,1,1);cycle(m,st,fn,54);m.uc.hook_del(h);assert not reads
 stop(m,fn,sensor);out["plain_no_gpio"]=True;refused=0
 for mode in (i for i in range(2,256) if i not in (11,13,15,17)):
    assert command(m,fn,mode,3)[0]!=0xa0;refused+=1
 out["rejected_modes"]=refused
print(out);(LAB/"triplet-faults.json").write_text(json.dumps(dict(model_only=True,results=out),indent=2))