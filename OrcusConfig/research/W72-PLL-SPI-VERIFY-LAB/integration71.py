from firmware import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
from itertools import product
POST=0xe06dd06;USB=0xe078374;TIMER=M.TIMER;G=e1.GRTC&~4095;STOCK=Image(T.IMAGES['mouse'].path)
def setup71(b,im):
 m=Arm(im,layout=S.LAYOUT)
 m.uc.mem_map(TIMER,4096);m.uc.mem_map(G,4096)
 m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
 for p in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(p,b'\1')
 m.uc.mem_write(e1.TRANSPORT,b'\0');m.uc.mem_write(M.TICKS,bytes([8]))
 m.put32(TIMER+0x540,115);m.put32(TIMER+0x200,1);m.put32(TIMER+0x304,0x10000)
 m.put32(TIMER+0x54c,0);m.put32(TIMER+0xcc,0);m.put32(TIMER+0x1cc,0)
 return m
def cmd(m,kind='stats',q=None):
 m.uc.mem_write(M.PACKET,packet(kind=kind) if q is None else q);m.run(M.GROUP1)
 return bytes(m.uc.mem_read(M.PACKET,64))
def sof(m,t,frame=7):
 m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,(t>>32)&0xfffff)
 m.setreg('r2',0x23021000);m.setreg('r3',frame);m.ends.add(USB+4);m.run(USB);m.ends.remove(USB+4)
 assert bytes(m.uc.mem_read(0x23021368,2))==struct.pack('<H',frame)
def tick(m,t,counter,mask=0):
 m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,(t>>32)&0xfffff)
 writes=[]
 def mmio(u,a,p,z,v,d):
  writes.append((p,v))
  if p==TIMER+0x4c:m.put32(TIMER+0x54c,counter)
 h=m.uc.hook_add(UC_HOOK_MEM_WRITE,mmio,begin=TIMER,end=TIMER+4095)
 for k in range(13):m.setreg('r'+str(k),0x100+k)
 m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000)
 m.ends.add(POST+4);m.run(POST);m.ends.remove(POST+4);m.uc.hook_del(h)
 assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
 assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000==0xa0000000
 assert m.reg('sp')==S.LAYOUT.stack
 assert all(m.reg('r'+str(k))==({1:STOCK.u32(0xe06dd70),2:STOCK.u32(0xe06dd6c)}.get(k,0x100+k)) for k in range(13))
 return writes
def main():
 b,im=build()
 # Each case starts stock-default OFF. Host ARM makes no peripheral writes.
 cases=0
 for age,counter,mask in product((0,4,40,73,75,77,90,124,125),(0,20,59,60,90),(0,1)):
  with setup71(b,im) as m:
   off=tick(m,1000,counter,mask);assert off==[] and m.u32(TIMER+0x540)==115
   q=cmd(m,'arm');assert q[0]==160 and q[3]==10 and m.u32(D+20)==16384
   sof(m,1000)
   writes=tick(m,1000+age,counter,mask)
   if age>=125 or counter>=60:assert m.u32(TIMER+0x540)==115
   else:
    from native_core import oracle
    expected=oracle(age,counter,115,3,16384,0,1)[0]
    assert m.u32(TIMER+0x540)==expected,(age,counter,writes,m.u32(TIMER+0x540),expected)
    assert m.u32(D+24)==expected
   assert all(p in (TIMER+0x4c,TIMER+0x54c,TIMER+0x540) for p,v in writes)
   assert m.u32(TIMER+0x54c)==0
   q=cmd(m,'stats');assert q[0]==160 and q[3]==58
   q=cmd(m,'stop');assert q[0]==160
   tick(m,1200,10,mask)
   assert m.u32(TIMER+0x540)==115 and m.u32(D+24)==0
   cases+=1
 # Mode guards each reject before capture; owner debt persists on unavailable hardware.
 guards=0
 for k,value in [('transport',1),('ready',0),('ticks',4),('shorts',0),('inten',0x80000),('cc3',1),('sub',1),('pub',1),('cc0',250)]:
  with setup71(b,im) as m:
   assert cmd(m,'arm')[0]==160;sof(m,1000)
   if k=='transport':m.uc.mem_write(e1.TRANSPORT,bytes([value]))
   elif k=='ready':m.uc.mem_write(e1.TIMER_READY,bytes([value]))
   elif k=='ticks':m.uc.mem_write(M.TICKS,bytes([value]))
   else:m.put32(TIMER+dict(shorts=0x200,inten=0x304,cc3=0x54c,sub=0xcc,pub=0x1cc,cc0=0x540)[k],value)
   writes=tick(m,1040,10)
   assert not any(p==TIMER+0x540 for p,v in writes),(k,writes)
   if k!='cc0':assert writes==[],(k,writes)
   assert m.u32(D+20)==0
   guards+=1
 # Lease expires, safely restores after a late tick, no blind compare change.
 with setup71(b,im) as m:
  assert cmd(m,'arm')[0]==160;sof(m,1000);tick(m,1040,10);assert m.u32(TIMER+0x540)==129
  m.put32(D+20,1);sof(m,1125);tick(m,1165,60);assert m.u32(D+24)==129 and m.u32(TIMER+0x540)==129
  tick(m,1300,10);assert m.u32(D+24)==0 and m.u32(TIMER+0x540)==115
 # Native rate change supersedes lease.
 with setup71(b,im) as m:
  assert cmd(m,'arm')[0]==160;sof(m,1000);tick(m,1040,10);m.run(0xe06de64,250)
  assert m.u32(TIMER+0x540)==250 and m.u32(D+20)==m.u32(D+24)==0 and m.byte(M.TICKS)==4
 # Initial SOF acquisition is bounded and cannot program compare.
 with setup71(b,im) as m:
  assert cmd(m,'arm')[0]==160
  for j in range(5):
   tick(m,1000+115*j,10);assert m.u32(TIMER+0x540)==115
  assert m.u32(D+20)==0
 # Bad packet cannot arm; a duplicate ARM cannot extend a running lease.
 with setup71(b,im) as m:
  for k in (2,3,4,6,12,13):
   q=bytearray(packet(kind='arm'));q[k]^=0x80;assert cmd(m,q=bytes(q))[0]==163 and not m.u32(D+20)
  assert cmd(m,'arm')[0]==160;assert cmd(m,'arm')[0]==163
 print('PASS',cases,'timer cases',guards,'hardware gates, timeout restore, native rate, warmup and malformed ARM')
 (LAB/'integration71.json').write_text(json.dumps(dict(timer_cases=cases,hardware_gates=guards,physical_tested=False,model_only=True),indent=2))
if __name__=='__main__':main()
