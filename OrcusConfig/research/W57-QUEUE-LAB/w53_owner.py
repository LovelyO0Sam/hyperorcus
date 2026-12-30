"""Offline native comparison publication gate; no device backend."""
from replay import *
def check(c):
 b,im,fn,_=c
 from start_deadline import load
 old=load("w52_old_gate",HERE.parent/"W52-R27"/"mouse23.py").mouse()
 result={}
 for name,cand in (("W52",old),("W53",c)):
  bb,ii,ff,_=cand
  counts=dict(rejected=0,published=0,false_success=0)
  for owner in (0,1,2,255):
   for fault in (0,1):
    for pending in (0,1):
     with Arm(ii,layout=S.LAYOUT) as m:
      m.uc.mem_map(TIMER,4096)
      byte(m,FLAG+12,owner);byte(m,FLAG+16,fault)
      byte(m,FLAG+13,3)
      m.put32(TIMER+0x140,pending);m.put32(TIMER+0x544,74)
      for reg,val in (("r4",FLAG),("r5",TIMER),("r6",4),("r7",84)):m.setreg(reg,val)
      m.run(bb.symbols["w41_publish_compare"])
      err=m.reg("r1");published=m.u32(TIMER+0x544)==84
      expected=owner==1 and not fault and not pending
      counts["published"]+=int(published);counts["rejected"]+=int(not published)
      if not expected and (not err or published):counts["false_success"]+=1
      if name=="W53":assert published==expected and (err==0)==expected,(owner,fault,pending,err,published)
  result[name]=counts
 assert result["W52"]["false_success"]>0 and result["W53"]["false_success"]==0
 return result
if __name__=="__main__":print(check(mouse()))
