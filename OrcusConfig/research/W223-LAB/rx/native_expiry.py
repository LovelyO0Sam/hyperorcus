"""Execute R41 without host commands through USB/SOF and sequence rollovers."""
import dual as d
import json,itertools
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_PRIMASK
r=d.r
_,im,_=r.build37()
markers=0
with d.setup(im) as m:
 start=2**32-3125
 d.sof(m,start,0)
 for k in range(1,16385):
  t=start+k*125
  d.sof(m,t,k)
  a=d.ack(m,t+20,16)
  assert a[0]==(2 if k%4 else 5),(k,a.hex())
  if not k%4:
   assert a[2:6]==bytes([168,225,4,k&255])
   assert d.ack(m,t+21,16)[0]==2
   markers+=1
 assert d.request(m,2)[0]==160
 for k in range(1,514):
  d.sof(m,t+k*125,k)
  assert d.ack(m,t+k*125+20,16)[0]==2
 assert d.request(m,1)[0]==160
 for k in range(514,517):
  d.sof(m,t+k*125,k)
  assert d.ack(m,t+k*125+20,16)[0]==(2 if k%4 else 5)
faults=0
for base,dt,step,mask in itertools.product((10000,2**32-40,2**48-160),(119,131,250,2000),(0,1,2),(0,1)):
 with d.setup(im) as m:
  d.sof(m,base-125,2);d.sof(m,base,3)
  m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  d.sof(m,base+dt,3+step)
  assert not m.byte(r.PHASE) and d.ack(m,base+dt+10,8)[0]==2
  assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
  faults+=1
for step in (0,2,3,255):
 with d.setup(im) as m:
  d.sof(m,1000,4-step);d.sof(m,1125,4)
  assert not m.byte(r.PHASE) and d.ack(m,1145,16)[0]==2
for age in (125,2000,65536):
 with d.setup(im) as m:
  d.sof(m,1000,3);d.sof(m,1125,4)
  assert d.ack(m,1125+age,16)[0]==2
  d.sof(m,1125+65536,5);assert not m.byte(r.PHASE)
out=dict(hostless_slots=16384,markers=markers,manual_stop_slots=513,invalid_gap_cases=faults,stale=3,sequence_faults=4,physical_tested=False)
Path('native-expiry.json').write_text(json.dumps(out,indent=2))
print(out)
