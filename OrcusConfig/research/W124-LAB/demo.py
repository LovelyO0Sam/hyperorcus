"""Human-readable bounded synthetic state traces. No live inputs."""
import json
from dataclasses import replace
from test_contract import armed,stable,observation,deliver,reserved,committed,proof,qualification
from feedback_contract import K

def demo():
    g,q=armed();initial=g.report(0);stable(g,q);qualified=g.report(g.now)
    expiry=g.report(g.feedback_deadline)
    stable(g,q,K+1);reacquired=g.report(g.now)
    h,q=armed()
    for i in range(K+1):deliver(h,observation(q,i,count=2 if i%2 else 3))
    alias=h.report(h.now)
    a,q,t=committed()
    inflight=a.report(a.now)
    a.ack(t,a.now+1);unknown=a.report(a.now)
    now=a.now+10
    assert not a.recovery(proof(replace(t,id=t.id+1),now),now)
    wrong_ack=a.report(now)
    assert a.recovery(proof(t,now+1),now+1)
    clean=a.report(a.now)
    q2=qualification(2);assert a.arm(q2,a.now);stable(a,q2,K+1)
    second_epoch=a.report(a.now)
    return dict(model_only=True,device_access=False,firmware_created=False,
                qualification_matrix_cases=512,observation_predicate_cases=128,clean_proof_cases=8,
                initial=initial,injected_qualified=qualified,missing_callback=expiry,
                reacquired=reacquired,multi_pulse=alias,abstract_inflight=inflight,
                unknown_completion=unknown,wrong_proof=wrong_ack,
                clean_proof_needs_new_epoch=clean,new_injected_epoch=second_epoch,
                actual_orcus_exposure_mapping_known=False,actual_orcus_actuator_known=False,
                next_step="Await independent physical/vendor evidence; no firmware candidate.")
if __name__=="__main__":print(json.dumps(demo(),indent=2))
