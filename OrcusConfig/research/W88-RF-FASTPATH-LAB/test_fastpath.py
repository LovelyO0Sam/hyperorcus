"""Compare normal RF ACK path for identical W87 ABI and flags. No hardware."""
from pathlib import Path
import sys,json,itertools
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent/"W87-R37-DOT-REVIEWED"))
import firmware87 as old, firmware88 as new
import verify87 as w
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK
def run(fw):
    b,im=fw.build()
    with w.setup(b,im) as m:
        state=w.stats(m)
        tr=[]
        hook=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,s,d:tr.append(p))
        w.legacy_marker(m,4,121,t=1200,length=2)
        m.uc.hook_del(hook)
        assert w.stats(m)==state
        return len(tr)
a=run(old);b=run(new)
print(a,b)
# If savings exist, run the previous strict native boundary scenarios as well.
bo,im=new.build()
rows=[]
for n,phase,dynamic,disconnect,dispatch in itertools.product((0,1,2),(121,72,9),((0,0),(25,0),(25,62),(84,62),(124,0)),(False,True),(False,True)):
    rows.append(w.trial(bo,im,n,phase,dynamic,disconnect,dispatch))
f=w.faults(bo,im);rep=w.repeated(bo,im)
assert a>b and len(rows)==180 and len(f)==9
(LAB/'native-fastpath.json').write_text(json.dumps(dict(model_only=True,old=a,new=b,boundary=len(rows),faults=len(f),repeated=rep,physical_tested=False)))
print("PASS",len(rows),"boundary, ",len(f),"faults, normal ACK",a,"->",b)