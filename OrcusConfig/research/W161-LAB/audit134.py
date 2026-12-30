from test134 import *
import random, nested
from verify import d
def audit(parent,new):
 diff={p for p in new.mem if new.mem[p]!=parent.mem[p]}
 assert parent.mem.keys()==new.mem.keys() and parent.entry==new.entry
 regions=[(0xe085ffc,0xe086288),(0xe07ef0a,0xe07ef38),(q.THREAD,q.THREAD_END)]+[(p,p+4) for p in (0xe07f1aa,0xe07f212,0xe07f7fc,0xe07f87a)]
 assert all(any(a<=p<b for a,b in regions)for p in diff)
 assert new.get(0xe07d3e0,0x17c)==parent.get(0xe07d3e0,0x17c)
 assert new.get(0xe08613c,32)==parent.get(0xe07d3e0,32)
 assert new.get(0xe0861a8,28)==parent.get(0xe07d494,28)
 for addr,refs in [(q.Q,[0xe07ef60,0xe07ef88,0xe07f2d0,0xe07f8cc]),(q.SAMPLE,[0xe07ef58,0xe07ef90]),(q.BUF,[0xe07f2cc]),(motion.NATIVE_CALLBACK|1,[0xe089fb0])]:
  assert [parent.base+j for j in range(len(parent.data)-3)if parent.data[j:j+4]==addr.to_bytes(4,'little')]==refs
 return len(diff)
def bootstrap(im):
 with Arm(im,layout=S.LAYOUT)as m:
  m.ends.update([0xe07f1ae,0xe07f216])
  for value in range(256):
   m.uc.mem_write(q.SAMPLE,bytes([value])*6)
   m.run(0xe07f1aa,nested.CFG)
   assert m.reg('r3')==motion.NATIVE_CALLBACK|1 and m.byte(q.SAMPLE)==128
   m.run(q.INIT)
   assert not m.byte(q.SAMPLE) and m.reg('r6')==m.reg('r7')==0
   assert m.u32(q.Q+16)==q.BUF and m.u32(q.Q+20)==q.NEXT
  w.configure(m);m.put32(q.CALLBACK,0);q.produce(m,q.payload(7));assert m.u32(q.Q+32)==0
  return 256
def random_fifo(im):
 rng=random.Random(134)
 with Arm(im,layout=S.LAYOUT) as m:
  w.configure(m);events=[];fifo=[];flush=0
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:events.append(cb(c)) or 0)
  for i in range(10000):
   if not fifo or rng.random()<.54:
    x=rng.randbytes(6)
    q.produce(m,x)
    if len(fifo)==8:fifo.clear();flush+=1
    fifo.append(q.decode(x))
   else:
    m.run(q.THREAD);assert events[-1]==fifo.pop(0)
   assert m.u32(q.Q+32)==len(fifo)
  return [len(events),flush]
def native(im):
 results=[];cost=[]
 for mode,rate in itertools.product((0,1),(1,2,4,8)):
  with Arm(im,layout=S.LAYOUT) as m:
   w.configure(m,mode,0,rate)
   for a in (0xe068c0c,0xe072c60,0xe068208,0xe06ffc8,0xe080526,0xe08052c):m.stub(a,value=0)
   pcs=[];reads=[]
   def hook(u,p,n,c):
    pcs.append(p)
    if p==0xe072d94:reads.append(bytes(u.mem_read(m.reg('sp')+14,4)))
    if p==0xe072eee:reads.append(m.byte(m.reg('r5')+1))
   m.add_hook(UC_HOOK_CODE,hook)
   for j in range(32):
    pcs.clear();reads.clear();data=q.payload(j)
    q.produce(m,data);m.run(q.THREAD)
    assert reads==[data[2:],j&1],reads
    results.append(list(reads));cost.append(pcs.index(motion.NATIVE_CALLBACK))
 return results,cost
def interrupt(im):
 # Pause between XY and final status read, run a real new producer on a separate stack.
 with Arm(im,layout=S.LAYOUT)as m:
  nested.setup_fixture(m,False);m.ends.add(w.END)
  for a in (0xe068c0c,0xe072c60,0xe068208,0xe06ffc8,0xe080526,0xe08052c):m.stub(a,value=0)
  nested.irq(m,1,False);m.ends.add(0xe072eee);m.run(q.THREAD)
  assert m.reg('pc')==0xe072eee
  ctx=m.uc.context_save();nested.irq(m,2,True);m.uc.context_restore(ctx)
  a=bytes(m.uc.mem_read(m.reg('r5'),6))
  m.ends.remove(0xe072eee);m.uc.emu_start(0xe072eef,m.stop,count=20000)
  assert m.reg('pc')==w.END
  return a
if __name__=='__main__':
 assert __debug__
 b,new=build()
 p=LAB.parent/'W131-LAB/W131-OFFLINE.hex'
 assert sha(p)=='42302a191bd6f21c95392bf4e329b5c2655195cf1c17134c302ebe325900811f'
 old=Image(p);a,c=native(old);b,deltas=native(new);assert a==b
 assert interrupt(new)==q.decode(q.payload(1)) and interrupt(old)==q.decode(q.payload(2))
 print(json.dumps(dict(changed=audit(old,new),boot=bootstrap(new),random_gets_purges=random_fifo(new),native=len(a),callback_preemption=True,queued_path_instruction_delta=sorted(set(y-x for x,y in zip(c,deltas))),offline=True),indent=2))
