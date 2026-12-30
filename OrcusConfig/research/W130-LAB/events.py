"""Native code with synthetic registers. No device or real-time clock."""
from probe import *
import json,itertools
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
def radio(image):
 with Arm(image,layout=S.LAYOUT)as m:
  timer=0x53028000;cc=timer+0x540;state=0x23007a24;mode=0x23007d00
  m.uc.mem_map(timer,4096);m.uc.mem_map(0x53022000,4096)
  m.ends.update([0x23003d18,0x23004082,0x23003908,0x2300338c,0x230035f0])
  def vals():return tuple(m.u32(cc+4*k) for k in range(7))
  def start(t):
   m.uc.mem_write(0x23007bd8,struct.pack('<H',t));m.setreg('r1',0);m.run(0x23003dae)
   assert vals()==(t-100,0,t-17,t,0,t-47,t-10)
  def restore(t,k):
   m.uc.mem_write(state,b'\x01');m.uc.mem_write(state+0x186,b'\x04')
   m.uc.mem_write(mode,bytes([k]));m.uc.mem_write(mode+8,struct.pack('<H',t))
   m.run(0x23004068)
  def nominal(t,k):
   return (0,t-16,t-17,t,0,t-47,t-10) if k==1 else (t-41,0,t-17,t,t-63,t-47,t-10)
  rows=[]
  for t,k in itertools.product((125,250,500,1000),(1,2)):
   m.setreg('r1',timer);m.run(0x2300336e);assert vals()==(0,)*7
   start(t);initial=vals();restore(t,k);assert vals()==initial and vals()!=nominal(t,k)
   restore(t+1,k);assert vals()==nominal(t+1,k)
   restore(t,k);assert vals()==nominal(t,k)
   # Re-enter the same dispatcher under the other mode, without initialization.
   restore(t,3-k);assert vals()==nominal(t,k)
   # Follow the separately dispatched mode-2 setup to its join.
   m.setreg('r3',2);m.setreg('r8',1);m.run(0x230039d6,0)
   assert vals()==nominal(t,2)
   m.setreg('r4',state);m.setreg('r6',0);m.run(0x230035c6)
   assert m.byte(state+0x186)==8 and vals()==(t-41,0,t-17,t,0,t-47,t-10)
   rows.append(dict(period=t,mode=k,startup=initial,after_mode2_setup=nominal(t,2),after_dispatch8_setup=vals()))
 return rows
def wired(image):
 # Reassert synthetic SOF after acknowledge and before the first status read.
 with Arm(image,layout=S.LAYOUT)as m:
  dev=0x23021000;regs=dev+0x1000;ctx=dev+0x2000;fn=dev+0x3000
  m.ends.add(0xe078390);m.put32(dev+16,dev+0x80);m.put32(dev+0x80+0x98,fn|1)
  seen=[];order=[]
  def cb(c):
   assert c.byte(c.reg('r1'))==5
   seen.append(int.from_bytes(c.uc.mem_read(ctx+0x368,2),'little'));return 0
  m.stub(fn,effect=cb)
  def ack(u,t,p,n,v,d):
   assert v==8;order.append('ack')
   if inject is not None:m.put32(regs+0x808,inject<<8)
  m.add_hook(UC_HOOK_MEM_WRITE,ack,begin=regs+20,end=regs+23)
  m.add_hook(UC_HOOK_MEM_READ,lambda *args:order.append('status'),begin=regs+0x808,end=regs+0x80b)
  rows=[]
  for f,skip in itertools.product((0,1,16382,16383),(1,2,8,16384)):
   nxt=(f+skip)%16384
   for race in (False,True):
    order.clear();seen.clear()
    for fr,inject in ((f,nxt if race else None),(nxt,None)):
     m.put32(S.LAYOUT.stack+4,regs);m.put32(S.LAYOUT.stack+8,ctx);m.put32(regs+0x808,fr<<8)
     m.setreg('r4',dev);m.setreg('r11',8);m.run(0xe07835c)
    assert order==['ack','status']*2 and seen==[nxt if race else f,nxt]
    rows.append(dict(first=f,distance=skip,injected=race,result=seen.copy()))
 return rows
if __name__=='__main__':
 assert __debug__
 report=dict(offline=True,radio=radio(im),wired=wired(im),physical_reachability=False)
 (lab/'events.json').write_text(json.dumps(report,indent=2))
 print(report['radio'][0],report['wired'][1])
