"""W98 offline-only candidate: A compare and preflight earlier, final absolute guard unchanged."""
import sys,inspect
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W97-A-DUAL-GUARD-TRACE-LAB'))
import dual97
from replay import Builder
import replay as r
from unicorn import UC_HOOK_MEM_WRITE

def make(close=54):
 orig=Builder.code
 def patch(self,name,src):
  s=list(src)
  def sub(old,new):
   hits=[i for i in range(len(s)) if s[i:i+len(old)]==old];assert len(hits)==1,(name,old,hits)
   i=hits[0];s[i:i+len(old)]=new
  if name=='w16_lab_timer_arm':
   sub(['cmp r3,#38','bhs no'],['cmp r3,#35','bhs no'])
   sub(['movs r3,#41','str.w r3,[r2,#0x544]'],['movs r3,#38','str.w r3,[r2,#0x544]'])
  if name=='w16_split_timer_step':
   sub(['movs r7,#41','movs r6,#1'],['movs r7,#38','movs r6,#1'])
   sub(['.byte 41,54,91,96,106,64,74,84'],['.byte 38,54,91,96,106,64,74,84'])
   i=s.index('failed_first_A:');assert s[i+1]=='movw r0,#0x181' and s[i+2].startswith('bl #') and s[i+3:i+5]==['b stop','after_near_stop:']
   del s[i:i+4]
   sub(['bhi failed_first_A'],['cmp r6,#1','it eq','addeq r3,#3','cmp r3,#1','bhi near_stop'])
  if name=='w55_capture_delta':
   sub(['cmp r2,#41'],['cmp r2,#38'])
   sub(['adds r2,#5'],['adds r2,#8'])
  if name=='w16_group1_control':
   sub(['movs r0,#97','strb r0,[r4,#24]'],['movs r0,#98','strb r0,[r4,#24]'])
  return orig(self,name,s)
 Builder.code=patch
 try:return dual97.make(close)
 finally:Builder.code=orig

def init(m,im,fn,mode=19):
 src=inspect.getsource(r.init).replace('==63','==98').replace('(1,11,13,15)','(1,11,13,15,17,19)')
 ns=dict(r.__dict__);exec(src,ns);return ns['init'](m,im,fn,mode)

def trigger(m,irq,st,t):
 # Explicit simulated captures: preflight occurs 3 ticks before launch.
 # Fault-injection tests can instead use the unmodified original trigger.
 if m.u32(r.TIMER+0x544)!=38:
  return r.trigger(m,irq,st,t)
 calls=[]
 def hook(u,a,p,z,v,d):
  if v==1:
   calls.append(1);m.put32(r.TIMER+0x548,t-3 if len(calls)==1 else t)
 h=m.uc.hook_add(UC_HOOK_MEM_WRITE,hook,begin=r.TIMER+0x48,end=r.TIMER+0x48)
 try:return r.trigger(m,irq,st,t)
 finally:m.uc.hook_del(h)

