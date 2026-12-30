import sys,json
from pathlib import Path
from prep104 import build,module as f
sys.path.insert(0,str(next(Path(__file__).resolve().parent.parent.glob('W102-*'))))
import prep102
from minimal_build_replay import setup,spi
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
rows=[]
for version,builder in [(102,prep102.build),(104,build)]:
 b,im=builder()
 ipsr={}
 for k in ('prep_entry','prep_start'):
  name=k+str(version);a=b.symbols[name];n=next(x['bytes'] for x in b.allocations if x['name']==name)
  for i in dec.disasm(im.get(a,n),a):
   if i.mnemonic=='mrs' and 'ipsr' in i.op_str:ipsr[i.address]=i.op_str.split(', ')[0]
 for budget in [0,16383,16384]:
  with f.Arm(im,layout=f.S.LAYOUT) as m:
   setup(m,init=True);assert m.run(0xe06d820)==1
   m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2);m.put32(f.D+36,budget)
   for p in (f.e1.SENSOR_READY,f.e1.TIMER_READY):m.uc.mem_write(p,b'\1')
   m.uc.mem_write(f.e1.TRANSPORT,b'\0');m.uc.mem_write(0x2300e1f1,b'\0')
   m.uc.mem_map(f.e1.GRTC&~4095,4096)
   tr=[];events=[]
   def step(u,a,z,d):
    tr.append(a)
    if a in ipsr:m.setreg(ipsr[a],31);u.reg_write(UC_ARM_REG_PC,(a+4)|1)
   def wr(u,a,p,z,v,d):
    if p==spi and v==1:events.append(len(tr))
   m.uc.hook_add(UC_HOOK_CODE,step);m.uc.hook_add(UC_HOOK_MEM_WRITE,wr)
   assert m.run(0xe06dc34,0x16,6)==1 and len(events)==1
   assert m.u32(f.D+24)>>16==int(budget==16384)
   rows.append(dict(version=version,budget=budget,start=events[0],total=len(tr)))
for x,y in zip(rows,rows[3:]):assert x['start']>y['start']
print(json.dumps(rows,indent=2))
