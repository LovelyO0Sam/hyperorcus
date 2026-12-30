"""W93 in-memory diagnostic candidate: reuse existing abort-report word only.
No new hardware permissions, no device access, no flashable output.
"""
from pathlib import Path
import sys,inspect
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W92-ABBA-GATE-LAB'))
import abba
from replay import Builder
import replay as r

def make(close=54):
 orig=Builder.code
 def patch(self,name,source):
  s=list(source)
  def replace(old,new):
   hits=[i for i in range(len(s)) if s[i:i+len(old)]==old]
   assert len(hits)==1,(name,old,hits)
   i=hits[0];s[i:i+len(old)]=new
  if name=='w16_request_mode':
   # Entire existing per-session diagnostics block, including count and trace.
   replace(['movs r2,#56','clear_phase:'],['movs r2,#48','clear_phase:'])
  if name=='w16_lab_timer_abort':
   # Existing word 52 used only for abort count and status. Save owner, stage,
   # transfer completion and expected length before original abort clears them.
   replace(['ldr r1,[r0,#52]','adds r1,#1','str r1,[r0,#52]'],[])
   replace(['str.w r1,[r2,#0x544]','strb r1,[r0,#12]'],['str.w r1,[r2,#0x544]','ldr r1,[r0,#52]','cbnz r1,keep_trace','ldr r1,[r0,#12]','str r1,[r0,#52]','keep_trace:','movs r1,#0','strb r1,[r0,#12]'])
  if name=='w16_acquire_watchdog':
   # Watchdog may run before ownership exists. Keep a distinct sentinel;
   # never overwrite a trace already captured by the abort path.
   replace(['cmp r1,#16','blo out','movs r1,#1','strb r1,[r0,#16]'],['cmp r1,#16','blo out','movs r1,#1','strb r1,[r0,#16]','ldr r1,[r0,#52]','cbnz r1,out','movs r1,#255','str r1,[r0,#52]'])
  if name=='w16_group1_control':
   replace(['movs r0,#92','strb r0,[r4,#24]'],['movs r0,#93','strb r0,[r4,#24]'])
  return orig(self,name,s)
 Builder.code=patch
 try:return abba.make(close)
 finally:Builder.code=orig

def init(m,im,fn,mode=19):
 src=inspect.getsource(r.init).replace('==63','==93').replace('(1,11,13,15)','(1,11,13,15,17,19)')
 ns=dict(r.__dict__);exec(src,ns);return ns['init'](m,im,fn,mode)

