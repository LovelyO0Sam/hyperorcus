"""Read-only backlog ownership comparison; hypothetical W59-like image stays in memory."""
import copy,ctypes,itertools,re
from pathlib import Path
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
from firmware import *
from verify113 import baseline,PURGE,END,TCB
import phase_motion_queue_candidate as q
from ORCUS import motion
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_BASEPRI
TAIL=M.STATE  # W81 and W86 use first 124 bytes on same board; no custom state in W112.
def references(im,vals):
 res={v:[] for v in vals}
 for p in vals:
  b=p.to_bytes(4,'little');start=0
  while True:
   n=im.data.find(b,start)
   if n<0:break
   res[p].append(im.base+n);start=n+1
 return res
def audit(im):
 assert im.u32(0xe07f2cc)==q.BUF and im.u32(0xe07f2d0)==q.Q
 assert TAIL%4==0 and M.QUEUE2+106<=TAIL and TAIL+48<=M.QUEUE2+298
 refs=references(im,[M.QUEUE,q.BUF,q.SAMPLE,q.CALLBACK,motion.NATIVE_CALLBACK|1,q.PRODUCER|1]+list(range(TAIL,TAIL+48)))
 assert refs[M.QUEUE]==[0xe074600,0xe074680,0xe08d5dc,0xe08d630,0xe08d69c,0xe08d6d0]
 assert refs[q.BUF]==[0xe07f2cc] and refs[q.SAMPLE]==[0xe07ef58,0xe07ef90]
 assert refs[q.PRODUCER|1]==[0xe08a555] and refs[motion.NATIVE_CALLBACK|1]==[0xe089fb0]
 assert refs[q.CALLBACK]==[0xe07ef5c,0xe07ef8c,0xe07f2a8,0xe07f894]
 assert all(not refs[p] for p in range(TAIL,TAIL+48))
 # Trace known direct queue helper callers and length/selector initialization.
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 helpers={0xe0745bc,0xe074604,0x23006888,0x23004c54,0x23004cc8,0x23004d1c,0x23004d88};hits=[]
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,n)) for src,dst,n in S.LAYOUT.copies]:
  for j in range(0,len(data)-3,2):
   h=data[j]|data[j+1]<<8
   if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   ins=next(d.disasm(data[j:j+4],base+j,1),None)
   if ins and ins.mnemonic.startswith(('b','cb')) and '#' in ins.op_str:
    try:t=int(ins.op_str.split('#')[-1],0)&~1
    except ValueError:continue
    if t in helpers:hits.append((ins.address,t))
 assert hits==[(0xe0805ea,0xe0745bc),(0x23003fb6,0x23006888),(0x23003ff6,0x23004c54),(0x2300400e,0x23004c54),(0x23004050,0x23004d88),(0x23004288,0x23004d1c),(0x230042c6,0x23004cc8),(0x230042e8,0x23004cc8),(0x23004306,0x23004cc8),(0x2300431e,0x23004cc8),(0x23004584,0x23004d88),(0x230045aa,0x23004d88),(0x2300478a,0x23004d88),(0x23004796,0x23004d88),(0x230047a4,0x23004d88),(0x230047b0,0x23004d88)],hits
 # Known historical documented state area. Do not claim that this proves
 # every runtime alias or possible dynamic selector. It is supporting evidence.
 for path in (LAB.parent/'W81-R31-FAST-DIAG-LAB'/'firmware81.py',LAB.parent/'W86-R36-STREAM-LAB'/'firmware86.py'):
  s=path.read_text('utf-8');assert 'D=M.STATE' in s and 'D+124<=M.QUEUE2+298' in s
 # Native callback pointer configuration object is immutable and known stock;
 # dynamic configure receives pointer. Identity not universally enforced.
 assert im.u32(0xe089fa7+9)==motion.NATIVE_CALLBACK|1
 return dict(known_tail_start=hex(TAIL),end_exclusive=hex(TAIL+48),ring2_capacity=8,ring2_stride=298,historical_state_bytes=124,queue_base_references=[hex(x) for x in refs[M.QUEUE]],known_direct_queue_callers=[[hex(a),hex(b)]for a,b in hits],tail_direct_references=0,producer_pointer=hex(refs[q.PRODUCER|1][0]),native_callback_literals=[hex(v) for v in refs[q.CALLBACK]],dynamic_configuration=True)
def shadow(old):
 # W59-like complete-snapshot variant exists only in RAM of the emulator.
 # No new code files for deployment, no actual firmware generated.
 im=copy.copy(old);im.mem=dict(old.mem);data=bytearray(old.data)
 changes=q.edits(old,False)
 changes[q.INIT]=bytes.fromhex('08230622') # preserve eight records
 changes[0xe07f2cc]=TAIL.to_bytes(4,'little')
 for a,z in changes.items():
  for i,v in enumerate(z):
   assert a+i in im.mem;im.mem[a+i]=v;data[a+i-im.base]=v
 im.data=bytes(data)
 return im
def init(m,modern):
 m.ends.add(q.INIT_END);m.run(q.INIT);m.ends.remove(q.INIT_END)
 buf=TAIL if modern else q.BUF
 assert m.u32(q.Q+8)==(6 if modern else 4) and m.u32(q.Q+12)==8
 assert m.u32(q.Q+16)==m.u32(q.Q+24)==m.u32(q.Q+28)==buf
 assert m.u32(q.Q+20)==buf+(48 if modern else 32)
 assert m.u32(q.Q+32)==0
def buffers(old):
 # Exercise all valid radio ring selectors' initialize plus both ring2
 # native writer/reader shapes using only legitimate stock lengths.
 with Arm(old,layout=S.LAYOUT) as m:
  expected=bytes(range(48));m.uc.mem_write(TAIL,expected)
  for selector in range(7):
   m.run(0xe0745bc,selector)
   assert bytes(m.uc.mem_read(TAIL,48))==expected
  buf=0x23021000;dest=0x23021100
  cases=0
  for n in range(1,7):
   m.run(0xe0745bc,2);assert m.byte(M.QUEUE2+4)==8
   for i in range(8):
    payload=bytes([i+1])*n;m.uc.mem_write(buf,payload);assert m.run(0xe074604,2,buf,n)==1
   assert m.run(0xe074604,2,buf,n)==0
   for i in range(8):
    assert m.run(0x23004d1c,2,dest,dest+12)==1
    assert bytes(m.uc.mem_read(dest,n))==bytes([i+1])*n and m.byte(dest+12)==n
   assert m.run(0x23004d1c,2,dest,dest+12)==0
   assert bytes(m.uc.mem_read(TAIL,48))==expected;cases+=1
  m.run(0xe0745bc,2);assert m.byte(M.QUEUE2+4)==8
  for i in range(8):
   m.uc.mem_write(buf,bytes([i+1])*4);assert m.run(0x23004c54,2,buf,4)==1
  assert m.run(0x23004c54,2,buf,4)==0
  for i in range(8):
   assert m.run(0x23004cc8,2,dest,4)==1 and bytes(m.uc.mem_read(dest,4))==bytes([i+1])*4
  assert m.run(0x23004cc8,2,dest,4)==0
  assert bytes(m.uc.mem_read(TAIL,48))==expected
 return dict(stock_ring_init_selectors=7,stock_ring2_length_coded_cases=cases,raw_ring2_4_byte_wrap=True)
def check_queues(im,modern):
 missing=dup=cases=0
 with Arm(im,layout=S.LAYOUT) as m:
  received=[];m.stub(motion.NATIVE_CALLBACK,effect=lambda c:received.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
  m.ends.add(END)
  for mode,rate,n in itertools.product((0,1),(1,2,4,8),range(1,9)):
   init(m,modern);q.configure(m,mode,0,rate)
   received.clear();expected=[]
   for i in range(n):
    sample=q.payload(i);q.produce(m,sample);expected.append(q.decode(sample))
   assert m.u32(q.Q+32)==n
   for i in range(n):m.run(q.THREAD)
   assert m.u32(q.Q+32)==0 and received==(expected if modern else [expected[-1]]*n)
   missing+=sum(v not in received for v in expected)
   dup+=len(received)-len(set(received))
   cases+=1
  init(m,modern);q.configure(m,1,0,8);received.clear()
  for i in range(9):q.produce(m,q.payload(i))
  assert m.u32(q.Q+32)==1;m.run(q.THREAD);assert received==[q.decode(q.payload(8))]
 return dict(cases=cases,missing=missing,duplicated=dup,ninth_purges=True)
def reset_interleave(im,modern):
 # A successful dequeue may be followed by native purge, then a new motion
 # notification in the next sensor lifecycle, and only then the old callback.
 with Arm(im,layout=S.LAYOUT) as m:
  received=[];m.stub(motion.NATIVE_CALLBACK,effect=lambda c:received.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
  init(m,modern);q.configure(m,1,0,8);q.produce(m,q.payload(1))
  m.setreg('sp',S.LAYOUT.stack);m.setreg('lr',m.stop|1)
  h=m.uc.hook_add(UC_HOOK_CODE,lambda u,pc,n,d:u.emu_stop(),begin=0xe07ef7c,end=0xe07ef7c)
  m.uc.emu_start(q.THREAD|1,m.stop,count=20000);m.uc.hook_del(h)
  assert m.reg('pc')==0xe07ef7c and m.u32(q.Q+32)==0 and not received
  ctx=m.uc.context_save()
  # Independent emulated stack for native purge; no nested emu_start.
  m.setreg('sp',S.LAYOUT.stack-0x8000);m.setreg('lr',m.stop|1);m.setreg('r0',q.Q)
  m.uc.emu_start(PURGE|1,m.stop,count=20000)
  assert m.reg('pc')==m.stop and m.u32(q.Q+32)==0
  # A fresh report following purge/reconfigure.
  m.uc.mem_write(q.INPUT,q.payload(9));m.setreg('sp',S.LAYOUT.stack-0x8000);m.setreg('lr',m.stop|1)
  m.setreg('r0',q.INPUT);m.setreg('r1',6);m.uc.emu_start(q.PRODUCER|1,m.stop,count=20000)
  assert m.reg('pc')==m.stop and m.u32(q.Q+32)==1
  m.uc.context_restore(ctx);m.ends.add(END);m.uc.emu_start(0xe07ef7d,m.stop,count=20000);assert m.reg('pc')==END
  assert received==[q.decode(q.payload(1 if modern else 9))]
  m.run(q.THREAD);assert received[-1]==q.decode(q.payload(9))
  return [x.hex()for x in received]
def main():
 assert __debug__
 old=baseline();refs=audit(old);n=shadow(old)
 checks=buffers(old);a=check_queues(old,False);b=check_queues(n,True)
 c=reset_interleave(old,False);d=reset_interleave(n,True)
 report=dict(stock=refs,native_ring_bounds=checks,stock_backlog=a,shadow_backlog=b,stock_after_purge=c,hypothetical_after_purge=d,blocker='complete snapshot already dequeued from prior lifecycle remains on private worker stack after native purge; no proven generation fence preventing dispatch into new configuration. The dynamic callback pointer is loaded immediately before dispatch. Do not ship or claim complete lifecycle invariants.',model_only=True,firmware_generated=False,hardware_tested=False)
 (LAB/'backlog-audit.json').write_text(json.dumps(report,indent=2)+'\n','utf-8')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
