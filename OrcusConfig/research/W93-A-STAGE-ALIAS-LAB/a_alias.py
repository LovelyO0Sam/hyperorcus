"""A-stage alias study in exact W93 Thumb candidate; no physical device access."""
import sys,json
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W93-FIRST-FAULT-LAB'))
from trace93 import make,init
from replay import S,Arm,FLAG,TIMER,ref,trigger,command,M,motion
b,im,fn,_=make()
results=[]
for case in ('late_compare','compare_mismatch','period_changed','transport_changed','timer_not_ready','pending_cc0','SOF_gap','SOF_phase','native_start_rejected','runtime_flag_invalid'):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);ref(m,st,fn,1,1)
  if case=='compare_mismatch':m.put32(TIMER+0x544,47)
  if case=='period_changed':m.put32(TIMER+0x540,123)
  if case=='transport_changed':m.uc.mem_write(motion.TRANSPORT,b'\1')
  if case=='timer_not_ready':m.uc.mem_write(M.TIMER_READY,b'\0')
  if case=='native_start_rejected':m.stub(0xe06dc34,value=0)
  if case=='runtime_flag_invalid':m.uc.mem_write(FLAG+17,b'\0')
  if case=='SOF_gap':st['now']=0;m.run(fn['sof'],10)
  elif case=='SOF_phase':st['now']=11;m.run(fn['sof'],2)
  else:trigger(m,fn['irq'],st,49 if case=='late_compare' else 46,cc0=(case=='pending_cc0'))
  p=command(m,fn);out=dict(case=case,status=list(p[8:16]),trace=list(p[20:24]),frames=int.from_bytes(p[16:20],'little'),started=st['starts'],alias=list(p[20:24])==[1,1,0,0]);assert out['alias'] and out['frames']==0 and not out['started'];results.append(out)
print(json.dumps(dict(model_only=True,physical_tested=False,results=results),indent=2))
