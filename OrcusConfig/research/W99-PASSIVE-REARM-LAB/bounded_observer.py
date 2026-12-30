"""W99 opt-in, bounded passive START-to-callback candidate. In-memory only.
D+36 is remaining native SPI-start opportunities, NOT time or phase.
Native sensor transactions/IRQ/peripheral writes unmodified.
"""
import types,struct
from start_observer import src,LAB
def once(a,b):
 global src
 assert src.count(a)==1,(a,src.count(a))
 src=src.replace(a,b)
# Default off at init; callback instrumentation gated before counters.
once("state,*tag,'bne plain',\n  f'ldr r0,={e1.SENSOR_READY:#x}'",
     "state,*tag,'bne plain','ldr r0,[r4,#36]','cbz r0,plain',\n  f'ldr r0,={e1.SENSOR_READY:#x}'")
# Count all native start opportunities, not just valid motion, so no unbounded retry.
once("'str.w r8,[r3,#0x108]','str r5,[r3]','push.w {r0-r4,r12}','mrs r12,apsr',state,*tag,'bne done',",
     "'str.w r8,[r3,#0x108]','str r5,[r3]','push.w {r0-r4,r12}','mrs r12,apsr',state,*tag,'bne done',\n  'ldr r0,[r4,#36]','cbz r0,done','subs r0,#1','str r0,[r4,#36]',")
once("*inc(36),'str r0,[r4,#68]','ldr r0,[r4,#56]','adds r0,#1'",
     "'ldr r0,[r4,#56]','adds r0,#1','str r0,[r4,#68]'")
# Replace old resources page (unused here) with bounded diagnostic RAM-only control.
a=src.index(' # E1 SYSCOUNTER read bracket')
z=src.index(' handler=b.code',a)
src=src[:a]+''' # Dedicated stats/arm/stop ABI, only known diagnostic RAM can be changed.
 active=e1.SAMPLE[e1.SAMPLE.index('active:'):]
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}','ldrb r0,[r4,#7]',f'cmp r0,#{OP}','bne.w stock',
  'ldrb r0,[r4,#5]','cmp r0,#0x96','beq get','cmp r0,#0x16','bne.w stock','movs r5,#1','b common','get:','movs r5,#0',
  'common:','ldrb r0,[r4,#4]','cmp r0,#1','bne.w fail','ldrb r0,[r4,#2]','ldrb r1,[r4,#6]','orrs r0,r1','bne.w fail',
  'ldrb r0,[r4,#3]','cmp r0,#8','bne.w fail','ldr r0,[r4,#8]','cmp r0,#0','beq.w fail','ldrh r0,[r4,#12]',f'movw r1,#{MAGIC}','subs r6,r0,r1',
  'cmp r5,#0','bne control','cmp r6,#0','bne fail','bl active','cmp r0,#1','bne fail','b stats',
  'control:','cmp r6,#2','bhi fail','cmp r6,#1','blo fail',
  # Stop is allowed irrespective of physical transport/readiness, but exact ABI and tag remain mandatory.
  'cmp r6,#2','beq locked','bl active','cmp r0,#1','bne fail',
  'locked:','.hword 0xf3ef,0x8710','cpsid i',f'ldr r5,={D:#x}','ldr r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne unlock_fail',
  'ldr r0,[r5,#52]','cbnz r0,unlock_fail','cmp r6,#2','beq stop',
  'ldr r0,[r5,#36]','cbnz r0,unlock_fail','ldr r0,=0x2300e1f1','ldrb r0,[r0]','cbnz r0,unlock_fail',
  'bl active','cmp r0,#1','bne unlock_fail','movs r0,#0','movs r2,#48',
  'reset_stats:','subs r2,#4','str r0,[r5,r2]','bne reset_stats','str r0,[r5,#56]','str r0,[r5,#60]','str r0,[r5,#64]','str r0,[r5,#68]',
  'movw r0,#16384','str r0,[r5,#36]','b unlock',
  'stop:','movs r0,#0','str r0,[r5,#36]','str r0,[r5,#56]',
  'unlock:','.hword 0xf387,0x8810','b stats','unlock_fail:','.hword 0xf387,0x8810','b fail',
  'stats:',f'bl #{b.symbols["stats"]:#x}','cmp r0,#1','bne fail',f'movw r0,#{SCHEMA}','strh r0,[r4,#14]',
  'movs r0,#58','strb r0,[r4,#3]','movs r0,#0xa0','b reply','fail:','movs r0,#0','strb r0,[r4,#3]','movs r0,#0xa3',
  'reply:','strb r0,[r4]','pop.w {r0-r7,r12,pc}',
  'stock:','pop.w {r0-r7,r12,lr}','push.w {r4,r5,r6,r7,r8,lr}',f'b.w #{M.GROUP1+4:#x}',*active]
''' +src[z:]
# Different exact schema from earlier in-memory prototype.
once('SCHEMA=0x0199','SCHEMA=0x0299')
module=types.ModuleType('w99_bounded')
module.__file__=str(LAB/'bounded_observer.py')
exec(compile(src,module.__file__,'exec'),module.__dict__)
build=module.build
def packet(op=0x96,action=0,nonce=0x12345678):
 return bytes([0,0,0,8,1,op,0,module.OP])+struct.pack('<IH',nonce,module.MAGIC+action)+bytes(50)
if __name__=='__main__':
 b,im=build();print('PASS in-memory, remaining pool',sum(z-a for a,z in b.pools))


