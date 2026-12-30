"""One-shot MOTION capture in simulated MMIO only. No deployment code.
An independent edge count and route-freeze acknowledgment are explicit model inputs.
"""
from owner_gate import *
from edge_capture_lab import consumer
from mouse23 import mouse
from unicorn import UC_HOOK_CODE

def run():
 b,im,fn,_=mouse()
 cases=accepted=races=0
 with Arm(im,layout=S.LAYOUT) as m:
  # Simulate loss of the sink after the first allocation. Verify the
  # first allocation is returned and competing ownership stays intact.
  def race(u,a,n,d):m.put32(MASKS[1],5)
  hook=m.uc.hook_add(UC_HOOK_CODE,race,begin=0xe07c2bc,end=0xe07c2bc)
  for old in range(256):
   for a,v in zip(MASKS,(13,13,255)):m.put32(a,v)
   m.put32(DST,old)
   assert m.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==EXHAUSTED
   assert tuple(m.u32(a) for a in MASKS)==(13,5,255)
   races+=1
  m.uc.hook_del(hook)
  code=DST+256
  m.uc.mem_write(code,assemble(consumer(),code))
  m.uc.mem_map(0x5f934000,4096);m.uc.mem_map(0x5f99c000,4096)
  # W52 verifies both controller enables, pin, polarity, mode and
  # the grant again at consumption. All register values are mock inputs.
  for base in (0x5f922000,0x5f991000):m.uc.mem_map(base,4096)
  for pin,cc in product(range(8),CCS):
   keys=resources(pin,cc)
   table=LeaseTable(keys);token=table.acquire('mock',keys)
   assert token and not table.acquire('other',('bridge130_132.3',))
   grant=dict(epoch=token.generation,snapshot_epoch=token.generation,pin_input=12,
              route=(130,3,132,3),domain=(3,1),exclusive=dict.fromkeys(keys,True),
              idle=dict.fromkeys(keys,True),spu=dict.fromkeys(keys,0x30110))
   assert admit(grant,pin,cc)
   for a,v in zip(MASKS,(13,13,255)):m.put32(a,v)
   m.put32(DST,255)
   assert m.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==OK and m.byte(DST)==3
   # Synthetic CC bitmap for this instance only. No live GRTC write.
   m.put32(0x23006bec,1<<cc)
   assert m.run(0xe07b06c,DST+4)==OK and m.byte(DST+4)==cc
   event=0x5f934100+4*pin;pair=0x5f99c520+16*cc
   for now,kind in product((1,2**32+3,2**52-1),('ok','lost','double','unfrozen','revoked','old','wrong_route','late','wrong_pin','rising','task','disabled_source','disabled_sink','wrong_owner','lease_replaced')):
    count={'lost':0,'double':2}.get(kind,1)
    stamp=(now-{'old':125,'late':-1}.get(kind,18))%(2**52)
    m.put32(event,int(count>0));m.put32(pair,stamp&0xffffffff);m.put32(pair+4,stamp>>32)
    # PUBLISH and SUBSCRIBE are emulated readback, not real bindings.
    pub=0x5f934180+4*pin;sub=0x5f99c080+4*cc
    m.put32(pub,0x80000003);m.put32(sub,0x80000002 if kind=='wrong_route' else 0x80000003)
    cfg=0x5f934510+4*pin
    m.put32(cfg,{'wrong_pin':0x20091,'rising':0x10081,'task':0x20083}.get(kind,0x20081))
    m.put32(0x5f922500,0 if kind=='disabled_source' else 8)
    m.put32(0x5f991500,0 if kind=='disabled_sink' else 8)
    snapshot=dict(grant)
    if kind=='wrong_owner':snapshot['spu']={**grant['spu'],keys[5]:0x20110}
    if kind=='lease_replaced':
     assert table.release(token)
     replacement=table.acquire('other',keys)
     assert replacement and not table.release(token)
    epoch=token.generation+int(kind=='revoked')
    fresh=epoch==grant['epoch'] and kind!='unfrozen' and count==1
    linked=m.u32(pub)==m.u32(sub)==0x80000003
    linked=linked and m.u32(cfg)==0x20081 and (m.u32(0x5f922500)&m.u32(0x5f991500)&8)!=0
    with table.lock:
     fresh=fresh and all(table.leases.get(k)==token for k in keys)
     fresh=fresh and admit(snapshot,pin,cc)
     age=m.run(code,event,pair,now>>32,now&0xffffffff) if fresh and linked else 255
    if kind=='lease_replaced':
     assert table.release(replacement)
     token=table.acquire('mock',keys)
     grant.update(epoch=token.generation,snapshot_epoch=token.generation)
    assert age==(18 if kind=='ok' else 255),(kind,age)
    cases+=1;accepted+=int(age!=255)
    m.put32(event,0)
   assert m.run(FREE,GPIO,GRTC_DOMAIN,3)==OK
   assert tuple(m.u32(a) for a in MASKS)==(13,13,255)
   assert table.release(token) and not table.release(token)
 return dict(cases=cases,accepted=accepted,second_allocation_races=races,physical_route=False,
             synthetic_inputs=['SPU grant','global lease','CC bitmap','edge count','freeze acknowledgment','register readback','timestamp'])
if __name__=='__main__':
 data=run();print(data);(HERE/'edge_epoch.json').write_text(json.dumps(data,indent=2))
