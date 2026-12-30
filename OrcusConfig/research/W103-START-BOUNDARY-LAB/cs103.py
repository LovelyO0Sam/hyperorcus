"""Original native CS GPIO helper replay, synthetic MMIO only."""
import ctypes,sys,json
from pathlib import Path
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W98-A-SPLIT-PREFLIGHT-LAB'))
from split98 import make
from replay import S,Arm
from unicorn import UC_HOOK_MEM_WRITE
b,im,fn,_=make();stock=b.image
table=int.from_bytes(stock.get(0xe06d768,4),'little')
port0=int.from_bytes(stock.get(table,4),'little')
assert port0==0x5f938000
out=[]
for what,entry,offset in [('assert',0xe08042a,8),('release',0xe080412,4)]:
 with Arm(stock,layout=S.LAYOUT) as m:
  m.uc.mem_map(port0,4096)
  writes=[]
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z,v)) if 0x40000000<=p<0x60000000 else None)
  m.run(entry,7)
  assert writes==[(port0+offset,4,0x80)],writes
  out.append(dict(action=what,gpio_port=0,pin=7,stock_function=hex(entry),synthetic_writes=[(hex(p),z,hex(v)) for p,z,v in writes]))
print(json.dumps(dict(model_only=True,physical_tested=False,stock_software_cs=out),indent=2))
