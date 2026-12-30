from verify86 import *
from unicorn import UC_HOOK_CODE
from itertools import product
def main():
 b,im=build();n=0;costs=[]
 for length,mark,mask in product((2,3,4,5,6),(0xda,0xdc,0),(0,1)):
  with setup(b,im) as m:
   for k in (4,8,12,16,20):
    tr=[];h=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,z,d:tr.append(p))
    legacy_marker(m,k,121,tag=mark,length=length,mask=mask)
    m.uc.hook_del(h)
    if length==2:costs.append(len(tr))
   assert stats(m)[10]==126*int(length==5 and mark==0xdc)
   n+=1
 for p in range(125):
  with setup(b,im) as m:
   for k in (4,8,12,16,20):marker(m,k,p)
   assert stats(m)[10]==(126 if p>=119 or p<=1 else 124 if 5<=p<=12 else 0),(p,stats(m))
   n+=1
 for mode in ('gap','late','reseed','invalid','cancel','clock','owner'):
  with setup(b,im) as m:
   for k in (4,8,12,16,20):marker(m,k,121)
   assert stats(m)[10]==126
   if mode=='owner':
    boundary(m,3520);m.put32(R_TIMER+0x54c,130);boundary(m,3646)
    assert m.u32(R_TIMER+0x54c)==130 and stats(m)[4]==126
    m.put32(R_TIMER+0x54c,126);boundary(m,3772)
    assert m.u32(R_TIMER+0x54c)==125 and stats(m)[7]==1
   else:
    if mode=='gap':marker(m,28,121,t=4000)
    elif mode=='late':marker(m,24,121,t=4101)
    elif mode=='reseed':marker(m,24,121,t=4000)
    elif mode=='invalid':marker(m,24,125,t=4000)
    elif mode=='cancel':marker(m,24,3,t=4000)
    elif mode=='clock':legacy_marker(m,24,121,t=4000,tag=0xdc,flags=1<<30)
    assert stats(m)[10]==0
    boundary(m,4120);assert stats(m)[6]==0 and m.u32(R_TIMER+0x54c)==125
   n+=1
 out=dict(cases=n,normal_ack_instructions=sorted(set(costs)),model_only=True)
 print(out);(LAB/'guards.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
