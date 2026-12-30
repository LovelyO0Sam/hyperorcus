"""Bounded wired USB scheduling reference, not optical SensorLock.
No device access. Target timer ISR at 75 us after observed SOF.
"""
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
NOMINAL=115; LOCK_PERIOD=125; TARGET=75; MAX_TRIM=4; DEAD=2; LIMIT=16384; SAFE_COUNTER=60
def correction(age):
 if not isinstance(age,int) or not 0<=age<125:raise ValueError('untrusted SOF age')
 e=TARGET-age
 if e>62:e-=125
 if e<-62:e+=125
 delta=0 if abs(e)<=DEAD else max(-MAX_TRIM,min(MAX_TRIM,e))
 return LOCK_PERIOD+delta
@dataclass
class Controller:
 remaining:int=0
 owner:int=0
 state:str='off'
 def arm(self,*,wired,ready,ticks,shorts,cc,cc3_owned=False):
  if self.owner or self.remaining or not wired or not ready or ticks!=8 or shorts!=1 or cc!=NOMINAL or cc3_owned:return False
  self.remaining=LIMIT;self.state='armed';return True
 def stop(self):self.remaining=0
 def tick(self,*,wired,ready,ticks,shorts,cc,counter,age,coherent,cc3_owned=False):
  # No new claim if native profile or timer ownership changed.
  if self.owner and cc!=self.owner:
   self.remaining=self.owner=0;self.state='native_changed';return None
  if not wired or not ready or ticks!=8 or shorts!=1 or cc3_owned:
   self.remaining=0;self.state='native_mode';return None
  if not self.remaining and not self.owner:return None
  if not self.owner and cc!=NOMINAL:
   self.remaining=0;self.state='native_changed';return None
  if self.remaining and (not coherent or age is None or not 0<=age<125):self.remaining=0;self.state='stale'
  if self.remaining:self.remaining-=1
  if counter>=SAFE_COUNTER:
   self.state='late';return None
  if not self.remaining:
   if self.owner:
    self.owner=0;self.state='restored';return NOMINAL
   return None
  nxt=correction(age);self.owner=nxt;self.state='active';return nxt
def check():
 phase_cases=0;max_lock=0;maxerr=0
 for start,drift in product(range(125),(-0.4,-0.2,0,0.2,0.4)):
  c=Controller();assert c.arm(wired=True,ready=True,ticks=8,shorts=1,cc=115);phase=float(start);cc=115;periods=[]
  for i in range(100):
   cmd=c.tick(wired=True,ready=True,ticks=8,shorts=1,cc=cc,counter=8,age=int(phase)%125,coherent=True)
   if cmd is not None:cc=cmd
   assert 121<=cc<=129
   phase=(phase+cc-125+drift)%125;periods.append(cc)
   error=abs(((phase-TARGET+62.5)%125)-62.5)
   if i>=40:assert error<=4.5;maxerr=max(maxerr,error)
   if error<=4.5 and all(abs(p-125)<=4 for p in periods):max_lock=max(max_lock,i if i<25 else 25)
  c.stop();assert c.tick(wired=True,ready=True,ticks=8,shorts=1,cc=cc,counter=8,age=0,coherent=False)==115
  phase_cases+=1
 fault_cases=0
 for wired,ready,ticks,shorts,changed,late,coherent,cc3 in product((0,1),(0,1),(4,8),(0,1),(0,1),(0,1),(0,1),(0,1)):
  c=Controller();assert c.arm(wired=True,ready=True,ticks=8,shorts=1,cc=115)
  v=c.tick(wired=True,ready=True,ticks=8,shorts=1,cc=115,counter=5,age=40,coherent=True)
  assert v==129
  cmd=c.tick(wired=bool(wired),ready=bool(ready),ticks=ticks,shorts=shorts,cc=250 if changed else v,counter=60 if late else 5,age=40,coherent=bool(coherent),cc3_owned=bool(cc3))
  if changed or not wired or not ready or ticks!=8 or shorts!=1 or cc3 or late:assert cmd is None
  elif not coherent:assert cmd==115
  else:assert cmd==129
  fault_cases+=1
 c=Controller();assert not c.arm(wired=False,ready=True,ticks=8,shorts=1,cc=115)
 c=Controller();assert c.arm(wired=True,ready=True,ticks=8,shorts=1,cc=115)
 v=115
 for _ in range(LIMIT):
  x=c.tick(wired=True,ready=True,ticks=8,shorts=1,cc=v,counter=5,age=75,coherent=True)
  if x is not None:v=x
 assert v==115 and c.owner==0
 return dict(model_only=True,phase_cases=phase_cases,fault_cases=fault_cases,max_error_after_40_us=maxerr,target=TARGET,lease_ticks=LIMIT,physical_tested=False)
if __name__=='__main__':
 d=check();Path('model.json').write_text(json.dumps(d,indent=2));print(d)
