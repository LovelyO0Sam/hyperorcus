"""W98 actual Thumb instruction trace at software guard, native START, and next compare.
Synthetic timestamps only, not real microseconds; no hardware access.
"""
import ctypes,json,sys
from pathlib import Path
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W98-A-SPLIT-PREFLIGHT-LAB'))
from split98 import make,init,r
from replay import S,Arm,FLAG,TIMER,ref,complete,command
from minimal_build_replay import setup,spi,motion
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
b,im,fn,_=make();out=[]
# Complete first guarded A only under synthetic valid or rearm-late conditions.
for close,pre,final,third in ((54,43,46,50),(54,44,47,52),(54,43,46,53),(56,43,46,54),(56,43,46,55)):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,15 if close==54 else 17);ref(m,st,fn,1,1)
  trace=[];events=[];captures=[]
  def ins(u,a,z,d):trace.append(a)
  def watch(u,a,p,z,v,d):
   if p==TIMER+0x48 and v==1:
    idx=len(captures);t=(pre,final,third)[min(idx,2)];captures.append(t);m.put32(TIMER+0x548,t)
    events.append(dict(event='software_capture',slot=idx+1,t=t,insn=len(trace),pc=hex(trace[-1])))
   elif p==spi and v==1:events.append(dict(event='native_start_store',insn=len(trace),pc=hex(trace[-1])))
   elif p==TIMER+0x544:events.append(dict(event='compare_store',value=v,insn=len(trace),pc=hex(trace[-1])))
  h=m.uc.hook_add(UC_HOOK_CODE,ins);j=m.uc.hook_add(UC_HOOK_MEM_WRITE,watch)
  r.trigger(m,fn['irq'],st,final)
  m.uc.hook_del(h);m.uc.hook_del(j)
  assert len(captures)==3 and st['starts']==['c041']
  starts=[e for e in events if e['event']=='native_start_store'];assert len(starts)==1
  assert events[1]['slot']==2
  slot2=next(e for e in events if e.get('slot')==2);slot3=next(e for e in events if e.get('slot')==3)
  assert slot2['insn']<starts[0]['insn']<slot3['insn']
  fault=bool(m.byte(FLAG+16));assert fault==(third>=close-1)
  out.append(dict(close=close,preflight=pre,final_guard=final,rearm_capture=third,accepted_native_start=True,abort=fault,software_guard_to_START_instructions=starts[0]['insn']-slot2['insn'],START_to_rearm_capture_instructions=slot3['insn']-starts[0]['insn'],events=events))
  complete(m,st,third+1,2)
  if not fault:command(m,fn,0)
  m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
  assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
# Compare actual native paths as separate modeled instruction counts, no time extrapolation.
native=[]
for role,cmd,n in [('stock6',0x16,6),('W98-normal6',0x16,6),('W98-A',0x41c0,1),('W98-B',0x40c0,1)]:
 image=b.image if role=='stock6' else im
 with Arm(image,layout=S.LAYOUT) as m:
  setup(m,init=True);assert m.run(0xe06d820)==1
  if role in ('W98-A','W98-B'):
   m.uc.mem_write(FLAG,bytes([1]));m.uc.mem_write(FLAG+56,b'\0');m.uc.mem_write(motion.TRANSPORT,b'\0')
  tr=[];start=[]
  m.uc.hook_add(UC_HOOK_CODE,lambda u,a,z,d:tr.append(a))
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:start.append(len(tr)) if p==spi and v==1 else None)
  assert m.run(0xe06dc34,cmd,n)==1 and len(start)==1
  got=bytes(m.uc.mem_read(m.u32(spi+0x73c),m.u32(spi+0x740))).hex()
  assert got.startswith({'stock6':'16','W98-normal6':'16','W98-A':'c041','W98-B':'c040'}[role]),(role,got)
  native.append(dict(role=role,transaction_bytes=m.u32(spi+0x740),instruction_count_entry_to_START=start[0],tx=got))
print(json.dumps(dict(model_only=True,hardware_tested=False,synthetic_captures=True,stage_cases=out,native_paths=native),indent=2))
