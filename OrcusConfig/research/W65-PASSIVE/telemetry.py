from firmware import *
from itertools import product
from superlamzu.emulation import Arm as Core
from unicorn.arm_const import UC_ARM_REG_BASEPRI
G=e1.GRTC&~4095
R=0x23006be8
def query(m):
 q=bytearray(packet());q[12]+=1
 m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1)
 return bytes(m.uc.mem_read(M.PACKET,64))
def init(m):
 m.stub(0xe0745bc,1)
 m.uc.mem_write(D-1,b'\xa5'*58)
 for n in (1,0,2):
  assert m.run(b.symbols['init65'],n)==1
  if n!=2:assert m.u32(D)==0xa5a5a5a5
 assert bytes(m.uc.mem_read(D-1,58))==b'\xa5'+bytes(48)+struct.pack('<II',TAG,0)+b'\xa5'
 for p in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(p,b'\1')
def irq_test(im):
 n=0
 for ch,hw,event,pin,mode in product((7,13,14,15),(0,1),(0,1),(0,1),range(6)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(G,4096);m.uc.mem_map(e1.GPIO,4096);init(m)
   m.put32(R,0);cb=0xe0757e4;m.stub(cb);m.run(0xe07b078)
   seen=[];io=[];writes=[]
   m.stub(cb,effect=lambda c:seen.append([c.reg('r0'),c.reg('r2'),c.reg('r3')]))
   m.run(0xe07b040,ch,cb|1,0)
   m.put32(S.LAYOUT.stack,0);m.run(0xe07b120,ch,0,100,1)
   off=0x520+16*ch
   m.put32(G+off,222);m.put32(G+off+4,2)
   m.put32(G+0x35c,1<<ch);m.put32(G+0x100+4*ch,event);m.put32(R+0x78,hw<<ch)
   m.put32(e1.GPIO+12,pin*256)
   start=[20,2**32-2,2**52-2,101,110,111][mode]
   def read(u,a,p,z,v,d):
    if p==e1.GRTC:
     t=start+([0,2,5,9] if hw else [0,9])[io.count(p)]
     m.put32(p,t&0xffffffff);m.put32(p+4,((t>>32)&0xfffff)|((mode==3)<<31))
    if p>=0x40000000:io.append(p)
   if mode>=4:m.uc.mem_write(e1.TIMER_READY if mode==4 else e1.SENSOR_READY,b'\0')
   m.add_hook(UC_HOOK_MEM_READ,read);m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append(p) if p>=0x40000000 else None)
   for k in range(4,12):m.setreg('r'+str(k),0xdead0000+k)
   m.run(IRQ)
   assert all(m.reg('r'+str(k))==0xdead0000+k for k in range(4,12)) and m.reg('sp')==S.LAYOUT.stack
   assert seen==([[ch,222,2] if hw else [ch,100,1]] if event else []),seen
   assert writes==[G+0x100+4*ch]*event
   assert [p-G for p in io if p not in (e1.GRTC,e1.GRTC+4,e1.GPIO+12)]==[0x35c]+([off+4,off] if hw else [])+[0x100+4*ch]
   assert m.u32(D+52)==0 and m.u32(R+0x78)==0
   vals=struct.unpack('<12I',bytes(m.uc.mem_read(D,48)))
   if mode>=4:assert vals==(0,)*12 and e1.GRTC not in io
   else:
    assert vals[:3]==(1,1-pin,65535 if mode==3 else 9*65537),vals
    assert vals[3:7]==((1,222,(ch<<24)|2,65535 if mode==3 else 3*65537) if hw else (0,)*4),vals
   n+=1
 return n
def alloc_test(im):
 count=0
 for src,dst in ((0xe089da4,0xe089dbc),(0xe089dbc,0xe089da4),(0xe089da4,0xe089da4)):
  for mask in range(16):
   with Arm(im,layout=S.LAYOUT) as m:
    init(m);p=0x23020000;m.put32(p,0xa5)
    for addr,v in zip((0x230074dc,0x230074e0,0x230074e4),(9,mask,251)):m.put32(addr,v)
    def call():
     ret=m.run(0xe07c22c,src,dst,p)
     return ret,m.byte(p),[m.u32(a) for a in (0x230074dc,0x230074e0,0x230074e4)]
    result=call()
    assert m.u32(D+28)==int(result[0]==0xbad0000) and m.u32(D+32)==int(src==0xe089da4 and dst==0xe089dbc and result[1]==3),result
    assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==0 and m.u32(D+52)==0
   with Arm(b.image,layout=S.LAYOUT) as m:
    m.put32(p,0xa5)
    for addr,v in zip((0x230074dc,0x230074e0,0x230074e4),(9,mask,251)):m.put32(addr,v)
    assert result==call()
   count+=1
 return count
def stats_test(im):
 with Arm(im,layout=S.LAYOUT) as m:
  init(m)
  vals=(100,15,9*65537,20,222,(7<<24)|2,3*65537,4,1,1,0x23006117,37)
  m.uc.mem_write(D,struct.pack('<12I',*vals))
  race=[False]
  def change(u,a,p,z,v,d):
   if race[0] and p==D+44:m.put32(D,101)
  m.add_hook(UC_HOOK_MEM_READ,change)
  good=query(m)
  assert good[:8]==bytes.fromhex('a000003a01960065') and struct.unpack_from('<12I',good,16)==vals
  for k in (1,256,65536):
   m.put32(D+52,k);assert query(m)[0]==163
  m.put32(D+52,0);m.put32(D+48,0);assert query(m)[0]==163
  m.put32(D+48,TAG)
  race[0]=True;assert query(m)[0]==163
  return good
def spi_test(im):
 with Arm(im,layout=S.LAYOUT) as m:
  init(m);m.ends.add(S.WRITE+4)
  for reg in (64,66,127):
   for val in range(256):
    before=m.u32(D+36);m.run(S.WRITE,reg,val)
    hit=reg==66 and val in (20,37,40)
    assert m.u32(D+36)==before+hit and m.reg('r4')==reg and m.reg('r1')==val
    if hit:assert m.u32(D+44)==val and m.u32(D+40)==m.stop+1
    assert m.u32(D+52)==0 and m.reg('sp')==S.LAYOUT.stack-16
 return 768
def extra(builder,im):
 global b
 b=builder
 tests=dict(irq_cases=irq_test(im),alloc_cases=alloc_test(im),spi_cases=spi_test(im),stats_rejected=5)
 return tests,stats_test(im)
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 r,mock=extra(*build());print(r);Path('stats.bin').write_bytes(mock)


