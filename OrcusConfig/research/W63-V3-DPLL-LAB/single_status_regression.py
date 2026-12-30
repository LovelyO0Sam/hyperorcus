from replay import *
from start_deadline import load
import phase_motion_queue_candidate as q
from itertools import product
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_CODE
def check():
 old=load('w61_status',HERE.parent/'W61-RING-READ-LAB'/'mouse23.py').mouse()
 new=mouse();rows={}
 for label,candidate in [('W61',old),('W63',new)]:
  b,im,fn,_=candidate;out=[]
  with Arm(im,layout=S.LAYOUT) as m:
   count=[0];reads=[]
   m.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,d:count.__setitem__(0,count[0]+1))
   m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append((p,z)),begin=q.INPUT,end=q.INPUT+5)
   for status,obs in product(range(256),(0,0xb7,0xbf,255)):
    m.ends.add(q.INIT_END);m.run(q.INIT);m.ends.remove(q.INIT_END);q.configure(m,1,0,8)
    raw=bytes([status,obs])+bytes.fromhex('0080ff7f')
    count[0]=0;reads.clear();q.produce(m,raw)
    data=bytes(m.uc.mem_read(FLAG+96,6));assert data==q.decode(raw)
    out.append((data,count[0],sum(p==q.INPUT for p,z in reads)))
  rows[label]=out
 assert all(a[0]==b[0] and a[1]-b[1]==1 and a[2]-b[2]==1 for a,b in zip(rows['W61'],rows['W63']))
 return dict(native_status_cases=len(rows['W61']),one_read_and_instruction_saved=True,physical_tested=False)
if __name__=='__main__':print(check())
