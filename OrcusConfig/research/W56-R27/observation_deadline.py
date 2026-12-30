"""Native Thumb P0.08 observation timing; mocked GPIO and timer only.""" 
from sof_preempt_guard import *
from unicorn import UC_HOOK_MEM_READ

def trial(candidate,runner,mode,stage,delay,kind,mask=0):
 b,im,fn,_=candidate
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
  bits,post,streak,budget={'direction':(4,1,7,2),'center':(6,1,15,4),'flat':(0,0,240,2),'sense':(0,1,0,0)}[kind]
  if mode>=13:byte(m,FLAG+89,streak);byte(m,FLAG+90,(budget<<5)|26)
  m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  active=[0];seen=[]
  def hook(u,access,a,n,v,x):
   if active[0]==stage:
    st['now']=stage+delay
    m.put32(0x5f93800c,lv<<8);seen.append(st['now'])
  m.uc.hook_add(UC_HOOK_MEM_READ,hook,begin=0x5f93800c,end=0x5f93800c)
  times=[(46,48,2),(50,52,2),(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)] if mode>=13 else [(46,48,2),(50,52,2),(91,92,1),(96,104,8),(106,0,0)]
  for t,e,n in times:
   active[0]=t;lv={56:bits>>2,74:(bits>>1)&1,84:bits&1,91:0,106:post}.get(t,0)
   # Nominal polarity differs from the wrong-time read.
   m.put32(0x5f93800c,(lv^(t==stage and delay>=2))<<8);trigger(m,fn['irq'],st,t)
   if n:complete(m,st,e,n)
  assert seen==[stage+delay] and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask,(mode,stage,kind,seen)
  return dict(fault=m.byte(FLAG+16),own=m.byte(FLAG+12),bits=m.byte(FLAG+88),streak=m.byte(FLAG+89),budget=m.byte(FLAG+90)>>5,
              vote=m.byte(FLAG+91),probe=m.byte(FLAG+94),sample=len(st['samples']),histogram=bytes(m.uc.mem_read(FLAG+88,8)))

def check(new):
 oldpath=HERE.parent/'W44-R27';old=load('w44_observation_old',oldpath/'mouse23.py').mouse();oldinit=load('w44_observation_replay',oldpath/'replay.py').init
 counts=dict(old_false_vote=0,new_late_rejected=0,new_valid_votes=0,new_center_budget_retained=0,new_flatline_not_counted=0,new_sense_skipped=0,new_sense_valid=0)
 for mode in (13,15):
  for t in (74,84,106):
   got=trial(old,oldinit,mode,t,3,'direction');assert not got['fault'] and got['sample']==1 and got['bits']==4
   assert got['probe']==1 if mode==13 else got['vote']==26
   counts['old_false_vote']+=1
   for mask in (0,1):
    for delay in (0,1,2,3,5):
     got=trial(new,init,mode,t,delay,'direction',mask)
     assert not got['fault'] and got['own']==1 and got['sample']==1,(mode,t,delay,mask,got)
     if delay<=1:
      assert got['bits']==4 and (got['probe']==1 if mode==13 else got['vote']==26)
      counts['new_valid_votes']+=1
     else:
      assert got['bits']>7 and got['streak']==0 and got['budget']==2 and got['vote']==25 and got['probe']==0
      counts['new_late_rejected']+=1
 for t,mask,kind in itertools.product((74,84,106),(0,1),('center','flat')):
  got=trial(new,init,15,t,3,kind,mask)
  assert not got['fault'] and got['own']==1 and got['sample']==1 and got['streak']==0 and got['vote']==25
  if kind=='center':
   assert got['budget']==4;counts['new_center_budget_retained']+=1
  else:
   assert got['budget']==2;counts['new_flatline_not_counted']+=1
 for mode,mask,delay in itertools.product((11,12),(0,1),(0,1,3)):
  got=trial(new,init,mode,106,delay,'sense',mask)
  assert not got['fault'] and got['own']==1 and got['sample']==1
  assert got['histogram']==(bytes(8) if delay>=2 else bytes([0,0,1,0,0,0,0,0]))
  counts['new_sense_skipped' if delay>=2 else 'new_sense_valid']+=1
 return dict(**counts,physical_gpio_or_latency_measured=False,invalid_observation_not_a_transport_failure=True)
if __name__=='__main__':print(check(mouse()))
