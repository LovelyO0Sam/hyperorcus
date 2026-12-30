"""W35 actual wired worker and completion with physical driver stub; no HID."""
from pair import *
from phase_usb_submit_copy_candidate import setup,FIRST,DONE,Q,BUSY,STABLE,SUBMIT
from phase_timing_w9 import check_entries
from unicorn import UC_HOOK_CODE
import itertools

def check(old,new):
 check_entries(old,S.LAYOUT,[(0xe06e0dc,0xe06e0ee)])
 rows=[];cases=0;busy_save=[];empty_extra=[]
 for image in (old,new):
  snapshots=[]
  with Arm(image,layout=S.LAYOUT) as c:
   offers=[];trace=[];c.stub(SUBMIT,effect=lambda a:offers.append(bytes(a.uc.mem_read(STABLE,8))) or rc)
   c.add_hook(UC_HOOK_CODE,lambda u,p,z,d:trace.append(p))
   for entry,n,i,busy,mode,rc in itertools.product((FIRST,DONE),(0,1,2,25),range(25),(0,1),(0,2),(0,255)):
    offers.clear();trace.clear();setup(c,busy,n,mode,i);c.run(entry)
    snapshots.append((tuple(offers),c.u32(BUSY),bytes(c.uc.mem_read(Q,640)),bytes(c.uc.mem_read(STABLE,8)),len(trace),entry,n,busy))
  rows.append(snapshots)
 for a,b in zip(*rows):
  assert a[:4]==b[:4] and a[5:]==b[5:]
  if a[5]==FIRST and a[7] and a[6]:busy_save.append(a[4]-b[4])
  elif a[5]==FIRST and not a[6] and not a[7]:empty_extra.append(b[4]-a[4])
  elif a[6] and not a[7] or a[5]==DONE:assert a[4]==b[4]
 assert min(busy_save)>0
 for n,i,rc in itertools.product((1,2,25),range(25),(0,255)):
  pair=[]
  for image,at in ((old,0xe06e0e6),(new,0xe06e0e2)):
   with Arm(image,layout=S.LAYOUT) as c:
    offers=[];c.stub(SUBMIT,effect=lambda a:offers.append(bytes(a.uc.mem_read(STABLE,8))) or rc)
    setup(c,1,n,2,i);assert c.preempt((FIRST,()),(DONE,()),at)
    pair.append((tuple(offers),c.u32(BUSY),c.byte(Q+1)))
  a,b=pair
  if n==1:assert len(a[0])==1 and not b[0] and b[1:]==(0,1);cases+=1
  elif rc==0:assert a==b and len(b[0])==1
  else:assert len(a[0])==2 and len(b[0])==1 and not b[1]
 return dict(direct_cases=len(rows[0]),interleave_cases=150,old_duplicate_final_head_cases=cases,new_duplicate_final_head_cases=0,busy_nonempty_instructions_saved=sorted(set(busy_save)),empty_free_extra_instructions=sorted(set(empty_extra)),physical_usb_tested=False,synthetic_preemption=True)
if __name__=='__main__':
 from mouse23 import mouse
 from start_deadline import load
 old=load('w34_old_mouse',HERE.parent/'W34-R27'/'mouse23.py').mouse()[1]
 print(check(old,mouse()[1]))
