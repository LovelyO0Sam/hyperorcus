"""Independent simplified phase-vote test for stale edge behavior.
This is not replay of Viper firmware and not hardware. Source-based abstraction
of fresh edge count, 6-report idle gate, 4 in-band lock votes, period 63, 8K lead18.
"""
import json
from itertools import product
def model(strict,ft,lead,deadband,capture,first_age,period=125,steps=8):
 prev=capture;seen=0;idle=0;streak=0;rows=[]
 for k in range(steps):
  t=capture+first_age+k*period
  # No new hardware edge throughout, i.e. stale captured timestamp.
  idle+=1
  raw=t-prev
  error=(raw%ft)-lead
  half=ft//2
  if error>half:error-=ft
  if error< -half:error+=ft
  if strict or idle>=6:
   streak=0
  elif -deadband<=error<=deadband:
   streak+=1
  else:streak=0
  rows.append(dict(k=k,raw_age=raw,phase_error=error,idle_reports=idle,fresh_edges=seen,streak=streak,locked=streak>=4))
 return rows
cases=0;aliases=0
for ft,age in product((50,53,63,76,115),range(0,125)):
 a=model(False,ft,18,5,100,age);z=model(True,ft,18,5,100,age)
 assert not any(x['locked'] for x in z)
 aliases+=int(any(x['locked'] for x in a))
 cases+=1
example=model(False,63,18,5,100,18)
assert example[3]['locked'] and example[3]['fresh_edges']==0 and not example[5]['locked']
print(json.dumps(dict(model_only=True,hardware_tested=False,source="https://github.com/Qiye-Theideamaker/ViperV3Pro-OpenConfig/blob/a9a24e48fd6953bcd3ecd6a2b017312a11182c02/OpenV3Pro/openv3_stage3.c#L368-L447",cases=cases,stale_lock_indication_cases=aliases,strict_stale_lock=0,representative=example),indent=2))
