from firmware import *
from itertools import product
MOD=1<<52
def verify_period(b,im):
 count=0
 for base,delta,flags0,flags1,seeded in product((0,100,2**32-10,MOD-10),(0,1,35,37,115,125,65534,65535,65536),(0,1<<30,1<<31),(0,1<<30,1<<31),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
   def call(t,flags,n):
    m.put32(D+28,n);m.setreg('r4',D);m.setreg('r6',t&0xffffffff);m.setreg('r7',(t>>32)|flags)
    m.run(b.symbols['adjacent_period'])
   if seeded:
    call(base,flags0,64)
    m.put32(D+20,base&0xffffffff);m.put32(D+24,(base>>32)|flags0)
   t=(base+delta)%MOD
   call(t,flags1,65)
   valid=seeded and not flags0 and not flags1 and 0<delta<65535
   assert m.u32(D+44)==int(valid)
   assert m.u32(D+36)==(delta*65537 if valid else 0)
   assert m.u32(D+40)==(delta if valid else 65536)
   assert m.byte(D+56)==0
   count+=1
 return count
if __name__=='__main__':
 b,im=build();n=verify_period(b,im);print('PASS',n,'period cases including 52-bit wrap, flags, unseeded and bounds')
 (LAB/'period.json').write_text(json.dumps(dict(cases=n,model_only=True,hardware_tested=False),indent=2))
