"""Run exact assembled compact SOF expiry against the R37 native replay harness.
In-memory only, no hardware or HEX release."""
from pathlib import Path
import sys,json,itertools
from unittest.mock import patch
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W87-R37-DOT-REVIEWED"))
import receiver37 as r
import dual
from compact_aligned_budget import sof
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
with patch.object(r,"sof",sof):
    old,image,layout=r.build37()
def active(d):return bool(d.byte(r.DIAG)&128)
def arm(d):assert dual.request(d,1)[0]==160 and active(d)
def run():
    cases=0;largest=0;markers=0
    for start,traffic in itertools.product(range(256),(False,True)):
        with dual.setup(image) as d:
            # Prime original SOF observer before the host arms.
            base=100000;dual.sof(d,base-125,start-1);dual.sof(d,base,start)
            arm(d)
            limit=256-start
            for n in range(1,limit+1):
                t=base+n*125;dual.sof(d,t,start+n)
                if n<limit:
                    assert active(d),(start,traffic,n,d.byte(r.DIAG))
                    if traffic:
                        a=dual.ack(d,t+20,16)
                        assert a[0] in (2,5)
                        if a[0]==5:markers+=1
                else:
                    assert not active(d) and d.byte(r.DIAG)&127==127
                    before=d.byte(r.DIAG+1)
                    assert dual.ack(d,t+20,16)[0]==2 and d.byte(r.DIAG+1)==before
            # A fresh valid SOF cannot silently rearm the expired trial.
            dual.sof(d,base+(limit+1)*125,start+limit+1)
            assert dual.ack(d,base+(limit+1)*125+20,16)[0]==2 and not active(d)
            largest=max(largest,limit);cases+=1
    fault=0
    for base,dt,step,mask in itertools.product((10000,2**32-40,2**48-160),(119,131,250,2000),(0,1,2),(0,1)):
        with dual.setup(image) as d:
            dual.sof(d,base-125,1);dual.sof(d,base,2);arm(d)
            d.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
            dual.sof(d,base+dt,2+step)
            assert not active(d) and d.byte(r.DIAG)&127==127
            assert d.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
            assert dual.ack(d,base+dt+10,8)[0]==2
            fault+=1
    with dual.setup(image) as d:
        dual.sof(d,1000,1);dual.sof(d,1125,2);arm(d)
        # No SOF while host absent: a stale reference cannot emit an ACK tag;
        # first resumed SOF invalidates the diagnostic even after raw index wraps.
        for age in (125,2000,65536):
            assert dual.ack(d,1125+age,16)[0]==2
        dual.sof(d,1125+65536,3)
        assert not active(d) and d.byte(r.DIAG)&127==127
    # Default-off across all cyclic epochs, ordinary packet format preserved.
    with dual.setup(image) as d:
        for i in range(1,513):
            t=i*125+1000;dual.sof(d,t,i)
            assert dual.ack(d,t+20,16)[0]==2 and not active(d)
    out=dict(model_only=True,native_replay=True,physical_tested=False,arm_phase_cases=cases,
             invalid_gap_cases=fault,max_sof_slots=largest,marker_count=markers,default_no_tag=512,
             code_layout=layout,flashable=False)
    print(out);(LAB/"native-expiry.json").write_text(json.dumps(out,indent=2))
if __name__=="__main__":run()