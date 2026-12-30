
"""W29 invalid radio flags -> no stale sensor actuation or stale feedback."""
from replay import *
def check(candidate,r):
 _,im,fn,_=candidate;cases=0;ack=0
 for off,invalid in [(1,0),(2,0),(0x186,4)]:
  for where in ('slot','midframe'):
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,16);ref(m,st,fn,3,1)
    for k,v in [(91,26),(77,1),(63,0),(62,0),(85,1),(76,64),(80,64),(90,26),(81,1),(58,7),(59,3),(61,1)]:byte(m,FLAG+k,v)
    m.uc.mem_write(FLAG+78,struct.pack('<h',12))
    byte(m,M.RADIO_STATE+off,invalid)
    if where=='slot':
     m.run(M.SLOT,123)
     assert m.byte(FLAG+91)==25 and not m.byte(FLAG+77)
    trigger(m,fn['irq'],st,46);complete(m,st,48,2);trigger(m,fn['irq'],st,50)
    assert st['starts'][-1]=='c040',(where,off,st['starts'])
    assert m.byte(FLAG+91)==25 and m.byte(FLAG+63)==16
    for k in (77,81,85,58,59,61):assert not m.byte(FLAG+k),(where,off,k)
    assert not int.from_bytes(m.uc.mem_read(FLAG+78,2),'little')
    complete(m,st,52,2)
    for t,e,n in [(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
     m.put32(0x5f93800c,int(t in (56,74,106))<<8);trigger(m,fn['irq'],st,t)
     if n and (t!=56 or not fn.get('conditional_track') or m.byte(FLAG+91)!=25):complete(m,st,e,n)
    assert not m.byte(FLAG+16)
    stop(m,fn,sensor);cases+=1
  h=NativeHarness(r,im,R,S,Arm)
  try:
   m=h.m;st,sensor=init(m,im,fn,3);ref(m,st,fn,3,1)
   for k,v in [(91,128),(77,1),(63,0),(62,0),(85,1),(81,1)]:byte(m,FLAG+k,v)
   byte(m,M.RADIO_STATE+off,invalid)
   m.uc.mem_write(PACKET+0x146,bytes([6,0,168,222,48,2,92]));m.setreg('r4',PACKET);m.run(h.apply)
   assert not m.u32(FLAG+64) and not m.byte(FLAG+77) and not m.byte(FLAG+81) and m.byte(FLAG+63)==16
   assert m.byte(FLAG+91)==128 # never clear active actuator's claim early
   assert m.u32(R_TIMER+0x54c)==125
   byte(m,M.RADIO_STATE+off,8 if off==0x186 else 1)
   byte(m,FLAG+91,25)
   m.uc.mem_write(PACKET+0x146,bytes([6,0,168,222,48,4,92]));m.setreg('r4',PACKET);m.run(h.apply)
   assert m.byte(FLAG+77)==2 and m.u32(FLAG+64)==1
   stop(m,fn,sensor);ack+=1
  finally:h.close()
 return dict(actual_slot_and_commit_cases=cases,stale_ack_and_reconnect_cases=ack,claimed_pulse_preserved=True,hardware_tested=False)
if __name__=='__main__':print(check(mouse(),receiver(baseline())))

