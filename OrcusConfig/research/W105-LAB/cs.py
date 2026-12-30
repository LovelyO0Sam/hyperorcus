from stock import *
from calibration import variants
sys.path.insert(0,str(ROOT.parent))
from phase_spi_tx_init_candidate import setup,spi
GPIO=0x5f938000
def wave(image,reg,value):
 with Arm(image,layout=S.LAYOUT) as m:
  setup(m,init=True);assert m.run(0xe06d820)==1
  for addr in (0xe08042a,0xe080412):del m.stubs[addr]
  m.uc.mem_map(GPIO,4096)
  m.stub(0xe07d7b8,0)
  out=[]
  def watch(u,a,p,z,v,d):
   if p in (GPIO+8,GPIO+4):
    assert v==128;out.append('low' if p==GPIO+8 else 'high')
   elif p==spi and v==1:
    tx=m.u32(spi+0x73c);n=m.u32(spi+0x740)
    assert n==m.u32(spi+0x708)
    out.append(bytes(u.mem_read(tx,n)).hex())
   elif p==spi+4 and v==1:out.append('stop')
  m.add_hook(UC_HOOK_MEM_WRITE,watch)
  if value is None:
   assert m.run(S.READ,reg,0x23020000)==1
   assert out==['low',f'{reg:02x}','stop','00','stop','high'],out
  else:
   assert m.run(S.WRITE,reg,value)==1
   assert out==['low',f'{reg|128:02x}{value:02x}','stop','high'],out
  return out
if __name__=='__main__':
 data={name:[wave(image,r,v) for r,v in [(108,None),(2,None),(21,None),(34,1),(34,0),(64,65),(64,64)]] for name,image in variants()}
 assert all(v==data['stock'] for v in data.values())
 print(json.dumps(dict(mock_completion=True,physical_test=False,waves=data),indent=2))
