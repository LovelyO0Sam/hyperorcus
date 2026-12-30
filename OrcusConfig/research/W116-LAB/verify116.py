"""W116 USB submission ownership and native differential; never calls physical USB."""
from firmware import *
import ctypes,itertools,inspect
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
import phase_usb_submit_copy_candidate as w3
import phase_usb_submit_lifecycle as life
from phase_hid_record_init_candidate import SPECS,matrix,mouse_life
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
ENTRY=0xe06ea84;END=0xe06ead8
BUSY=w3.BUSY;STABLE=w3.STABLE;SCRATCH=w3.SCRATCH;FIRST=w3.FIRST;DONE=w3.DONE
DRIVER=w3.SUBMIT
STAGE=0xe06e0ee
P1=0x23022000;P2=0x23022020
A=b'ABCDEFGH';B=b'abcdefgh'
def baseline():
 p=LAB.parent/'W113-LAB'/'W113-RELEASE.hex'
 assert sha(p)=='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137'
 return Image(p)
def static(old,new):
 local=w3.candidate(old)
 oldproof=life.static_audit(old,local)
 assert oldproof['changed_bytes']==42
 diff={a for a,v in local.mem.items()if new.mem[a]!=v}
 assert diff and diff<=set(range(ENTRY,END))
 assert old.mem.keys()==new.mem.keys() and old.entry==new.entry
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);refs=[];ptr=[];callers=[]
 for base,data in [(old.base,old.data)]+[(dst,old.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  for j in range(len(data)-3):
   t=int.from_bytes(data[j:j+4],'little')&~1
   if ENTRY<=t<END:ptr.append((base+j,t))
  for j in range(0,len(data)-3,2):
   h=data[j]|data[j+1]<<8
   if h&0xf800 not in (0xe000,0xf000)and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   i=next(d.disasm(data[j:j+4],base+j,1),None)
   if i and i.mnemonic.startswith(('b','cb'))and '#'in i.op_str:
    try:t=int(i.op_str.split('#')[-1],0)&~1
    except ValueError:continue
    if ENTRY<=t<END and not ENTRY<=i.address<END:refs.append((i.address,t))
    if t in (ENTRY,0x230068c0):callers.append(i.address)
 assert old.u32(0xe06ea38)==0x2300bbbc and refs==[(0xe06e0fc,ENTRY),(0xe06ea38,0xe06eaaa)] and ptr==[(0xe08f1dc,ENTRY),(0x230068c4,ENTRY)],(refs,ptr)
 assert callers==[0xe06e0fc,0x23002902,0x23002c9a],callers
 assert new.get(S.flash_source(0x230028ec),0x1a)==old.get(S.flash_source(0x230028ec),0x1a)
 assert [(i.mnemonic,i.op_str)for i in d.disasm(new.get(0xe06eace,4),0xe06eace)]==[('clrex','')]
 assert new.get(END,16)==old.get(END,16)
 return dict(local_snapshot=oldproof,claim_changed_bytes=len(diff),submit_callers=[hex(x)for x in callers],native_descriptor_unchanged=True,exclusive_monitor_cleared_on_busy_refusal=True,queue_layout_unchanged=True)
def equivalents(old,new):
 # Use the original prior W3 lifecycle fixture with semantically corresponding
 # SUBMIT boundaries remapped after the in-place 4-byte layout movement.
 src=inspect.getsource(life.explore)
 x="c.uc.mem_write(MESSAGE,bytes([event]))"
 assert src.count(x)==1
 src=src.replace(x,"if modern:at={0x0e06ea92:0x0e06ea8a,0x0e06eaaa:0x0e06eaa6,0x0e06eab4:0x0e06eab0}.get(at,at)\n            "+x)
 mods=life.__dict__.copy();exec(src,mods)
 a=mods['explore'](old,False);b=mods['explore'](new,True)
 counts=[]
 for j,(x,y)in enumerate(zip(a,b)):
  assert len(x)==len(y)
  diff=[i for i,(u,v)in enumerate(zip(x,y))if u!=v]
  counts.append(dict(group=j,cases=len(x),differences=diff))
 return counts
def fixture(m,mode=2,busy=0,ret=0):
 w3.setup(m,busy,0,mode);m.uc.mem_write(P1,A);m.uc.mem_write(P2,B);events=[]
 def driver(c):
  assert c.reg('r2')==STABLE
  events.append((c.reg('r1'),bytes(c.uc.mem_read(STABLE,8)),c.u32(BUSY)))
  return ret
 m.stub(DRIVER,effect=driver)
 return events
def third(im,modern):
 # The unmodified third direct button/status path already passes local stack
 # sp+4. Native SUBMIT consumes it before final driver callback.
 rows=[]
 with Arm(im,layout=S.LAYOUT)as m:
  for busy,mode,ret,flag,pri in itertools.product((0,1,2),(0,2),(0,0xff),(0,0x7f),(0,0x60)):
   events=fixture(m,mode,busy,ret);m.uc.mem_write(S.LAYOUT.stack+3,bytes([flag]))
   m.setreg('r0',0);m.uc.reg_write(UC_ARM_REG_BASEPRI,pri)
   m.ends.add(0x23002906);m.run(0x230028ec)
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.reg('sp')==S.LAYOUT.stack
   delivered=busy!=1 and mode==2
   if delivered:assert events==[(8,bytes([flag])+bytes(7),1)]
   else:assert not events
   rows.append((m.reg('r0'),m.u32(BUSY),tuple(events),bytes(m.uc.mem_read(STABLE,8))))
 return rows
def pause(m,entry,stop,args=(),sp=None):
 m.setreg('sp',S.LAYOUT.stack if sp is None else sp);m.setreg('lr',m.stop|1)
 for j,v in enumerate(args):m.setreg('r'+str(j),v)
 h=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,z:u.emu_stop(),begin=stop,end=stop)
 m.uc.emu_start(entry|1,m.stop,count=100000);m.uc.hook_del(h)
 assert m.reg('pc')==stop,hex(m.reg('pc'))
 return m.uc.context_save()
def resume(m,ctx,entry):
 m.uc.context_restore(ctx);m.uc.emu_start(entry|1,m.stop,count=100000);assert m.reg('pc')==m.stop;return m.reg('r0')
def collision(im,modern):
 with Arm(im,layout=S.LAYOUT)as m:
  events=fixture(m)
  stop=0xe06ea94 if modern else 0xe06ea9c
  first=pause(m,ENTRY,stop,(P1,8))
  # Nested legitimate second submit on private independent stack.
  m.setreg('sp',S.LAYOUT.stack-0x1000);m.setreg('lr',m.stop|1);m.setreg('r0',P2);m.setreg('r1',8)
  m.uc.emu_start(ENTRY|1,m.stop,count=100000)
  assert m.reg('pc')==m.stop and m.reg('r0')==0 and bytes(m.uc.mem_read(STABLE,8))==B
  r=resume(m,first,stop)
  assert [v[1]for v in events]==([B]if modern else [B,A])
  assert r==(0xff if modern else 0)
  assert bytes(m.uc.mem_read(STABLE,8))==(B if modern else A)
  return dict(final_return=r,submissions=[p.hex()for _,p,_ in events],stable_after=bytes(m.uc.mem_read(STABLE,8)).hex(),previous_descriptor_bytes_preserved=modern)
def stage_frame(m,sp,data):
 # Exact native FIRST stack frame: PUSH LR then SUB 0x24; 8-aligned report
 # at SP+8, original return LR at SP+0x24. Begin after valid head peek/busy test.
 m.uc.mem_write(sp,bytes(40));m.uc.mem_write(sp+8,data);m.put32(sp+0x24,m.stop|1)
def scratch_order(im,modern,which):
 with Arm(im,layout=S.LAYOUT)as m:
  events=fixture(m)
  spb=S.LAYOUT.stack-40;spa=S.LAYOUT.stack-0x1000-40
  stage_frame(m,spb,B);stage_frame(m,spa,A)
  # B has staged its private native queue record. For old code this is a
  # shared buffer. Suspend immediately before claim, or just after claim.
  at=(0xe06ea94 if modern else 0xe06ea9c)if which=='before'else(0xe06eaa6 if modern else 0xe06eaaa)
  ctxb=pause(m,STAGE,at,sp=spb)
  # A had already passed its caller busy check. It starts staging before B
  # claim (pause at helper entry) or after (runs through ordinary refusal).
  if which=='before':
   ctxa=pause(m,STAGE,ENTRY,sp=spa)
   resume(m,ctxb,at)
   resume(m,ctxa,ENTRY)
  else:
   m.setreg('sp',spa);m.setreg('lr',m.stop|1);m.uc.emu_start(STAGE|1,m.stop,count=100000);assert m.reg('pc')==m.stop
   resume(m,ctxb,at)
  assert len(events)==1 and events[0][1]==(B if modern else A)
  assert bytes(m.uc.mem_read(STABLE,8))==(B if modern else A)
  return dict(order=which,delivered=events[0][1].hex(),winner_expected=B.hex(),matches=modern)
def retry_native(new,compete=False,release=False):
 # Stop before actual native STLEX, execute actual CLREX instruction as an
 # explicit emulated exclusive monitor invalidation, then run native retry.
 # Not a claim that any particular IRQ is observed in the hardware.
 with Arm(new,layout=S.LAYOUT)as m:
  events=fixture(m,ret=0xff if release else 0)
  at=0xe06eac4 if release else 0xe06ea9e
  pending=pause(m,ENTRY,at,(P1,8))
  # Context remains live; avoid restoring a preserved monitor after CLREX.
  m.uc.emu_start(0xe06eacf,0xe06ead2,count=1)
  assert m.reg('pc')==0xe06ead2
  if compete:m.put32(BUSY,1)
  retr=[]
  def code(u,pc,n,d):
   if pc in (0xe06eaa2,0xe06eac8):retr.append(m.reg('r1'))
  m.add_hook(UC_HOOK_CODE,code);m.uc.emu_start(at|1,m.stop,count=100000)
  assert m.reg('pc')==m.stop and retr and retr[0]!=0,(retr,hex(m.reg('pc')))
  if compete:
   assert not events and m.reg('r0')==0xff and m.u32(BUSY)==1
  elif release:
   assert len(events)==1 and m.u32(BUSY)==0 and m.reg('r0')==0xff and retr[-1]==0
  else:
   assert len(events)==1 and m.reg('r0')==0 and m.u32(BUSY)==1 and retr[-1]==0
  return dict(exclusive_statuses=retr,other_claim=compete,release_retry=release,submissions=len(events),final_busy=m.u32(BUSY))
def main():
 assert __debug__
 old=baseline();b,new=build();rep=static(old,new)
 ordinary=equivalents(old,new)
 print('fixture groups',ordinary,flush=True)
 assert all(not x['differences'] for x in ordinary)
 a=third(old,False);c=third(new,True);assert a==c and len(a)==48
 co=collision(old,False);cn=collision(new,True)
 scratch=[dict(old=scratch_order(old,False,x),new=scratch_order(new,True,x)) for x in ('before','after')]
 retry=[retry_native(new),retry_native(new,compete=True),retry_native(new,release=True)]
 report=dict(patch=rep,serialized_fixture=ordinary,third_caller_cases=len(a),conditional_double_entry=dict(stock=co,new=cn),scratch_contender=scratch,exclusive_retry=retry,hardware_tested=False,actual_irq_reachability=False,physical_latency=False,queue_epoch_not_proven=True)
 path=LAB/'W116-OFFLINE-CANDIDATE.hex';b.write(path);chk=Image(path);assert chk.mem==new.mem and chk.entry==old.entry
 report['candidate_sha256']=sha(path)
 (LAB/'regression.json').write_text(json.dumps(report,indent=2)+'\n','utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
