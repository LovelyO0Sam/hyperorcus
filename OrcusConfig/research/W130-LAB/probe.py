from pathlib import Path
import sys,struct
lab=Path(__file__).resolve().parent
sys.path.insert(1,str(lab.parent/'W127-LAB'))
from firmware import Image,S,T,Arm,sha
from capstone import *
path=lab.parents[1]/'release/W127-QUEUE16-WIRED/W127-RELEASE.hex'
assert sha(path)=='2cdb7c5491bc9d338e6f2b104dc23b9740a6603f993b9c7a4e6bb1d3053c03ff'
im=Image(path)
d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
def read(a,n):return im.get(S.flash_source(a) if a>=0x23000000 else a,n)
def show(a,n):
 for i in d.disasm(read(a,n),a):print('%08x'%i.address,i.mnemonic,i.op_str)
if __name__=='__main__':
 if len(sys.argv)>1:show(int(sys.argv[1],0),int(sys.argv[2],0))
 else:
  for src,dst,n in S.LAYOUT.copies:
   buf=im.get(src,n)
   for j in range(0,n-3,2):
    v=int.from_bytes(buf[j:j+4],'little')
    if v in [0x23007d00,0x23007d08,0x53028000,0x23007baa]:print(hex(dst+j),hex(v))
    if buf[j+1]==248 and buf[j+2] in (0x40,0x44,0x48,0x4c,0x50,0x54,0x58) and buf[j+3]&15==5:
     for i in d.disasm(buf[j:j+4],dst+j):
      if i.mnemonic=='str.w':print(hex(i.address),i.op_str)
