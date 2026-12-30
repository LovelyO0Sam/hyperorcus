from review import gate,tin
from collections import Counter
import json
def trace(case,p=3,lag=30):
    ev=[]
    def add(t,e,**kv):ev.append(dict(time_us=t,event=e,**kv))
    for k in range(64):
        s=k*125;add(s,"sof")
        a=15;b=40+14*((k//16)%2)
        add(s+a,"gate_a");add(s+b,"gate_b")
        if case!="no_exposure" or k!=20:add(s+b+lag,"exposure_end")
        if case=="double" and k==20:add(s+b+lag+2,"exposure_end")
        if case=="gap" and k==20:add(s+4,"gap")
        if case!="completion_only":
            add(s+p,"host_in",endpoint="motion",token_id=str(k))
        add(s+99,"ready",endpoint="motion",report_id=str(k))
        if k and p<99 and case!="no_ack":
            rid=str(k-1 if case!="identity_mismatch" or k!=10 else 999)
            if case!="skip_one" or k!=10:add(s+p+0.25,"data_ack",endpoint="motion",token_id=str(k),report_id=rid)
        elif p>99 and case!="no_ack":
            if case!="skip_one" or k!=10:add(s+p+0.25,"data_ack",endpoint="motion",token_id=str(k),report_id=str(k if case!="identity_mismatch" or k!=10 else 999))
        if case=="double_in" and k==5:add(s+80,"host_in",endpoint="motion",token_id="duplicate")
        if case=="other_endpoint":add(s+12,"host_in",endpoint="keyboard",token_id="other"+str(k))
        add(s+118,"complete",endpoint="motion")
    add(64*125,"sof")
    return sorted(ev,key=lambda r:r["time_us"])
results={}
for case in ("normal","no_exposure","double","gap"):
    z=gate(trace(case),(5,60));results[case]=z
    assert z["absolute_follow_candidate"]==(case=="normal"),case
z=gate(trace("normal",lag=-10),(5,60));results["phase_alias"]=z
assert z["phase_lag_mod125_us"]==115 and z["before_gate"]==64 and not z["absolute_follow_candidate"]
assert not gate(trace("normal"))["absolute_follow_candidate"]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"W87-R37-GATE-LAB"))
from gate_tin import inspect as prior_inspect
old=prior_inspect([r for r in trace("normal",lag=-10) if r["event"]!="data_ack"])
assert old["gate"]["follows_b"] and old["gate"]["lag_mod125_us"]==115
results["prior_phase_alias"]=old
for p in (3,20,98,100,120):
    z=tin(trace("normal",p));results["phase_"+str(p)]=z
    assert z["calibrated"] and z["tin_phase_us"]==p and z["token_skips"]==0
    assert z["min_signed_lead_us"]==(p-99 if p>99 else 125+p-99)
    assert z["unresolved_ready"]==(0 if p>99 else 1)
for case in ("completion_only","double_in","identity_mismatch","no_ack","skip_one","other_endpoint"):
    z=tin(trace(case,120));results[case]=z
    if case=="other_endpoint":assert z["calibrated"] and z["report_identity_complete"]
    else:assert not z["report_identity_complete"],case
# All phase bins, exact positive lead, match actual token and never wrap a late report.
for p in range(125):
    if p==99:continue
    z=tin(trace("normal",p));assert z["calibrated"] and z["token_skips"]==0
    assert z["acknowledged"]==(64 if p>99 else 63)
with open("review-results.json","w") as f:json.dump(dict(model_only=True,physical_hardware=False,phase_bins=124,results=results),f,indent=2)
print("PASS: 16 scenarios; 124 phase bins; no device I/O")