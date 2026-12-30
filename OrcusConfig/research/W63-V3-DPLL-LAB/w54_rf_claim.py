from replay import *
from start_deadline import load
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from itertools import product
def check(c,r):
 old=load('w53_rf_claim',HERE.parent/'W53-R27'/'mouse23.py').mouse()
 runner=load('w53_rf_claim_init',HERE.parent/'W53-R27'/'replay.py').init
 summary={}
 for name,candidate,initialize in (('W53',old,runner),('W54',c,init)):
  b,im,fn,_=candidate
  start=fn['feedback'];size=next(x['bytes'] for x in b.allocations if x['name']=='w23_idle_feedback')
  counts={'normal':0,'rejected':0,'stale_commit':0}
  for mask,kind in product((0,1),('normal','owner0','owner2','fault','lost','provisional','pulse')):
   h=NativeHarness(r,im,R,S,Arm)
   try:
    m=h.m;st,sensor=initialize(m,im,fn,3);ref(m,st,fn,3,1)
    for off,v in [(86,3),(77,1),(60,10),(63,2),(76,70),(80,64),(59,3),(61,255),(62,0),(91,25)]:byte(m,FLAG+off,v)
    m.uc.mem_write(FLAG+78,struct.pack('<h',24));m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    ins=list(md.disasm(bytes(m.uc.mem_read(start,size)),start))
    before=next(i.address for i in ins if i.mnemonic=='mrs' and i.op_str=='r1, primask')
    hit=[]
    def revoke(u,a,n,d):
     hit.append(1)
     if kind=='owner0':byte(m,FLAG+12,0)
     elif kind=='owner2':byte(m,FLAG+12,2)
     elif kind=='fault':byte(m,FLAG+16,1)
     elif kind=='lost':byte(m,FLAG+77,0)
     elif kind=='provisional':byte(m,FLAG+77,2)
     elif kind=='pulse':byte(m,FLAG+91,128)
    hook=m.uc.hook_add(UC_HOOK_CODE,revoke,begin=before,end=before)
    m.uc.mem_write(PACKET+0x146,bytes([6,0,0xa8,0xde,54,12,0x5c]))
    m.setreg('r4',PACKET);m.run(h.apply);m.uc.hook_del(hook)
    delta=m.u32(R_TIMER+0x54c)-125
    assert hit==[1] and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask,(name,kind,hit)
    if kind=='normal':assert delta==-1;counts['normal']+=1
    elif kind=='pulse' or name=='W54':
     assert delta==0 and not m.byte(FLAG+62),(name,kind,delta)
     if name=='W54':assert not m.byte(FLAG+59) and m.uc.mem_read(FLAG+78,2)==bytes(2)
     counts['rejected']+=1
    else:assert delta==-1;counts['stale_commit']+=1
   finally:h.close()
  summary[name]=counts
 return summary
if __name__=='__main__':print(check(mouse(),receiver(baseline())))
