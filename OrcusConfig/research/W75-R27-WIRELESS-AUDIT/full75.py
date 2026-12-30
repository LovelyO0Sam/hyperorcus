import sys,json,itertools
import firmware75 as f
sys.modules['firmware']=f
from firmware75 import *
import integration71,sof71,joint_phase,actual_callback_audit,ring75,target_checks,lease_checks,native_rate,native_core
def main():
 b,im=build()
 integration71.main()
 out=dict(integration=json.loads((LAB/'integration71.json').read_text()),sof=sof71.run_sof(b,im),joint=joint_phase.verify_phase(b,im),ring=ring75.ring(b,im),targets=target_checks.check(),leases=lease_checks.check(),native_rate=native_rate.native_rate(b,im))
 print('W74 firmware integration and expanded 124-byte ring guard pass',flush=True)
 rows=[]
 for w,n,s,seed,profile in itertools.product((0,1),(6,8),(0,1,0x80,0xff),(0,1,127,255),(0,1)):
  a=actual_callback_audit.run(b,b.image,False,w,n,s,seed,False)
  z=actual_callback_audit.run(b,im,True,w,n,s,seed,profile)
  assert a['samples']==z['samples'] and a['sample_state']==z['sample_state']
  rows.append((profile,a['depth'],z['depth']))
 out['actual_callback_cases']=len(rows)
 out['max_normal_stack']=max(x[2] for x in rows if not x[0])
 assert out['actual_callback_cases']==128 and out['max_normal_stack']==32
 print('128 actual callback cases pass',flush=True)
 out['core']=native_core.check()
 print('Native controller oracle pass',flush=True)
 (LAB/'full-regression.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
 print(json.dumps(out),flush=True)
if __name__=='__main__':main()
