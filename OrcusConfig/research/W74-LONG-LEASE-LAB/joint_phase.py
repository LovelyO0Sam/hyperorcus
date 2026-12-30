from firmware import *
from itertools import product
MOD=1<<52
def verify_phase(b,im):
 n=valids=0
 for base,age,seq,flags0,flags1,race in product((100,MOD-10),(0,1,37,63,75,100,124,125,-1),(0,1,2),(0,1<<30),(0,1<<31),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2);m.put32(D+56,seq)
   m.put32(D+60,base&0xffffffff);m.put32(D+64,(base>>32)|flags0)
   t=(base+age)%MOD;m.setreg('r4',D);m.setreg('r6',t&0xffffffff);m.setreg('r7',(t>>32)|flags1)
   def tear(u,a,p,z,v,d):
    if race and p==D+64:m.put32(D+56,seq+2)
   m.add_hook(UC_HOOK_MEM_READ,tear);m.run(b.symbols['spi_phase72'])
   valid=bool(seq==2 and 0<=age<125 and not flags0 and not flags1 and not race)
   assert m.u32(D+44)==(65536+age if valid else 0)
   assert m.u32(D+40)==(age*65537 if valid else 0)
   assert m.u32(D+12)==int(not valid)
   n+=1;valids+=valid
 return n,valids
if __name__=='__main__':
 b,im=build();n,v=verify_phase(b,im);print('PASS',n,'joint phase cases',v,'accepted')
 (LAB/'joint-phase.json').write_text(json.dumps(dict(cases=n,accepted=v,model_only=True,hardware_tested=False),indent=2))
