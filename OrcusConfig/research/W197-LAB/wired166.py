import gap
from full87 import integration71,recipes76,sof71,joint_phase,ring76,target_checks,lease_checks,native_rate
import firmware87 as f,json
b,i=f.build()
data=recipes76.recipes(b,i)
integration71.main()
data.update(sof=sof71.run_sof(b,i),joint=joint_phase.verify_phase(b,i),ring=ring76.ring(b,i),targets=target_checks.check(),leases=lease_checks.check(),rate=native_rate.native_rate(b,i))
with integration71.setup71(b,i) as m:
 for k in ('arm','arm81','arm87','arm90','soak','play','stop'):
  old=bytearray(f.packet(kind=k));old[13]=0x7d
  assert integration71.cmd(m,q=bytes(old))[0]==163 and m.u32(f.D+20)==0
  old[13]=0x69
  assert integration71.cmd(m,q=bytes(old))[0]==163 and m.u32(f.D+20)==0
  old[13]=0x6a
  assert integration71.cmd(m,q=bytes(old))[0]==163 and m.u32(f.D+20)==0
  old[13]=0x6b
  assert integration71.cmd(m,q=bytes(old))[0]==163 and m.u32(f.D+20)==0
  old[13]=0x6c
  assert integration71.cmd(m,q=bytes(old))[0]==163 and m.u32(f.D+20)==0
  old[13]=0x6d
  assert integration71.cmd(m,q=bytes(old))[0]==163 and m.u32(f.D+20)==0
data['legacy_rejections']=42
(f.LAB/'wired.json').write_text(json.dumps(data,indent=2))
print('PASS wired and recipe ABI')
