from pathlib import Path
import sys,inspect,json
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W91-PROBE-PREBURST-TRIPLET-LAB"))
import triplet
from split98 import make,init as fresh_init,trigger
from replay import S,Arm,FLAG,TIMER,ref,complete,stop,command
# Reuse previous native triplet comparison with W92's actual image, output in new lab.
body=inspect.getsource(triplet.main);ns=dict(triplet.__dict__);ns.update(make=make,fresh_init=fresh_init,LAB=LAB,trigger=trigger)
exec(body,ns);ns["main"]()
b,im,fn,_=make(54);out={}
for case in ("switch_after_A","late_64","late_74","late_84"):
 with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,19)
    for i in range(1,9):
        ref(m,st,fn,1,i)
        for t,e,n in ((46,48,2),(54,56,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1),(96,104,8)):
            trigger(m,fn["irq"],st,t)
            if n:complete(m,st,e,n)
        trigger(m,fn["irq"],st,106);st["now"]=0;m.put32(TIMER+0x140,1);m.run(fn["irq"]);m.put32(TIMER+0x140,0)
    ref(m,st,fn,1,9)
    for t,e,n in ((46,48,2),(56,58,2),(64,0,0),(74,0,0),(84,0,0)):
        if t==56 and case=="switch_after_A":
            m.uc.mem_write(FLAG+80,bytes([54]));trigger(m,fn["irq"],st,t);break
        if case=="late_"+str(t):trigger(m,fn["irq"],st,t+3);break
        trigger(m,fn["irq"],st,t)
        if n:complete(m,st,e,n)
    assert m.byte(FLAG+16) and not m.byte(FLAG+12)
    m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
    assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and m.u32(TIMER+0x540)==115
    out[case]=True
with Arm(im,layout=S.LAYOUT) as m:
 st,sensor=fresh_init(m,im,fn,1);stop(m,fn,sensor);n=0
 for mode in (i for i in range(2,256) if i not in (11,13,15,17,19)):
    assert command(m,fn,mode,3)[0]!=0xa0;n+=1
 out["rejected"]=n
print(out);(LAB/"abba-faults.json").write_text(json.dumps(dict(model_only=True,results=out),indent=2))



