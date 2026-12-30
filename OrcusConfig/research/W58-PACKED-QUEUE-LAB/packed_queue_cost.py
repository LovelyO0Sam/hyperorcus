from replay import *
from start_deadline import load
import phase_motion_queue_candidate as q
from unicorn import UC_HOOK_CODE
from itertools import product
def check():
 old=load('w57_packed_cost',HERE.parent/'W57-QUEUE-LAB'/'mouse23.py').mouse()
 new=mouse();out={}
 for tag,candidate,kind in [('W57',old,(6,5)),('W58',new,(5,6))]:
  b,im,fn,_=candidate;rows=[]
  with Arm(im,layout=S.LAYOUT) as c:
   c.stub(motion.NATIVE_CALLBACK,value=0);c.ends.add(0x0e07ef86)
   ic=[0];c.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,d:ic.__setitem__(0,ic[0]+1))
   for rate,mode,direct in product((1,2,4,8),(0,1),(0,1)):
    q.init(c,kind);q.configure(c,mode,direct,rate)
    ic[0]=0;q.produce(c,q.payload(0));n=ic[0]
    ic[0]=0;c.run(q.THREAD);rows.append((n,ic[0]))
  out[tag]=rows
 assert set(out['W57'])=={(113,79)} and set(out['W58'])=={(108,85)}
 return {'cases':16,'W57_producer':113,'W57_worker':79,'W58_producer':108,'W58_worker':85,'physical_tested':False}
if __name__=='__main__':print(check())
