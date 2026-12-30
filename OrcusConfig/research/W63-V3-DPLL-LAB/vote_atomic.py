"""Native W38/W39 state publication under a synthetic IRQ ordering.
No actual NVIC priorities, GPIO levels, sensor or USB traffic are measured.
"""
from replay import *
from start_deadline import load
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import itertools

def addresses(c):
 b,im,_,_=c;entry=b.symbols['w23_window'];md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 with Arm(im,layout=S.LAYOUT) as m:
  for i in md.disasm(bytes(m.uc.mem_read(entry,360)),entry):
   out.append(i)
   if i.mnemonic=='bx' and i.op_str=='lr':break
 assert out[-1].mnemonic=='bx';return out

def seed(m,kind,mask=0,rf=1):
 m.uc.mem_map(TIMER&~4095,4096);m.put32(TIMER+0x540,125);m.setreg('r5',TIMER);m.uc.mem_write(FLAG,bytes(96));m.setreg('r4',FLAG);m.setreg('r3',0x12345678);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
 bits,streak,budget={'center':(6,15,4),'vote':(4,6,2),'pulse':(4,7,2),'flat':(0,224,2),'reset':(5,7,2),'probe':(4,7,2)}[kind]
 for k,v in {12:1,56:rf,86:2 if kind=='probe' else 3,37:0,87:0,88:bits,77:1,63:0,85:1,62:0,76:64,80:64,89:streak,90:(budget<<5)|26,91:25}.items():byte(m,FLAG+k,v)
 return 0 if kind=='flat' else 1

def check(candidate):
 old=load('w38_atomic_old',HERE.parent/'W38-R27'/'mouse23.py').mouse();ob,oi,_,_=old;b,im,_,_=candidate
 oldins=addresses(old);newins=addresses(candidate)
 def target(ins,kind,rebased=False):
  op={'center':'r1, [r4, #0x5a]','vote':'r1, [r4, #0x59]','pulse':'r2, [r4, #0x5b]'}[kind]
  if rebased:op=op.replace('#0x5a','#0x1a').replace('#0x59','#0x19').replace('#0x5b','#0x1b')
  if rebased and kind=='center':
   # Cooldown also writes byte 90. Locate the actual zero-budget store.
   hit,=[i.address for k,i in enumerate(ins) if i.mnemonic.startswith('strb') and i.op_str==op
         and ins[k-1].mnemonic=='movs' and ins[k-1].op_str=='r1, #0']
   return hit
  a=[i.address for i in ins if i.mnemonic.startswith('strb') and i.op_str==op];return a[-1] if kind!='center' else a[0]
 stale=0;atomic=0;maskcases=0;counts=[]
 for kind in ('center','vote','pulse'):
  at=target(oldins,kind)
  with Arm(oi,layout=S.LAYOUT) as m:
   arg=seed(m,kind);assert m.preempt((ob.symbols['w23_window'],(arg,)),(ob.symbols['w29_rf_invalidate'],()),at)
   assert not m.byte(FLAG+77)
   assert (m.byte(FLAG+90)==0 if kind=='center' else m.byte(FLAG+89)==7 if kind=='vote' else m.byte(FLAG+91)==26);stale+=1
  # Before the gate/after the completed publication, the real ISR runs
  # at an unmasked boundary. During the publication it is deferred.
  restore=[i for i in newins if i.mnemonic=='msr' and 'primask' in i.op_str.lower()];assert len(restore)==1
  resume=restore[0].address+restore[0].size
  for before in (True,False):
   with Arm(im,layout=S.LAYOUT) as m:
    arg=seed(m,kind);hit=[];target_address=target(newins,kind,True)
    def hook(u,a,n,x):
     if a==target_address:hit.append(u.reg_read(UC_ARM_REG_PRIMASK))
    m.uc.hook_add(UC_HOOK_CODE,hook)
    assert m.preempt((b.symbols['w23_window'],(arg,)),(b.symbols['w29_rf_invalidate'],()),newins[0].address if before else resume)
    assert not m.byte(FLAG+77) and not m.byte(FLAG+85) and m.byte(FLAG+89)==0 and m.byte(FLAG+91)==25
    assert m.byte(FLAG+90)==((4<<5)|26 if kind=='center' and before else 0 if kind=='center' else (2<<5)|26)
    assert hit==([] if before and kind in ('center','pulse') else [1])
    assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==0 and m.reg('r3')==0x12345678;atomic+=1
 for kind,rf,mask in itertools.product(('center','vote','pulse','flat','reset','probe'),(0,1),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   arg=seed(m,kind,mask,rf);steps=[]
   def hook(u,a,n,x):
    if u.reg_read(UC_ARM_REG_PRIMASK):steps.append(a)
   m.uc.hook_add(UC_HOOK_CODE,hook);m.run(b.symbols['w23_window'],arg)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask and m.reg('r3')==0x12345678
   if not mask:counts.append(len(steps))
   maskcases+=1
 return dict(old_interrupted_publication_failures=stale,new_serialized_interleavings=atomic,mask_preservation_cases=maskcases,max_masked_instructions=max(counts),physical_irq_priorities_verified=False,physical_duration_measured=False)
if __name__=='__main__':print(check(mouse()))

