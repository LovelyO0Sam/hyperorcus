"""Reconstruct timer route from the recorded driver masks. Mock MMIO only."""
from audit import load
import sys,json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W105-LAB'))
from stock import Arm,S,im,UC_HOOK_MEM_WRITE
def run(filename):
 (w,p),_=load(Path(filename))
 assert len(set(r[12:] for r in w))==len(set(r[:44] for r in p))==1
 fields=struct.unpack('<12I',w[0]);actual=p[0][:12]
 with Arm(im,layout=S.LAYOUT) as m:
  for page in (0x5f934000,0x5f9b2000,0x5f922000,0x5f9b1000):m.uc.mem_map(page,4096)
  for a,val in [(0x230074d4,fields[10]|1<<31),(0x230074e4,fields[5]|4),(0x230074dc,fields[11]|4)]:m.put32(a,val)
  # Assumed output pin association; W106 does not read the output metadata.
  m.put32(0x2300ba28,0x23006cfc);m.put32(0x2300ba2c,0x23020000)
  m.uc.mem_write(0x23020003,struct.pack('<H',71))
  idx=m.run(0xe07a5ec,71)
  m.uc.mem_write(0x2300db20+idx*2,struct.pack('<H',5<<13))
  m.ends.add(0xe06a7e0)
  io=[]
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,x,z,v,d:io.append((hex(x),hex(v))) if 0x40000000<=x<0x60000000 else None)
  m.run(0xe06a784)
  h=m.byte(0x2300e06a)
  data=bytes(m.uc.mem_read(0x2300dc64+12*h,12))
  assert h==31 and data==actual,(h,data.hex(),actual.hex())
  assert [m.u32(x) for x in (0x230074d4,0x230074e4,0x230074dc)]==[fields[10],fields[5],fields[11]]
  return dict(simulation=True,output_ch5_assumed=True,handle=h,record=data.hex(),route=io[-2:],grant_verified=False)
if __name__=='__main__':print(json.dumps(run('sample.csv'),indent=2))
