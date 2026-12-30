"""Adversarial IRQ and direction transitions on actual W85 Thumb."""
from verify85 import *
from unicorn import UC_HOOK_CODE
def run():
 b,im=build();cases=0
 for phase,period in [(121,126),(9,124)]:
  for age in (-1,0,1,79,80,81,125,250):
   with setup(b,im) as m:
    for k in range(4,21,4):marker(m,k,phase)
    assert stats(m)[10]==period
    boundary(m,3500+age)
    accepted=0<=age<=80
    assert m.u32(R_TIMER+0x54c)==(period if accepted else 125)
    assert not stats(m)[10]
    if accepted:
     m.uc.mem_write(M.RADIO_STATE+2,b'\0')
     boundary(m,3500+age+period)
     assert not stats(m)[4] and m.u32(R_TIMER+0x54c)==125 and stats(m)[6:8]==(1,1)
    cases+=1
  for fault in ('pending','late6','late3','corrupt','slow','reverse','old','pending_restore','stolen'):
   with setup(b,im) as m:
    for k in (4,8,12,16):marker(m,k,phase)
    if fault=='pending':m.put32(R_TIMER+0x14c,1)
    if fault=='old':legacy_marker(m,20,phase,tag=0xda)
    else:marker(m,20,(9 if phase==121 else 121) if fault=='reverse' else phase)
    if fault in ('pending','reverse','old'):assert not stats(m)[10]
    else:assert stats(m)[10]==period
    if fault=='corrupt':m.put32(RF+40,127)
    def race(u,pc,z,data):
     if pc==b.symbols['rf_apply78']:
      if fault=='late6':m.put32(R_TIMER+0x158,1)
      if fault=='late3':m.put32(R_TIMER+0x14c,1)
      if fault=='slow':time(m,3581)
     if pc==b.symbols['rf_restore78'] and fault=='pending_restore':m.put32(R_TIMER+0x158,1)
    h=m.uc.hook_add(UC_HOOK_CODE,race)
    if fault=='late3':
     time(m,3520);m.put32(R_TIMER+0x14c,1);m.run(RADIO_IRQ);assert m.u32(R_TIMER+0x14c)==1
    else:boundary(m,3520)
    if fault in ('pending_restore','stolen'):
     assert stats(m)[4]==period
     if fault=='stolen':m.put32(R_TIMER+0x54c,130)
     boundary(m,3520+period)
     assert stats(m)[4]==period and m.u32(R_TIMER+0x54c)==(130 if fault=='stolen' else period)
     m.uc.hook_del(h);m.put32(R_TIMER+0x158,0);m.put32(R_TIMER+0x54c,period)
     boundary(m,3800);assert not stats(m)[4] and m.u32(R_TIMER+0x54c)==125
    else:assert not stats(m)[6] and m.u32(R_TIMER+0x54c)==125,(fault,stats(m))
    cases+=1
 with setup(b,im) as m:
  changes=[]
  for k in range(4,253,4):
   t=1000+k*125;marker(m,k,121 if len(changes)%2==0 else 9)
   boundary(m,t+20)
   if stats(m)[4]:
    changes.append(stats(m)[4]);boundary(m,t+20+changes[-1])
  assert changes==[126,124]*4 and stats(m)[6:8]==(8,8) and not stats(m)[4]
 return dict(faults=cases,mixed=changes,model_only=True)
if __name__=='__main__':
 out=run();print(out);(LAB/'directions.json').write_text(json.dumps(out,indent=2))
