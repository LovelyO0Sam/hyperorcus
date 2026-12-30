"""W97 in-memory trace of W96 first/second failure; no changed launch window."""
import sys,inspect
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W96-A-PRETRIGGER-LAB'))
import pretrigger96
from replay import Builder
import replay as r

def make(close=54):
 orig=Builder.code
 def patch(self,name,src):
  s=list(src)
  def sub(old,new):
   hits=[i for i in range(len(s)) if s[i:i+len(old)]==old];assert len(hits)==1,(name,old,hits)
   i=hits[0];s[i:i+len(old)]=new
  if name=='w16_split_timer_step':
   # Existing guard has already rejected. Preserve the signed value (or
   # sentinel) in the existing snapshot word before original cleanup.
   # Both failure paths still immediately run original abort/release.
   h=self.code('w97_failed_A_delta',['cmp r6,#1','bne out','ldr r1,[r4,#52]','cbnz r1,out','ssat r3,#8,r3','orr.w r0,r0,r3,lsl #24','str r0,[r4,#52]','out:','bx lr'])
   sub(['bhi near_stop','b after_near_stop','near_stop:','b stop','after_near_stop:'],['bhi failed_first_A','b after_near_stop','near_stop:','b stop','failed_first_A:','movw r0,#0x181',f'bl #{h:#x}','b stop','after_near_stop:'])
   sub(['bhi launch_cancel','ldr.w r2,[r5,#0x140]','cbnz r2,launch_cancel'],['bhi failed_launch_A','ldr.w r2,[r5,#0x140]','cbnz r2,launch_cancel'])
   sub(['launch_cancel:','movs r0,#0'],['failed_launch_A:','movw r0,#0x182',f'bl #{h:#x}','launch_cancel:','movs r0,#0'])
  if name=='w55_capture_delta':
   # Invalid compare remains unconditionally rejected. Saturated +127 is
   # explicitly shown as invalid compare OR saturated, never numeric evidence.
   sub(['invalid_a:','movs r3,#2','cmp r3,#1'],['invalid_a:','movs r3,#255','cmp r3,#1'])
  if name=='w16_group1_control':sub(['movs r0,#96','strb r0,[r4,#24]'],['movs r0,#97','strb r0,[r4,#24]'])
  return orig(self,name,s)
 Builder.code=patch
 try:return pretrigger96.make(close)
 finally:Builder.code=orig

def init(m,im,fn,mode=19):
 src=inspect.getsource(r.init).replace('==63','==97').replace('(1,11,13,15)','(1,11,13,15,17,19)')
 ns=dict(r.__dict__);exec(src,ns);return ns['init'](m,im,fn,mode)
