"""W90 dual G37/G35 experiment: verify native worker recovery and normal data path."""
from pathlib import Path
import sys,json,inspect
LAB=Path(__file__).resolve().parent;BASE=LAB.parent/"W63-V3-DPLL-LAB";sys.path.insert(0,str(BASE))
from split98 import make,trigger
import worker_handoff_w26 as worker
import wired_head_guard as wired
import tail_queue_regression as tq
import ring_read_regression as rr
import single_status_regression as ss
from pair import S,T,Image,R,Arm,baseline,receiver
from phase_rf_ack_lifecycle import ordinary
c=make(54);b,im,fn,_=c
base=Image(T.IMAGES["mouse"].path)
src=inspect.getsource(worker.main)
for before,after in [("46,50,91","46,54,91"),("50:52","54:56"),("50:2","54:2"),
                     ("st,50)","st,54)"),("st,51,2)","st,55,2)"),("(50,52,2)","(54,56,2)")]:
 src=src.replace(before,after)
ns=dict(worker.__dict__);ns.update(trigger=trigger);exec(src,ns)
out={"model_only":True,"physical_tested":False,"worker":ns["main"](c[:3],opcode=86,reply_size=50),
     "wired":wired.check(base,im),"tail_queue":tq.check(),"ring_read":rr.check(),"single_status":ss.check(),
     "ordinary":ordinary(receiver(baseline()),im,R,S,Arm),"recipes":S.verify(b)}
# The tail/ring helpers from the historical research may use their own
# production branch. Keep those results as reference; separately check
# actual W89 candidate's payload queue through wired check and worker.
print(json.dumps(out,indent=2,default=str))
(LAB/"gate98-safety.json").write_text(json.dumps(out,indent=2,default=str))



