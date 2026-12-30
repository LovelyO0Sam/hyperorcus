"""W113 native cancellation replay. No device APIs or hardware access."""
from pathlib import Path
import ctypes,itertools
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
from firmware import *
import phase_motion_queue_candidate as q
from ORCUS import motion
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
TCB=0x23021000
CUR=0x2300de40
GET=0xe07d494
SCHED=0xe07df70
PURGE=0xe08561a
END=0xe07ef86
def baseline():
 p=LAB.parent/'W112-LAB'/'W112-RELEASE.hex'
 assert sha(p)=='59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e'
 return Image(p)
def static(old,new):
 assert old.entry==new.entry and old.mem.keys()==new.mem.keys()
 delta={p for p in old.mem if old.mem[p]!=new.mem[p]}
 assert delta and delta<=set(range(q.THREAD,q.THREAD_END))
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 refs=[];pointers=[]
 for base,data in [(old.base,old.data)]+[(dst,old.get(src,n)) for src,dst,n in S.LAYOUT.copies]:
  for i in range(len(data)-3):
   dest=int.from_bytes(data[i:i+4],'little')&~1
   if q.THREAD<=dest<q.THREAD_END:pointers.append((base+i,dest))
  for j in range(0,len(data)-3,2):
   h=data[j]|data[j+1]<<8
   if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   ins=next(d.disasm(data[j:j+4],base+j,1),None)
   if ins and ins.mnemonic.startswith(('b','cb')) and '#' in ins.op_str:
    try:t=int(ins.op_str.split('#')[-1],0)&~1
    except ValueError:continue
    if q.THREAD<=t<q.THREAD_END and not q.THREAD<=ins.address<q.THREAD_END:refs.append((ins.address,t))
 assert pointers==[(0xe07f2e4,q.THREAD)] and not refs
 assert old.get(q.INIT,12)==new.get(q.INIT,12)
 assert old.get(PURGE,0x86)==new.get(PURGE,0x86)
 assert old.get(GET,0xc2)==new.get(GET,0xc2)
 return dict(changed_bytes=len(delta),start=hex(q.THREAD),span_bytes=q.THREAD_END-q.THREAD,direct_interior_entries=0,entry_pointer=hex(pointers[0][0]),queue_layout_unchanged=True)
def configure(m,mode=1,direct=0,rate=8):
 q.init(m,(4,8))
 q.configure(m,mode,direct,rate)
 m.ends.add(END)
 m.uc.mem_write(q.BUF,bytes(32));m.uc.mem_write(q.NEXT,b'\x77'*4)
def callback(m):
 data=bytes(m.uc.mem_read(m.reg('r0'),6))
 assert m.reg('r0')==q.SAMPLE
 return (data,m.reg('sp'),m.uc.reg_read(UC_ARM_REG_BASEPRI),m.uc.reg_read(UC_ARM_REG_PRIMASK),m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000)
def ordinary(im):
 out=[]
 with Arm(im,layout=S.LAYOUT) as m:
  cb=[];m.stub(motion.NATIVE_CALLBACK,effect=lambda a:cb.append(callback(a)) or 0)
  for mode,direct,rate,depth,pri,mask in itertools.product((0,1),(0,1),(1,2,4,8),(1,2,3,4,5,6,7,8),(0,0x60),(0,1)):
   configure(m,mode,direct,rate);cb.clear()
   m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   for i in range(depth):q.produce(m,q.payload(i))
   assert m.u32(q.Q+32)==depth
   for j in range(depth):m.run(q.THREAD)
   assert len(cb)==depth and all(v[0]==q.decode(q.payload(depth-1)) for v in cb)
   assert m.u32(q.Q+32)==0 and m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert m.uc.mem_read(q.NEXT,4)==b'\x77'*4
   out.append((tuple(cb),bytes(m.uc.mem_read(q.Q,40)),bytes(m.uc.mem_read(q.BUF,32))))
  # Stock overflow and wrap policy stays exactly eight notices, ninth purges.
  configure(m)
  for i in range(9):q.produce(m,q.payload(i))
  assert m.u32(q.Q+32)==1;cb.clear();m.run(q.THREAD)
  assert [x[0] for x in cb]==[q.decode(q.payload(8))]
  for i in range(24):
   q.produce(m,q.payload(i));m.run(q.THREAD)
   assert cb[-1][0]==q.decode(q.payload(i))
  assert m.u32(q.Q+32)==0
 return out
def purge_status(im):
 with Arm(im,layout=S.LAYOUT) as m:
  configure(m);m.put32(q.Q,TCB);m.put32(q.Q+4,TCB)
  m.uc.mem_write(TCB,bytes(200));m.put32(TCB,q.Q);m.put32(TCB+4,q.Q)
  m.put32(TCB+0x88,0xa5a5a5a5)
  # Native list removal, TCB error store, ring purge are executed.
  # Only scheduling/timeout services are modeled.
  for p in (0xe085c28,0xe085a66):m.stub(p,value=0)
  m.stub(0xe07e098,effect=lambda c:(c.uc.reg_write(UC_ARM_REG_BASEPRI,c.reg('r1')) or 0))
  m.run(PURGE,q.Q)
  assert m.u32(q.Q)==m.u32(q.Q+4)==q.Q
  assert m.u32(q.Q+32)==0 and m.u32(TCB+0x88)==0xffffffdd
  assert m.u32(q.Q+24)==m.u32(q.Q+28)
  return m.u32(TCB+0x88)
def failures(im,modern,err):
 rows=0;stale=0;recover=0
 for mode,rate,count,pri,mask in itertools.product((0,1),(1,8),(1,2,3),(0,0x60),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   configure(m,mode,0,rate)
   m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   calls=[];events=[];old=q.decode(q.payload(2));fresh=q.decode(q.payload(17))
   m.uc.mem_write(q.SAMPLE,old);m.put32(CUR,TCB);m.uc.mem_write(TCB,bytes(200))
   def block(c):
    calls.append(1)
    assert c.reg('r2')==q.Q and c.reg('r0')==q.Q+8
    sp_dest=c.u32(TCB+0x10);assert sp_dest==S.LAYOUT.stack-20
    if len(calls)<=count:
     # Native purge oracle writes this same TCB return value.
     c.put32(TCB+0x88,err);r=err
    else:
     # Native successful delivery writes the 4-byte notice in the waiting stack.
     c.uc.mem_write(sp_dest,b'\xff\0\0\0');c.uc.mem_write(q.SAMPLE,fresh);r=0
    c.uc.reg_write(UC_ARM_REG_BASEPRI,c.reg('r1'));return r
   m.stub(SCHED,effect=block);m.stub(motion.NATIVE_CALLBACK,effect=lambda c:events.append(callback(c)) or 0)
   m.run(q.THREAD)
   if modern:
    assert [e[0] for e in events]==[fresh] and len(calls)==count+1
    recover+=1
   else:
    assert [e[0] for e in events]==[old] and len(calls)==1;stale+=1
   assert events[0][2]==pri and events[0][3]==mask
   rows+=1
 return dict(cases=rows,stale_callbacks=stale,reacquired_after_valid= recover)
def main():
 assert __debug__
 old=baseline();b,new=build()
 pre=Image(LAB/'W113-OFFLINE-CANDIDATE.hex')
 assert sha(LAB/'W113-OFFLINE-CANDIDATE.hex')=='0470de475283553726cdbbb07be3459fd17e630423ca4f46b1c7351624510c52'
 evidence=static(old,pre)
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 handled=[v for v in b.allocations if v['name']=='read_only'];h,=handled;start=int(h['address'],16)
 ins,=[i for i in d.disasm(pre.get(start,h['bytes']),start) if i.mnemonic=='movw' and i.op_str=='r0, #0x112']
 post,=d.disasm(new.get(ins.address,4),ins.address)
 assert post.mnemonic=='movw' and post.op_str=='r0, #0x113'
 diff={p for p in pre.mem if pre.mem[p]!=new.mem[p]}
 assert pre.mem.keys()==new.mem.keys() and pre.entry==new.entry and diff=={0xe08616e} and ins.address==0xe08616c
 schema=dict(address=hex(ins.address),prior=pre.get(ins.address,4).hex(),now=new.get(ins.address,4).hex(),changed_bytes=1)
 e1=purge_status(old);e2=purge_status(new);assert e1==e2==0xffffffdd
 o=ordinary(old);n=ordinary(new);assert o==n and len(o)==512
 # Compare error -> successful delivery on native blocking get path, with
 # scheduling services modeled. Neither hardware nor actual RTOS is run.
 a=failures(old,False,e1);c=failures(new,True,e2)
 assert a['cases']==c['cases']==48 and a['stale_callbacks']==48 and c['stale_callbacks']==0 and c['reacquired_after_valid']==48
 report=dict(patch=evidence,parent_sha256=sha(LAB.parent/'W112-LAB'/'W112-RELEASE.hex'),schema='0x0113',schema_patch=schema,normal_queue_cases=len(o),native_purge_tcb_status=hex(e1),stock_overflow_policy='unchanged 8 slots; ninth purges',native_callback_abi='same pointer, data, stack location, masks and NZCV; private worker r4 no longer caches global pointer',old=a,new=c,known_limitation='stock notification queue still repeats the latest sample under backlog; this patch only fixes canceled/failed get, not sample buffering or exposure feedback',hardware_tested=False,physical_io=False)
 # Save candidate only after native comparisons.
 path=LAB/'W113-RELEASE.hex';b.write(path);check=Image(path);assert check.mem==new.mem and check.entry==old.entry
 report['candidate_sha256']=sha(path)
 (LAB/'regression.json').write_text(json.dumps(report,indent=2)+'\n','utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
