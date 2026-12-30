"""W98 abort snapshot localization; native instructions/emulator only, no hardware."""
import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from split98 import make,init,r
from replay import S,Arm,FLAG,TIMER,ref,complete,command
from unicorn import UC_HOOK_MEM_WRITE
b,im,fn,_=make()
out=[]
for third in (48,50,52,53,54,55,56):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1)
  calls=[]
  def hook(u,a,p,z,v,d):
   if v==1:
    calls.append(1);m.put32(TIMER+0x548,(43,46,third)[min(len(calls)-1,2)])
  h=m.uc.hook_add(UC_HOOK_MEM_WRITE,hook,begin=TIMER+0x48,end=TIMER+0x48)
  r.trigger(m,fn['irq'],st,46);m.uc.hook_del(h)
  # Both launch guard captures pass. Third capture is rearm time.
  assert len(calls)==3 and st['starts']==['c041']
  before=command(m,fn)
  trace=list(before[20:24]);fault=bool(m.byte(FLAG+16))
  assert fault==(third>=53),(third,trace)
  assert trace==([1,1,0,1] if fault else [0,0,0,0]),(third,trace)
  # Complete the emulated in-flight transfer before recovery.
  complete(m,st,third+1,2)
  if not fault:command(m,fn,0)
  m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
  assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and m.u32(TIMER+0x540)==115
  p=command(m,fn)
  if fault: assert list(p[20:24])==trace
  out.append(dict(preflight=43,launch_capture=46,rearm_capture=third,modeled_spi_start=True,fault=fault,trace=trace,restored=True))
print(json.dumps(dict(model_only=True,physical_tested=False,actual_snapshot=[1,1,0,1],matches=[x['rearm_capture'] for x in out if x['trace']==[1,1,0,1]],cases=out),indent=2))
