"""Wired SOF hook + relative 125 us timebase for minimal W16 emulator branch.
Real Thumb/stock ISR code on synthetic MMIO only: no actual data or flashing.
"""
import json,struct
from split_timer_replay import build_integrated,setup_case,trigger,complete,FLAG,OWNER,STAGE,FAULT,SPLIT,CS_ASSERT,CS_RELEASE,BUSY,SEM,Arm,S,M,motion,patched_image,TIMER,TIMER_PTR,PTR
from unicorn import UC_HOOK_MEM_WRITE
USB_SITE=0xe078374
FRAME=28;SEEN=30;AGE=31;OLDPER=32;OWN_TIME=34;TRIM=35

def build_sof():
 b,old,previous_irq,arm,abort,release=build_integrated()
 assert old.get(USB_SITE,4)==bytes.fromhex('a2f86833')
 # Worker-side timebase release; only a still-owned layout is restored.
 release_time=b.code('w16_sof_release_timebase',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#34]','cmp r0,#1','bne no','ldrb r0,[r4,#12]','cmp r0,#0','bne no',f'ldr r0,={BUSY:#x}','ldrb r0,[r0]','cmp r0,#0','bne no',f'ldr r2,={TIMER:#x}',f'ldr r0,={M.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#0','beq stopped','cmp r0,#1','bne no','ldr.w r1,[r2,#0x200]','cmp r1,#1','bne no','ldr.w r1,[r2,#0x304]','cmp.w r1,#0x10000','bne no','ldr.w r1,[r2,#0x544]','cmp r1,#0','bne no','ldr.w r1,[r2,#0x540]','ldrh r3,[r4,#32]','cmp r1,r3','beq relinquish','cmp r1,#124','blo native_rate','cmp r1,#126','bhi native_rate','ldrh r3,[r4,#32]','cmp r3,#115','beq good','cmp r3,#125','bne no','good:','movs r0,#1','str r0,[r2,#4]','str.w r3,[r2,#0x540]','str r0,[r2,#0xc]','str r0,[r2]','b relinquish','native_rate:',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','beq no','cmp r1,#115','beq relinquish','cmp r1,#250','beq relinquish','cmp.w r1,#500','beq relinquish','cmp.w r1,#1000','beq relinquish','cmp.w r1,#2000','beq relinquish','b no','stopped:','ldr.w r1,[r2,#0x200]','cmp r1,#0','bne no','ldr.w r1,[r2,#0x304]','cmp r1,#0','bne no','ldr.w r1,[r2,#0x540]','cmp r1,#0','bne no','ldr.w r1,[r2,#0x544]','cmp r1,#0','bne no','relinquish:','movs r0,#1','movs r1,#0','strb r1,[r4,#34]','strb r1,[r4,#17]','strb r1,[r4,#30]','strb r1,[r4,#31]','strb r1,[r4,#35]','pop {r4,pc}','no:','movs r0,#0','pop {r4,pc}','.ltorg'])
 # The initial alignment uses the already-serviced native report TIMER, only with an exact known stock layout.
 # Subsequent SOFs track frame number, reject duplicates, normalize phase around counter wrap.
 sof=b.code('w16_sof_observe',['push.w {r4-r8,lr}','ubfx r7,r0,#0,#14',f'ldr r4,={FLAG:#x}','ldrb r0,[r4]','cmp r0,#1','bne.w out','ldrb r0,[r4,#2]','cmp r0,#1','bne.w out','ldrb r0,[r4,#16]','cmp r0,#0','bne.w out',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w fault',f'ldr r0,={M.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w fault',f'ldr r5,={TIMER:#x}','ldrb r0,[r4,#34]','cmp r0,#1','beq track','ldr.w r0,[r5,#0x200]','cmp r0,#1','bne.w out','ldr.w r0,[r5,#0x304]','cmp.w r0,#0x10000','bne.w out','ldr.w r0,[r5,#0x544]','cmp r0,#0','bne.w out','ldr.w r0,[r5,#0x140]','cmp r0,#0','bne.w out',f'ldr r0,={BUSY:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w out','ldr r0,=0x2300bb80','ldr r0,[r0]','cmp r0,#1','bne.w out','ldr r0,=0x2300bb84','ldr r0,[r0]','cmp r0,#1','bne.w out','ldr.w r0,[r5,#0x540]','cmp r0,#115','beq acquire','cmp r0,#125','bne.w out','acquire:','strh r0,[r4,#32]','movs r0,#1','str r0,[r5,#4]','movs r1,#125','str.w r1,[r5,#0x540]','str r0,[r5,#0xc]','str r0,[r5]','strb r0,[r4,#34]','strb r0,[r4,#17]','strb r0,[r4,#30]','strh r7,[r4,#28]','movs r0,#0','strb r0,[r4,#31]','strb r0,[r4,#35]',f'bl #{arm:#x}','cmp r0,#1','bne.w fault','b out','track:','ldrb r0,[r4,#30]','cmp r0,#1','bne.w fault','ldrh r0,[r4,#28]','subs r0,r7,r0','ubfx r0,r0,#0,#14','cmp r0,#0','beq.w out','cmp r0,#8','bhi.w fault','strh r7,[r4,#28]','movs r0,#0','strb r0,[r4,#31]','movs r0,#1','str r0,[r5,#0x4c]','ldr.w r1,[r5,#0x54c]','ldr.w r2,[r5,#0x540]','cmp r2,#124','blo.w fault','cmp r2,#126','bhi.w fault','cmp r1,r2','bhs.w fault','lsrs r0,r2,#1','cmp r1,r0','it hi','subhi r1,r1,r2','cmp r1,#8','bgt.w fault','cmn r1,#8','blt.w fault','movs r0,#0','cmp r1,#1','bgt pos','cmn r1,#1','bge trim','movs r0,#255','b trim','pos:','movs r0,#1','trim:','strb r0,[r4,#35]','b out','fault:','movs r0,#0','strb r0,[r4,#17]','movs r0,#1','strb r0,[r4,#16]',f'bl #{abort:#x}',f'bl #{release:#x}','out:','pop.w {r4-r8,pc}','.ltorg'])
 wrapper=b.code('w16_sof_hook',['strh.w r3,[r2,#0x368]','push.w {r0-r4,lr}','mrs r4,apsr','mov r0,r3',f'bl #{sof:#x}','msr apsr_nzcvq,r4','pop.w {r0-r4,lr}','ldr.w pc,=0xe078379','.ltorg'])
 b.branch(USB_SITE,wrapper,'replay stock SOF frame-number write and call opt-in lab observer')
 # COMPARE0 is the existing periodic report boundary; adjust only after its hardware auto-clear.
 # Inactive and foreign timer layouts are left to the original handler.
 cc0=b.code('w16_sof_cc0_boundary',['push {r4,r5,r6,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#34]','cmp r0,#1','bne out',f'ldr r5,={TIMER:#x}','ldr.w r0,[r5,#0x140]','cmp r0,#1','bne out','ldrb r0,[r4,#16]','cmp r0,#0','bne out','ldrb r0,[r4,#12]','cmp r0,#1','bne fault','ldrb r0,[r4,#13]','cmp r0,#1','bne fault','ldr.w r0,[r5,#0x144]','cmp r0,#0','bne fault','ldrb r0,[r4,#31]','adds r0,#1','strb r0,[r4,#31]','cmp r0,#3','bhs fault','movs r0,#1','str r0,[r5,#0x48]','ldr.w r0,[r5,#0x548]','cmp r0,#4','bhi out','ldrsb.w r0,[r4,#35]','cmp r0,#1','bgt fault','cmn r0,#1','blt fault','adds r0,#125','str.w r0,[r5,#0x540]','b out','fault:','movs r0,#0','strb r0,[r4,#17]','movs r0,#1','strb r0,[r4,#16]',f'bl #{abort:#x}',f'bl #{release:#x}','out:','pop {r4,r5,r6,pc}','.ltorg'])
 irq=b.code('w16_sof_cc0_irq',['push.w {r0-r4,lr}',f'bl #{cc0:#x}','pop.w {r0-r4,lr}',f'ldr.w pc,={previous_irq|1:#x}','.ltorg'])
 assert old.u32(TIMER_PTR)==previous_irq|1
 for i in range(4):b.changes.pop(TIMER_PTR+i,None);b.reasons.pop(TIMER_PTR+i,None)
 b.edit(TIMER_PTR,struct.pack('<I',irq|1),'minimal test SOF-tracked IRQ wrapper')
 return b,patched_image(b),sof,irq,abort,release_time,wrapper

def main():
 b,im,sof,irq,abort,release_time,wrapper=build_sof();counts={}
 # Setup derives from split_timer_replay and generates synthetic MMIO events only.
 def init(c,period=115,active=1,wireless=0):
  st=setup_case(c,im,period,active,wireless);st['now']=0
  def capture(u,access,p,z,v,d):
   if v==1:c.put32(TIMER+0x54c,st['now'])
  c.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x4c,end=TIMER+0x4c);return st
 def feed(c,st,f,t):st['now']=t;c.run(sof,f)
 def compare0(c,st,t=0):st['now']=t;c.put32(TIMER+0x140,1);c.run(irq)
 for old in (115,125):
  with Arm(im,layout=S.LAYOUT) as c:
   st=init(c,old);feed(c,st,16383,0);assert c.byte(FLAG+OWN_TIME)==1 and c.byte(FLAG+OWNER)==1 and c.u32(TIMER+0x540)==125 and c.u32(TIMER+0x544)==46
   for t in (46,50,91,96,106):
    trigger(c,irq,st,t)
    if t in (46,50,91,96):complete(c,st,{46:48,50:52,91:92,96:104}[t],{46:2,50:2,91:1,96:8}[t])
   feed(c,st,0,2);assert c.byte(FLAG+AGE)==0 and c.byte(FLAG+TRIM)==1
   feed(c,st,0,5);assert c.byte(FLAG+TRIM)==1 # duplicate ignored
   compare0(c,st);assert c.u32(TIMER+0x540)==126 and st['cc0']==1
   feed(c,st,1,124);assert c.byte(FLAG+TRIM)==255
   # Force verified compare release in this emulator before restoring the original period.
   c.run(abort);c.put32(TIMER+0x304,0x10000);assert c.run(release_time)==1 and c.u32(TIMER+0x540)==old and c.byte(FLAG+OWN_TIME)==0
   counts['timebase_acquire_restore']=counts.get('timebase_acquire_restore',0)+1
 for name in ('disabled','wireless','cc0_pending','foreign_compare','unexpected_period','busy'):
  with Arm(im,layout=S.LAYOUT) as c:
   st=init(c)
   if name=='disabled':c.uc.mem_write(FLAG,b'\0')
   elif name=='wireless':c.uc.mem_write(motion.TRANSPORT,b'\1')
   elif name=='cc0_pending':c.put32(TIMER+0x140,1)
   elif name=='foreign_compare':c.put32(TIMER+0x544,4)
   elif name=='unexpected_period':c.put32(TIMER+0x540,1000)
   else:c.uc.mem_write(BUSY,b'\1')
   before=c.u32(TIMER+0x540);feed(c,st,1,0);assert c.byte(FLAG+OWN_TIME)==0 and c.byte(FLAG+OWNER)==0 and c.u32(TIMER+0x540)==before;counts['acquire_rejected']=counts.get('acquire_rejected',0)+1
 for fault in ('frame_gap','phase_jump','missing_sof'):
  with Arm(im,layout=S.LAYOUT) as c:
   st=init(c);feed(c,st,10,0)
   if fault=='frame_gap':feed(c,st,30,0)
   elif fault=='phase_jump':feed(c,st,11,20)
   else:
    # isolate freshness; all earlier subframe work has completed in this fixture.
    for _ in range(3):c.uc.mem_write(FLAG+STAGE,b'\1');compare0(c,st)
   assert c.byte(FLAG+FAULT)==1 and c.byte(FLAG+OWNER)==0 and c.byte(FLAG+2)==1;counts['fault_routes']=counts.get('fault_routes',0)+1
 return dict(counts,remaining_pool_total=sum(z-a for a,z in b.pools),mmio_mocked=True,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(main(),indent=2))
