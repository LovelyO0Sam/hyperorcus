"""W92 offline early-fault discrimination; no physical device access."""
import sys,json
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W92-ABBA-GATE-LAB'))
from abba import make,fresh_init
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,command

def main():
 b,im,fn,_=make(54)
 results=[]
 for scenario in ['no_sof','late_first','late_second','late64','missing_first_end','missing_second_end']:
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,19)
   if scenario=='no_sof':
    for _ in range(16):
     m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
   else:
    ref(m,st,fn,1,1)
    if scenario=='late_first':trigger(m,fn['irq'],st,49)
    else:
     trigger(m,fn['irq'],st,46)
     if scenario=='missing_first_end':trigger(m,fn['irq'],st,54);complete(m,st,55,2)
     else:
      complete(m,st,48,2)
      if scenario=='late_second':trigger(m,fn['irq'],st,57)
      else:
       trigger(m,fn['irq'],st,54)
       if scenario=='missing_second_end':trigger(m,fn['irq'],st,64);complete(m,st,65,2)
       else:complete(m,st,56,2);trigger(m,fn['irq'],st,67)
   pre=command(m,fn);m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);p=command(m,fn)
   out=dict(case=scenario,pre=list(pre[8:16]),final=list(p[8:16]),frames=int.from_bytes(p[16:20],'little'),histogram=list(p[28:44]),started=list(st['starts']),restored=sensor.reg==sensor.initial,ownership=m.byte(FLAG+2),period=m.u32(TIMER+0x540))
   assert out['final']==[0,0,0,1,0,0,0,0] and out['frames']==0 and out['histogram']==[0]*16
   assert out['restored'] and out['ownership']==0 and out['period']==115
   results.append(out)
 assert {len(r['started']) for r in results}=={0,1,2}
 print(json.dumps(dict(model_only=True,physical_tested=False,results=results),indent=2))
if __name__=='__main__':main()
