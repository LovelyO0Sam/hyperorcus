"""W37 Track counts only a valid U END followed by a valid gate-close END.
The budget still counts attempts. Claims survive until the end of the slot.
Actual Thumb timer/END paths with synthetic peripherals, no device I/O.
"""
from replay import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import itertools

def check(candidate):
 _,im,fn,_=candidate;cases=0
 for mode,u,mask,kind in itertools.product((15,16),(24,26),(0,1),('start_rejected','u_missing','u_short','gate_missing','gate_short','good','saturated','duplicate','normal')):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,mode);ref(m,st,fn,1 if mode==15 else 3,1)
   for k,v in [(91,25 if kind=='normal' else u),(77,1),(63,0),(62,0),(85,1),(76,64),(80,64),(90,u)]:byte(m,FLAG+k,v)
   off=FLAG+(94 if u==26 else 92);other=FLAG+(92 if u==26 else 94)
   if kind=='saturated':m.uc.mem_write(off,bytes([255,255]))
   initially=int.from_bytes(m.uc.mem_read(off,2),'little');m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   trigger(m,fn['irq'],st,46);complete(m,st,48,2)
   if kind=='start_rejected':m.stub(0xe06dc34,value=0)
   trigger(m,fn['irq'],st,50);assert int.from_bytes(m.uc.mem_read(off,2),'little')==initially
   assert m.byte(FLAG+90)>>5==int(kind!='normal')
   if kind=='start_rejected':assert m.byte(FLAG+16) and st['starts']==['c041']
   elif kind=='u_missing':trigger(m,fn['irq'],st,56);assert m.byte(FLAG+16)
   elif kind=='u_short':complete(m,st,52,1);assert m.byte(FLAG+16)
   else:
    complete(m,st,52,2);assert int.from_bytes(m.uc.mem_read(off,2),'little')==initially
    assert m.byte(FLAG+91)==(25 if kind=='normal' else 129)
    trigger(m,fn['irq'],st,56)
    if kind=='gate_missing':trigger(m,fn['irq'],st,74);assert m.byte(FLAG+16)
    elif kind=='gate_short':complete(m,st,58,1);assert m.byte(FLAG+16)
    else:
     if kind!='normal':complete(m,st,58,2)
     assert m.byte(FLAG+91)==(25 if kind=='normal' else 130)
     if kind=='duplicate':complete(m,st,59,2)
   expected=min(65535,initially+int(kind in ('good','saturated','duplicate')))
   assert int.from_bytes(m.uc.mem_read(off,2),'little')==expected and not int.from_bytes(m.uc.mem_read(other,2),'little'),(kind,mode,u,mask)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;cases+=1
 return dict(cases=cases,complete_sequences=24,failed_or_incomplete_never_counted=True,duplicate_no_double_count=True,saturated_no_wrap=True,attempt_budget_preserved=True,physical_sensor_ack_verified=False)
if __name__=='__main__':print(check(mouse()))
