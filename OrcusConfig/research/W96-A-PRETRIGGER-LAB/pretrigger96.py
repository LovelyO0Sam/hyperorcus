"""W96 in-memory candidate: A interrupt scheduled earlier, original absolute launch window unchanged."""
import sys,inspect
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W93-FIRST-FAULT-LAB'))
import trace93
from replay import Builder
import replay as r

def make(close=54):
 orig=Builder.code
 def patch(self,name,src):
  s=list(src)
  def sub(old,new):
   hits=[i for i in range(len(s)) if s[i:i+len(old)]==old];assert len(hits)==1,(name,old,hits)
   i=hits[0];s[i:i+len(old)]=new
  if name=='w16_lab_timer_arm':
   # Preserve >=3-tick arming lead; the target compare event is now 41.
   sub(['cmp r3,#43','bhs no'],['cmp r3,#38','bhs no'])
   sub(['movs r3,#46','str.w r3,[r2,#0x544]'],['movs r3,#41','str.w r3,[r2,#0x544]'])
  if name=='w16_split_timer_step':
   # Initial/rollover compare validation use the pretrigger; all actual
   # sensor/SPI targets remain unchanged in the shared capture helper.
   sub(['movs r7,#46','movs r6,#1'],['movs r7,#41','movs r6,#1'])
   sub(['.byte 46,54,91,96,106,64,74,84'],['.byte 41,54,91,96,106,64,74,84'])
  if name=='w55_capture_delta':
   # Stage A both capture checks accept the ORIGINAL 46..47 absolute ticks.
   # Any changed compare in A fails, even if capture equals the wrong target.
   # Other stages use the same previous subtract and unsigned <=1 guard.
   sub(['ldr.w r2,[r5,#0x544]','subs r3,r3,r2','cmp r3,#1','bx lr'],['ldr.w r2,[r5,#0x544]','cmp r6,#1','bne original_target','cmp r2,#41','bne invalid_a','adds r2,#5','original_target:','subs r3,r3,r2','cmp r3,#1','bx lr','invalid_a:','movs r3,#2','cmp r3,#1','bx lr'])
  if name=='w16_group1_control':sub(['movs r0,#93','strb r0,[r4,#24]'],['movs r0,#96','strb r0,[r4,#24]'])
  return orig(self,name,s)
 Builder.code=patch
 try:return trace93.make(close)
 finally:Builder.code=orig

def init(m,im,fn,mode=19):
 src=inspect.getsource(r.init).replace('==63','==96').replace('(1,11,13,15)','(1,11,13,15,17,19)')
 ns=dict(r.__dict__);exec(src,ns);return ns['init'](m,im,fn,mode)
