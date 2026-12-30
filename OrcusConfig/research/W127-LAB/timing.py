"""Exercise native SOF event and RF restore branches only on emulated memory."""
from native import *
import firmware,json,itertools,struct
from ORCUS import receiver
from phase_rf_closedloop import NativeHarness,R_TIMER,PACKET,M_SEQ
from unicorn import UC_HOOK_MEM_WRITE
def wired(image):
 rows=[]
 with Arm(image,layout=S.LAYOUT) as m:
  dev=0x23021000;regs=dev+0x1000;ctx=dev+0x2000;fn=dev+0x3000
  m.ends.add(0xe078390);m.put32(dev+16,dev+0x80);m.put32(dev+0x80+0x98,fn|1)
  seen=[]
  def event(c):
   seen.append((c.byte(c.reg('r1')),bytes(c.uc.mem_read(ctx+0x368,2))))
   return 0
  m.stub(fn,effect=event)
  for active,frames in itertools.product((0,1),((16382,16383,0,1),(0,0,1,1),(1,2,101,102),(3,4,3,4))):
   m.uc.mem_write(ctx+0x368,b'\xff\xff')
   for f in frames:
    m.put32(S.LAYOUT.stack+4,regs);m.put32(S.LAYOUT.stack+8,ctx)
    m.put32(regs+0x808,0xffc000ff|(f<<8));m.setreg('r4',dev);m.setreg('r11',active*8)
    seen.clear();m.run(0xe07835c)
    assert seen==([(5,struct.pack('<H',f))] if active else [])
    rows.append(tuple(seen))
 return rows
def wireless(image):
 rows=[];rx=Image(T.IMAGES['receiver_cpurad'].path)
 h=NativeHarness(rx,image,receiver,S,Arm)
 try:
  m=h.m;writes=[];cc=R_TIMER+0x540
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,t,p,n,v,d:writes.append((p-cc,v)),begin=cc,end=cc+27)
  m.ends.update([0x23004168,0x2300420a])
  for ticks,mode,flag,correction,partial in itertools.product((125,250,500,1000),(1,2),(0,4,8),(1,5),(False,True)):
   m.uc.mem_write(0x23007a24,b'\x01');m.uc.mem_write(0x23007a24+0x186,bytes([flag]))
   m.uc.mem_write(0x23007d00,bytes([mode]));m.uc.mem_write(0x23007d08,struct.pack('<H',ticks))
   m.uc.mem_write(M_SEQ,b'\0');m.uc.mem_write(PACKET+0x147,bytes([0,0xaa,correction]))
   m.setreg('r4',PACKET);m.run(h.apply)
   assert m.u32(cc+12)==ticks+correction
   if partial:m.put32(cc+12,ticks)
   writes.clear();m.run(0x23004068)
   expected=flag==4 and not partial
   assert len(writes)==(7 if expected else 0),(ticks,mode,flag,partial,writes)
   values=tuple(m.u32(cc+4*i)for i in range(7))
   nominal=(0,ticks-16,ticks-17,ticks,0,ticks-47,ticks-10)if mode==1 else(ticks-41,0,ticks-17,ticks,ticks-63,ticks-47,ticks-10)
   if expected:assert values==nominal
   else:assert values!=nominal
   rows.append((expected,partial,flag,values))
 finally:h.close()
 return rows
new=firmware.build()[1]
w=wired(im);assert w==wired(new)
r=wireless(im);assert r==wireless(new)
print(json.dumps(dict(offline_only=True,wired_invocations=len(w),wired_events=sum(map(len,w)),rf_invocations=len(r),restored=sum(v[0] for v in r),equal_primary_stale_secondary=sum(v[1] and v[2]==4 for v in r),other_dispatch_not_followed=sum(v[2]!=4 for v in r)),indent=2))
