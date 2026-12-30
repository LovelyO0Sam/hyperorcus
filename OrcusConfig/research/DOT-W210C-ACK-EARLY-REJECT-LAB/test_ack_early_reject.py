from pathlib import Path
import json,itertools,collections
from test210 import *
from firmware import Image,M
from unicorn import UC_HOOK_CODE
P=Path(__file__).resolve().parent
old=Image(P.parent/'DOT-W210C-EARLY-PUBLISH-FAST0-LAB/W210.hex')
b,new=build()
assert Image(P/'W210.hex').mem==new.mem
PKT=0x23020000
def setup1(m):
 init_hw(m)
 m.ends.update((0x230038ae,0x230039a0))
 for addr,val in [(M.TICKS,8),(M.DIVIDER,1),(e1.TRANSPORT,1),(M.RADIO_STATE+1,1),(M.RADIO_STATE+2,1)]:m.uc.mem_write(addr,bytes([val]))
 assert call(m,setpkt(0x7f5a))[0]==160
 def ack(t,k):
  m.put32(e1.GRTC,t);m.put32(e1.GRTC+4,0)
  m.uc.mem_write(PKT+0x146,bytes([5,0,168,225,8,k]))
  m.setreg('r4',PKT);m.run(0x23003998)
 ack(500,0)
 assert m.byte(HW+38)==0
def run(image,case,race=False):
 n,marker,tag,phase,seq=case
 with Arm(image,layout=S.LAYOUT) as m:
  setup1(m);m.put32(e1.GRTC,1000);m.put32(e1.GRTC+4,0)
  m.uc.mem_write(PKT+0x146,bytes(case[:1])+bytes([0,marker,tag,phase,seq]))
  for i in (0,1,2,5,6,7):m.setreg('r'+str(i),0x12340000+i)
  m.setreg('r4',PKT);m.setreg('primask',0)
  counts=[];change=[]
  def hook(u,a,n,d):
   mask=m.reg('primask');counts.append(mask)
   if race and mask and not change:
    m.uc.mem_write(PKT+0x14b,b'\x05')
    change.append(True)
  m.add_hook(UC_HOOK_CODE,hook)
  m.run(0x23003998)
  assert m.reg('primask')==0
  return dict(state=bytes(m.uc.mem_read(HW,128)),regs=[m.reg('r'+str(i)) for i in range(8)]+[m.reg('pc'),m.reg('sp'),m.reg('apsr')],masked=sum(bool(v) for v in counts),total=len(counts),changed=bool(change))
rows=[]
for case in itertools.product((2,5),(168,169),(225,224),(0,124,125,255),(0,3,4,255)):
 a=run(old,case);c=run(new,case)
 assert a['state']==c['state'] and a['regs']==c['regs'],(case,a,c)
 rejected=case[0]==5 and case[1]==168 and case[2]==225 and (case[3]>124 or case[4]%4!=0)
 if rejected:assert a['masked']>0 and c['masked']==0
 rows.append(dict(case=case,early_reject=rejected,old_masked=a['masked'],new_masked=c['masked'],old_total=a['total'],new_total=c['total']))
race=run(new,(5,168,225,8,4),True)
assert race['changed'] and race['state'][38]==0
out=dict(cases=len(rows),rejected_cases=sum(x['early_reject'] for x in rows),same_state_regs=True,race_revalidation_rejects=True,masked_instruction_savings=sorted(set(x['old_masked']-x['new_masked'] for x in rows if x['early_reject'])),valid_feedback_extra_unmasked_instructions=sorted(set(x['new_total']-x['old_total'] for x in rows if x['case'][0]==5 and x['case'][1]==168 and x['case'][2]==225 and not x['early_reject'])),rows=rows,physical_tested=False)
(P/'ack-early-reject.json').write_text(json.dumps(out,indent=2))
print({k:v for k,v in out.items() if k!='rows'})

