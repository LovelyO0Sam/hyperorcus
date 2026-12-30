"""Distinguish late rearm from period-pending publication without hardware."""
import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from split98 import make,init,r
from replay import S,Arm,FLAG,TIMER,ref,complete,command
from unicorn import UC_HOOK_MEM_WRITE
b,im,fn,_=make()
out=[]
for case in ('cc0_after_second','cc0_before_publish','clean_control'):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1);calls=[]
  def hook(u,a,p,z,v,d):
   if v==1:
    calls.append(1);m.put32(TIMER+0x548,(43,46,50)[min(len(calls)-1,2)])
    if (case=='cc0_after_second' and len(calls)==2) or (case=='cc0_before_publish' and len(calls)==3):
     m.put32(TIMER+0x140,1)
  h=m.uc.hook_add(UC_HOOK_MEM_WRITE,hook,begin=TIMER+0x48,end=TIMER+0x48)
  r.trigger(m,fn['irq'],st,46);m.uc.hook_del(h)
  p=command(m,fn);trace=list(p[20:24]);fault=bool(m.byte(FLAG+16))
  if case=='cc0_after_second':assert trace==[1,1,0,0] and not st['starts'] and fault
  elif case=='cc0_before_publish':assert trace==[1,1,0,1] and st['starts']==['c041'] and fault
  else:assert trace==[0]*4 and st['starts']==['c041'] and not fault
  m.put32(TIMER+0x140,0)
  if st['starts']:complete(m,st,51,2)
  if not fault:command(m,fn,0)
  m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
  assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
  out.append(dict(case=case,captures=len(calls),trace=trace,modeled_spi_start=bool(st['starts']),restored=True))
print(json.dumps(dict(model_only=True,actual_snapshot=[1,1,0,1],cases=out),indent=2))
