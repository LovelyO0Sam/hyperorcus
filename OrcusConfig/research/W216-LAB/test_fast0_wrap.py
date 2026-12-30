from pathlib import Path
import json,itertools
from test210 import *
from firmware import Image
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_WRITE
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
old=Image(ROOT/'release/W210C-R41-EXPERIMENTAL/Mouse/W210C-CPURAD.hex')
old_entry=json.loads((ROOT/'release/W210C-R41-EXPERIMENTAL/Evidence/layout.json').read_text())['symbols']['hw_wrap']
b,new=build();new_entry=b.symbols['hw_wrap']
def run(im,entry,phase,sticky,initial):
 with Arm(im,layout=S.LAYOUT) as m:
  map_hw(m)
  m.uc.mem_write(HW,bytes(128));m.uc.mem_write(HW+1,bytes([phase]));m.put32(TIMER+0x148,sticky)
  m.uc.mem_write(HW+96,bytes([initial]*4))
  m.put32(HW+100,1000);m.uc.mem_write(HW+122,b'\x50')
  for off in (0x1c0,0x1c4,0x1cc,0x1d0,0x1d4):m.put32(TIMER+off,0x80000000)
  m.setreg('r4',HW)
  trace=[];steps=[]
  def hook(u,kind,a,n,v,d):
   trace.append(('W' if kind==UC_MEM_WRITE else 'R',a,n,v if kind==UC_MEM_WRITE else None))
  m.add_hook(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,hook,begin=TIMER,end=TIMER+4095)
  m.add_hook(UC_HOOK_CODE,lambda u,a,n,d:steps.append(a))
  m.run(entry)
  return dict(trace=trace,ram=bytes(m.uc.mem_read(HW,128)),timer=bytes(m.uc.mem_read(TIMER+0x140,0xa0)),regs=[m.reg(r) for r in ('r0','r1','r2','r3','r4','r5','r6','r12','sp','apsr')],steps=len(steps))
rows=[]
for case in itertools.product(range(8),(0,1),(0,254,255)):
 a=run(old,old_entry,*case);c=run(new,new_entry,*case)
 d=a.pop('steps')-c.pop('steps')
 if case[1] and 1<=case[0]<=4:assert c['ram'][36:40]==bytes(4)
 assert a==c,(case,a,c)
 rows.append(dict(case=case,saved_virtual_instructions=d))
o=dict(cases=len(rows),exact_same_virtual_peripheral_access_order=True,exact_same_ram_and_registers=True,rows=rows)
(P/'fast0-wrap.json').write_text(json.dumps(o,indent=2))
print('PASS',len(rows),'cases, phase0 savings',sorted(set(r['saved_virtual_instructions'] for r in rows if r['case'][0]==0)),'other',sorted(set(r['saved_virtual_instructions'] for r in rows if r['case'][0]!=0)))

