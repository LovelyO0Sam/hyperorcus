from firmware import *
from itertools import product
from unicorn.arm_const import UC_ARM_REG_APSR
MOD=1<<52
TIMER=0xe06dcfe
def run_sof(b,im):
 n=0
 for tag,ready,transport,busy,seq,flags in product((0,1),(0,1),(0,1),(0,1),(0,2,0xfffffffe),(0,1<<30)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(e1.GRTC&~4095,4096);m.uc.mem_map(0x5f9a2000,4096)
   m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
   if not tag:m.put32(D+48,0)
   m.put32(D+56,seq);m.put32(e1.GRTC,1234);m.put32(e1.GRTC+4,flags)
   m.uc.mem_write(e1.TIMER_READY,bytes([ready]));m.uc.mem_write(e1.TRANSPORT,bytes([transport]));m.uc.mem_write(0x2300e1f1,bytes([busy]))
   for k in range(13):m.setreg('r'+str(k),k+0x100)
   m.setreg('r3',0x5f9a2000);m.setreg('r5',0)
   m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000)
   m.ends.add(TIMER+4)
   reads=[];writes=[]
   m.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if 0x40000000<=p<0x60000000 else None)
   m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,v)) if 0x40000000<=p<0x60000000 else None)
   m.run(TIMER)
   assert m.reg('sp')==S.LAYOUT.stack
   assert all(m.reg('r'+str(k))==({3:0x5f9a2000,5:0}.get(k,k+0x100)) for k in range(13))
   assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000==0xa0000000
   active=tag and ready and not transport and not busy
   if active:assert m.u32(D+56)==((seq+2)&0xffffffff) and m.u32(D+60)==1234 and m.u32(D+64)==flags and m.u32(D+68)==1 and m.u32(D+36)==1
   else:assert m.u32(D+56)==(0 if tag else seq) and m.u32(D+36)==0
   assert reads==([e1.GRTC,e1.GRTC+4] if active else []) and writes==[(0x5f9a2140,0)]
   n+=1
 return n
def run_phase(b,im):
 n=valids=0
 for base,age,seq,flags0,flags1,transport,race in product((100,MOD-10),(0,1,35,37,63,124,125,126,-1),(0,1,2),(0,1<<30),(0,1<<31),(0,1),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2);m.put32(D+56,seq)
   m.put32(D+60,base&0xffffffff);m.put32(D+64,(base>>32)|flags0);m.put32(D+68,321)
   m.uc.mem_write(e1.TRANSPORT,bytes([transport]))
   t=(base+age)%MOD;m.setreg('r4',D);m.setreg('r6',t&0xffffffff);m.setreg('r7',(t>>32)|flags1)
   def tear(u,a,p,z,v,d):
    if race and p==D+68:m.put32(D+56,seq+2)
   m.add_hook(UC_HOOK_MEM_READ,tear)
   m.run(b.symbols['phase_age69'])
   valid=bool(seq==2 and 0<=age<125 and not flags0 and not flags1 and not transport and not race)
   assert m.u32(D+16)==int(valid)
   assert m.u32(D+8)==(age*65537 if valid else 0)
   assert m.u32(D+12)==(age if valid else 65536)
   assert m.u32(D+40)==(321 if valid else 0)
   assert m.u32(D+44)==(1<<(age//16) if valid else 0)
   n+=1;valids+=valid
 return n,valids
if __name__=='__main__':
 b,im=build();a=run_sof(b,im);n,v=run_phase(b,im);print('PASS',a,'TIMER native cases',n,'phase cases',v,'accepted');(LAB/'phase.json').write_text(json.dumps(dict(timer_cases=a,phase_cases=n,accepted=v,model_only=True,hardware_tested=False),indent=2))
