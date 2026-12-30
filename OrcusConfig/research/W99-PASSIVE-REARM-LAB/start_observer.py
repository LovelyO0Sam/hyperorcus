"""W99 prototype: stock SPI START observer, in-memory only; no flashable output.
Timestamp is AFTER native START register write and after observer qualification,
not an electrical timestamp, sensor exposure or W98 synthetic A timing.
"""
from pathlib import Path
import types,sys
LAB=Path(__file__).resolve().parent
BASE=LAB.parent/'W70-TIMER-SPI-LAB'
src=(BASE/'firmware.py').read_text(encoding='utf-8-sig')
def once(a,b):
 global src
 assert src.count(a)==1,(a,src.count(a))
 src=src.replace(a,b)
once('OP=0x70','OP=0x79')
once('MAGIC=0x7047','MAGIC=0x7947')
once('SCHEMA=0x0146','SCHEMA=0x0199')
once('TAG=0x7031','TAG=0x7931')
once('0xe06d7dc,0xe06dcfe)','0xe06d7dc,0xe06dcb8)')
a=src.index(' # Original TIMER130 COMPARE0 IRQ')
z=src.index(' # Carry forward the W60',a)
src=src[:a]+''' # Replay original END clear and START before observer. No added peripheral writes.
 START=0xe06dcb8
 assert b.image.get(START,6).hex()=='c3f808811d60'
 timer=b.code('start_stamp99',[
  'str.w r8,[r3,#0x108]','str r5,[r3]','push.w {r0-r4,r12}','mrs r12,apsr',state,*tag,'bne done',
  # Mark mailbox odd even for unqualified launches, preventing stale pairing.
  'ldr r0,[r4,#56]','adds r0,#1','orr r0,r0,#1','str r0,[r4,#56]','dmb sy',
  'cmp r6,#0x16','bne done','ldr r0,[sp,#16]','cmp r0,#7','beq length_ok','cmp r0,#9','bne done','length_ok:',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,done',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne done',
  f'ldr r0,={e1.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne done',
  # Same eligible motion ordinal used by existing callback sampler.
  'ldr r0,[r4,#28]','ldr r1,[r4,#32]','adds r0,r1','adds r0,#1','tst r0,#63','bne done',
  f'ldr r0,={e1.GRTC:#x}','ldrd r1,r2,[r0]','strd r1,r2,[r4,#60]',
  *inc(36),'str r0,[r4,#68]','ldr r0,[r4,#56]','adds r0,#1','dmb sy','str r0,[r4,#56]',
  'done:','msr apsr_nzcvq,r12','pop.w {r0-r4,r12}',f'b.w #{START+6:#x}', '.ltorg'])
 b.branch(START,timer,'passive stock SPI START timestamp')
''' +src[z:]
module=types.ModuleType('w99_passive')
module.__file__=str(LAB/'start_observer.py')
exec(compile(src,module.__file__,'exec'),module.__dict__)
build=module.build
if __name__=='__main__':
 b,im=build()
 print('PASS in-memory build; existing code pools only',[(x['name'],x['bytes']) for x in b.allocations if x['name']=='start_stamp99'],sum(z-a for a,z in b.pools))
