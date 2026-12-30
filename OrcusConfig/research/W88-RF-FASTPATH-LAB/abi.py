from pathlib import Path
import sys,itertools,json
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent/"W87-R37-DOT-REVIEWED"))
import firmware87 as old,firmware88 as new
import verify87 as w
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK
results={}
# Run each fresh pair with the same stock setup to check real flags/register/stack path.
# Full 256 possible length+type values separately and arm interrupt masks.
cases=[(k,2,0,0) for k in range(256)]+[(0xa8,l,0,0) for l in range(256)]
cases += list(itertools.product((0xa8,0x00,0xe2,0xff),(2,5,6),(0,1),(0,0xf8000000)))
def perform(fw):
 b,im=fw.build();out=[]
 with w.setup(b,im) as m:
  for kind,length,mask,flags in cases:
   m.uc.reg_write(UC_ARM_REG_APSR,flags)
   w.legacy_marker(m,4,121,t=1200,length=length,kind=kind,tag=0x00,mask=mask)
   out.append((m.reg("pc"),m.reg("r3"),m.uc.reg_read(UC_ARM_REG_APSR),m.uc.reg_read(UC_ARM_REG_PRIMASK),w.stats(m)))
 return out
a,b=perform(old),perform(new)
assert a==b
print("PASS",len(cases),"native ABI/flag/length/type/PRIMASK comparisons")
(LAB/"abi.json").write_text(json.dumps(dict(cases=len(cases),all_equal=True,model_only=True)))