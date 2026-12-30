"""W94 source-specific abort reason; in-memory only; no hardware access."""
import sys,inspect
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W93-FIRST-FAULT-LAB'))
import trace93
from replay import Builder
import replay as r

def make(close=54):
 orig=Builder.code;origins={}
 def patch(self,name,source):
  s=list(source)
  def sub(old,new):
   hits=[i for i in range(len(s)) if s[i:i+len(old)]==old];assert len(hits)==1,(name,old,hits)
   i=hits[0];s[i:i+len(old)]=new
  if name=='w16_split_timer_step':
   # First existing snapshot must already be present; reason in unused nibble
   # of expected-byte field (expected length is <=8). No hardware reads.
   h=self.code('w94_origin',['.hword 0xf3ef,0x8310','cpsid i','ldr r1,[r4,#52]','uxtb r2,r1','cmp r2,#1','bne done','lsrs r2,r1,#28','cbnz r2,done','orr.w r1,r1,r0,lsl #28','str r1,[r4,#52]','done:','.hword 0xf383,0x8810','bx lr'])
   origins['helper']=h
   sub(['bhi near_stop','b after_near_stop','near_stop:','b stop','after_near_stop:'],['bhi late_compare_reason','b after_near_stop','near_stop:','movs r0,#1','b trace_stop','late_compare_reason:','movs r0,#2','b trace_stop','after_near_stop:'])
   sub(['failed_start:','movs r0,#0','strb r0,[r4,#15]','b stop'],['failed_start:','movs r0,#0','strb r0,[r4,#15]','movs r0,#3','b trace_stop'])
   i=s.index('stop:');assert s[i+1].startswith('bl #') and s[i+2].startswith('bl #') and s[i+3]=='out:'
   s[i:i+4]=['stop:','movs r0,#6','trace_stop:','mov r8,r0',s[i+1],s[i+2],'mov r0,r8',f'bl #{h:#x}','out:']
  if name in ('w16_sof_observe','w16_sof_cc0_boundary'):
   i=s.index('fault:');j=s.index('out:',i);assert s[j-1].startswith('bl #')
   s[j:j]=['movs r0,#4' if name=='w16_sof_observe' else 'movs r0,#5',f"bl #{origins['helper']:#x}"]
  if name=='w16_group1_control':sub(['movs r0,#93','strb r0,[r4,#24]'],['movs r0,#94','strb r0,[r4,#24]'])
  return orig(self,name,s)
 Builder.code=patch
 try:return trace93.make(close)
 finally:Builder.code=orig

def init(m,im,fn,mode=19):
 src=inspect.getsource(r.init).replace('==63','==94').replace('(1,11,13,15)','(1,11,13,15,17,19)')
 ns=dict(r.__dict__);exec(src,ns);return ns['init'](m,im,fn,mode)


