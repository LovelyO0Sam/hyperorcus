"""MMIO/read-order and condition flag regression for the combined helper. Mock timer only."""
from replay import *
from start_deadline import load
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_APSR
from itertools import product
def check():
 old=load('w54_capture_delta',HERE.parent/'W54-R27'/'mouse23.py').mouse();new=mouse()
 result=[]
 for cmp,now in product((0,1,46,91,106,125,0xffffffff), (0,1,2,46,47,48,91,92,93,106,107,125,0xfffffffe,0xffffffff)):
  res=[]
  for (b,im,fn,_),version in ((old,54),(new,55)):
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(TIMER,4096)
    m.setreg('r5',TIMER);m.setreg('r0',0xa5a5);m.setreg('r1',0x5a5a)
    m.put32(TIMER+0x544,cmp);m.put32(TIMER+0x548,now)
    seen=[]
    def access(u,a,addr,size,v,data):
     seen.append((a,addr,size))
    m.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access,begin=TIMER,end=TIMER+4095)
    if version==54:
     m.run(b.symbols['w43_capture']);m.run(b.symbols['w43_delta'])
    else:m.run(b.symbols['w55_capture_delta'])
    assert m.reg('r0')==0xa5a5 and m.reg('r1')==0x5a5a
    res.append((seen,m.reg('r2'),m.reg('r3'),m.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000))
  assert res[0]==res[1],(cmp,now,res)
  result.append(res[0])
 return {'native_cases':len(result),'same_capture_and_compare_mmio':True,'same_flags':True,'physical_validation':False}
if __name__=='__main__':print(check())
