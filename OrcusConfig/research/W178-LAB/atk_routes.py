from atk import raw,base,struct,Path
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_LR,UC_ARM_REG_SP,UC_ARM_REG_R0,UC_ARM_REG_PC
import json,hashlib
def replay(count):
 m=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
 m.mem_map(0x10000,0x80000)
 m.mem_write(base+0xc00,raw[0xc00:])
 m.mem_map(0x20000000,0x40000)
 def word(a,v):m.mem_write(a,struct.pack('<I',v))
 word(0x20028984,count)
 handles=[0x8100+i*13 for i in range(6)]
 for i,h in enumerate(handles):word(0x200289a8+i*12,h)
 calls=[]
 def hook(m,a,size,data):
  calls.append(m.reg_read(UC_ARM_REG_R0))
  m.reg_write(UC_ARM_REG_PC,m.reg_read(UC_ARM_REG_LR))
 m.hook_add(UC_HOOK_CODE,hook,begin=0x1cedc,end=0x1cedc)
 m.reg_write(UC_ARM_REG_LR,0x78001)
 m.reg_write(UC_ARM_REG_SP,0x2003ff00)
 m.emu_start(0x17a95,0x78000,count=150)
 assert m.reg_read(UC_ARM_REG_PC)==0x78000 and calls==handles[:count]
 return calls
Path('atk-routes.json').write_text(json.dumps(dict(image=hashlib.sha256(raw).hexdigest(),entry='0x17a94',stub='0x1cedc',synthetic_handles=[replay(n) for n in range(6)]),indent=2))
