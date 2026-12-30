"""In-memory W16 timer compare dispatcher and bounded SPI sequence replay.
Uses synthetic timer/SPI events only; exact H20 hardware timing is unmeasured.
No firmware file, HID, device MMIO, or accessory flashing is performed.
"""
import json,struct,itertools
from minimal_build_replay import build,FLAG,Arm,S,M,motion,patched_image,setup,spi,rx,tx,PTR
from config_worker_replay import install as install_config
from unicorn import UC_HOOK_MEM_WRITE
TIMER=M.TIMER; TIMER_PTR=0xe0676c8; PERIODIC_PTR=0xe08a551
OWNER=12;STAGE=13;DONE=14;EXPECTED=15;FAULT=16;SOF=17
# SOF flag is test-injected; real SOF tracking and worker dispatch remain separate.

def build_timer():
 b,_,_,_,_,_,old_guard=build();cap,apply,restore=install_config(b)
 assert b.image.u32(TIMER_PTR)==0xe06dce9 and b.image.u32(PERIODIC_PTR)==0xe07efbd
 # Reserve an independent callback that never publishes short control requests,
 # checks both completed DMA quantities and a bounded sample policy.
 end=b.code('w16_lab_frame_done',[f'ldr r2,={FLAG:#x}','ldrb r3,[r2,#2]','cmp r3,#0','beq.w native','ldrb r3,[r2,#15]','cmp r3,r1','bne fault','cmp r3,#0','beq.w fault','movs r3,#0','strb r3,[r2,#15]','ldrb r3,[r2,#16]','cmp r3,#0','bne.w drop','push {r4,lr}',f'ldr r4,={spi:#x}','adds r3,r1,#1','ldr.w r4,[r4,#0x70c]','cmp r4,r3','bne amount_fault',f'ldr r4,={spi:#x}','ldr.w r4,[r4,#0x744]','cmp r4,r3','bne amount_fault','pop {r4,lr}','cmp r1,#1','beq control','cmp r1,#8','bne fault','cmp r0,#0','beq.w fault','ldrb r3,[r0,#1]','cmp r3,#0xb7','beq obs_ok','cmp r3,#0xbf','bne fault','obs_ok:','ldrb r3,[r0,#6]','cmp r3,#94','bls fault','ldrb r3,[r0]','tst r3,#8','bne fault','tst r3,#4','beq fault','movs r3,#1','strb r3,[r2,#14]','ldr.w pc,=0xe07eee1','control:','movs r3,#1','strb r3,[r2,#14]','bx lr','amount_fault:','pop {r4,lr}','fault:','movs r3,#1','strb r3,[r2,#16]','movs r3,#0','strb r3,[r2,#15]','strb r3,[r2,#14]','drop:','bx lr','native:',f'ldr.w pc,={old_guard|1:#x}','.ltorg'])
 # Reuse the allocation already proven for PTR, replacing only our own prior edit.
 assert patched_image(b).u32(PTR)==old_guard|1
 for i in range(4):
  a=PTR+i
  assert a in b.image.mem
  b.changes.pop(a,None);b.reasons.pop(a,None)
 b.edit(PTR,struct.pack('<I',end|1),'minimal test frame completion callback')
 periodic=b.code('w16_lab_periodic_gate',[f'ldr r2,={FLAG:#x}','ldrb r3,[r2,#2]','cmp r3,#0','bne.w off','ldrb r3,[r2]','cmp r3,#0','bne.w off','ldr.w pc,=0xe07efbd','off:','bx lr','.ltorg'])
 b.edit(PERIODIC_PTR,struct.pack('<I',periodic|1),'minimal test suppress ordinary motion while snapshot is owned')
 # Only the explicit compare-1 owner can disable compare-1. Never force SPI free.
 abort=b.code('w16_lab_timer_abort',[f'ldr r0,={FLAG:#x}','ldrb r1,[r0,#12]','cmp r1,#0','beq.w out',f'ldr r2,={TIMER:#x}','mov.w r1,#0x20000','str.w r1,[r2,#0x308]','movs r1,#0','str.w r1,[r2,#0x144]','str.w r1,[r2,#0x544]','strb r1,[r0,#12]','strb r1,[r0,#13]','movs r1,#1','strb r1,[r0,#16]','ldr r1,[r0,#52]','adds r1,#1','str r1,[r0,#52]','out:','bx lr','.ltorg'])
 arm=b.code('w16_lab_timer_arm',[f'ldr r0,={FLAG:#x}','ldrb r1,[r0]','cmp r1,#1','bne no','ldrb r1,[r0,#1]','cmp r1,#1','bne no','ldrb r1,[r0,#2]','cmp r1,#1','bne no','ldrb r1,[r0,#12]','cmp r1,#0','bne.w no','ldrb r1,[r0,#17]','cmp r1,#1','bne no',f'ldr r1,={motion.TRANSPORT:#x}','ldrb r1,[r1]','cmp r1,#0','bne.w no',f'ldr r1,={M.TIMER_READY:#x}','ldrb r1,[r1]','cmp r1,#1','bne no',f'ldr r2,={TIMER:#x}','ldr.w r1,[r2,#0x200]','cmp r1,#1','bne no','ldr.w r1,[r2,#0x540]','cmp r1,#125','bne no','ldr.w r1,[r2,#0x544]','cmp r1,#0','bne.w no','ldr.w r1,[r2,#0x304]','cmp.w r1,#0x10000','bne no','movs r1,#1','str r1,[r2,#0x48]','ldr.w r3,[r2,#0x548]','cmp r3,#43','bhs no','strb r1,[r0,#12]','strb r1,[r0,#13]','movs r3,#0','strb r3,[r0,#14]','strb r3,[r0,#15]','strb r3,[r0,#16]','str.w r3,[r2,#0x144]','movs r3,#46','str.w r3,[r2,#0x544]','mov.w r3,#0x20000','str.w r3,[r2,#0x304]','mov r0,r1','bx lr','no:','movs r0,#0','bx lr','.ltorg'])
 # One compare channel, four stages. Stage time checks and END proof must pass before launching next.
 # Dispatch uses original timer rate/shortcuts only when they have been verified in arm.
 step=b.code('w16_lab_timer_step',['push.w {r4-r8,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#12]','cmp r0,#0','beq.w out',f'ldr r5,={TIMER:#x}','ldr.w r0,[r5,#0x144]','cmp r0,#1','bne out','movs r0,#0','str.w r0,[r5,#0x144]','ldrb r0,[r4]','cmp r0,#1','bne stop','ldrb r0,[r4,#16]','cmp r0,#0','bne.w stop','ldrb r0,[r4,#17]','cmp r0,#1','bne stop',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w stop','ldr.w r0,[r5,#0x140]','cmp r0,#0','bne.w stop','ldr.w r0,[r5,#0x540]','cmp r0,#125','bne stop','ldrb r6,[r4,#13]','cmp r6,#1','blo stop','cmp r6,#4','bhi stop','movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','ldr.w r2,[r5,#0x544]','subs r1,r1,r2','cmp r1,#1','bhi stop','cmp r6,#1','beq first','ldrb r0,[r4,#14]','cmp r0,#1','bne stop','ldrb r0,[r4,#15]','cmp r0,#0','bne.w stop','cmp r6,#4','beq wrap','cmp r6,#2','beq second','movw r0,#0x1616','movs r1,#8','movs r7,#106','b launch','second:','movw r0,#0x40c0','movs r1,#1','movs r7,#91','b launch','first:','movw r0,#0x41c0','movs r1,#1','movs r7,#50','launch:','movs r2,#0','strb r2,[r4,#14]','strb r1,[r4,#15]',f'ldr.w r8,={0xe06dc35:#x}','blx r8','cmp r0,#1','bne failed_start','movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','adds r1,#1','cmp r1,r7','bhs stop','adds r6,#1','strb r6,[r4,#13]','str.w r7,[r5,#0x544]','b out','failed_start:','movs r0,#0','strb r0,[r4,#15]','b stop','wrap:','movs r0,#46','str.w r0,[r5,#0x544]','movs r0,#1','strb r0,[r4,#13]','b out','stop:',f'bl #{abort:#x}','out:','pop.w {r4-r8,pc}','.ltorg'])
 irq=b.code('w16_lab_timer_irq',['push.w {r0-r4,lr}',f'bl #{step:#x}','pop.w {r0-r4,lr}','ldr.w pc,=0xe06dce9','.ltorg'])
 b.edit(TIMER_PTR,struct.pack('<I',irq|1),'minimal test timer compare-1 dispatch')
 return b,patched_image(b),arm,abort,irq,periodic,cap,apply,restore

def run_tests():
 b,im,arm,abort,irq,periodic,cap,apply,restore=build_timer();n={}
 def init(c,active=1,wireless=0,period=125):
  setup(c,init=True)
  for a in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4,0xe0692dc,0xe06c2c8):c.stub(a,value=0)
  c.put32(0x2300d390,0x23022100);c.put32(0x23022147,im.u32(PTR));c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0);assert c.run(0xe06d820)==1
  c.uc.mem_write(FLAG,bytes(32));c.uc.mem_write(FLAG,bytes([active,active,active]));c.uc.mem_write(FLAG+17,b'\x01');c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(M.TIMER_READY,b'\x01');c.uc.mem_write(M.TICKS,b'\x08');c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.MOTION_STATE,b'\x00');c.uc.mem_write(0x2300f37f,b'\x00');c.uc.mem_write(0x2300f377,b'\xb7\x00');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
  c.put32(TIMER+0x200,1);c.put32(TIMER+0x304,0x10000);c.put32(TIMER+0x540,period);c.put32(TIMER+0x544,0)
  state={'now':0,'starts':[],'samples':[],'cc0':0,'periodic':0}
  c.stub(0xe072a7c,effect=lambda a:state.__setitem__('cc0',state['cc0']+1) or 0);c.stub(0xe087d84,effect=lambda a:state['samples'].append(bytes(a.uc.mem_read(0x2300e04e,6)).hex()) or 0)
  c.stub(0xe07efbc,effect=lambda a:state.__setitem__('periodic',state['periodic']+1) or 0)
  def watch(u,access,p,z,v,d):
   if p==TIMER+0x48 and v==1:c.put32(TIMER+0x548,state['now'])
   if p==spi and v==1:
    size=c.u32(spi+0x740);state['starts'].append(bytes(u.mem_read(tx,size)).hex())
  c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=TIMER+0x48,end=TIMER+0x48);c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=spi,end=spi)
  return state
 def ev(c,s,t,cc0=False):
  s['now']=t;c.put32(TIMER+0x144,1);c.put32(TIMER+0x140,int(cc0));c.run(irq)
 def finish(c,amount,quality=100,obs=0xb7,mot=0x84):
  c.put32(spi+0x70c,amount);c.put32(spi+0x744,amount);c.uc.mem_write(rx,bytes([0,mot,obs,1,0,2,0,quality,0]));c.put32(spi+0x108,1);c.run(0xe06d7a0)
 for _ in range(3):
  with Arm(im,layout=S.LAYOUT) as c:
   s=init(c);assert c.run(arm)==1;ev(c,s,46);finish(c,2);ev(c,s,50);finish(c,2);ev(c,s,91);finish(c,9);ev(c,s,106)
   assert s['starts']==['c041','c040','16'+'ff'*8] and s['samples']==['010001000200'];assert c.u32(TIMER+0x544)==46 and c.byte(FLAG+12)==1 and c.byte(FLAG+13)==1
   c.run(periodic);assert s['periodic']==0
   assert c.byte(FLAG+16)==0;n['full_cycles']=n.get('full_cycles',0)+1
 for name in ('disabled','wireless','wrong_period','other_owner','late_arm','stale_sof','wrong_shortcuts'):
  with Arm(im,layout=S.LAYOUT) as c:
   s=init(c)
   if name=='disabled':c.uc.mem_write(FLAG,b'\0')
   elif name=='wireless':c.uc.mem_write(motion.TRANSPORT,b'\1')
   elif name=='wrong_period':c.put32(TIMER+0x540,115)
   elif name=='other_owner':c.put32(TIMER+0x304,0x30000)
   elif name=='late_arm':s['now']=43
   elif name=='stale_sof':c.uc.mem_write(FLAG+17,b'\0')
   else:c.put32(TIMER+0x200,2)
   assert c.run(arm)==0 and c.byte(FLAG+12)==0 and c.u32(TIMER+0x544)==0;n['arm_rejected']=n.get('arm_rejected',0)+1
 for name in ('late','lost_end','bad_amount','bad_quality','bad_observation','lift','wrong_mode','dual_event','unplug','stale_sof'):
  with Arm(im,layout=S.LAYOUT) as c:
   s=init(c);assert c.run(arm)==1
   if name=='late':ev(c,s,48)
   elif name=='dual_event':ev(c,s,46,True);assert s['cc0']==1
   elif name=='unplug':c.uc.mem_write(motion.TRANSPORT,b'\1');ev(c,s,46)
   elif name=='stale_sof':c.uc.mem_write(FLAG+17,b'\0');ev(c,s,46)
   else:
    ev(c,s,46)
    if name=='lost_end':ev(c,s,50)
    elif name=='bad_amount':finish(c,1);ev(c,s,50)
    else:
     finish(c,2);ev(c,s,50);finish(c,2);ev(c,s,91)
     finish(c,9,quality=94 if name=='bad_quality' else 100,obs=0 if name=='bad_observation' else 0xb7,mot=0x8c if name=='lift' else 0x80 if name=='wrong_mode' else 0x84);ev(c,s,106)
   assert c.byte(FLAG+12)==0 and c.byte(FLAG+16)==1 and c.byte(FLAG+2)==1 and not s['samples'],(name,s)
   assert c.u32(TIMER+0x308)==0x20000 and c.u32(TIMER+0x544)==0
   if name=='lost_end':assert c.byte(0x2300e1f1)==1;finish(c,2);assert c.byte(0x2300e1f1)==0 and not s['samples']
   n['fault_routes']=n.get('fault_routes',0)+1
 with Arm(im,layout=S.LAYOUT) as c:
  s=init(c,active=0);c.run(periodic);assert s['periodic']==1;c.put32(TIMER+0x140,1);c.run(irq);assert s['cc0']==1 and c.u32(TIMER+0x140)==0;n['native_default']=1
 return dict(n,remaining_pool_total=sum(z-a for a,z in b.pools),mmio_mocked=True,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(run_tests(),indent=2))
