"""Reproduce expected 32-frame W92 completion with a latched fault bit. Offline only."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W92-ABBA-GATE-LAB'))
from abba import make,fresh_init
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,command
b,im,fn,_=make(54)
with Arm(im,layout=S.LAYOUT) as m:
 m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,19)
 for i in range(1,33):
  ref(m,st,fn,1,i);close=54 if (i-1)//8 in (0,3) else 56
  for t,e,n in ((46,48,2),(close,close+2,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1),(96,104,8)):
   trigger(m,fn['irq'],st,t)
   if n:complete(m,st,e,n)
  trigger(m,fn['irq'],st,106)
  if i<32:
   st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
 before=command(m,fn);m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);p=command(m,fn)
 result=dict(model_only=True,case='successful_32_frames',before=list(before[8:16]),final=list(p[8:16]),frames=int.from_bytes(p[16:20],'little'),histogram=list(p[28:44]),restored=sensor.reg==sensor.initial,ownership=m.byte(FLAG+2),period=m.u32(TIMER+0x540),old_host_idle=all(v==0 for v in p[8:15]))
 assert result['final']==[0,0,0,1,0,0,0,0] and result['frames']==32 and sum(result['histogram'][:8])==sum(result['histogram'][8:])==16
 assert result['restored'] and result['ownership']==0 and result['period']==115 and not result['old_host_idle']
 print(json.dumps(result,indent=2))
