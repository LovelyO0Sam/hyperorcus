from gate_tin import inspect
import json
from pathlib import Path
def trial(case,phase=3):
 events=[]
 for k in range(64):
  def add(t,e):events.append((k*125+t,e))
  add(0,'sof')
  if case=='gap' and k==9:add(4,'gap')
  if case=='clock' and k==9:events.pop()
  a=15;b=40+14*((k//16)%2)
  if case=='fixed_gate':b=40
  if case=='a_moves':a=b-20
  if case=='short' and k==12:a=b-4
  if case=='reverse':a=b+1
  add(a,'gate_a')
  if case!='missing_b' or k!=11:add(b,'gate_b')
  x=70 if case=='free' else b+30
  if case!='stuck' or k!=15:add(x,'exposure_end')
  if case=='double' and k==16:add(x+10,'exposure_end')
  if case!='latch' or k%2==0:add(x+1,'motion_fall')
  if k%2:add(110,'motion_read_end')
  if case!='completion_only':add((phase+(7 if k%2 and case=='unstable' else 0))%125,'host_in')
  if case=='duplicate' and k==4:add(56,'host_in')
  add(99,'ready');add(118,'complete')
 events.append((64*125,'sof'))
 return inspect([dict(time_us=t,event=e) for t,e in sorted(events,key=lambda pair:pair[0])])
out={}
for case in ('good','free','fixed_gate','a_moves','short','reverse','missing_b','stuck','double','gap','clock','completion_only','unstable','duplicate','latch'):
 z=trial(case);out[case]=z
 assert not z['sensorlock_verified']
 assert z.get('gate',{}).get('follows_b',False)==(case in ('good','completion_only','unstable','duplicate','latch')),case
 assert ('candidate_ready_phases_us' in z.get('tin',{}))==(case not in ('gap','clock','completion_only','unstable','duplicate')),case
assert out['good']['motion']['patterns']=={'one_per_exposure':30}
assert out['latch']['motion']['patterns']=={'first_only':30}
for p in range(125):
 z=trial('good',p)['tin']
 assert z['nonpositive_same_epoch']==64*int(p<=99)
 for m in (22,16,12,10):assert z['candidate_ready_phases_us'][str(m)]==(p-m)%125
Path('gate_test.json').write_text(json.dumps(dict(synthetic=True,token_phases=125,cases=out),indent=2))
print('PASS 15 scenarios, 500 phase-margin pairs')

