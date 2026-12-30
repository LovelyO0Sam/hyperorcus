from atk_routes import *
from unicorn import UC_HOOK_MEM_WRITE
from itertools import product
m=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
m.mem_map(0x10000,0x80000)
m.mem_write(base+0xc00,raw[0xc00:])
m.mem_map(0x20000000,0x40000)
m.mem_map(0x40000000,0x3000)
def put(a,x):m.mem_write(a,struct.pack('<I',x))
assert struct.unpack_from('<I',raw,0xd2d8)[0]==struct.unpack_from('<I',raw,0xd334)[0]==0x20029610
put(0x20029610,0x20000100);put(0x20000100,0x20000200)
writes=[]
m.hook_add(UC_HOOK_MEM_WRITE,lambda u,t,a,n,v,d:writes.append((a,v)),begin=0x40000000,end=0x40002fff)
n=0
for entry,off in [(0x1ce80,0x504),(0x1cedc,0x508)]:
 for domain,count in product((0,1,3),(1,3,5)):
  node=0x20000200+domain*8
  put(node,0x20000300);put(node+4,count)
  for j in range(3):
   put(0x20000300+8*j,0x20000400+16*j)
   put(0x2000040c+16*j,0x40000000+4096*j)
  for channels in product((0,3,7,31),repeat=3):
   handle=(domain<<26)|sum(ch<<(10*j) for j,ch in enumerate(channels))
   writes.clear()
   for r,v in [(UC_ARM_REG_R0,handle),(UC_ARM_REG_SP,0x2003ff00),(UC_ARM_REG_LR,0x78001)]:m.reg_write(r,v)
   m.emu_start(entry+1,0x78000,count=160)
   assert m.reg_read(UC_ARM_REG_PC)==0x78000
   assert writes==[(0x40000000+4096*j+off,1<<ch) for j,ch in enumerate(channels[:(count+1)//2]) if ch!=31]
   n+=1
Path('atk-channel.json').write_text(json.dumps(dict(native_entries=['0x1ce80','0x1cedc'],cases=n,domain_table='synthetic',skip=31,shift=[0,10,20],domain_shift=26,offsets=['0x504','0x508'],device=False),indent=2))
print('PASS',n)
