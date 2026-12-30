"""Held-CS two-stage motion burst alternative, native Thumb emulator only.
This tests a documented command/data gap using the already owned SPI peripheral;
no actual bus is accessed and no flashable firmware is generated.
"""
import json,struct
from timer_sequence_replay import build_timer,FLAG,spi,rx,tx,TIMER,OWNER,STAGE,EXPECTED,DONE,FAULT,PTR,Arm,S,M,motion,patched_image,setup,UC_HOOK_MEM_WRITE
SPLIT=18;ADDR_END=24;CS_ASSERT=0xe08042a;CS_RELEASE=0xe080412;BUSY=0x2300e1f1;SEM=0x2300bb84

def build_split():
 b,_,arm,abort,irq,periodic,cap,apply,restore=build_timer();prior=patched_image(b);old_end=prior.u32(PTR)
 assert prior.get(0xe06dcb8,4)==bytes.fromhex('c3f80881') # original END clear
 # Native SPI preparation has already allocated sole ownership and asserted CS.
 prepare=b.code('w16_split_address_prepare',[f'ldr r0,={FLAG:#x}','ldrb r1,[r0,#12]','cmp r1,#1','bne normal','ldrb r1,[r0,#13]','cmp r1,#3','bne normal','ldrb r1,[r0,#15]','cmp r1,#8','bne normal','movs r1,#1','strb r1,[r0,#18]','str.w r1,[r3,#0x740]','str.w r1,[r3,#0x708]','movs r1,#0','str.w r1,[r3,#0x104]','normal:','str.w r8,[r3,#0x108]','ldr.w pc,=0xe06dcbd','.ltorg'])
 b.branch(0xe06dcb8,prepare,'in-memory split address preparation')
 # Only the explicitly expected first address END retains CS/ownership. All other ENDs take original cleanup.
 first=b.code('w16_split_address_end',[f'ldr r0,={FLAG:#x}','ldrb r1,[r0,#18]','cmp r1,#1','bne normal','ldrb r1,[r0,#16]','cmp r1,#0','bne invalid','ldrb r1,[r0,#12]','cmp r1,#1','bne invalid','ldr.w r2,[r3,#0x70c]','cmp r2,#1','bne invalid','ldr.w r2,[r3,#0x744]','cmp r2,#1','bne invalid','movs r1,#2','strb r1,[r0,#18]',f'ldr r2,={TIMER:#x}','movs r1,#1','str r1,[r2,#0x48]','ldr.w r2,[r2,#0x548]','strh r2,[r0,#24]','movs r1,#0','str.w r1,[r3,#0x104]','movs r1,#1','str r1,[r3,#4]','ldr.w pc,=0xe06d7ed','invalid:','movs r1,#1','strb r1,[r0,#16]','movs r1,#0','strb r1,[r0,#18]','normal:','movs r2,#1','movs r0,#7','ldr.w pc,=0xe06d7c5','.ltorg'])
 b.branch(0xe06d7c0,first,'in-memory first END owns CS through address/data gap')
 resume=b.code('w16_split_data_resume',[f'ldr r0,={FLAG:#x}','ldrb r1,[r0,#12]','cmp r1,#1','bne fail','ldrb r1,[r0,#18]','cmp r1,#2','bne fail','ldrb r1,[r0,#16]','cmp r1,#0','bne fail','ldrb r1,[r0,#15]','cmp r1,#8','bne fail',f'ldr r1,={motion.TRANSPORT:#x}','ldrb r1,[r1]','cmp r1,#0','bne fail',f'ldr r1,={BUSY:#x}','ldrb r1,[r1]','cmp r1,#1','bne fail',f'ldr r3,={spi:#x}','ldr.w r1,[r3,#0x104]','cmp r1,#1','bne fail',f'ldr r2,={TIMER:#x}','movs r1,#1','str r1,[r2,#0x48]','ldr.w r1,[r2,#0x548]','cmp r1,#96','blo fail','cmp r1,#97','bhi fail','ldrh r2,[r0,#24]','adds r2,#2','cmp r1,r2','blo fail','ldr.w r1,[r3,#0x73c]',f'ldr r2,={tx:#x}','cmp r1,r2','bne fail','ldr.w r1,[r3,#0x704]',f'ldr r2,={rx:#x}','cmp r1,r2','bne fail','movs r1,#3','strb r1,[r0,#18]',f'ldr r1,={tx+4:#x}','mov.w r2,#0xffffffff','str r2,[r1]','str r2,[r1,#4]','str.w r1,[r3,#0x73c]',f'ldr r1,={rx+4:#x}','str.w r1,[r3,#0x704]','movs r1,#8','str.w r1,[r3,#0x740]','str.w r1,[r3,#0x708]','movs r1,#0','str.w r1,[r3,#0x108]','str.w r1,[r3,#0x104]','movs r1,#1','str r1,[r3]','mov r0,r1','bx lr','fail:','movs r1,#1','strb r1,[r0,#16]','movs r0,#0','bx lr','.ltorg'])
 final=b.code('w16_split_final_done',[f'ldr r2,={FLAG:#x}','ldrb r3,[r2,#18]','cmp r3,#3','bne native','movs r3,#0','strb r3,[r2,#18]','ldrb r3,[r2,#16]','cmp r3,#0','bne fail','ldrb r3,[r2,#15]','cmp r3,#8','bne fail','cmp r1,#8','bne fail',f'ldr r3,={rx+1:#x}','cmp r0,r3','bne fail','push {r4-r6,lr}',f'ldr r4,={spi:#x}','ldr.w r3,[r4,#0x70c]','cmp r3,#8','bne amount_fail','ldr.w r3,[r4,#0x744]','cmp r3,#8','bne amount_fail',f'ldr r4,={rx+4:#x}','mov r5,r0','movs r6,#8','copy:','ldrb r3,[r4],#1','strb r3,[r5],#1','subs r6,#1','bne copy','pop {r4-r6,lr}','ldrb r3,[r0,#1]','cmp r3,#0xb7','beq obs','cmp r3,#0xbf','bne fail','obs:','ldrb r3,[r0,#6]','cmp r3,#94','bls fail','ldrb r3,[r0]','tst r3,#8','bne fail','tst r3,#4','beq fail','push {r4,r5,r6,lr}','ldrb r4,[r0,#6]','ldrb r5,[r2,#36]','cmp r4,r5','bne new_quality','ldrb r5,[r2,#37]','adds r5,#1','cmp r5,#16','it hi','movhi r5,#16','b same_quality','new_quality:','movs r5,#1','strb r4,[r2,#36]','same_quality:','tst r3,#128','beq inactive','ldrh r4,[r0,#2]','ldrh r6,[r0,#4]','orrs r4,r6','beq inactive','movs r5,#0','movw r6,#1600','strh r6,[r2,#38]','b sample_count','inactive:','ldrh r6,[r2,#38]','cmp r6,#0','it ne','subne r6,#1','strh r6,[r2,#38]','sample_count:','strb r5,[r2,#37]','cmp r5,#16','pop {r4,r5,r6,lr}','bhs fail','movs r3,#0','strb r3,[r2,#15]','movs r3,#1','strb r3,[r2,#14]','ldrb r3,[r0]','tst r3,#128','it eq','bxeq lr','ldr.w pc,=0xe07eee1','amount_fail:','pop {r4-r6,lr}','fail:','movs r3,#0','str r3,[r2,#36]','strb r3,[r2,#15]','strb r3,[r2,#14]','movs r3,#1','strb r3,[r2,#16]','bx lr','native:',f'ldr.w pc,={old_end:#x}','.ltorg'])
 for i in range(4):b.changes.pop(PTR+i,None);b.reasons.pop(PTR+i,None)
 b.edit(PTR,struct.pack('<I',final|1),'in-memory split final callback')
 # Only an address transfer with a proven STOPPED event may be released without final native END.
 release=b.code('w16_split_abort_held',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#18]','cmp r0,#2','bne no','ldrb r0,[r4,#16]','cmp r0,#1','bne no',f'ldr r0,={spi:#x}','ldr.w r1,[r0,#0x104]','cmp r1,#1','bne no',f'ldr r0,={BUSY:#x}','ldrb r1,[r0]','cmp r1,#1','bne no','movs r0,#7',f'bl #{CS_RELEASE:#x}','movs r1,#0','strb r1,[r4,#18]','strb r1,[r4,#15]',f'ldr r0,={BUSY:#x}','strb r1,[r0]','movs r1,#1',f'ldr r0,={SEM:#x}','bl #0xe08046e','movs r0,#1','pop {r4,pc}','no:','movs r0,#0','pop {r4,pc}','.ltorg'])
 return b,patched_image(b),resume,release

def run_tests():
 b,im,resume,release=build_split();counts={}
 def prepare(c):
  setup(c,init=True)
  for a in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(a,value=0)
  c.put32(0x2300d390,0x23022100);c.put32(0x23022147,im.u32(PTR));c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0);assert c.run(0xe06d820)==1
  c.uc.mem_write(FLAG,bytes(32));c.uc.mem_write(FLAG,bytes([1,1,1]));c.uc.mem_write(FLAG+OWNER,b'\x01');c.uc.mem_write(FLAG+STAGE,b'\x03');c.uc.mem_write(FLAG+EXPECTED,b'\x08');c.uc.mem_write(motion.TRANSPORT,b'\x00');c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.TICKS,b'\x01');c.uc.mem_write(M.MOTION_STATE,b'\x00');c.uc.mem_write(0x2300f37f,b'\x00');c.uc.mem_write(0x2300f377,b'\xb7\x00');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
  st={'now':91,'starts':[],'cs':[],'samples':[],'stop_evidence':True}
  c.stub(CS_ASSERT,effect=lambda a:st['cs'].append('low') or 0);c.stub(CS_RELEASE,effect=lambda a:st['cs'].append('high') or 0);c.stub(0xe087d84,effect=lambda a:st['samples'].append(bytes(a.uc.mem_read(0x2300e04e,6)).hex()) or 0)
  def watch(u,access,p,z,v,d):
   if p==TIMER+0x48 and v==1:c.put32(TIMER+0x548,st['now'])
   if p==spi and v==1:
    size=c.u32(spi+0x740);ptr=c.u32(spi+0x73c);assert ptr%4==0 and c.u32(spi+0x704)%4==0;st['starts'].append(bytes(u.mem_read(ptr,size)).hex())
   if p==spi+4 and v==1 and st['stop_evidence']:c.put32(spi+0x104,1)
  c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=TIMER+0x48,end=TIMER+0x48);c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=spi,end=spi+4)
  return st
 def address_end(c,st,amount=1,t=92):
  assert c.run(0xe06dc34,0x1616,8)==1;assert st['starts']==['16'];assert c.u32(spi+0x740)==c.u32(spi+0x708)==1;assert c.byte(BUSY)==1
  st['now']=t;c.uc.mem_write(rx,b'\x00');c.put32(spi+0x70c,amount);c.put32(spi+0x744,amount);c.put32(spi+0x108,1);c.run(0xe06d7a0)
 def data_end(c,st,amount=8):
  c.uc.mem_write(rx+4,b'\x84\xb7\x01\x00\x02\x00\x64\x00');c.put32(spi+0x70c,amount);c.put32(spi+0x744,amount);c.put32(spi+0x108,1);c.run(0xe06d7a0)
 for t in (92,93,94):
  with Arm(im,layout=S.LAYOUT) as c:
   st=prepare(c);address_end(c,st,t=t);assert c.byte(FLAG+SPLIT)==2 and c.byte(BUSY)==1 and st['cs']==['low'] and not st['samples'];assert c.run(0xe06dc34,0x16,6)==0
   st['now']=96;assert c.run(resume)==1;assert st['starts']==['16','ff'*8] and st['cs']==['low'];data_end(c,st);assert st['samples']==['010001000200'] and st['cs']==['low','high'] and c.byte(BUSY)==0 and c.u32(SEM)==1 and c.byte(FLAG+DONE)==1
   c.run(0xe06d7a0);assert len(st['samples'])==1;counts['valid_split']=counts.get('valid_split',0)+1
 for name in ('missing_stopped','too_short_gap','late_resume','address_amount','final_amount','unplug'):
  with Arm(im,layout=S.LAYOUT) as c:
   st=prepare(c)
   if name=='missing_stopped':st['stop_evidence']=False
   address_end(c,st,0 if name=='address_amount' else 1,95 if name=='too_short_gap' else 92)
   if name=='address_amount':assert c.byte(BUSY)==0 and not st['samples'] and c.byte(FLAG+FAULT)==1
   else:
    st['now']=98 if name=='late_resume' else 96
    if name=='unplug':c.uc.mem_write(motion.TRANSPORT,b'\1')
    if name=='final_amount':assert c.run(resume)==1;data_end(c,st,7);assert c.byte(BUSY)==0 and c.byte(FLAG+FAULT)==1 and not st['samples']
    else:
     assert c.run(resume)==0 and c.byte(FLAG+FAULT)==1 and c.byte(BUSY)==1 and st['cs']==['low'] and not st['samples']
     if name=='missing_stopped':assert c.run(release)==0 and c.byte(BUSY)==1;c.put32(spi+0x104,1)
     assert c.run(release)==1 and c.byte(BUSY)==0 and c.u32(SEM)==1 and st['cs']==['low','high']
   counts['fault_routes']=counts.get('fault_routes',0)+1
 return dict(counts,remaining_pool_total=sum(z-a for a,z in b.pools),physical_gap_measured=False,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(run_tests(),indent=2))
