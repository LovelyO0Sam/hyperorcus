"""Five-stage timed split-burst lab replay in actual Thumb code, emulator only."""
import json,struct
from split_burst_replay import build_split,FLAG,spi,rx,tx,TIMER,OWNER,STAGE,EXPECTED,DONE,FAULT,PTR,SPLIT,CS_ASSERT,CS_RELEASE,BUSY,SEM,Arm,S,M,motion,patched_image,setup,UC_HOOK_MEM_WRITE
TIMER_PTR=0xe0676c8;PERIODIC_PTR=0xe08a551

def build_integrated():
 b,old,resume,release=build_split();abort=b.symbols['w16_lab_timer_abort']
 step=b.code('w16_split_timer_step',['push.w {r4-r8,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#12]','cmp r0,#1','bne.w out',f'ldr r5,={TIMER:#x}','ldr.w r0,[r5,#0x144]','cmp r0,#1','bne.w out','movs r0,#0','str.w r0,[r5,#0x144]','ldrb r0,[r4]','cmp r0,#1','bne.w stop','ldrb r0,[r4,#16]','cmp r0,#0','bne.w stop','ldrb r0,[r4,#17]','cmp r0,#1','bne.w stop',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w stop','ldr.w r0,[r5,#0x140]','cmp r0,#0','bne.w stop','ldr.w r0,[r5,#0x540]','cmp r0,#124','blo.w stop','cmp r0,#126','bhi.w stop','ldr.w r0,[r5,#0x200]','cmp r0,#1','bne.w stop',f'ldr r0,={M.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w stop','ldrb r6,[r4,#13]','cmp r6,#1','blo.w stop','cmp r6,#5','bhi.w stop','adr r2,offsets','subs r0,r6,#1','ldrb r2,[r2,r0]','ldr.w r0,[r5,#0x544]','cmp r0,r2','bne.w stop','movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','subs r1,r1,r2','cmp r1,#1','bhi.w stop','cmp r6,#4','beq.w data','cmp r6,#1','beq first','ldrb r0,[r4,#14]','cmp r0,#1','bne.w stop','ldrb r0,[r4,#15]','cmp r0,#0','bne.w stop',f'ldr r0,={BUSY:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w stop','cmp r6,#5','beq wrap','cmp r6,#2','beq second','movw r0,#0x1616','movs r1,#8','movs r7,#96','b launch','second:','movw r0,#0x40c0','movs r1,#1','movs r7,#91','b launch','first:','movw r0,#0x41c0','movs r1,#1','movs r7,#50','launch:','movs r2,#0','strb r2,[r4,#14]','strb r1,[r4,#15]','ldr.w r8,=0xe06dc35','blx r8','cmp r0,#1','bne failed_start','b rearm','data:',f'bl #{resume:#x}','cmp r0,#1','bne.w stop','movs r7,#106','rearm:','movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','adds r1,#1','cmp r1,r7','bhs.w stop','adds r6,#1','strb r6,[r4,#13]','str.w r7,[r5,#0x544]','b out','failed_start:','movs r0,#0','strb r0,[r4,#15]','b stop','wrap:','ldr r0,[r4,#48]','adds r0,#1','str r0,[r4,#48]','movs r0,#46','str.w r0,[r5,#0x544]','movs r0,#1','strb r0,[r4,#13]','b out','stop:',f'bl #{abort:#x}',f'bl #{release:#x}','out:','pop.w {r4-r8,pc}','.balign 4','offsets:','.byte 46,50,91,96,106','.balign 4','.ltorg'])
 irq=b.code('w16_split_timer_irq',['push.w {r0-r4,lr}',f'bl #{step:#x}','pop.w {r0-r4,lr}','ldr.w pc,=0xe06dce9','.ltorg'])
 assert b.image.u32(TIMER_PTR)==0xe06dce9 and old.u32(TIMER_PTR)==(b.symbols['w16_lab_timer_irq']|1)
 for i in range(4):b.changes.pop(TIMER_PTR+i,None);b.reasons.pop(TIMER_PTR+i,None)
 b.edit(TIMER_PTR,struct.pack('<I',irq|1),'minimal test split timer IRQ ownership')
 return b,patched_image(b),irq,b.symbols['w16_lab_timer_arm'],abort,release

def setup_case(c,im,period=125,active=1,wireless=0):
 setup(c,init=True)
 for a in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4,0xe0692dc,0xe06c2c8):c.stub(a,value=0)
 c.put32(0x2300d390,0x23022100);c.put32(0x23022147,im.u32(PTR));c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0);assert c.run(0xe06d820)==1
 c.uc.mem_write(FLAG,bytes(64));c.uc.mem_write(FLAG,bytes([active,active,active]));c.uc.mem_write(FLAG+17,b'\1');c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(M.TIMER_READY,b'\1');c.uc.mem_write(M.TICKS,b'\x08');c.uc.mem_write(0x2300f382,b'\1');c.uc.mem_write(M.MOTION_STATE,b'\0');c.uc.mem_write(0x2300f37f,b'\0');c.uc.mem_write(0x2300f377,b'\xb7\0');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
 c.put32(TIMER+0x200,1);c.put32(TIMER+0x304,0x10000);c.put32(TIMER+0x540,period);c.put32(TIMER+0x544,0)
 st={'now':0,'starts':[],'cs':[],'samples':[],'cc0':0,'stop_evidence':True}
 c.stub(CS_ASSERT,effect=lambda a:st['cs'].append('low') or 0);c.stub(CS_RELEASE,effect=lambda a:st['cs'].append('high') or 0);c.stub(0xe072a7c,effect=lambda a:st.__setitem__('cc0',st['cc0']+1) or 0);c.stub(0xe087d84,effect=lambda a:st['samples'].append(bytes(a.uc.mem_read(0x2300e04e,6)).hex()) or 0)
 def watch(u,access,p,z,v,d):
  if p==TIMER+0x48 and v==1:c.put32(TIMER+0x548,st['now'])
  if p==spi and v==1:
   assert c.u32(spi+0x73c)%4==0 and c.u32(spi+0x704)%4==0;st['starts'].append(bytes(u.mem_read(c.u32(spi+0x73c),c.u32(spi+0x740))).hex())
  if p==spi+4 and v==1 and st['stop_evidence']:c.put32(spi+0x104,1)
 c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=TIMER+0x48,end=TIMER+0x48);c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=spi,end=spi+4)
 return st

def trigger(c,irq,st,t,cc0=False):
 st['now']=t;c.put32(TIMER+0x144,1);c.put32(TIMER+0x140,int(cc0));c.run(irq)
def complete(c,st,t,amount,quality=100):
 st['now']=t;c.put32(spi+0x70c,amount);c.put32(spi+0x744,amount)
 if amount==8:c.uc.mem_write(rx+4,bytes([0x84,0xb7,1,0,2,0,quality,0]))
 c.put32(spi+0x108,1);c.run(0xe06d7a0)

def main():
 b,im,irq,arm,abort,release=build_integrated();counts={}
 def prefix(c,s):
  trigger(c,irq,s,46);complete(c,s,48,2);trigger(c,irq,s,50);complete(c,s,52,2);trigger(c,irq,s,91);complete(c,s,92,1)
 for num in (1,2,8):
  with Arm(im,layout=S.LAYOUT) as c:
   s=setup_case(c,im);assert c.run(arm)==1
   for i in range(num):
    prefix(c,s);assert c.byte(SPLIT+FLAG)==2 and c.byte(BUSY)==1;trigger(c,irq,s,96);complete(c,s,104,8);trigger(c,irq,s,106)
    assert c.byte(FLAG+OWNER)==1 and c.byte(FLAG+STAGE)==1 and c.u32(TIMER+0x544)==46
    c.put32(TIMER+0x140,1);c.run(irq);assert s['cc0']==i+1
   assert s['starts']==['c041','c040','16','ff'*8]*num and s['cs']==['low','high']*3*num and s['samples']==['010001000200']*num and c.u32(FLAG+48)==num;counts['clean_cycles']=counts.get('clean_cycles',0)+num
 for fault in ('late_data','lost_stopped','lost_address_end','bad_data','stale_sof','wrong_compare','dual_event','bad_quality'):
  with Arm(im,layout=S.LAYOUT) as c:
   s=setup_case(c,im);assert c.run(arm)==1
   if fault=='lost_stopped':s['stop_evidence']=False
   if fault=='lost_address_end':
    trigger(c,irq,s,46);complete(c,s,48,2);trigger(c,irq,s,50);complete(c,s,52,2);trigger(c,irq,s,91);trigger(c,irq,s,96)
    assert c.byte(BUSY)==1;complete(c,s,97,1);assert c.byte(BUSY)==0
   else:
    prefix(c,s)
    if fault=='stale_sof':c.uc.mem_write(FLAG+17,b'\0')
    if fault=='wrong_compare':c.put32(TIMER+0x544,97)
    trigger(c,irq,s,98 if fault=='late_data' else 96,cc0=fault=='dual_event')
    if fault in ('bad_data','bad_quality'):complete(c,s,104,7 if fault=='bad_data' else 8,quality=94 if fault=='bad_quality' else 100);trigger(c,irq,s,106)
    if fault=='lost_stopped':assert c.byte(BUSY)==1;c.put32(spi+0x104,1);assert c.run(release)==1
   assert c.byte(FLAG+OWNER)==0 and c.byte(FLAG+FAULT)==1 and c.byte(FLAG+2)==1 and c.byte(BUSY)==0 and not s['samples'],(fault,s)
   counts['fault_routes']=counts.get('fault_routes',0)+1
 return dict(counts,remaining_pool_total=sum(z-a for a,z in b.pools),physical_gap_measured=False,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(main(),indent=2))
