"""Native synthetic proof of unchanged absolute A gate and second-check safety."""
import ctypes,json,itertools
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from pretrigger96 import make,init
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,command
from unicorn import UC_HOOK_MEM_WRITE
b,im,fn,_=make();results=[]
def setup(m):
 m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1);assert m.u32(TIMER+0x544)==41;return st,sensor
def restore(m,sensor):
 m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);assert sensor.reg==sensor.initial and m.byte(FLAG+2)==0 and m.u32(TIMER+0x540)==115
for first,second in itertools.product((41,42,44,45,46,47,48,49,51),(45,46,47,48)):
 with Arm(im,layout=S.LAYOUT) as m:
  st,sensor=setup(m);calls=[]
  def hook(u,a,p,z,v,d):
   if v==1:
    calls.append(1);m.put32(TIMER+0x548,first if len(calls)==1 else second)
  h=m.uc.hook_add(UC_HOOK_MEM_WRITE,hook,begin=TIMER+0x48,end=TIMER+0x48)
  trigger(m,fn['irq'],st,first);m.uc.hook_del(h)
  ok=first in (46,47) and second in (46,47)
  assert (st['starts']==['c041'])==ok,(first,second,calls,st['starts'])
  if ok:complete(m,st,49,2);command(m,fn,0)
  else:assert m.byte(FLAG+16)
  restore(m,sensor);results.append(dict(first=first,second=second,accepted=ok,started=len(st['starts']),capture_calls=len(calls)))
# Corrupted compare or pending CC0 at the second gate must still reject.
for case in ('compare_changed','cc0_pending'):
 with Arm(im,layout=S.LAYOUT) as m:
  st,sensor=setup(m);calls=[]
  def hook(u,a,p,z,v,d):
   if v==1:
    calls.append(1);m.put32(TIMER+0x548,46)
    if len(calls)==2:
     if case=='compare_changed':m.put32(TIMER+0x544,42)
     else:m.put32(TIMER+0x140,1)
  h=m.uc.hook_add(UC_HOOK_MEM_WRITE,hook,begin=TIMER+0x48,end=TIMER+0x48);trigger(m,fn['irq'],st,46);m.uc.hook_del(h)
  assert not st['starts'] and m.byte(FLAG+16);restore(m,sensor)
print(json.dumps(dict(model_only=True,physical_tested=False,initial_compare=41,target_window=[46,47],cases=results,accepted=sum(x['accepted'] for x in results),second_guard_faults=2,remaining_pool=sum(z-a for a,z in b.pools)),indent=2))
