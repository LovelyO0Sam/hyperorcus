from pathlib import Path
import sys,struct
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W78-NATIVE-BOUNDARY-LAB'))
from firmware78 import *
from capstone import *
from capstone.arm import *
b,im=build();d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);d.detail=True;d.skipdata=True
v=struct.pack('<I',e1.TRANSPORT);data=bytes(b.image.data);literals={b.image.base+i for i in range(len(data)-3) if data[i:i+4]==v}
start=0xe06fb00;rows=list(d.disasm(b.image.get(start,0x1050),start));hits=[]
for k,i in enumerate(rows):
 if i.id==0 or not i.mnemonic.startswith('ldr'):continue
 for op in i.operands:
  if op.type==ARM_OP_MEM and op.mem.base==ARM_REG_PC:
   a=((i.address+4)&~3)+op.mem.disp
   if a in literals:hits.append(k)
print('\n'.join('\n'.join(f'{j.address:08x} {j.mnemonic} {j.op_str}' for j in rows[max(0,k-4):k+14])+'\n---' for k in hits))