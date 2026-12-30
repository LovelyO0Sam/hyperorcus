"""Actual Thumb start deadline, owned DMA prefill, and preemption fault replay."""
from replay import *
from split_timer_replay import tx,rx,spi,BUSY
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import importlib.util

def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x);return x

def trial(cand,runner,mode,case):
 b,im,fn,_=cand;loc=next(x for x in b.allocations if x['name']=='w16_split_data_resume');start=int(loc['address'],16);end=start+loc['bytes']-1
 with Arm(im,layout=S.LAYOUT) as m:
  if mode>=11:m.uc.mem_map(0x5f938000,4096)
  st,sensor=runner.init(m,im,fn,mode);runner.ref(m,st,fn,1 if mode%2 else 3,1)
  steps=[(46,48,2),(50,52,2),(91,92,1)]
  if mode>=13:steps=steps[:2]+[(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0)]+steps[2:]
  for t,e,n in steps:
   trigger(m,fn['irq'],st,t)
   if n:complete(m,st,e,n)
  prefix=len(st['starts']);pre=bytes(m.uc.mem_read(tx+4,8))
  assert m.byte(BUSY)==1 and m.run(0xe06dc34,0x16,6)==0 and len(st['starts'])==prefix
  assert bytes(m.uc.mem_read(tx+4,8))==pre
  ins=[0];total=[0];launch=[];whole=[];writes=[]
  m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,x:ins.__setitem__(0,ins[0]+1),begin=start,end=end)
  m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,x:total.__setitem__(0,total[0]+1))
  def launched_hook(u,x,p,n,v,d):
   if v==1:launch.append(ins[0]);whole.append(total[0])
  m.uc.hook_add(UC_HOOK_MEM_WRITE,launched_hook,begin=spi,end=spi)
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,x,p,n,v,d:writes.append((p,n,v)),begin=tx,end=tx+11)
  def inject(u,a,p,n,v,x):
   if v!=8:return
   if isinstance(case,int):st['now']=case
   elif case=='period':m.put32(TIMER+0x140,1)
   elif case=='transport':byte(m,motion.TRANSPORT,0 if mode%2==0 else 1)
   elif case=='fault':byte(m,FLAG+16,1)
  m.uc.hook_add(UC_HOOK_MEM_WRITE,inject,begin=spi+0x740,end=spi+0x740)
  trigger(m,fn['irq'],st,96)
  launched=len(st['starts'])==prefix+1
  assert launched==bool(launch)
  if launched:
   assert st['starts'][-1]=='ff'*8
  outcome=dict(launched=launched,before_start=launch,irq_to_start=whole,tx_dummy_writes=len(writes),fault=bool(m.byte(FLAG+16)),prefilled=pre==b'\xff'*8)
  if runner is sys.modules['replay']:
   expected=case in (96,97)
   assert launched==expected and outcome['fault']!=expected,(mode,case,outcome)
   assert outcome['prefilled'] and not writes
   if expected:
    complete(m,st,104,8);trigger(m,fn['irq'],st,106);assert len(st['samples'])==1
    runner.stop(m,fn,sensor)
   else:
    assert not m.byte(BUSY) and not st['samples']
    if case=='transport':byte(m,motion.TRANSPORT,0 if mode%2 else 1)
    m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
    assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
  return outcome

def check(candidate):
 oldpath=HERE.parent/'W31-R25';old=load('old_w31_mouse',oldpath/'mouse23.py').mouse();rp=load('old_w31_replay',oldpath/'replay.py')
 oldlate=trial(old,rp,1,99);assert oldlate['launched'] and not oldlate['fault']
 normal=[];cases=0
 for mode in (1,11,12,13,14,15,16):
  baseline=trial(old,rp,mode,96);assert baseline['launched'] and baseline['tx_dummy_writes']==2
  for case in (96,97,98,99,105,126,'period','transport','fault'):
   got=trial(candidate,sys.modules['replay'],mode,case)
   if case==96:normal.append({'mode':mode,'W31_instructions_to_start':baseline['before_start'][0],'W33_instructions_to_start':got['before_start'][0],'W31_IRQ_to_start':baseline['irq_to_start'][0],'W33_IRQ_to_start':got['irq_to_start'][0],'old_dummy_writes':2,'new_dummy_writes':0})
   cases+=1
 return dict(old_99us_starts=True,new_cases=cases,normal=normal,late_or_invalid_start_rejected=cases-14,recovered=True,no_physical_latency_measured=True,remaining_cpu_irq_tail_not_hardware_trigger=True)
if __name__=='__main__':print(check(mouse()))
