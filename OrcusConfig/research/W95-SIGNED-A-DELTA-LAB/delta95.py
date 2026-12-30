"""W95: in-memory signed first A compare delta, no new hardware reads or changed gates."""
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
  if name=='w16_split_timer_step':
   i=s.index('stop:');abort,release=s[i+1:i+3]
   # Original gate predicate remains identical; preserve the captured signed
   # delta in a callee-saved register and original first-trace word in r8.
   # Annotate only the exact initial A snapshot [1,1,0,0], after shutdown.
   # Other abort snapshots retain their original W93 meaning unchanged.
   sub(['bhi near_stop','b after_near_stop','near_stop:','b stop','after_near_stop:'],['bhi late_delta','b after_near_stop','near_stop:','b stop','late_delta:','mov r7,r3','ldr.w r8,[r4,#52]',abort,release,'cmp r8,#0','bne.w out','ldr r0,[r4,#52]','movw r1,#0x101','cmp r0,r1','bne.w out','ssat r7,#8,r7','orr r0,r0,#0x80','orr.w r0,r0,r7,lsl #24','str r0,[r4,#52]','b.w out','after_near_stop:'])
  if name=='w16_group1_control':sub(['movs r0,#93','strb r0,[r4,#24]'],['movs r0,#95','strb r0,[r4,#24]'])
  return orig(self,name,s)
 Builder.code=patch
 try:return trace93.make(close)
 finally:Builder.code=orig

def init(m,im,fn,mode=19):
 src=inspect.getsource(r.init).replace('==63','==95').replace('(1,11,13,15)','(1,11,13,15,17,19)')
 ns=dict(r.__dict__);exec(src,ns);return ns['init'](m,im,fn,mode)
