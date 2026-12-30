import sys
sys.path.insert(0,'../W64-READONLY')
from firmware import *
from capstone import *
b,im=build()
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
def dis(a,n):
 for i in md.disasm(im.get(a,n),a):print('%08x'%i.address,i.mnemonic,i.op_str)
if __name__=='__main__':
 for p in sorted(im.mem):
  if p%4==0 and im.mem.get(p+3)==95 and im.mem.get(p+2)==153:
   v=int.from_bytes(im.get(p,4),'little')
   if 0x5f99c000<=v<0x5f99d000:print(hex(p),hex(v))
 dis(0xe07b078,240)
