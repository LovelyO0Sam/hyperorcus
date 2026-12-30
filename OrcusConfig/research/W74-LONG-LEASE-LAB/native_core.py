"""Native Thumb pure controller core and model comparison. No peripheral access."""
from pathlib import Path
import sys,json,struct
from itertools import product
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W70-TIMER-SPI-LAB'))
from firmware import Arm,S,T,Image,assemble
# ABI r0 age, r1 timer counter, r2 current CC0, r3 eligible/coherent bitmask, r4 state.
# Offsets +20 lease, +24 owner compare, +28 state. Return 0=no write.
# If mode guard fails but compare still owned, retain debt until original reprograms or safe restoration.
CORE=[
 'push {r5-r7,lr}','mov r5,r0','ldr r6,[r4,#20]','ldr r7,[r4,#24]',
 'cbz r7,no_owner','cmp r2,r7','bne native_changed','b eligibility',
 'no_owner:','cmp r6,#0','beq.w no_write','cmp r2,#115','bne native_changed',
 'eligibility:','tst r3,#1','beq ineligible',
 'cbz r6,restore','tst r3,#2','beq stale','cmp r5,#124','bhi stale',
 'subs r6,#1','str r6,[r4,#20]','cbz r6,restore',
 'cmp r1,#60','bhs late',
 'ldrb r0,[r4,#33]','cmp r0,#75','blo stale','cmp r0,#90','bhi stale','subs r0,r0,r5','cmp r0,#62','it gt','subgt r0,#125','cmn r0,#62','it lt','addlt r0,#125',
 'adds r1,r0,#2','cmp r1,#4','bls deadband','cmp r0,#4','it gt','movgt r0,#4','cmn r0,#4','it lt','movlt r0,#-4','b choose',
 'deadband:','movs r0,#0','choose:','adds r0,#125','str r0,[r4,#24]','movs r1,#2','str r1,[r4,#28]','b done',
 'native_changed:','movs r0,#0','str r0,[r4,#20]','str r0,[r4,#24]','movs r1,#4','str r1,[r4,#28]','b done',
 'ineligible:','movs r0,#0','str r0,[r4,#20]','movs r1,#6','str r1,[r4,#28]','b done',
 'stale:','movs r0,#0','str r0,[r4,#20]','movs r0,#7','str r0,[r4,#28]',
 'restore:','cbz r7,no_write','cmp r1,#60','bhs late','movs r0,#0','str r0,[r4,#24]','str r0,[r4,#20]','movs r1,#3','str r1,[r4,#28]','movs r0,#115','b done',
 'late:','movs r1,#5','str r1,[r4,#28]',
 'no_write:','movs r0,#0','done:','pop {r5-r7,pc}']
# Python independent exhaustive oracle
def oracle(age,counter,cc,flags,lease,owner,status,target=75):
 if owner and cc!=owner or not owner and lease and cc!=115:return (0,0,0,4)
 if not owner and not lease:return (0,lease,owner,status)
 if not flags&1:return (0,0,owner,6)
 if lease and (not flags&2 or age>124):lease=0;status=7
 if lease:lease-=1
 if not lease:
  if not owner:return (0,lease,owner,status)
  if counter>=60:return (0,0,owner,5)
  return (115,0,0,3)
 if counter>=60:return (0,lease,owner,5)
 e=target-age
 if e>62:e-=125
 if e<-62:e+=125
 nxt=125+(0 if abs(e)<=2 else min(4,max(-4,e)))
 return (nxt,lease,nxt,2)
def check():
 im=Image(T.IMAGES['mouse'].path)
 # Separate emulated scratch RAM for test code, no flash patch.
 code=0x23020000;state=0x23021000
 data=assemble(CORE,code)
 count=0
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_write(code,data)
  for a,ct,cc,flags,lease,owner,target in product(range(126),(0,59,60,124),(115,121,125,129,250),(0,1,2,3),(0,1,2,2048),(0,121,125,129),(75,81,87,90)):
   m.put32(state+20,lease);m.put32(state+24,owner);m.put32(state+28,1);m.uc.mem_write(state+33,bytes([target]))
   m.setreg('r4',state);out=m.run(code,a,ct,cc,flags)
   got=(out,m.u32(state+20),m.u32(state+24),m.u32(state+28));exp=oracle(a,ct,cc,flags,lease,owner,1,target)
   assert got==exp,(a,ct,cc,flags,lease,owner,got,exp)
   count+=1
 return dict(native_cases=count,bytes=len(data),model_only=True,peripheral_accesses=0,hardware_tested=False)
if __name__=='__main__':
 result=check();(LAB/'native_core.json').write_text(json.dumps(result,indent=2));print(result)
