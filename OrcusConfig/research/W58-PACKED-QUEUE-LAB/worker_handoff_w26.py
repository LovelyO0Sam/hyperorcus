"""Minimal W16 worker handoff + narrow session-only control ABI, in-memory only.
Native queue, register transactions and MMIO are emulated. No device flashing.
"""
import json,struct
from sof_timebase_replay import build_sof,FLAG,OWNER,FAULT,USB_SITE,TIMER,TIMER_PTR,BUSY,Arm,S,M,motion,patched_image
from config_worker_replay import Sensor
from split_timer_replay import setup_case,trigger,complete
REQ=40;QUEUED=41;STATUS=42;RUNNING=43;OP=0x51
PACKET=M.PACKET;GROUP=M.GROUP1;WORKER=0xe07f3de

def build_worker():
 b,old,sof,old_irq,abort,release_time,old_usb=build_sof();cap=b.symbols['w16_capture_worker'];apply=b.symbols['w16_apply_worker'];rest=b.symbols['w16_restore_worker'];release=b.symbols['w16_split_abort_held']
 # Native sensor worker owns the normal SPI semaphore at entry. Restore only after active compare and DMA are drained.
 recover=b.code('w16_runtime_restore',['push {r4,lr}',f'ldr r4,={FLAG:#x}',f'bl #{abort:#x}',f'bl #{release:#x}',f'ldr r0,={BUSY:#x}','ldrb r0,[r0]','cmp r0,#0','bne pending','ldrb r0,[r4,#34]','cmp r0,#0','beq sensor',f'bl #{release_time:#x}','cmp r0,#1','bne pending','sensor:','ldrb r0,[r4,#2]','cmp r0,#0','beq success','ldrb r0,[r4,#1]','cmp r0,#1','bne pending',f'bl #{rest:#x}','cmp r0,#1','bne pending','success:','movs r1,#0','strb r1,[r4,#42]','strb r1,[r4,#46]','strb r1,[r4,#47]','ldrb r0,[r4,#44]','cmp r0,#1','bne keep_fault','strb r1,[r4,#16]','strb r1,[r4,#44]','keep_fault:','movs r0,#1','pop {r4,pc}','pending:','movs r1,#2','strb r1,[r4,#42]','movs r0,#0','pop {r4,pc}','.ltorg'])
 post=b.code('w16_post_sensor_request',['push {r4,r5,r6,lr}',f'ldr r4,={FLAG:#x}','.hword 0xf3ef,0x8510','cpsid i','ldrb r0,[r4,#40]','cmp r0,#0','beq skip','ldrb r0,[r4,#41]','cmp r0,#0','bne skip','ldrb r0,[r4,#43]','cmp r0,#0','bne skip','ldrb r0,[r4,#46]','cmp r0,#0','beq can_post','subs r0,#1','strb r0,[r4,#46]','b skip','can_post:','movs r0,#1','strb r0,[r4,#41]','.hword 0xf385,0x8810','sub sp,#16','movs r0,#11','str r0,[sp]','movs r2,#0','movs r3,#0','str r2,[sp,#4]','str r2,[sp,#8]',f'ldr r0,={M.SENSOR_QUEUE:#x}','mov r1,sp',f'ldr r6,={M.SENSOR_POST|1:#x}','blx r6','add sp,#16','cmp r0,#0','beq posted','.hword 0xf3ef,0x8510','cpsid i','movs r0,#0','strb r0,[r4,#41]','movs r0,#64','strb r0,[r4,#46]','.hword 0xf385,0x8810','movs r0,#0','pop {r4,r5,r6,pc}','skip:','.hword 0xf385,0x8810','posted:','movs r0,#1','pop {r4,r5,r6,pc}','.ltorg'])
 service=b.code('w16_runtime_service',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#2]','cmp r0,#1','bne requested','ldrb r0,[r4,#16]','cmp r0,#0','beq requested','ldrb r0,[r4,#42]','cmp r0,#4','beq.w out','movs r0,#2','strb r0,[r4,#40]','requested:','ldrb r0,[r4,#40]','cmp r0,#2','bne maybe_post',f'bl #{abort:#x}',f'bl #{release:#x}',f'ldr r0,={BUSY:#x}','ldrb r0,[r0]','cmp r0,#0','bne out','maybe_post:','ldrb r0,[r4,#40]','cmp r0,#0','beq out',f'bl #{post:#x}','out:','pop {r4,pc}','.ltorg'])
 request=b.code('w16_request_mode',['push {r4,r5,r6,lr}','mov r5,r0',f'ldr r4,={FLAG:#x}','cmp r5,#1','bhi no','cmp r5,#0','beq disable',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne no',f'ldr r0,={M.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne no',f'ldr r0,={M.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne no',f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne no',f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne no','ldrb r0,[r4,#2]','cmp r0,#0','bne already','ldrb r0,[r4,#40]','cmp r0,#0','bne already','movs r0,#0','strb r0,[r4,#16]','strb r0,[r4,#44]','strb r0,[r4,#46]','strb r0,[r4,#47]','str r0,[r4,#36]','strb r0,[r4,#45]','movs r0,#1','strb r0,[r4,#40]','strb r0,[r4,#42]','b service','already:','ldrb r0,[r4]','cmp r0,#1','beq yes','ldrb r0,[r4,#40]','cmp r0,#1','beq yes','b no','disable:','ldrb r0,[r4,#16]','cmp r0,#0','bne disable_fault','movs r0,#1','strb r0,[r4,#44]','disable_fault:','movs r0,#0','strb r0,[r4,#46]','strb r0,[r4,#47]','ldrb r0,[r4,#2]','ldrb r1,[r4,#40]','orrs r0,r1','beq yes','movs r0,#2','strb r0,[r4,#40]','strb r0,[r4,#42]','service:',f'bl #{service:#x}','yes:','movs r0,#1','pop {r4,r5,r6,pc}','no:','movs r0,#0','pop {r4,r5,r6,pc}','.ltorg'])
 worker=b.code('w16_native_worker_request',['push {r4,r5,r6,lr}',f'ldr r4,={FLAG:#x}','.hword 0xf3ef,0x8610','cpsid i','ldrb r5,[r4,#40]','movs r0,#1','strb r0,[r4,#43]','.hword 0xf386,0x8810','cmp r5,#2','beq do_restore','cmp r5,#1','bne finish','ldrb r0,[r4,#2]','cmp r0,#0','bne enable_fail',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne enable_fail',f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne enable_fail',f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne enable_fail',f'ldr r0,={M.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne enable_fail',f'ldr r0,={M.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne enable_fail',f'bl #{cap:#x}','cmp r0,#1','bne enable_fail',f'bl #{apply:#x}','cmp r0,#1','bne enable_fail','movs r0,#3','strb r0,[r4,#42]','b success','enable_fail:','ldrb r0,[r4,#2]','cmp r0,#0','bne retain','strb r0,[r4,#1]','retain:','movs r0,#4','strb r0,[r4,#42]','ldrb r0,[r4,#2]','cmp r0,#1','beq pending','b success','do_restore:',f'bl #{recover:#x}','cmp r0,#1','bne pending','success:','.hword 0xf3ef,0x8610','cpsid i','ldrb r0,[r4,#40]','cmp r0,r5','bne release_flags','movs r0,#0','strb r0,[r4,#40]','b release_flags','pending:','.hword 0xf3ef,0x8610','cpsid i','ldrb r0,[r4,#1]','cmp r0,#1','bne lockout','ldrb r0,[r4,#47]','adds r0,#1','strb r0,[r4,#47]','cmp r0,#3','bhs lockout','movs r0,#64','strb r0,[r4,#46]','movs r0,#2','strb r0,[r4,#40]','b release_flags','lockout:','movs r0,#4','strb r0,[r4,#42]','movs r0,#0','strb r0,[r4,#40]','b release_flags','finish:','.hword 0xf3ef,0x8610','cpsid i','release_flags:','movs r0,#0','strb r0,[r4,#41]','strb r0,[r4,#43]','.hword 0xf386,0x8810','pop {r4,r5,r6,pc}','.ltorg'])
 # Existing native worker dispatch event 11; standard events restore before using banked sensor state.
 dispatch=b.code('w16_native_worker_dispatch',['ldr r3,[sp,#4]','cmp r3,#11','bne standard',f'bl #{worker:#x}','ldr.w pc,=0xe07f4f1','standard:','push.w {r0-r4,lr}',f'ldr r0,={FLAG:#x}','ldrb r0,[r0,#2]','cmp r0,#0','beq native',f'bl #{recover:#x}','cmp r0,#1','bne suppress','native:','pop.w {r0-r4,lr}','ldr r3,[sp,#4]','subs r3,#1','ldr.w pc,=0xe07f3e3','suppress:','pop.w {r0-r4,lr}','ldr.w pc,=0xe07f4f1','.ltorg'])
 assert b.image.get(WORKER,10)==bytes.fromhex('019b013b092b00f28480');b.branch(WORKER,dispatch,'minimal test native sensor worker event 11')
 # Explicit opt-in/status only. No arbitrary register access, no save/persist.
 fallback=b.code('w16_group1_original',['push.w {r4,r5,r6,r7,r8,lr}',f'ldr.w pc,={GROUP+5:#x}','.ltorg'])
 group=b.code('w16_group1_control',[f'ldr r3,={PACKET:#x}','ldrb r2,[r3,#7]',f'cmp r2,#{OP}','bne stock','ldrb r2,[r3,#5]','cmp r2,#0x16','beq custom','cmp r2,#0x96','bne stock','custom:','mov r0,r2','push {r4,r5,r6,lr}','mov r4,r3','ldrb r2,[r4,#6]','cmp r2,#0','bne reject','ldrb r2,[r4,#3]','cmp r0,#0x16','bne get','cmp r2,#3','bne reject','ldrb r0,[r4,#8]',f'bl #{request:#x}','cmp r0,#1','bne reject','b reply','get:','cmp r2,#2','bne reject','reply:',f'ldr r5,={FLAG:#x}','.hword 0xf3ef,0x8610','cpsid i',*[op for i,offset in enumerate((0,40,41,16,1,12,34,42)) for op in (f'ldrb r0,[r5,#{offset}]',f'strb r0,[r4,#{8+i}]')],'ldr r0,[r5,#48]','str r0,[r4,#16]','ldr r0,[r5,#52]','str r0,[r4,#20]','.hword 0xf386,0x8810','movs r0,#18','strb r0,[r4,#3]','movs r0,#0xa0','b done','reject:','movs r0,#0xa2','done:','strb r0,[r4]','pop {r4,r5,r6,pc}','stock:',f'ldr.w pc,={fallback|1:#x}','.ltorg'])
 assert b.image.get(GROUP,8)==bytes.fromhex('2de9f041ac4c6379');b.branch(GROUP,group,'minimal test explicit session-only group 1 mode command')
 # Service pending restore on already running timer/SOF boundaries, never busy-wait.
 # Count native report boundaries while prepared but still waiting for first SOF.
 # Byte 45 belongs to this session. Only count CC0, never individual SPI stages.
 watchdog=b.code('w16_acquire_watchdog',[
  f'ldr r0,={FLAG:#x}','ldrb r1,[r0,#42]','cmp r1,#3','bne out',
  'ldrb r1,[r0,#34]','cmp r1,#0','bne out',
  f'ldr r2,={TIMER:#x}','ldr.w r1,[r2,#0x140]','cmp r1,#1','bne out',
  'ldrb r1,[r0,#45]','adds r1,#1','strb r1,[r0,#45]','cmp r1,#16','blo out',
  'movs r1,#1','strb r1,[r0,#16]','out:','bx lr','.ltorg'])
 final_irq=b.code('w16_runtime_irq_service',['push.w {r0-r4,lr}',f'ldr r0,={FLAG:#x}','ldrb r1,[r0,#34]','cmp r1,#1','beq owned',f'bl #{watchdog:#x}','b serve','owned:','ldrb r1,[r0,#16]','ldrb r2,[r0,#40]','orrs r1,r2','beq fast','serve:',f'bl #{service:#x}','fast:','pop.w {r0-r4,lr}',f'ldr.w pc,={old_irq|1:#x}','.ltorg'])
 assert old.u32(TIMER_PTR)==old_irq|1
 for i in range(4):b.changes.pop(TIMER_PTR+i,None);b.reasons.pop(TIMER_PTR+i,None)
 b.edit(TIMER_PTR,struct.pack('<I',final_irq|1),'minimal test worker recovery IRQ service')
 # Keep exact stock SOF frame store and previous observer, add worker service separately.
 usb=b.code('w16_runtime_usb_service',['push.w {r0-r4,lr}','mrs r4,apsr',f'bl #{service:#x}','msr apsr_nzcvq,r4','pop.w {r0-r4,lr}',f'ldr.w pc,={old_usb|1:#x}','.ltorg'])
 for i in range(4):b.changes.pop(USB_SITE+i,None);b.reasons.pop(USB_SITE+i,None)
 b.branch(USB_SITE,usb,'minimal test SOF worker recovery service')
 return b,patched_image(b),dict(request=request,worker=worker,dispatch=dispatch,group=group,service=service,irq=final_irq,sof=sof,recover=recover)

def main(candidate=None,*,opcode=OP,reply_size=18):
 b,im,fn=candidate or build_worker();counts={}
 def init(c,wireless=0,rate=8):
  st=setup_case(c,im,period=115,active=0,wireless=wireless);c.uc.mem_write(FLAG,bytes(64));c.uc.mem_write(M.DIVIDER,b'\1');c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(M.SENSOR_READY,b'\1');sensor=Sensor();c.stub(S.WRITE,effect=sensor.write);c.stub(S.READ,effect=sensor.read);st['posts']=[];st['post_fail']=False
  # The native post helper is also invoked by the data completion path; record queue identity.
  def post(a):
   if a.reg('r0')==M.SENSOR_QUEUE:st['posts'].append(bytes(a.uc.mem_read(a.reg('r1'),12)));return 1 if st['post_fail'] else 0
   assert a.reg('r0')==0x2300de70 and a.reg('r1')==0x2300e04e
   payload=bytes(a.uc.mem_read(a.reg('r1'),5));assert payload[4]<=3
   st['samples'].append((bytes([payload[4]&1,payload[4]>>1])+payload[:4]).hex());return 0
  c.stub(M.SENSOR_POST,effect=post)
  def captain(u,access,p,z,v,d):
   if v==1:c.put32(TIMER+0x54c,st['now'])
  from unicorn import UC_HOOK_MEM_WRITE
  c.uc.hook_add(UC_HOOK_MEM_WRITE,captain,begin=TIMER+0x4c,end=TIMER+0x4c)
  return st,sensor
 def send(c,cmd,length,arg=None,profile=0):
  buf=bytearray(64);buf[3]=length;buf[4]=1;buf[5]=cmd;buf[6]=profile;buf[7]=opcode
  if arg is not None:buf[8]=arg
  c.uc.mem_write(PACKET,bytes(buf));c.run(fn['group']);return bytes(c.uc.mem_read(PACKET,24))
 for n in (1,2,4):
  with Arm(im,layout=S.LAYOUT) as c:
   st,s=init(c);assert send(c,0x16,3,1)[0]==0xa0 and len(st['posts'])==1 and st['posts'][0]==b'\x0b'+b'\0'*11
   # W51 explicitly rejects a duplicate start, preserving the original queue entry.
   assert send(c,0x16,3,1)[0]==0xa2 and len(st['posts'])==1
   c.run(fn['worker']);assert c.byte(FLAG)==1 and c.byte(FLAG+2)==1 and c.byte(FLAG+STATUS)==3
   st['now']=0;c.run(fn['sof'],1);assert c.byte(FLAG+OWNER)==1
   for cycle in range(n):
    for t in (46,50,91,96,106):
     trigger(c,fn['irq'],st,t)
     if t in (46,50,91,96):complete(c,st,{46:48,50:52,91:92,96:104}[t],{46:2,50:2,91:1,96:8}[t])
    st['now']=0;c.run(fn['sof'],cycle+2);c.put32(TIMER+0x140,1);c.run(fn['irq'])
   assert len(st['samples'])==n and c.u32(FLAG+48)==n
   assert send(c,0x16,3,0)[0]==0xa0 and c.byte(FLAG+OWNER)==0 and len(st['posts'])==2
   c.put32(TIMER+0x304,0x10000);c.run(fn['worker']);assert c.byte(FLAG)==0 and c.byte(FLAG+2)==0 and s.reg==s.initial and c.u32(TIMER+0x540)==115
   reply=send(c,0x96,2);assert reply[3]==reply_size and reply[8:16]==bytes([0,0,0,0,0,0,0,0]) and int.from_bytes(reply[16:20],'little')==n;counts['full_sessions']=counts.get('full_sessions',0)+1
 for kind in ('wireless','rate','profile','invalid_arg','bad_len'):
  with Arm(im,layout=S.LAYOUT) as c:
   st,s=init(c,wireless=kind=='wireless',rate=4 if kind=='rate' else 8);reply=send(c,0x16,4 if kind=='bad_len' else 3,2 if kind=='invalid_arg' else 1,1 if kind=='profile' else 0);assert reply[0]==0xa2 and not st['posts'] and c.byte(FLAG)==0;counts['rejected']=counts.get('rejected',0)+1
 with Arm(im,layout=S.LAYOUT) as c:
  st,s=init(c);st['post_fail']=True;assert send(c,0x16,3,1)[0]==0xa0 and c.byte(FLAG+QUEUED)==0 and c.byte(FLAG+REQ)==1;st['post_fail']=False
  for _ in range(65):c.run(fn['service'])
  assert c.byte(FLAG+QUEUED)==1 and len(st['posts'])==2;counts['queue_retry']=1
 with Arm(im,layout=S.LAYOUT) as c:
  st,s=init(c);send(c,0x16,3,1);c.run(fn['worker']);c.run(fn['sof'],1);trigger(c,fn['irq'],st,46);trigger(c,fn['irq'],st,50) # missing END
  assert c.byte(BUSY)==1 and c.byte(FLAG+FAULT)==1;c.run(fn['service']);assert len(st['posts'])==1
  complete(c,st,51,2);assert c.byte(BUSY)==0;c.run(fn['service']);assert len(st['posts'])==2;c.put32(TIMER+0x304,0x10000);c.run(fn['worker']);assert s.reg==s.initial and c.byte(FLAG+2)==0;counts['deferred_fault_restore']=1
 with Arm(im,layout=S.LAYOUT) as c:
  st,s=init(c);assert send(c,0x16,3,1)[0]==0xa0;c.uc.mem_write(S.LAYOUT.stack+4,struct.pack('<I',11));c.ends.add(0xe07f4f0);c.run(WORKER);assert c.reg('pc')==0xe07f4f0 and c.byte(FLAG)==1 and c.byte(FLAG+2)==1;counts['actual_event_dispatch']=1
 with Arm(im,layout=S.LAYOUT) as c:
  st,s=init(c);c.uc.mem_write(FLAG,bytes([0,1,1]));c.uc.mem_write(FLAG+REQ,b'\x02');c.uc.mem_write(FLAG+16,b'\x01')
  c.stub(S.WRITE,value=0)
  for _ in range(3):c.run(fn['worker'])
  assert c.byte(FLAG+47)==3 and c.byte(FLAG+STATUS)==4 and c.byte(FLAG+REQ)==0 and c.byte(FLAG+2)==1;n=len(st['posts'])
  for _ in range(100):c.run(fn['service'])
  assert len(st['posts'])==n;counts['bounded_recovery_lockout']=1
 from split_timer_replay import spi,rx
 for case in ('no_sof','stale_rate','idle','lift','bad_quality','mode'):
  with Arm(im,layout=S.LAYOUT) as c:
   st,s=init(c);assert c.run(fn['request'],1)==1
   if case=='stale_rate':
    c.uc.mem_write(M.DIVIDER,b'\2');c.run(fn['worker'])
    assert not s.calls and c.byte(FLAG+STATUS)==4
    counts[case]=1;continue
   c.run(fn['worker'])
   if case=='no_sof':
    for i in range(16):
     c.put32(TIMER+0x140,1);c.run(fn['irq'])
     assert c.byte(FLAG+FAULT)==int(i==15)
   else:
    for i in range(16 if case=='idle' else 1):
     st['now']=0;c.run(fn['sof'],i+1)
     for t,end,n in ((46,48,2),(50,52,2),(91,92,1)):
      trigger(c,fn['irq'],st,t);complete(c,st,end,n)
     trigger(c,fn['irq'],st,96);st['now']=104
     motion_byte={'idle':4,'lift':140,'bad_quality':132,'mode':128}[case]
     c.uc.mem_write(rx+4,bytes([motion_byte,183,1,0,2,0,94 if case=='bad_quality' else 100,0]))
     c.put32(spi+0x70c,8);c.put32(spi+0x744,8);c.put32(spi+0x108,1);c.run(0xe06d7a0)
     assert st['samples']==(['010001000200'] if case=='mode' else []), (case,st['samples'])
     if case=='idle':
      assert not c.byte(FLAG+FAULT)
      trigger(c,fn['irq'],st,106);st['now']=0;c.put32(TIMER+0x140,1);c.run(fn['irq'])
   if case=='idle':
    # Valid stationary motion-bit-clear frames must not trigger recovery.
    # Explicit user stop must still restore through the same worker path.
    assert not c.byte(FLAG+FAULT) and c.byte(FLAG)==1
    assert c.run(fn['request'],0)==1
   else:
    assert c.byte(FLAG+FAULT)==1
   c.run(fn['service']);assert c.byte(FLAG+QUEUED)==1
   c.put32(TIMER+0x304,0x10000);c.run(fn['worker'])
   assert s.reg==s.initial and c.byte(FLAG+2)==0 and c.u32(TIMER+0x540)==115
   assert c.run(fn['request'],1)==1 and c.u32(FLAG+36)==0 and c.byte(FLAG+45)==0
   c.run(fn['worker']);assert c.byte(FLAG)==1 and not c.byte(FLAG+FAULT)
   counts[case]=1
 return dict(counts,remaining_pool_total=sum(z-a for a,z in b.pools),native_worker_and_queue_mocked=True,physical_timing_measured=False,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(main(),indent=2))
