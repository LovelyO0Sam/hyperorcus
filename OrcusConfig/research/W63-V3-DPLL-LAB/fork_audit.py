"""Compare two allocation orders with E2 bitmap inputs and the pinned SDK fork contract."""
from resource_replay import *
import hashlib

def check():
 sdk=HERE.parent/'FLASH-MOTION-LAB/sdk/nrfx_gppi_dppi_ppib.c'
 src=sdk.read_text()
 for action in ('setup','clear'):
  block=src.split('void nrfx_gppi_fork_endpoint_'+action+'(',1)[1].split('\n}',1)[0]
  assert all(t in block for t in ('p_path->p_dst_apb != p_apb','p_path->p_src_apb != p_apb',
    'p_apb != nrfx_interconnect_apb_main_get()', 'NRFX_ASSERT(false)'))
 f=T.IMAGES['mouse'];assert sha(f.path)==f.sha256
 results=[]
 with Arm(Image(f.path),layout=S.LAYOUT) as m:
  hits=[]
  m.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:hits.append(p),begin=0x40000000,end=0x5fffffff)
  assert m.run(0xe07c8dc,0x5f9b3000)==TIMER_DOMAIN
  for first,second in ((GRTC_DOMAIN,TIMER_DOMAIN),(TIMER_DOMAIN,GRTC_DOMAIN)):
   initial=(9,13,251)
   for addr,val in zip(MASKS,initial):m.put32(addr,val)
   def snapshot():return tuple(m.u32(a) for a in MASKS)
   m.put32(DST,255);m.put32(DST+4,255)
   assert m.run(ALLOC,GPIO,first,DST)==OK and m.byte(DST)==3
   taken=snapshot()
   assert m.run(ALLOC,GPIO,second,DST+4)==EXHAUSTED and snapshot()==taken
   assert m.run(FREE,GPIO,first,3)==OK and snapshot()==initial
   results.append(dict(first=hex(first),second=hex(second),after_first=taken,second_rejected=True,restored=True))
  assert not hits
 return dict(stock=f.sha256,sdk=hashlib.sha256(sdk.read_bytes()).hexdigest(),orders=results,
             third_apb_fork_supported_by_sdk=False,hardware_permission_known=False,physical_tested=False)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 d=check();print(d);(HERE/'fork_audit.json').write_text(json.dumps(d,indent=2))
