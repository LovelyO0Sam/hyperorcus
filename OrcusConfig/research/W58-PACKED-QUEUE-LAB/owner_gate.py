"""Cross-check the factory local allocator against an offline cross-core grant.
A decoded SPU permission is not a reservation. No device/backend or binding writes.
"""
from resource_replay import *
from itertools import product
from pathlib import Path

# Explicit conditional candidates, never default MMIO assignments.
CCS=(7,13,14,15)
def resources(pin_ch,cc):
 return ('P0.08',f'GPIOTE130.{pin_ch}','DPPIC130.3','bridge130_132.3','DPPIC132.3',f'GRTC.{cc}')

def permission(raw):
 return (raw>>16)&15,(raw>>4)&1,(raw>>8)&1

def admit(grant,pin_ch,cc):
 if not grant or grant.get("domain") not in ((3,0),(3,1)) or pin_ch not in range(8) or cc not in CCS:return False
 keys=resources(pin_ch,cc)
 if grant.get('epoch')!=grant.get('snapshot_epoch') or not grant.get('epoch'):return False
 if grant.get('pin_input')!=0x0c or grant.get('route')!=(130,3,132,3):return False
 if not all(grant.get('exclusive',{}).get(k) is True for k in keys):return False
 if not all(grant.get('idle',{}).get(k) is True for k in keys):return False
 for k in (keys[1],keys[2],keys[4],keys[5]):
  raw=grant.get('spu',{}).get(k)
  if type(raw)!=int or not 0<=raw<=0xffffffff:return False
  owner,secure,locked=permission(raw)
  if (owner,secure)!=grant.get('domain') or not locked:return False
 return True

def check(candidate):
 b,im,fn,_=candidate
 h=(ROOT/'bin/nrf54h20_types.h').read_text(encoding='utf8')
 for feature in ('GPIOTE_CH','DPPIC_CH','GRTC_CC'):
  for field,pos in [('OWNERID',16),('LOCK',8),('SECATTR',4)]:
   assert f'SPU_FEATURE_{feature}_{field}_Pos ({pos}UL)' in h
 accesses=[];rejected=0;matches=0
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:accesses.append(p),begin=0x40000000,end=0x5fffffff)
  assert m.run(0xe07c8dc,0x5f934000)==GPIO and m.run(0xe07c8dc,0x5f99c000)==GRTC_DOMAIN
  assert m.u32(0x23006bec)==0xe080
  for cc in reversed(CCS):
   assert m.run(0xe07b06c,DST)==OK and m.byte(DST)==cc
  assert m.run(0xe07b06c,DST)==EXHAUSTED
  for a,v in zip(MASKS,(13,13,255)):m.put32(a,v)
  assert m.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==OK and m.byte(DST)==3
  assert m.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==EXHAUSTED
  assert m.run(FREE,GPIO,GRTC_DOMAIN,3)==OK
  assert tuple(m.u32(a) for a in MASKS)==(13,13,255)
 # The W50 stock routine can release an unowned channel on failure
 # when the destination still contains the previous successful result.
 for image,patched in ((Image(T.IMAGES['mouse'].path),False),(im,True)):
  with Arm(image,layout=S.LAYOUT) as m:
   for a,v in zip(MASKS,(13,13,255)):m.put32(a,v)
   assert m.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==OK
   assert m.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==EXHAUSTED
   assert tuple(m.u32(a) for a in MASKS)==(13,5,247 if patched else 255)
   if patched:assert m.run(FREE,GPIO,GRTC_DOMAIN,3)==OK
 with Arm(im,layout=S.LAYOUT) as m:
  stale=0
  for src,dst in ((GPIO,GRTC_DOMAIN),(GRTC_DOMAIN,GPIO),(GPIO,TIMER_DOMAIN),(GRTC_DOMAIN,TIMER_DOMAIN)):
   for value in range(256):
    for a in MASKS:m.put32(a,0)
    m.put32(DST,value)
    assert m.run(ALLOC,src,dst,DST)==EXHAUSTED and m.u32(DST)==value
    assert all(m.u32(a)==0 for a in MASKS)
    stale+=1
 assert not accesses
 for pin_ch,cc in product(range(8),CCS):
  keys=resources(pin_ch,cc)
  # RADIOCORE id from Nordic binding. SECATTR here is synthetic.
  g=dict(epoch=1,snapshot_epoch=1,pin_input=12,route=(130,3,132,3),domain=(3,1),
         exclusive=dict.fromkeys(keys,True),idle=dict.fromkeys(keys,True),
         spu=dict.fromkeys([keys[i] for i in (1,2,4,5)],0x30110))
  assert admit(g,pin_ch,cc) and not admit(None,pin_ch,cc);matches+=1
  # Matching caller-supplied owner and SPU fields alone were insufficient.
  for foreign in (0,1,2,5,12,13):
   fake=dict(g,domain=(foreign,1),spu=dict.fromkeys(g['spu'],(foreign<<16)|0x110))
   assert not admit(fake,pin_ch,cc);rejected+=1
  for field in ('idle','exclusive','spu'):
   for key in g[field]:
    for value in ([None,0x40110,0x30100,0x30010] if field=='spu' else [False]):
     assert not admit(dict(g,**{field:{**g[field],key:value}}),pin_ch,cc);rejected+=1
  for override in (dict(epoch=2),dict(route=(132,3,130,3)),dict(pin_input=0)):
   assert not admit(dict(g,**override),pin_ch,cc);rejected+=1
 return dict(native_route=[130,3,132,3],local_grtc_order=list(reversed(CCS)),
             stale_output_failures_isolated=stale,simulated_grants=matches,rejected_conflicts=rejected,hardware_accesses=0,
             board_grant_present=False,enabled=False,missing=['mouse secure allocation','GPIOTE channel lease','bridge reservation','same-epoch owner and idle snapshots'])
if __name__=='__main__':
 from mouse23 import mouse
 print(check(mouse()))
