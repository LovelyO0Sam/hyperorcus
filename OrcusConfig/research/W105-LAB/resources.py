"""Stock driver resource requests using historical masks. Emulator only."""
from stock import *
sys.path.insert(0,str(ROOT.parent))
import phase_capture_native_lifecycle as native
def verify():
 assert len(snapshots)==38
 # Call only the native endpoint lookup. A null lookup is not an allocatable resource.
 with Arm(im,layout=S.LAYOUT) as m:
  bases=[0x5f934100,0x5f99c000,0x5f9b2040,0x5f9a2140,0x5f9a5000,0x5f9a5108]
  lookup={hex(b):[hex(m.run(0xe07c8dc,b+4*i)) for i in range(n)] for b,n in zip(bases,[8,16,6,8,1,1])}
  for k,expected in zip(lookup,[0xe089da4,0xe089dbc,0xe089dd4,0,0,0]): assert set(lookup[k])=={hex(expected)}
 result={}
 for w in snapshots:
  s=w[5:8]+w[9:]
  assert s==(251,13,24704,31,2147483647,9) and w[8]==65536
  for fail,expected in [(None,'ok'),('after_bind','injected_after_bind'),('after_enable','injected_after_enable'),('route_race','route_rejected'),('partial_bind','partial_binding_rejected'),('uncleared_endpoint','quarantine_reset_required')]:
   with Arm(im,layout=S.LAYOUT) as m:
    for p in (native.GPIO,native.GPIOTE,native.GRTC,native.DP130,native.DP132):m.uc.mem_map(p,4096)
    for a,v in zip(mask,s):m.put32(a,v)
    m.put32(native.GPIO+16,w[3]);m.put32(native.GPIO+160,w[4]);m.put32(native.PIN_META,0)
    m.uc.mem_write(0x2300dbbc,b'\1')
    trace=[];io=[]
    m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:io.append([hex(p),hex(v)]),begin=0x40000000,end=0x5fffffff)
    status=native.tx(m,enabled=True,evidence=True,fail=fail,trace=trace)
    assert status==expected,(status,fail)
    if not fail:
     assert ['0x5f934190','0x80000003'] in io and ['0x5f99c0b8','0x80000003'] in io
     normal=io
    result[status]=result.get(status,0)+1
 return dict(simulated=True,permission_assumed_in_model_only=True,physical_capture=False,lookup=lookup,cases=result,normal=normal)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
