from pathlib import Path
import sys
lab=Path(__file__).resolve().parent
sys.path.insert(1,str(lab.parent/'W118-LAB'))
from firmware import Image,Arm,S,T,sha
from capstone import *
path=lab.parent/'W118-LAB/W118-RELEASE.hex'
assert sha(path)=='aed6ff05a38aa90441ea62708ed9e7b726d0ec97e3c713b7c01f79cbe04195e7'
im=Image(path)
def show(addr,n):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 for i in d.disasm(im.get(S.flash_source(addr) if addr>=0x23000000 else addr,n),addr):print('%08x'%i.address,i.mnemonic,i.op_str)
if __name__=='__main__':show(int(sys.argv[1],0),int(sys.argv[2],0))

