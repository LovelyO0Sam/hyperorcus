"""Reference configuration handoff/restore worker in an in-memory minimal build.
Calls the stock register ABI only into emulator stubs. No device backend or output.
"""
import json
from minimal_build_replay import build,FLAG,Arm,S,M,motion,patched_image
# State bytes: 0 lab/active, 1 snapshot-valid, 2 restore-required; saved data starts at 4.
REGS=((0,0x40),(7,0x40),(7,0x42),(6,0x53),(6,0x62),(6,0x6d),(6,0x6e),(13,0x48))
SLOTS={r:4+i for i,r in enumerate(REGS)}
W,R,WS,CS,CI,WAKE,WAKE_CHECK=0,1,2,3,4,5,6

def ops(items):
 out=[];bank=None
 for mode,b,reg,arg in items:
  if b!=bank:out.extend([W,127,b,0]);bank=b
  out.extend([mode,reg,arg,0])
 out.extend([W,127,0,0,255,0,0,0]);return bytes(out)

def config_ops():
 capture=ops([(R,b,r,SLOTS[b,r]) for b,r in REGS])
 apply=[(W,13,0x48,0xfc),(CI,13,0x48,0xfc),(WAKE,0,0x40,SLOTS[0,0x40]),(WAKE_CHECK,0,0x40,SLOTS[0,0x40])]
 for b,r,value in ((6,0x53,3),(6,0x62,3),(6,0x6d,0x8f),(6,0x6e,0x70),(7,0x42,0x19)):
  apply.extend([(W,b,r,value),(CI,b,r,value)])
 # Keep bank 7 selected for the timed sequence only after the full config succeeds.
 data=bytearray(ops(apply));data[-8:]=bytes([W,127,7,0,W,0x40,0x40,0,255,0,0,0])
 restore=[]
 for b,r in ((7,0x40),(7,0x42),(6,0x53),(6,0x62),(6,0x6d),(6,0x6e),(0,0x40),(13,0x48)):
  restore.extend([(WS,b,r,SLOTS[b,r]),(CS,b,r,SLOTS[b,r])])
 return capture,bytes(data),ops(restore)

def install(b):
 capture,apply,restore=config_ops();ct=b.alloc('w16_snap_table',capture,4);at=b.alloc('w16_apply_table',apply,4);rt=b.alloc('w16_restore_table',restore,4)
 runner=b.code('w16_config_table_exec',['push.w {r4-r8,lr}','sub sp,#8','mov r4,r0',f'ldr r5,={FLAG:#x}','loop:','ldrb r6,[r4],#1','cmp r6,#255','beq done','ldrb r0,[r4],#1','ldrb r7,[r4],#1','adds r4,#1','cmp r6,#0','beq immediate','cmp r6,#2','beq saved','cmp r6,#5','beq wake','mov r1,sp',f'ldr.w r8,={S.READ|1:#x}','blx r8','cmp r0,#0','beq fail','ldrb r1,[sp]','cmp r6,#1','beq store','cmp r6,#3','beq compare_saved','cmp r6,#6','beq compare_wake','cmp r1,r7','bne fail','b loop','compare_wake:','ldrb r0,[r5,r7]','orr r0,r0,#128','b compare','compare_saved:','ldrb r0,[r5,r7]','compare:','cmp r0,r1','bne fail','b loop','store:','strb r1,[r5,r7]','b loop','immediate:','mov r1,r7','b write','saved:','ldrb r1,[r5,r7]','b write','wake:','ldrb r1,[r5,r7]','orr r1,r1,#128','write:',f'ldr.w r8,={S.WRITE|1:#x}','blx r8','cmp r0,#0','beq fail','b loop','done:','movs r0,#1','b ret','fail:','movs r0,#0','ret:','add sp,#8','pop.w {r4-r8,pc}','.ltorg'])
 restore_fn=b.code('w16_restore_worker',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#12]','cmp r0,#0','bne fail','ldr r0,=0x2300e1f1','ldrb r0,[r0]','cmp r0,#0','bne fail','movs r0,#0','strb r0,[r4]','ldrb r0,[r4,#1]','cbz r0,fail','movs r0,#1','strb r0,[r4,#2]',f'ldr r0,={rt:#x}',f'bl #{runner:#x}','cbz r0,fail','movs r1,#0','strb r1,[r4,#1]','strb r1,[r4,#2]','pop {r4,pc}','fail:','movs r0,#0','pop {r4,pc}','.ltorg'])
 capture_fn=b.code('w16_capture_worker',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#1]','cbnz r0,fail','ldrb r0,[r4,#2]','cbnz r0,fail',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,fail',f'ldr r0,={ct:#x}',f'bl #{runner:#x}','cbz r0,capfail','strb r0,[r4,#1]','pop {r4,pc}','capfail:','movs r0,#127','movs r1,#0',f'ldr r2,={S.WRITE|1:#x}','blx r2','cbnz r0,fail','movs r0,#1','strb r0,[r4,#2]','fail:','movs r0,#0','pop {r4,pc}','.ltorg'])
 apply_fn=b.code('w16_apply_worker',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#1]','cmp r0,#1','bne fail','ldrb r0,[r4,#2]','cbnz r0,fail',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,fail','movs r0,#1','strb r0,[r4,#2]',f'ldr r0,={at:#x}',f'bl #{runner:#x}','cbz r0,applyfail','strb r0,[r4]','pop {r4,pc}','applyfail:',f'bl #{restore_fn:#x}','fail:','movs r0,#0','pop {r4,pc}','.ltorg'])
 return capture_fn,apply_fn,restore_fn

class Sensor:
 def __init__(self,tag=0):self.bank=0;self.reg={(b,r):(i*31+17+tag)&255 for i,(b,r) in enumerate(REGS)};self.initial=dict(self.reg);self.calls=0;self.fail=None
 def tick(self):self.calls+=1;return self.calls not in (self.fail if isinstance(self.fail,set) else {self.fail})
 def write(self,c):
  if not self.tick():return 0
  r,v=c.reg('r0'),c.reg('r1')
  if r==127:self.bank=v
  else:self.reg[self.bank,r]=v
  return 1
 def read(self,c):
  if not self.tick():return 0
  r,ptr=c.reg('r0'),c.reg('r1');c.uc.mem_write(ptr,bytes([self.reg.get((self.bank,r),0)]));return 1

def main():
 b,_,_,checks,_,_,_=build();cap,app,restore=install(b);im=patched_image(b); counts={'normal':0,'capture_failure':0,'apply_failure':0,'restore_failure':0,'wireless_rejected':0,'capture_double_failure_lockout':0,'restore_busy_rejected':0}
 def make(tag=0):
  c=Arm(im,layout=S.LAYOUT);return c,Sensor(tag)
 def setup(c,s):
  c.stub(S.WRITE,effect=s.write);c.stub(S.READ,effect=s.read);c.uc.mem_write(FLAG,bytes(16));c.uc.mem_write(motion.TRANSPORT,b'\x00')
 for tag in (0,1,255):
  c,s=make(tag)
  with c:
   setup(c,s);assert c.run(cap)==1; assert c.byte(FLAG+1)==1 and s.bank==0
   cl=s.calls;assert c.run(cap)==0 and s.calls==cl
   assert c.run(app)==1 and s.bank==7 and c.byte(FLAG)==c.byte(FLAG+2)==1
   assert s.reg[7,0x42]==0x19 and s.reg[13,0x48]==0xfc
   assert c.run(restore)==1 and s.reg==s.initial and s.bank==0
   assert bytes(c.uc.mem_read(FLAG,3))==b'\0\0\0';counts['normal']+=1
 # Inject a failure on every transaction in each stage. A failed restore must keep the snapshot.
 for stage,fn in (('capture_failure',cap),('apply_failure',app),('restore_failure',restore)):
  c,s=make()
  with c:
   setup(c,s)
   if fn!=cap:assert c.run(cap)==1
   if fn==restore:assert c.run(app)==1
   start=s.calls;assert c.run(fn)==1;span=s.calls-start
  for fault in range(1,span+1):
   c,s=make()
   with c:
    setup(c,s)
    if fn!=cap:assert c.run(cap)==1
    if fn==restore:assert c.run(app)==1
    s.fail=s.calls+fault;assert c.run(fn)==0,(stage,fault)
    assert c.byte(FLAG)==0
    if fn==cap:assert c.byte(FLAG+1)==0
    elif fn==app:assert c.byte(FLAG+1)==0 and s.reg==s.initial and s.bank==0
    else:
     assert c.byte(FLAG+1)==c.byte(FLAG+2)==1
     s.fail=None;assert c.run(restore)==1 and s.reg==s.initial and s.bank==0
    counts[stage]+=1
 c,s=make()
 with c:
  setup(c,s);assert c.run(cap)==1;c.uc.mem_write(motion.TRANSPORT,b'\x01');n=s.calls;assert c.run(app)==0 and n==s.calls and c.byte(FLAG)==0;counts['wireless_rejected']+=1
 c,s=make()
 with c:
  setup(c,s);s.fail={2,3};assert c.run(cap)==0;assert c.byte(FLAG)==c.byte(FLAG+1)==0 and c.byte(FLAG+2)==1;n=s.calls;assert c.run(cap)==0 and s.calls==n;counts['capture_double_failure_lockout']+=1
 for addr in (FLAG+12,0x2300e1f1):
  c,s=make()
  with c:
   setup(c,s);assert c.run(cap)==1 and c.run(app)==1; c.uc.mem_write(addr,b'\x01');n=s.calls;assert c.run(restore)==0 and n==s.calls and c.byte(FLAG+2)==1; c.uc.mem_write(addr,b'\x00');assert c.run(restore)==1;counts['restore_busy_rejected']+=1
 return dict(counts,allocated=[(x['name'],x['bytes']) for x in b.allocations if x['name'].startswith('w16_')],remaining_pool_total=sum(z-a for a,z in b.pools),native_abi_stubs_only=True,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(main(),indent=2))
