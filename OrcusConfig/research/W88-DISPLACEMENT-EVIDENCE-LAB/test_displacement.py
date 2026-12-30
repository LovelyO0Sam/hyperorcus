from displacement import inspect
import math,json
def synth(sensor_period,phase,velocity=0.18,n=800,drop=False,quantize=True,resampled=False):
    out=[];last=0;position=lambda t:velocity*t + 3*math.sin(t/8000)
    for i in range(1,n+1):
        t=i*125
        # Last completed optical frame (constant phase, free-running).
        edge=math.floor((t-phase)/sensor_period)*sensor_period+phase
        p=position(edge)
        if i==1:last=position(math.floor((t-125-phase)/sensor_period)*sensor_period+phase)
        ref=position(t)-position(t-125)
        dx=p-last;last=p
        if resampled:dx=ref
        if quantize:dx=round(dx)
        if drop and i==200:continue
        out.append(dict(t_us=t,dx_counts=dx,ref_delta_counts=ref))
    return out
cases={
"locked_8k":synth(125,0),
"free_20k":synth(50,0),
"free_16k_offset":synth(62.5,20),
"resampled_free_20k":synth(50,20,resampled=True),
"low_counts_20k":synth(50,0,velocity=.005),
"lost_report":synth(50,0,drop=True),
}
results={n:inspect(rows) for n,rows in cases.items()}
assert results["free_20k"]["alternating_report_window_candidate"]
assert not results["locked_8k"]["alternating_report_window_candidate"]
assert not results["free_16k_offset"]["alternating_report_window_candidate"]
assert not results["resampled_free_20k"]["alternating_report_window_candidate"]
assert not results["low_counts_20k"]["alternating_report_window_candidate"]
assert not results["lost_report"]["regular_grid"]
assert all(not v["sensorlock_verified"] for v in results.values())
# The reference result cannot support a readout claim when there is no independent encoder trace.
assert not inspect(cases["free_20k"],external_ref=False)["candidate_periods"]
for ph in range(50):
    assert inspect(synth(50,ph))["alternating_report_window_candidate"]
for ph in range(62):
    assert not inspect(synth(62.5,ph))["alternating_report_window_candidate"]
print("PASS 6 scenarios + 112 phase offsets; absence of bands does not prove SensorLock")
with open("results.json","w") as f:json.dump(dict(model_only=True,phase_offsets=112,cases=results),f,indent=2)