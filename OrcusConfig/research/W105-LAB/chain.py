"""Native burst -> scheduler -> queue -> worker -> calibration + restoration requests.
Clock, SPI I/O, callbacks, OS queue delivery are synthetic. Never enter reset."""
from stock import *
from calibration import variants
from itertools import product
def chain(image,first,second,ready):
 with Arm(image,layout=S.LAYOUT) as m:
  for p in (0x2300df60,0x2300df64,0x2300df68,0x2300df6c,0x2300df70,0x2300df74,0x2300df78,0x2300df7c,0x2300df80):m.put32(p,0)
  m.uc.mem_write(0x2300f382,b'\1')
  data=0x23020000
  m.uc.mem_write(data,bytes([first,second,1,2,3,4]))
  plan=ready if isinstance(ready,tuple) else (ready,)*3
  pending=[];requests=[];bursts=[];polls=[];delivered=[]
  def queue(c):
   assert c.reg('r0')==0x2300deb8
   pending.append(c.u32(c.reg('r1')));return 0
  def dequeue(c):
   delivered.append(pending.pop(0));c.put32(c.reg('r1'),delivered[-1]);return 0
  m.stub(0xe087d84,effect=queue);m.stub(0xe07d494,effect=dequeue)
  for a in (0xe07eb1c,0xe07ef94,0xe07e2c0,0xe087d62,S.WRITE):m.stub(a,1)
  def rd(c):
   r=c.reg('r0')
   if r==108:polls.append(1)
   c.uc.mem_write(c.reg('r1'),bytes([128 if r==108 and (len(polls)-1)%46+1==plan[len(delivered)-1] else 183 if r==21 else 0]))
   return 1
  m.stub(S.READ,effect=rd)
  m.stub(0xe06dc34,1,effect=lambda c:bursts.append((c.reg('r0'),c.reg('r1'))))
  for a in (0xe07ee04,0xe07edcc,0xe07ed94,0xe07ed24,0xe07ecec,0xe07ed5c,0xe07ecb4,0xe07ee48):
   m.stub(a,effect=lambda c,fn=a:requests.append(fn))
  m.ends.update([0xe07eaf8,0xe07f4f0])
  m.run(0xe07eee0,data,6)
  m.run(0xe07efbc)
  if first&32 and second in (0xb7,0xbf):
   assert bursts==[(22,6)] and not pending
   return 'native_read'
  assert not bursts and pending==[10] and not m.byte(0x2300f382)
  for i in range(3):
   assert pending==[10]
   m.run(0xe07f3b0,count=100000)
   if not pending:break
  assert not pending and delivered==[10]*len(delivered)
  successful=next((i for i,n in enumerate(plan) if n<=45),None)
  if successful is not None:
   assert len(delivered)==successful+1 and m.u32(0x2300df74)==0
   ready=46*successful+plan[successful]
   assert len(requests)==8 and len(polls)==ready and m.byte(0x2300f382)
   assert m.reg('pc')==0xe07f4f0 and m.u32(0x2300df74)==0
   return 'restore_requested'
  assert len(delivered)==3 and len(polls)==138 and m.reg('pc')==0xe07eaf8 and not requests
  return 'reset_branch'
if __name__=='__main__':
 from collections import Counter
 results={}
 for name,image in variants():
  results[name]=Counter(chain(image,*args) for args in product([0,32,160,128],[183,191,0,255],[1,24,45,46,47,(46,24,47),(47,46,45)]))
 assert all(r==results['stock'] for r in results.values())
 print(json.dumps(dict(mock_io=True,physical=False,results=results),indent=2))

