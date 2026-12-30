"""Compare original/candidate first frame failure and new session reset. Offline."""
import json,sys
from pathlib import Path
LAB=Path(__file__).resolve().parent
from split98 import make,init,trigger,r; from dual97 import pretrigger96
trace93=pretrigger96.trace93
abba=trace93.abba
from replay import S,Arm,FLAG,TIMER,ref,complete,command,stop

def finish(m,st,fn,sensor):
 m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);p=command(m,fn)
 assert sensor.reg==sensor.initial and m.byte(FLAG+2)==0 and m.u32(TIMER+0x540)==115
 return p

def one_frame(m,st,fn,i=1):
 ref(m,st,fn,1,i);close=54 if (i-1)//8 in (0,3) else 56
 for t,e,n in ((46,48,2),(close,close+2,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1),(96,104,8)):
  trigger(m,fn['irq'],st,t)
  if n:complete(m,st,e,n)
 trigger(m,fn['irq'],st,106)

def setup(im,fn,m,initializer):
 m.uc.mem_map(0x5f938000,4096);return initializer(m,im,fn,19)

def main():
 b,im,fn,_=make();out=[]
 for scenario in ['no_sof','late_first','late_second','late64','missing_first_end','missing_second_end']:
  with Arm(im,layout=S.LAYOUT) as m:
   st,sensor=setup(im,fn,m,init)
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
   p=finish(m,st,fn,sensor)
   assert list(p[8:16])==[0,0,0,1,0,0,0,0] and int.from_bytes(p[16:20],'little')==0 and not any(p[28:44])
   trace=list(p[20:24]);assert any(trace)
   assert command(m,fn,0)[0]==0xa0 and list(command(m,fn)[20:24])==trace
   out.append(dict(case=scenario,trace=trace,started=st['starts'],restored_model=True))
 # A and B late vs missing completion must each be distinguishable.
 assert len({tuple(c['trace']) for c in out})==6,out
 reset=[]
 for label,cand,initializer in [('original',abba.make(54),abba.fresh_init),('candidate',(b,im,fn,None),init)]:
  _,image,func,_=cand
  with Arm(image,layout=S.LAYOUT) as m:
   st,sensor=setup(image,func,m,initializer);one_frame(m,st,func);stop(m,func,sensor)
   prior=command(m,func);assert int.from_bytes(prior[16:20],'little')==1
   assert command(m,func,19)[0]==0xa0;m.run(func['worker']);p=command(m,func)
   frames=int.from_bytes(p[16:20],'little');trace=list(p[20:24])
   assert frames==(1 if label=='original' else 0)
   if label=='candidate':assert trace==[0]*4
   reset.append(dict(label=label,prior_frames=1,restart_frames=frames,restart_trace=trace))
 # Full candidate run; budget and restore behavior unchanged.
 with Arm(im,layout=S.LAYOUT) as m:
  st,sensor=setup(im,fn,m,init)
  for i in range(1,33):
   one_frame(m,st,fn,i)
   if i<32:
    st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
  p=finish(m,st,fn,sensor);assert int.from_bytes(p[16:20],'little')==32 and sum(p[28:36])==sum(p[36:44])==16
  budget=dict(completed_frames=32,trace=list(p[20:24]),histogram=list(p[28:44]),restored_model=True)
 print(json.dumps(dict(model_only=True,physical_tested=False,firmware_generated=False,early=out,reset=reset,budget=budget,remaining_pool=sum(z-a for a,z in b.pools)),indent=2))
if __name__=='__main__':main()



