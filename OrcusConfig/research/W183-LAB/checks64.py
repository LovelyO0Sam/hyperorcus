from firmware import *
from itertools import product
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from superlamzu.emulation import Arm as Core
def recipes(b,im):
 entries=[(a,()) for a in (*S.RECIPES.FLASH_RECIPES,S.STARTUP)]+[(S.DISPATCH,(i,j)) for i in range(1,9) for j in range(1,4)]
 n=0;values=set()
 for (entry,args),v in product(entries,[0,165,255]):
  def events(image):return [(e['op'],e['page'],e['reg'],e['value']) for e in S.run(image,entry,rd_value=v,args=args)]
  a=events(b.image);assert a==events(im)
  values.update(t[3] for t in a if t[:3]==('write',7,66))
  n+=1
 def abi(image,ok,ret):
  with Core(image,layout=S.LAYOUT) as m:
   trace=[]
   def disturb(c):
    for k in (1,2,3,12):c.setreg('r'+str(k),0xdeadbeef)
   def wr(c):
    trace.append((c.reg('r0'),c.reg('r1'),c.reg('sp')))
    disturb(c);return ret
   def rd(c):
    if ok:c.uc.mem_write(c.reg('r1'),b'\xd7')
    disturb(c);return int(ok)
   m.stub(S.READ,effect=rd);m.stub(S.WRITE,effect=wr)
   for k in range(4,12):m.setreg('r'+str(k),k+123)
   val=m.run(S.RECIPES.FLASH_RECIPES[0])
   return trace,val,m.reg('sp'),[m.reg('r'+str(k)) for k in range(4,12)]
 for ok,ret in product((True,False),(0,1,0x76543210)):
  assert abi(b.image,ok,ret)==abi(im,ok,ret)
 return dict(stock_spi_traces=n,changed_recipe_abi_cases=6,stock_0742_values_sorted=sorted(values))
def verify(b,im):
 result=recipes(b,im)
 with Arm(im,layout=S.LAYOUT) as m:
  for base in (e1.GPIO,e1.GRTC&~4095):m.uc.mem_map(base,4096)
  writes=[];reads=[];after=[0];endhi=[0];revoke=[0]
  def read(u,a,p,z,v,d):
   reads.append(p)
   if p==e1.GPIO+12:
    if revoke[0]:u.mem_write(revoke[0],bytes([int(revoke[0]==e1.TRANSPORT)]))
    m.put32(e1.GRTC,after[0]);m.put32(e1.GRTC+4,endhi[0])
  m.add_hook(UC_HOOK_MEM_READ,read)
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)))
  def req(q=packet(),start=0,dt=1,flags=0,flags2=0,pin=1,active=(0,1,1),mid=0,mask=0):
   for p,v in zip((e1.TRANSPORT,e1.TIMER_READY,e1.SENSOR_READY),active):m.uc.mem_write(p,bytes([v]))
   for p,v in zip(META,(251,13,0x6080,0,251,0xfffe,9)):m.put32(p,v)
   m.uc.mem_write(0x2300dbbc,b'\1')
   m.put32(e1.GPIO+12,pin<<8);m.put32(e1.GPIO+16,188);m.put32(e1.GPIO+160,12)
   m.put32(e1.GRTC,start&0xffffffff);m.put32(e1.GRTC+4,(start>>32)|flags)
   after[0]=(start+dt)&0xffffffff;endhi[0]=(((start+dt)>>32)&0xfffff)|flags2;revoke[0]=mid
   m.uc.mem_write(M.PACKET,q)
   m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   for k in range(13):m.setreg('r'+str(k),0xb00+k)
   writes.clear();reads.clear()
   m.run(M.GROUP1)
   assert all(M.PACKET<=p and p+z<=M.PACKET+64 or S.LAYOUT.stack-40<=p and p+z<=S.LAYOUT.stack for p,z in writes),writes
   assert all(p in (e1.GRTC,e1.GRTC+4,e1.GPIO+12,e1.GPIO+16,e1.GPIO+160) for p in reads if 0x40000000<=p<0x60000000)
   assert m.reg('sp')==S.LAYOUT.stack and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert all(m.reg('r'+str(k))==0xb00+k for k in range(13))
   return bytes(m.uc.mem_read(M.PACKET,64))
  good=bad=0
  for t,dt,pin,mask in product((0,2**32-2,2**52-2,0x123456789abcd),(0,1,4,8,9,10,2**32+1,-1),(0,1),(0,1)):
   r=req(start=t,dt=dt,pin=pin,mask=mask)
   if 0<=dt<=8:
    assert r==bytes([160,0,0,58])+packet()[4:14]+struct.pack('<H12I',SCHEMA,t&0xffffffff,(t>>32)|(pin<<20),(t+dt)&0xffffffff,188,12,251,13,0x6080,0x10000,251,0xfffe,9)
    good+=1
   else:assert r[0]==163 and r[3]==0;bad+=1
  for k in (2,3,4,6,12,13):
   for bit in range(8):
    q=bytearray(packet());q[k]^=1<<bit
    assert req(bytes(q))[0]==163 and e1.GRTC not in reads
    bad+=1
  assert req(packet(0))[0]==163;bad+=1
  for a in product((0,1),(0,1),(0,1)):
   if a!=(0,1,1):assert req(active=a)[0]==163 and e1.GRTC not in reads;bad+=1
  for addr in (e1.TRANSPORT,e1.SENSOR_READY,e1.TIMER_READY):
   assert req(mid=addr)[0]==163;bad+=1
  for flags in (1<<30,1<<31,3<<30):
   assert req(flags=flags)[0]==req(flags2=flags)[0]==163;bad+=2
  result.update(valid=good,rejected=bad,diagnostic_mmio_writes=0)
  # Verify that ordinary dispatch retains entry registers and stack.
  m.ends.add(M.GROUP1+4)
  for op in range(256):
   if op==0x96:continue
   q=bytearray(packet());q[5]=op;m.uc.mem_write(M.PACKET,bytes(q))
   for i in range(13):m.setreg('r'+str(i),i+400)
   m.run(M.GROUP1)
   assert m.reg('pc')==M.GROUP1+4 and m.reg('sp')==S.LAYOUT.stack-24
   assert all(m.reg('r'+str(k))==400+k for k in range(13))
  m.ends.remove(M.GROUP1+4)
  for op in (0x56,0x64):
   q=bytearray(packet());q[5]=0x16;q[7]=op;m.uc.mem_write(M.PACKET,bytes(q))
   m.run(M.GROUP1);assert m.byte(M.PACKET)==0xa3
  result.update(fallbacks=255,experiment_set_rejected=2)
  return result,req(start=2**52-2,dt=5)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 r,frame=verify(*build());print(r);(LAB/'mock.bin').write_bytes(frame)
