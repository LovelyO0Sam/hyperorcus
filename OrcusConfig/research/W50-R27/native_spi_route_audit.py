
"""Read-only native SPIM130/TIMER130 DPPI feasibility audit.
All writes occur inside Unicorn's synthetic MMIO, never a physical device.
The stock driver path does not establish new secure resource ownership.
"""
from pair import *
from split_timer_replay import spi,TIMER
from replay_w15 import setup
from unicorn import UC_HOOK_MEM_WRITE
def run():
 fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
 im=Image(fact.path)
 bases={'SPIM130':spi,'TIMER130':TIMER,'TIMER131':0x5f9a3000,
        'TIMER132':0x5f9b2000,'GRTC':0x5f99c000,'GPIOTE130':0x5f934000}
 with Arm(im,layout=S.LAYOUT) as d:
  routes={k:hex(d.run(0xe07c8dc,v)) for k,v in bases.items()}
  assert routes['SPIM130']==routes['TIMER130']==routes['TIMER131']=='0x0'
  assert all(routes[k]!='0x0' for k in ('TIMER132','GRTC','GPIOTE130'))
 with Arm(im,layout=S.LAYOUT) as d:
  setup(d,init=True)
  for a in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4,0xe075800):d.stub(a,value=0)
  d.put32(0x2300d390,0x23022100);d.put32(0x23022147,0xe07eee1);d.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);d.put32(motion.QUEUE,0x2300b808);d.put32(motion.QUEUE+32,0)
  writes=[];d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:writes.append((p,v)),begin=0x5f9a0000,end=0x5f9affff)
  assert d.run(0xe06d820)==1
  sw=[(p-spi,v) for p,v in writes if spi<=p<spi+4096]
  assert (0x52c,2) in sw and not any(0x80<=p<0x100 or 0x180<=p<0x200 for p,v in sw)
  nvic=im.u32(0xe06ddfc)&~4095
  try:d.uc.mem_map(nvic,4096)
  except Exception:pass
  d.put32(im.u32(0xe06de00),1);writes.clear()
  assert d.run(0xe06dd7c)==1
  tw=[(p-TIMER,v) for p,v in writes if TIMER<=p<TIMER+4096]
  assert (0x510,4) in tw and not any(0x80<=p<0x100 or 0x1c0<=p<0x1e0 for p,v in tw)
 return dict(stock_sha=fact.sha256,domain_lookup=routes,spim_init_writes=[[hex(p),hex(v)] for p,v in sw],timer_init_writes=[[hex(p),hex(v)] for p,v in tw],native_initialized_subscription_or_publication=False,hardware_route_verified=False,secure_ownership_verified=False,physical_io=False)
if __name__=='__main__':print(json.dumps(run(),indent=2))

