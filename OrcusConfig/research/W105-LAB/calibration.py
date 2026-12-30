from stock import *
def trial(image,ready):
 with Arm(image,layout=S.LAYOUT) as m:
  ops=[];polls=[];delays=[]
  for a in (0xe07eb1c,0xe07ef94,0xe07e2c0):m.stub(a,1)
  def delay(c):
   delays.append(c.reg('r0'))
  def rd(c):
   reg=c.reg('r0');val=0
   if reg==108:
    polls.append(len(ops));val=128 if len(polls)==ready else 0
   c.uc.mem_write(c.reg('r1'),bytes([val]));ops.append(('r',reg,val))
   return 1
  def wr(c):ops.append(('w',c.reg('r0'),c.reg('r1')));return 1
  m.stub(0xe087d62,effect=delay);m.stub(S.READ,effect=rd);m.stub(S.WRITE,effect=wr)
  result=m.run(0xe07f078,count=100000)
  n=min(ready,46)
  assert len(polls)==n and delays[-n:]==[1000]*n and result==int(ready<46)
  assert ops[polls[0]-1]==('w',34,1)
  close=ops[polls[-1]+1:]
  if result:assert close[:4]==[('w',34,0),('w',85,0),('w',64,0),('w',104,1)]
  else:assert close==[('w',127,20),('w',108,0),('w',127,0)]
  return result,ops,delays
def variants():
 yield 'stock',im
 for name in ['W102-ZERO-STACK-PREP-LAB','W104-LAB']:
  sys.path.insert(0,str(ROOT/name))
  b,image=__import__('prep'+name[1:4]).build()
  yield name,image
def main():
 v=list(variants())
 cases=[]
 for i in range(1,48):
  a=[trial(image,i) for _,image in v]
  assert a[0]==a[1]==a[2]
  status,ops,delays=a[0]
  cases.append(dict(first_ready=i,success=status,waits=delays.count(1000)))
 print(json.dumps(dict(model_only=True,hardware_timing=False,images=[n for n,_ in v],cases=cases),indent=2))
if __name__=='__main__':main()
