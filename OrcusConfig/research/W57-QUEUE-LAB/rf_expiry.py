"""Real Thumb state cancellation, age expiry and phase/stamp discontinuities."""
from replay import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import itertools

def check(candidate,r):
 _,im,fn,_=candidate;cases=0
 for which,pending,mask in itertools.product(('age','phase','stamp'),(24,26,128,129,130,131,132,133,134),(0,1)):
  h=NativeHarness(r,im,R,S,Arm)
  try:
   m=h.m;m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,16);ref(m,st,fn,3,1)
   for k,v in [(91,pending),(77,1),(63,15 if which=='age' else 2),(62,7),(85,1),(76,64),(80,64),(90,26),(81,1),(58,7),(59,3),(61,1),(60,10)]:byte(m,FLAG+k,v)
   m.uc.mem_write(FLAG+78,struct.pack('<h',12));m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   def ack(phase,stamp,marker=222):
    m.uc.mem_write(PACKET+0x146,bytes([6,0,168,marker,(phase-16)%125 if marker==222 else phase,stamp,92]));m.setreg('r4',PACKET);m.run(h.apply)
   if which=='age':m.run(M.SLOT,123)
   else:ack(106 if which=='phase' else 64,12 if which=='phase' else 15)
   assert m.byte(FLAG+91)==(pending if pending>=128 else 25)
   assert all(not m.byte(FLAG+k) for k in (77,81,85,59,61))
   assert m.byte(FLAG+58)<7 and m.uc.mem_read(FLAG+78,2)==bytes(2)
   assert m.byte(FLAG+62)==(6 if which=='age' else 7) and m.byte(FLAG+63)==16
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask and m.byte(FLAG+90)==26
   # On re-acquisition, source and queue state are fresh, no old pending pulse.
   ack(64,30);assert m.byte(FLAG+77)==2 and m.byte(FLAG+81)==1
   byte(m,FLAG+63,2);ack(64,32);assert m.byte(FLAG+77)==1
   assert m.byte(FLAG+91)==(pending if pending>=128 else 25)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   cases+=1
  finally:h.close()
 return dict(cases=cases,expiry_and_phase_stamp_outlier_cancel_old_vote=True,inflight_preserved=True,mask_and_cooldown_preserved=True,two_fresh_references_required=True,hardware_tested=False)
if __name__=='__main__': print(check(mouse(),receiver(baseline())))
