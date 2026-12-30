"""R27: actual native USB worker and completion callback; physical endpoint stub."""
from pair import *
from phase_timing_w9 import BUSY,COMPLETE,check_entries
from phase_slot_w11 import endpoint_tests
from unicorn import UC_HOOK_CODE
import itertools
Q=0x23006b18+1280;FIRST=USB_HEAD;END=0x23001a3e

def setup(c,n,i,busy):
 hid.reset_queue(c,Q,n,i,25,3);c.put32(BUSY,busy);c.uc.mem_write(0x23008b7d,b'\0');c.setreg('r6',0x23008b52)

def interleave(im,new,n,i,rc):
 cut=0x23001a12 if new else 0x23001a16
 with Arm(im,layout=R.LAYOUT) as c:
  offers=[];c.stub(0x230039a0,effect=lambda a:offers.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or rc)
  setup(c,n,i,1);c.ends.add(cut);c.run(FIRST);ctx=c.uc.context_save();c.ends.remove(cut)
  c.run(COMPLETE);callback=tuple(offers);state=c.u32(BUSY)
  c.uc.context_restore(ctx);c.ends.add(END);c.uc.emu_start(cut|1,c.stop,count=10000);assert c.reg('pc')==END
  resumed=tuple(offers[len(callback):]);assert c.byte(Q+1)==int(n==1)
  return callback,resumed,state,c.u32(BUSY)

def check(old,new):
 check_entries(old,R.LAYOUT,[(FIRST,FIRST+18),(RF(FIRST),RF(FIRST+18))])
 assert endpoint_tests(old)==endpoint_tests(new)  # normal route + completion instruction parity
 snapshots=[];savings=[];empty=[]
 for image in (old,new):
  rows=[]
  with Arm(image,layout=R.LAYOUT) as c:
   offers=[];trace=[];c.stub(0x230039a0,effect=lambda a:offers.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or rc)
   c.add_hook(UC_HOOK_CODE,lambda u,p,z,d:trace.append(p));c.ends.add(END)
   for n,i,busy,rc in itertools.product((0,1,2,25),range(25),(0,1),(0,1,255)):
    setup(c,n,i,busy);offers.clear();trace.clear();c.run(FIRST)
    rows.append((tuple(offers),c.u32(BUSY),bytes(c.uc.mem_read(Q,640)),len(trace),n,busy))
  snapshots.append(rows)
 for a,b in zip(*snapshots):
  assert a[:3]==b[:3] and a[4:]==b[4:]
  if a[5] and a[4]:savings.append(a[3]-b[3])
  elif not a[4] and not a[5]:empty.append(b[3]-a[3])
  elif a[4] and not a[5]:assert a[3]==b[3]
 assert min(savings)>0
 duplicates=0;cases=0
 for n,i,rc in itertools.product((1,2,25),range(25),(0,1,255)):
  a=interleave(old,False,n,i,rc);b=interleave(new,True,n,i,rc);assert a[0]==b[0] and not b[1]
  if n==1:assert a[1] and not b[2] and not b[3];duplicates+=1
  cases+=1
 return dict(direct_cases=len(snapshots[0]),ordinary_endpoint_cases=150,interleave_cases=cases,old_duplicate_final_head_cases=duplicates,new_duplicate_final_head_cases=0,busy_nonempty_instructions_saved=sorted(set(savings)),empty_free_extra_instructions=sorted(set(empty)),physical_usb_timing=False,preemption_order_synthetic=True)
if __name__=='__main__':
 old=baseline();print(check(receiver_r26(old),receiver(old)))
