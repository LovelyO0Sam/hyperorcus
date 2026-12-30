from firmware import *
from itertools import product
from unicorn.arm_const import UC_ARM_REG_APSR
MOD=1<<52
USB=0xe078374
def run_sof(b,im):
 n=0
 for tag,ready,transport,seq,frame,flags,armed in product((0,1),(0,1),(0,1),(0,2,0xfffffffe),(0,1,0x3fff),(0,1<<30),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(e1.GRTC&~4095,4096);m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
   if not tag:m.put32(D+48,0)
   m.put32(D+20,16384 if armed else 0);m.put32(D+56,seq);m.put32(e1.GRTC,1234);m.put32(e1.GRTC+4,flags)
   m.uc.mem_write(e1.TIMER_READY,bytes([ready]));m.uc.mem_write(e1.TRANSPORT,bytes([transport]))
   dest=0x23021000
   for k in range(13):m.setreg('r'+str(k),k+0x100)
   m.setreg('r2',dest);m.setreg('r3',frame)
   m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000)
   m.ends.add(USB+4)
   reads=[];writes=[]
   m.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if 0x40000000<=p<0x60000000 else None)
   m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append(p) if 0x40000000<=p<0x60000000 else None)
   m.run(USB)
   assert bytes(m.uc.mem_read(dest+0x368,2))==struct.pack('<H',frame)
   assert m.reg('sp')==S.LAYOUT.stack
   assert all(m.reg('r'+str(k))==({2:dest,3:frame}.get(k,k+0x100)) for k in range(13))
   assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000==0xa0000000
   active=tag and ready and not transport and armed
   if active:
    assert m.u32(D+56)==((seq+2)&0xffffffff) and m.u32(D+60)==1234 and m.u32(D+64)==flags and m.u32(D+68)==frame and m.u32(D+36)==1
   else:assert m.u32(D+56)==seq and m.u32(D+36)==0
   assert reads==([e1.GRTC,e1.GRTC+4] if active else []) and not writes
   n+=1
 return n

if __name__=='__main__':
 b,im=build();n=run_sof(b,im);print('PASS',n,'SOF gated native cases');(LAB/'sof71.json').write_text(json.dumps(dict(cases=n,model_only=True,hardware_tested=False),indent=2))
