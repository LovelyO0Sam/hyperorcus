"""W114 read-only lifecycle audit. No image generation or device access."""
import sys,itertools,ctypes,copy,json
from pathlib import Path
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W113-LAB'))
from firmware import *
LAB=Path(__file__).resolve().parent # imports above expose their own W113 LAB
import phase_motion_queue_candidate as q
from ORCUS import motion
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
RESET_CHAIN=0xe072a20
RESET_FN=0xe07f7e8
PURGE=0xe08561a
WORKER=q.THREAD
BOOT=0xe07d0b4
REINIT_THREAD=0xe06d298
WDOG=0xe06e6e0
CFG=0xe089fa7
TCB_MOTION=0x2300b808
TCB_RESET=0x2300a5b0
TCB_BOOT=0x2300b618
CUR=0x2300de40
TAIL=M.STATE
STATES=((q.Q,40),(q.BUF,32),(q.SAMPLE,6),(q.CALLBACK-24,28),
        (0x2300df74,16),(0x2300d38c,8),(0x2300e6fa,1),(0x2300e713,2),
        (0x2300f377,12),(0x2300e1f1,1),(0x2300bb80,8))
def baseline():
 p=LAB.parent/'W113-LAB'/'W113-RELEASE.hex'
 assert sha(p)=='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137'
 return Image(p)
def static(im):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 refs={v:[]for v in (RESET_CHAIN,RESET_FN,0xe0728c4,0xe06e840,REINIT_THREAD,BOOT,0xe06d4a8)}
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  for j in range(0,len(data)-3,2):
   h=data[j]|data[j+1]<<8
   if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   i=next(d.disasm(data[j:j+4],base+j,1),None)
   if i and i.mnemonic.startswith(('b','cb'))and '#'in i.op_str:
    try:t=int(i.op_str.split('#')[-1],0)&~1
    except ValueError:continue
    if t in refs:refs[t].append(i.address)
 assert refs[RESET_CHAIN]==[0xe06d448,0xe06e8d2] and refs[0xe0728c4]==[0xe06d3e0,0xe06e8b6]
 assert refs[0xe06e840]==[0xe07d0ec] and refs[0xe06d4a8]==[0xe06d60c]
 assert im.u32(0xe072a5c)==0xe08a50e and im.u32(0xe072a60)==CFG
 assert im.u32(0xe08a50e+0x4b)==RESET_FN|1 and im.u32(0xe08a50e+3)==0xe07f191
 assert im.u32(CFG+9)==motion.NATIVE_CALLBACK|1
 # Return-from-get before callback has no yielding call, except asynchronous IRQs;
 # selected original kernel code writes priority at TCB+0xe and orders by signed values.
 native=lambda a,n:[(i.mnemonic,i.op_str)for i in d.disasm(im.get(a,n),a)]
 assert native(0xe07dbf8,2)==[('strb','r3, [r0, #0xe]')]
 assert native(0xe07dd34,12)[:3]==[('ldrsb.w','r5, [r0, #0xe]'),('ldrsb.w','r6, [r3, #0xe]'),('cmp','r5, r6')]
 assert native(0xe07dd40,4)==[('cmp','r6, r5'),('ble','#0xe07dd2a')]
 assert im.u32(0xe06d280)==REINIT_THREAD|1 and im.u32(0xe07f2e4)==WORKER|1 and im.u32(0xe07d2d0)==BOOT|1
 return {'reset_callers':[hex(x)for x in refs[RESET_CHAIN]],'init_callers':[hex(x)for x in refs[0xe0728c4]],'boot_main_dispatch':hex(refs[0xe06e840][0]),'runtime_resume':hex(refs[0xe06d4a8][0]),'priority_order':'signed ascending TCB+0xe','boot_creates_runtime_before_sensor_probe':True}
def priority_replay(im):
 # Execute native create wrapper and real kernel TCB initialization through
 # priority store, then stop BEFORE architecture stack/setup or scheduling.
 out=[]
 for name,start,tcb,entry,expected,seed in [
   ('motion',0xe07f244,TCB_MOTION,WORKER|1,6,{'r4':0,'r6':0,'r7':0}),
   ('runtime reset',0xe06d23c,TCB_RESET,REINIT_THREAD|1,10,{}),
   ('boot main',0xe07d284,TCB_BOOT,BOOT|1,0,{'r4':TCB_BOOT,'r5':0,'r7':BOOT|1})]:
  with Arm(im,layout=S.LAYOUT) as m:
   created=[]
   def snap(u,p,n,d):
    if p==0xe07dbd0:created.append((m.reg('r0'),m.reg('r3'),m.u32(m.reg('sp')+0xc)))
   m.add_hook(UC_HOOK_CODE,snap);m.ends.add(0xe07dbfa)
   for r,v in seed.items():m.setreg(r,v)
   m.run(start)
   assert created==[(tcb,entry,expected)] and m.byte(tcb+0xe)==expected
   out.append(dict(name=name,tcb=hex(tcb),entry=hex(entry&~1),priority=m.byte(tcb+0xe)))
 return out
def real_reset_setup(m):
 q.init(m,(4,8));q.configure(m,1,0,8)
 # Only external peripheral calls from stock reset are mocked; its ordinary
 # configuration stores, atomic clears, queue purge and sleep flags execute.
 sensor=[];m.stub(WDOG,value=0)
 def read(c):
  reg=c.reg('r0');sensor.append(('read',reg))
  c.uc.mem_write(c.reg('r1'),bytes([0xb7 if reg==0x15 else 0]));return 1
 def write(c):
  sensor.append(('write',c.reg('r0'),c.reg('r1')));return 1
 m.stub(S.READ,effect=read);m.stub(S.WRITE,effect=write)
 m.run(RESET_CHAIN,4)
 assert m.u32(q.CALLBACK)==motion.NATIVE_CALLBACK|1 and m.u32(q.Q+32)==0
 assert ('read',0x15)in sensor and ('read',0x40)in sensor
 return sensor
def observe(m):
 return tuple(bytes(m.uc.mem_read(p,n))for p,n in STATES)
def aba_resets(im):
 # No new sample after successful dequeue. The already-dequeued request is
 # logically pre-reset, but the stock queue and known state fields cannot
 # distinguish the identical-state reset sequence.
 rows=[]
 with Arm(im,layout=S.LAYOUT) as m:
  sensor=real_reset_setup(m)
  q.produce(m,q.payload(2))
  assert m.u32(q.Q+32)==1
  # Successfully read the notification without invoking callback. Native
  # get moves read cursor and leaves no linked waiter.
  m.run(0xe07d494, q.Q,0x23021000,0,0)
  assert m.u32(q.Q+32)==0 and m.u32(q.Q)==q.Q
  # A private immutable sample is held outside queue after a valid dequeue.
  token=bytes(m.uc.mem_read(q.SAMPLE,6))
  before=observe(m)
  reset_count=0
  for n in (1,2,8,256):
   for j in range(n-reset_count):m.run(RESET_CHAIN,4)
   reset_count=n
   after=observe(m)
   assert before==after,[(hex(a),x.hex(),y.hex())for(a,_),x,y in zip(STATES,before,after)if x!=y]
   assert bytes(m.uc.mem_read(q.SAMPLE,6))==token and m.u32(q.Q+32)==0
   rows.append(dict(resets=n,observable_fields_equal=True,worker_no_longer_waiter=True,previous_sample=token.hex()))
 return rows
def main():
 assert __debug__
 im=baseline();res=dict(static=static(im),priorities=priority_replay(im),idempotent_reset=aba_resets(im),model_only=True,device_access=False,firmware_built=False)
 (LAB/'lifecycle-audit.json').write_text(json.dumps(res,indent=2)+'\n','utf-8');print(json.dumps(res,indent=2))
if __name__=='__main__':main()
