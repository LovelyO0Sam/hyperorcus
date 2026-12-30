"""Image-pinned check of the native GPPI record table. No hardware/flash I/O."""
from pair import *
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE

def run():
 f=T.IMAGES['mouse'];im=Image(f.path);assert sha(f.path)==f.sha256
 blob=bytes(im.mem.get(a,0) for a in range(f.base,f.end))
 bases={'DPPIC130':0x5f922000,'DPPIC132':0x5f991000,'DPPIC133':0x5f9a1000,'DPPIC134':0x5f9b1000,'PPIB134':0x5f9ad000,'SPIM130':0x5f9a5000,'TIMER130':0x5f9a2000,'TIMER131':0x5f9a3000,'TIMER132':0x5f9b2000}
 results={}
 with Arm(im,layout=S.LAYOUT) as m:
  access=[];m.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,x,p,n,v,d:access.append(p),begin=0x40000000,end=0x5fffffff)
  for name,x in bases.items():
   ptr=m.run(0xe07c8dc,x);hits=[hex(f.base+i) for i in range(0,len(blob)-3,4) if blob[i:i+4]==struct.pack('<I',x)]
   results[name]={'address':hex(x),'stock_gppi_record':hex(ptr),'aligned_literal_hits':hits}
  for n in ('DPPIC133','PPIB134','SPIM130','TIMER130','TIMER131'): assert results[n]['stock_gppi_record']=='0x0'
  for n in ('DPPIC130','DPPIC132','DPPIC134','TIMER132'): assert results[n]['stock_gppi_record']!='0x0'
  assert not results['DPPIC133']['aligned_literal_hits'] and not access
 return {'stock_sha256':f.sha256,'results':results,'peripheral_accesses':len(access),'factory_channel_ownership_confirmed':False,'physical_route_tested':False,'sources':['https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/dts/vendor/nordic/nrf54h20.dtsi','https://github.com/zephyrproject-rtos/zephyr/blob/main/dts/arm/nordic/nrf54h20_cpurad.dtsi'],'conclusion':'Stock lookup groups peripherals by address region. Region 0x9a (DPPIC133, TIMER130/131 and SPIM130) is absent. Public CPURAD default explicitly assigns selected channels of DPPIC130 and 132, not 133. This is a software/resource-ownership boundary, not proof that the silicon lacks the route.'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
