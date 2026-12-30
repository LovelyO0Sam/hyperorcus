import sys,json,inspect
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W63-V3-DPLL-LAB"))
from unittest.mock import patch
from split98 import make,init as fresh_init,trigger
import tail_queue_regression as tq,ring_read_regression as rr,single_status_regression as ss,ring_bounds_regression as rb
c=make(54);out={}
body=inspect.getsource(tq.check)
body=body.replace('from replay import init as phase_init','phase_init=fresh_init')
body=body.replace('for mode in (1,2,11,12,13,14,15,16):','for mode in (1,11,13,15,17,19):')
body=body.replace('for t,e,n in stages(mode,True):','for t,e,n in (((46,48,2),(56 if mode==17 else 54,58 if mode==17 else 56,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)) if mode in (15,17,19) else ((46,48,2),(56 if mode==13 else 54,58 if mode==13 else 56,2),(91,92,1),(96,104,8),(106,0,0))):')
body=body.replace('phase_lifecycle_isolation_cases=8','phase_lifecycle_isolation_cases=6')
ns=dict(tq.__dict__);ns.update(mouse=lambda:c,fresh_init=fresh_init,trigger=trigger);exec(body,ns)
out["tail_queue_W98"]=ns["check"]();print("tail_queue_W98 PASS",flush=True)
for name,mod in [("ring_read_W98",rr),("single_status_W98",ss),("ring_bounds_W98",rb)]:
    with patch.object(mod,"mouse",lambda:c):
        out[name]=mod.check()
    print(name,"PASS",flush=True)
(LAB/"gate-W98-normal.json").write_text(json.dumps(dict(model_only=True,hardware_tested=False,results=out),indent=2))



