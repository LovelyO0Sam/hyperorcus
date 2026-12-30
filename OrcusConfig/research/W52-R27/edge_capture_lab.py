"""Offline-only GPIOTE falling-edge to GRTC capture consumer, never linked into the mouse.
The harness emulates an exclusive frozen route; no assumption of live cross-core ownership.
"""
from resource_replay import *
from unicorn import UC_HOOK_MEM_READ

def consumer():
 # Inputs: leased event and CC addresses, expected high word and read-start low.
 # Snapshot twice. Reject a missing latch, epoch change, torn pair or old edge.
 ops=['push {r4-r7,lr}','ldr r4,[r0]','cmp r4,#1','bne invalid',
      'ldr r5,[r1,#4]','ldr r6,[r1]','ldr r7,[r1,#4]','cmp r5,r7','bne invalid',
      'ldr r7,[r1]','cmp r6,r7','bne invalid','ldr r4,[r0]','cmp r4,#1','bne invalid',
      'cmp r6,r3','bls current','subs r2,#1','ubfx r2,r2,#0,#20',
      'current:','cmp r5,r2','bne invalid','subs r0,r3,r6','cmp r0,#125','blo done',
      'invalid:','movs r0,#255','done:','pop {r4-r7,pc}']
 return ops

def check(candidate):
 b,im,_,_=candidate
 code=0x23020000
 ops=consumer()
 lease=LeaseTable(('gpiote','dppi130','bridge','dppi132','grtc_cc'))
 token=lease.acquire('emulator',lease.authorized)
 assert token and not lease.acquire('other',('bridge',))
 cases=valid=0
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_write(code,assemble(ops,code))
  m.uc.mem_map(0x5f934000,4096);m.uc.mem_map(0x5f99c000,4096)
  event=0x5f934100;cc=0x5f99c520
  # Channel zero is a mock address, not a proposed physical assignment.
  torn=[None]
  def inject(u,access,address,size,value,user):
   if torn[0] and address==cc+4:
    torn[0]-=1
    if not torn[0]:m.put32(cc,m.u32(cc)^1)
  m.uc.hook_add(UC_HOOK_MEM_READ,inject,begin=cc,end=cc+7)
  writes=[]
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append(p),begin=0x40000000,end=0x5fffffff)
  for now,age,kind in product((0,1,125,2**32+3,2**52-1),(-1,0,1,18,124,125,126,2**32+1),('valid','missing','torn','stale')):
   edge=(now-age)%(2**52)
   m.put32(event,int(kind!='missing'));m.put32(cc,edge&0xffffffff)
   m.put32(cc+4,((edge>>32)+int(kind=='stale'))&0xfffff)
   torn[0]=2 if kind=='torn' else None
   result=m.run(code,event,cc,now>>32,now&0xffffffff)
   ok=kind=='valid' and 0<=age<125
   # A forged high word can exactly alias a current edge. A valid lease
   # and a per-epoch rearm are indispensable, even with stable reads.
   if age==2**32+1 and kind=='stale':ok=True
   assert result==(age&0xffffffff if ok else 255),(now,age,kind,result)
   cases+=1;valid+=int(ok)
  assert not writes
 assert lease.release(token) and not lease.release(token)
 return dict(cases=cases,accepted=valid,alias_counterexamples=5,hardware_route_enabled=False,mmio_writes=0)
if __name__=='__main__':
 from mouse23 import mouse
 print(check(mouse()))
