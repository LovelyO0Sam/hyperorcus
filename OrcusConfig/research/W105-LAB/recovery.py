"""Replay stock worker dispatch. Terminate before reset. No hardware."""
from calibration import variants
from stock import *
def case(image,event,counter,success,flag=1,identity=0xb7):
 with Arm(image,layout=S.LAYOUT) as m:
  m.put32(0x2300df74,counter);m.put32(0x2300df7c,0)
  m.uc.mem_write(0x2300f377,bytes([identity,flag]))
  for p in (0x2300df60,0x2300df64,0x2300df68,0x2300df6c):m.put32(p,0)
  m.stub(0xe07d494,effect=lambda c:c.put32(c.reg('r1'),event))
  m.stub(0xe087d62)
  m.stub(0xe07f078,int(success))
  sent=[];restored=[]
  m.stub(0xe087d84,effect=lambda c:sent.append(c.u32(c.reg('r1'))))
  for a in (0xe07ee04,0xe07edcc,0xe07ed94,0xe07ed24,0xe07ecec,0xe07ed5c,0xe07ecb4,0xe07ee48):
   m.stub(a,effect=lambda c,fn=a:restored.append(fn))
  m.ends.update([0xe07eaf8,0xe07f4f0])
  m.run(0xe07f3b0)
  stop=m.reg('pc')
  called=sum(a==0xe07f078 for a,_,_ in m.calls)
  skip=event==1 and not flag and identity in (0xb7,0xbf)
  assert called==int(not skip)
  assert len(restored)==8*int(success and not skip)
  if skip:assert not sent and m.u32(0x2300df74)==counter
  elif success:assert not sent and m.u32(0x2300df74)==0
  elif counter+1<=(1 if event==1 else 2):
   assert sent==[10] and m.u32(0x2300df74)==counter+1
  else:assert stop==0xe07eaf8 and not sent and m.u32(0x2300df74)==0
  return dict(event=event,counter=counter,success=success,flag=flag,identity=identity,called=called,restore_requests=len(restored),sent=sent,reset_branch=stop==0xe07eaf8)
if __name__=='__main__':
 import itertools
 images=list(variants());rows=[]
 for args in itertools.product([1,10],range(4),[0,1],[0,1],[0xb7,0xbf,0]):
  cases=[case(i,*args) for _,i in images]
  assert cases[0]==cases[1]==cases[2]
  rows.append(cases[0])
 print(json.dumps(dict(model_only=True,images=3,per_image=len(rows),cases=rows),indent=2))
