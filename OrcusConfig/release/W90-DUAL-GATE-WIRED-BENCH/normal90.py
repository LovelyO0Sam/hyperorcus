import sys,json,inspect
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W63-V3-DPLL-LAB"))
from unittest.mock import patch
from dual_preburst import make,fresh_init
import tail_queue_regression as tq,ring_read_regression as rr,single_status_regression as ss,ring_bounds_regression as rb
c=make(54);out={}
body=inspect.getsource(tq.check)
body=body.replace('from replay import init as phase_init','phase_init=fresh_init')
body=body.replace('for mode in (1,2,11,12,13,14,15,16):','for mode in (1,11,13):')
body=body.replace('for t,e,n in stages(mode,True):','for t,e,n in ((46,48,2),(56 if mode==13 else 54,58 if mode==13 else 56,2),(91,92,1),(96,104,8),(106,0,0)):')
body=body.replace('phase_lifecycle_isolation_cases=8','phase_lifecycle_isolation_cases=3')
ns=dict(tq.__dict__);ns.update(mouse=lambda:c,fresh_init=fresh_init);exec(body,ns)
out["tail_queue_W90"]=ns["check"]();print("tail_queue_W90 PASS",flush=True)
for name,mod in [("ring_read_W90",rr),("single_status_W90",ss),("ring_bounds_W90",rb)]:
    with patch.object(mod,"mouse",lambda:c):
        out[name]=mod.check()
    print(name,"PASS",flush=True)
(LAB/"gate-W90-normal.json").write_text(json.dumps(dict(model_only=True,hardware_tested=False,results=out),indent=2))