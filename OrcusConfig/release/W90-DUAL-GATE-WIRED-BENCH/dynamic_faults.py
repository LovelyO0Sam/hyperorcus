from pathlib import Path
import json
from dual_preburst import make,fresh_init
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,stop,command
from gate_window import cycle
from unicorn import UC_HOOK_MEM_READ
LAB=Path(__file__).resolve().parent
c=make(54);b,im,fn,_=c
results={}
# Plain mode must retain no diagnostic GPIO reads even during active experiment.
with Arm(im,layout=S.LAYOUT) as m:
 m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,1);reads=[]
 hook=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(st["now"]),begin=0x5f93800c,end=0x5f93800f)
 for i in range(1,9):ref(m,st,fn,1,i);cycle(m,st,fn,54)
 m.uc.hook_del(hook);stop(m,fn,sensor);assert not reads
 results["plain_no_gpio_reads"]=8
for mode,gate in ((11,54),(13,56)):
 for kind in ("invalid_before_A","profile_mismatch","invalid_at_B","missing_A_END","late_B","late_read"):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,mode)
   ref(m,st,fn,1,1)
   if kind=="invalid_before_A":
    m.uc.mem_write(FLAG+80,b'\x00');trigger(m,fn["irq"],st,46);assert not st["starts"]
   else:
    trigger(m,fn["irq"],st,46)
    if kind!="missing_A_END":complete(m,st,48,2)
    if kind=="profile_mismatch":
     m.uc.mem_write(FLAG+80,bytes([56 if gate==54 else 54]));trigger(m,fn["irq"],st,gate)
    elif kind=="invalid_at_B":
     m.uc.mem_write(FLAG+80,b'\x00');m.put32(TIMER+0x544,0);trigger(m,fn["irq"],st,gate)
    elif kind=="late_B":trigger(m,fn["irq"],st,gate+3)
    elif kind=="missing_A_END":
     trigger(m,fn["irq"],st,gate)
     complete(m,st,gate+1,2) # delayed native END, no speculative restore before it
    else:
     trigger(m,fn["irq"],st,gate);complete(m,st,gate+2,2);trigger(m,fn["irq"],st,94)
   assert m.byte(FLAG+16) and not m.byte(FLAG+12),(mode,kind,st["starts"])
   m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
   assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and m.u32(TIMER+0x540)==115
   results[str(mode)+"-"+kind]=True
print(results)
(LAB/"dynamic-faults.json").write_text(json.dumps(dict(model_only=True,hardware_tested=False,results=results),indent=2))