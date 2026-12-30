import sys,json,itertools
from pathlib import Path
import firmware85 as f
sys.path.append(str(Path(__file__).resolve().parent.parent/'W76-R29-WIRELESS-PLL-LAB'))
sys.modules['firmware']=f
from firmware85 import *
import integration71,sof71,joint_phase,actual_callback_audit,ring76,target_checks,lease_checks,native_rate,native_core,recipes76
from receiver29 import build29
from usb_head_guard import check as usb_head_check
from pair import baseline,receiver_r26
def main():
 b,im=build()
 out=recipes76.recipes(b,im);assert out['changed_recipe_abi_cases']==42
 print('All 7 stock recipes pass exact trace and ABI, including preserved RMW',flush=True)
 integration71.main()
 out.update(integration=json.loads((LAB/'integration71.json').read_text()),sof=sof71.run_sof(b,im),joint=joint_phase.verify_phase(b,im),ring=ring76.ring(b,im),targets=target_checks.check(),leases=lease_checks.check(),native_rate=native_rate.native_rate(b,im))
 print('W74 controller and expanded 124-byte ring guard pass',flush=True)
 rows=[]
 for w,n,s,seed,profile in itertools.product((0,1),(6,8),(0,1,0x80,0xff),(0,1,127,255),(0,1)):
  a=actual_callback_audit.run(b,b.image,False,w,n,s,seed,False)
  z=actual_callback_audit.run(b,im,True,w,n,s,seed,profile)
  assert a['samples']==z['samples'] and a['sample_state']==z['sample_state']
  rows.append((profile,a['depth'],z['depth']))
 out['actual_callback_cases']=len(rows);out['max_normal_stack']=max(x[2] for x in rows if not x[0])
 assert out['actual_callback_cases']==128 and out['max_normal_stack']==32
 print('128 actual callback cases pass',flush=True)
 code=b.symbols['core71']
 data=assemble(native_core.CORE,code)
 assert im.get(code,len(data))==data
 out['core']=native_core.check();print('645120 native core checks pass',flush=True)
 old,rx,layout=build29();out['receiver_usb']=usb_head_check(receiver_r26(baseline()),rx)
 assert out['receiver_usb']['direct_cases']==600 and out['receiver_usb']['interleave_cases']==225
 (LAB/'full85-29.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
 print(json.dumps(out),flush=True)
if __name__=='__main__':main()
