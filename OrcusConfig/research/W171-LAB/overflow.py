from test134 import *
import random
def move(x,y,flag=0xa0):return bytes([flag,183])+struct.pack('<hh',x,y)
def model(row,data):
 if len(row)==8:
  if row[-1][:2]==data[:2]==b'\1\0':
   xy=[x+y for x,y in zip(struct.unpack('<hh',row[-1][2:]),struct.unpack('<hh',data[2:]))]
   if all(-32768<=v<=32767 for v in xy):
    row[-1]=data[:2]+struct.pack('<hh',*xy)
    return True
  row.pop(0)
 row.append(data)
 return False
def run():
 b,image=build()
 rng=random.Random(162)
 with Arm(image,layout=S.LAYOUT) as m:
  out=[]
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:out.append(cb(c)) or 0)
  n=merges=fallback=0
  for offset,mode,pri,mask in itertools.product(range(8),(0,1),(0,96),(0,1)):
   w.configure(m,mode,0,8)
   m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   row=[]
   def drain():
    out.clear();m.run(q.THREAD)
    assert out==[row.pop(0)]
   def send(raw):
    merged=model(row,q.decode(raw))
    q.produce(m,raw)
    assert len(row)==m.u32(q.Q+32) and bytes(m.uc.mem_read(q.NEXT,4))==b'\x77'*4
    assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
    return merged
   for _ in range(offset):send(move(1,-1));drain()
   for x,y,u,v,ok in [(32766,-32767,1,-1,True),(32767,1,1,0,False),(-32768,1,-1,0,False),(5,32767,2,1,False),(5,-32768,2,-1,False),(300,-200,-300,200,True)]:
    for j in range(7):send(move(j,-j))
    send(move(x,y));assert send(move(u,v))==ok
    while row:drain()
   for j in range(120):
    if row and rng.random()<0.25:drain()
    full=len(row)==8
    merged=send(move(rng.randrange(-80,81),rng.randrange(-80,81),rng.choice((160,160,160,168,32))))
    n+=1;merges+=merged;fallback+=full and not merged
   while row:drain()
  # Abnormal header previously went through purge and retry. Trap any call to purge.
  m.ends.add(0xe07ef3e)
  faults=0
  for off,val in [(12,0),(12,9),(32,9),(24,q.BUF+4),(28,q.BUF+4),(24,q.BUF+1),(24,q.BUF+32)]:
   w.configure(m,0,0,8)
   for j in range(8):q.produce(m,move(1,1))
   m.put32(q.Q+off,val)
   if off==24 and val in (q.BUF+1,q.BUF+32):m.put32(q.Q+28,val)
   saved=bytes(m.uc.mem_read(q.Q,76));q.produce(m,move(1,-1))
   assert m.reg('pc')==m.stop and saved==bytes(m.uc.mem_read(q.Q,76))
   faults+=1
  assert merges and fallback
  return dict(random_inputs=n,merges=merges,fallbacks=fallback,invalid_headers=faults,boundaries=384)
if __name__=='__main__':
 r=run();print(r);(LAB/'overflow.json').write_text(json.dumps(r,indent=2))
