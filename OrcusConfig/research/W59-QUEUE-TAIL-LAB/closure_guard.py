
"""W27 native arm-time commit, RF claim and phase reacquisition checks.
All timing and hardware responses are synthetic. No device I/O.
"""
from replay import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK
def check(candidate,r):
 _,im,fn,_=candidate
 # A single proposed U must be checked again at the actual SPI write;
 # a cancelled proposal may not consume its vote budget or counters.
 commit_cases=[]
 for u in (24,26):
  for kind,over in [
   ('ready',{}),('lost',{77:0}),('provisional',{77:2}),
   ('old',{63:9}),('edge_age',{63:8}),('local_unsettled',{85:0}),
   ('rf_correction',{62:20}),('phase_late',{76:67}),
   ('phase_early',{76:61}),('budget',{90:(4<<5)|u})]:
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,16)
    ref(m,st,fn,3,1)
    settings={91:u,77:1,63:0,62:0,85:1,76:64,80:64,90:(2<<5)|u}
    settings.update(over)
    for off,v in settings.items():byte(m,FLAG+off,v)
    budget=m.byte(FLAG+90)>>5
    trigger(m,fn['irq'],st,46);complete(m,st,48,2);trigger(m,fn['irq'],st,50)
    good=kind in ('ready','edge_age')
    assert st['starts'][-1]==('c2%02x'%u if good else 'c040'),(kind,u,st['starts'])
    assert m.byte(FLAG+91)==(128 if good else 25),(kind,m.byte(FLAG+91))
    assert m.byte(FLAG+90)>>5==budget+int(good)
    assert int.from_bytes(m.uc.mem_read(FLAG+(94 if u==26 else 92),2),'little')==0
    complete(m,st,52,2)
    assert int.from_bytes(m.uc.mem_read(FLAG+(94 if u==26 else 92),2),'little')==0
    assert m.byte(FLAG+91)==(129 if good else 25)
    for t,e,n in [(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
     m.put32(0x5f93800c,int(t in (56,74,106))<<8)
     trigger(m,fn['irq'],st,t)
     if n and (t!=56 or not fn.get('conditional_track') or m.byte(FLAG+91)!=25):complete(m,st,e,n)
     if t==56:
      assert int.from_bytes(m.uc.mem_read(FLAG+(94 if u==26 else 92),2),'little')==int(good)
      assert m.byte(FLAG+91)==(130 if good else 25)
    assert m.byte(FLAG+91)==(131 if good else 25) and not m.byte(FLAG+16),kind
    stop(m,fn,sensor)
    commit_cases.append((u,kind,good))
 h=NativeHarness(r,im,R,S,Arm)
 try:
  m=h.m;st,sensor=init(m,im,fn,3);ref(m,st,fn,3,1)
  def apply(phase,stamp):
   m.uc.mem_write(PACKET+0x146,bytes([6,0,0xa8,0xde,(phase-16)%125,stamp&255,0x5c]))
   m.setreg('r4',PACKET);m.run(h.apply)
   delta=m.u32(R_TIMER+0x54c)-125
   m.run(h.restore);return delta
  assert not apply(70,250) and m.byte(FLAG+77)==2
  assert not apply(70,250) and m.byte(FLAG+77)==2 # duplicate
  byte(m,FLAG+63,2)
  assert not apply(70,252) and m.byte(FLAG+77)==1
  byte(m,FLAG+63,2)
  assert not apply(105,254) and not m.byte(FLAG+77)
  assert m.byte(FLAG+83)==1
  assert not apply(70,0) and m.byte(FLAG+77)==2
  byte(m,FLAG+63,2)
  assert not apply(70,2) and m.byte(FLAG+77)==1
  # Claim test: a mature RF vote would change the compare, but an in-flight
  # sensor write excludes it. Verify IRQ mask restored on both outcomes.
  for mask,claim in ((i,j) for i in (0,1) for j in range(128,135)):
   for off,v in [(86,3),(77,1),(60,10),(63,2),(76,70),(80,64),(59,3),(61,255),(62,0),(91,claim)]:byte(m,FLAG+off,v)
   m.uc.mem_write(FLAG+78,struct.pack('<h',24));m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   assert not apply(70,12) and not m.byte(FLAG+62)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   byte(m,FLAG+91,25);byte(m,FLAG+63,2)
   assert m.byte(FLAG+59)==0 and m.uc.mem_read(FLAG+78,2)==bytes(2)
   for stamp in (14,16):
    byte(m,FLAG+63,2);assert not apply(70,stamp)
   byte(m,FLAG+63,2);assert apply(70,18)==-1 and m.byte(FLAG+62)>=20
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
  byte(m,FLAG+63,15);byte(m,FLAG+77,1)
  m.run(M.SLOT,123);assert m.byte(FLAG+63)==16 and not m.byte(FLAG+77)
  stop(m,fn,sensor)
 finally:h.close()
 return dict(commit_cases=len(commit_cases),commit_accepted=sum(x[2] for x in commit_cases),two_sample_reacquire=True,duplicate_provisional_ignored=True,stamp_wrap=True,rf_claim_mask_cases=28,exact_16_slot_expiry=True,hardware_tested=False)
if __name__=='__main__':print(check(mouse(),receiver(baseline())))

