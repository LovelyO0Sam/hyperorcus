"""W112 USB producer offline W111/W112 compare; no device API."""
import ctypes,hashlib,json,importlib.util,itertools,inspect
from pathlib import Path
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
from firmware import *
from phase_hid_record_init_candidate import SPECS,static,matrix,mouse_life,D,reset_queue
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
from collections import Counter
P=SPECS['mouse'];a=P['site'];f=P['translate'](a)
def baseline():
 path=LAB.parent/'W111-LAB'/'W111-OFFLINE-CANDIDATE.hex'
 assert sha(path)=='8b2098aa69464764f04b79c097f64b40a5d8231cfbc7177dcebbb63e1d27e155'
 return Image(path)
def exact_window(im):
 # Observe precisely the local init sequence, the immediately following
 # overwrite of byte 0, native queue publication and caller state.
 rows=[]
 with Arm(im,layout=S.LAYOUT) as c:
  q=P['queue'];stack=S.LAYOUT.stack;active=False;steps=[];writes=[];after=[]
  def code(u,pc,n,d):
   nonlocal active
   if pc==a:active=True
   if pc==a+12:active=False
   if active:steps.append(pc)
   if pc in (a+12,a+18,P['push']):
    if pc==P['push'] and c.reg('r2')!=16:return
    ptr=c.reg('sp') if pc!=P['push'] else c.reg('r1')
    if pc!=P['push']:assert ptr==stack-56 and ptr%8==0
    after.append((pc,ptr,bytes(c.uc.mem_read(ptr,20)),c.uc.reg_read(UC_ARM_REG_APSR),c.reg('basepri'),c.uc.reg_read(UC_ARM_REG_PRIMASK)))
  def write(u,t,p,n,v,d):
   if active:writes.append((p,n,v))
  c.add_hook(UC_HOOK_CODE,code);c.add_hook(UC_HOOK_MEM_WRITE,write)
  for rate,pri,mask,initial in itertools.product(P['rates'],(0,0x60),(0,1),(0xa5,0x7f,0xff)):
   reset_queue(c,q,0,0,25,3)
   for other in P['siblings']:reset_queue(c,other,0,0,25,3)
   c.uc.mem_write(D,bytes(range(8)));c.uc.mem_write(stack-0x100,bytes([initial])*0x100)
   c.uc.mem_write(P['rate'],bytes([rate]));c.uc.mem_write(0x2300e1f7,b'\x43');c.uc.mem_write(M.native_lock.TRANSPORT,b'\0')
   c.uc.reg_write(UC_ARM_REG_BASEPRI,pri);c.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   c.uc.reg_write(UC_ARM_REG_APSR,0x98000000)
   for j in range(4,12):c.setreg(f'r{j}',0x98760000+j)
   steps.clear();writes.clear();after.clear();c.uc.ctl_flush_tb()
   rc=c.run(P['entry'],3,D,8)
   assert c.reg('sp')==stack and all(c.reg(f'r{j}')==0x98760000+j for j in range(4,12))
   assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and c.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert len(after)==3,after
   # Every initialization store is private, inside 16-byte local record.
   assert all(stack-56<=p and p+n<=stack-40 for p,n,v in writes)
   assert after[0][2][16:]==bytes([initial])*4
   assert after[1][2][:16]==bytes([3])+bytes(15) and after[1][2][16:]==bytes([initial])*4
   assert after[2][2][:16]==bytes([3,0,0x43,1,2,3,4,5,6,7,0,0,0,0,10,0])
   # Ignore ABI-clobberable stack record byte0 before immediate overwrite.
   final=(tuple(after[1:]),after[0][:2],after[0][2][1:],after[0][3:],rc,tuple(c.reg('r'+str(i)) for i in range(13)),bytes(c.uc.mem_read(q,640)))
   rows.append((len(steps),len(writes),final))
 return rows
def run():
 assert __debug__
 old=baseline();b,new=build()
 pre=Image(LAB/'W112-OFFLINE-CANDIDATE.hex')
 assert sha(LAB/'W112-OFFLINE-CANDIDATE.hex')=='2cff706a558d1e7ad94c5fdbbe40d485d36e52c04e6cc5420ea9a62bd8018ae6'
 rep=static(old,pre,P)
 delta={p for p in old.mem if old.mem[p]!=pre.mem[p]};assert old.mem.keys()==pre.mem.keys() and old.entry==pre.entry and len(delta)==10 and delta<=set(range(f,f+12))
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 handled=[v for v in b.allocations if v['name']=='read_only'];h,=handled;start=int(h['address'],16)
 sites=[i for i in d.disasm(pre.get(start,h['bytes']),start) if i.mnemonic=='movw' and i.op_str=='r0, #0x108']
 ins,=sites
 post,=d.disasm(new.get(ins.address,4),ins.address)
 assert post.mnemonic=='movw' and post.op_str=='r0, #0x112'
 diff={p for p in pre.mem if pre.mem[p]!=new.mem[p]}
 assert pre.mem.keys()==new.mem.keys() and pre.entry==new.entry and diff and diff<=set(range(ins.address,ins.address+4))
 schema=dict(address=hex(ins.address),previous=pre.get(ins.address,4).hex(),current=new.get(ins.address,4).hex(),changed_bytes=len(diff))
 # Native USB record initialization, 48 aligned private stack/PSR boundary cases.
 eo,en=exact_window(old),exact_window(new)
 assert len(eo)==len(en)==48
 assert all(x[2]==y[2] for x,y in zip(eo,en))
 # Existing stock queue producer fixture, bounded serial run, no mock USB handle.
 o,oc=matrix(old,P);n,nc=matrix(new,P)
 assert len(o)==len(n)==2304 and oc==nc
 assert all(x[:-2]==y[:-2] for x,y in zip(o,n))
 saved=sorted({x[-2]-y[-2] for x,y in zip(o,n)})
 assert min(saved)>0
 # Full lifecycle: fail alloc/enqueue, retries, disconnect/reconnect;
 # fixture executes only ARM image and stubs physical USB.
 ol=mouse_life(old,P);nl=mouse_life(new,P)
 assert ol==nl and len(ol)==32
 out=LAB/'W112-RELEASE.hex';b.write(out)
 chk=Image(out);assert chk.mem==new.mem and chk.entry==new.entry
 result=dict(parent_sha256=sha(LAB.parent/'W111-LAB'/'W111-OFFLINE-CANDIDATE.hex'),candidate_sha256=sha(out),patch=rep,schema_patch=schema,record_init_cases=48,init_counts_before=sorted({x[0] for x in eo}),init_counts_after=sorted({x[0] for x in en}),init_stores_before=sorted({x[1] for x in eo}),init_stores_after=sorted({x[1] for x in en}),queue_producer_cases=len(o),control_routes=len(oc),saved_thumb= saved,usb_lifecycles=len(ol),hardware_tested=False,physical_delay_measured=False,device_access=False)
 (LAB/'usb-regression.json').write_text(json.dumps(result,indent=2)+'\n','utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
