"""Synthetic capture delta signs, saturation, unchanged valid window. Offline."""
import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from delta95 import make,init
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,command
b,im,fn,_=make(); cases=[]
def recover(m,st,sensor):
 m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker']);p=command(m,fn)
 assert sensor.reg==sensor.initial and m.byte(FLAG+2)==0 and m.u32(TIMER+0x540)==115
 return p
for t in (0,1,30,44,45,46,47,48,49,60,100,125,173,200,0xffffffff):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1)
  trigger(m,fn['irq'],st,t)
  raw=(t-46)&0xffffffff;delta=raw if raw<2**31 else raw-2**32
  if delta in (0,1):
   assert st['starts']==['c041'] and m.byte(FLAG+16)==0
   complete(m,st,48,2);assert command(m,fn,0)[0]==0xa0;p=recover(m,st,sensor)
   assert p[20]!=129;cases.append(dict(capture=t,delta=delta,allowed=True,started=st['starts']));continue
  assert not st['starts'] and m.byte(FLAG+16)==1
  p=recover(m,st,sensor);trace=list(p[20:24]);signed=trace[3] if trace[3]<128 else trace[3]-256
  assert trace[:3]==[129,1,0] and signed==max(-128,min(127,delta)) and int.from_bytes(p[16:20],'little')==0
  assert command(m,fn,0)[0]==0xa0 and list(command(m,fn)[20:24])==trace
  cases.append(dict(capture=t,delta=delta,allowed=False,trace=trace,stored_delta=signed,started=st['starts']))
# W93 diagnostic for a later stage stays intact; no A marker.
with Arm(im,layout=S.LAYOUT) as m:
 m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1);trigger(m,fn['irq'],st,46);complete(m,st,48,2);trigger(m,fn['irq'],st,57);p=recover(m,st,sensor);assert list(p[20:24])==[1,2,1,0]
# Existing trace cannot be replaced even by an injected late A event.
with Arm(im,layout=S.LAYOUT) as m:
 m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1);m.put32(FLAG+52,0x12345678);trigger(m,fn['irq'],st,49);p=recover(m,st,sensor);assert int.from_bytes(p[20:24],'little')==0x12345678
print(json.dumps(dict(model_only=True,physical_tested=False,results=cases,late_B_preserved=True,existing_trace_preserved=True,remaining_pool=sum(z-a for a,z in b.pools)),indent=2))
