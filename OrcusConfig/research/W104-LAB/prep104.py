"""Zero-extra-stack preparation observer, offline prototype.
Use the native common entry/exit to invalidate a single RAM anchor.
Capture only in Handler mode and correlate SP + IPSR before measuring post-START.
The native SPI routine/control registers and data writes remain unchanged.
"""
import sys,types,struct
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W99-PASSIVE-REARM-LAB'))
from bounded_observer import src
def once(a,b):
 global src
 assert src.count(a)==1,(a,src.count(a))
 src=src.replace(a,b)
once('SCHEMA=0x0299','SCHEMA=0x0104')
once('MAGIC=0x7947','MAGIC=0x7d47')
once('TAG=0x7931','TAG=0x7d31')
once('0xe06d7dc,0xe06dcb8)','0xe06dc34,0xe06dc46,0xe06dcb8)')
a=src.index(' # Original IRQ\'s callback')
z=src.index(' # Carry forward the W60',a)
src=src[:a]+''' # Native original shared prologue/epilogue. No additional pushes, same ABI.
 ENTRY=0xe06dc34;EXIT=0xe06dc46;START=0xe06dcb8
 assert b.image.get(ENTRY,4).hex()=='2de9f843' and b.image.get(EXIT,4).hex()=='bde8f883' and b.image.get(START,6).hex()=='c3f808811d60'
 h=b.code('prep_entry104',[
  'push.w {r3-r9,lr}',state,'ldr r5,[r4,#36]','cbnz r5,armed','ldr r4,[sp,#4]','ldr r5,[sp,#8]',f'b.w #{ENTRY+4:#x}',
  'armed:','mrs r9,apsr','ldr r5,[r4,#48]',f'movw r6,#{TAG}','cmp r5,r6','bne flags',
  # Every new invocation invalidates a previous anchor, including nested/failed entries.
  # Thread mode is not sampled; it cannot preempt a Handler; invalidation only.
  'movs r5,#0','str r5,[r4,#56]','.hword 0xf3ef,0x8505','cbz r5,flags',
  '.hword 0xf3ef,0x8810','cpsid i',
  'ldr r6,[r4,#36]','cbz r6,unlock','movs r7,#1','str r7,[r4,#52]',
  'subs r6,#1','str r6,[r4,#36]','ands r6,r6,#63','cmp r6,#63','bne finish',
  'cmp r0,#0x16','bne finish','cmp r1,#6','beq qualified','cmp r1,#8','bne finish',
  'qualified:',f'ldr r6,={e1.TRANSPORT:#x}','ldrb r6,[r6]','cbnz r6,finish',
  f'ldr r6,={e1.TIMER_READY:#x}','ldrb r6,[r6]','cmp r6,#1','bne finish',
  f'ldr r6,={e1.SENSOR_READY:#x}','ldrb r6,[r6]','cmp r6,#1','bne finish',
  'ldr r6,=0x2300e1f1','ldrb r6,[r6]','cbnz r6,finish',
  'ldr r6,[r4]','adds r6,#1','str r6,[r4]',
  f'ldr r6,={e1.GRTC:#x}','ldrd r6,r7,[r6]','strd r6,r7,[r4,#60]',
  'str r5,[r4,#44]','mov r6,sp','str r6,[r4,#68]','movs r6,#1','str r6,[r4,#56]',
  'finish:','movs r6,#0','str r6,[r4,#52]',
  'unlock:','.hword 0xf388,0x8810','flags:','msr apsr_nzcvq,r9',
  'restore:','ldrd r4,r5,[sp,#4]','ldrd r6,r7,[sp,#12]','ldrd r8,r9,[sp,#20]',f'b.w #{ENTRY+4:#x}', '.ltorg'])
 b.branch(ENTRY,h,'entry anchor uses original saved registers')
 # All native returns consume any unpaired entry marker. Use only registers that
 # the stock POP restores; preserve r0 return value and APSR.
 h=b.code('prep_exit104',[
  state,'ldr r5,[r4,#56]','cbz r5,plain','mrs r8,apsr','ldr r6,[r4,#48]',f'movw r7,#{TAG}','cmp r6,r7','bne exit_flags','movs r5,#0','str r5,[r4,#56]',
  'exit_flags:','msr apsr_nzcvq,r8','plain:','pop.w {r3-r9,pc}', '.ltorg'])
 b.branch(EXIT,h,'invalidate unpaired native invocation on return')
 # START native stores first; afterwards r4/r6/r7/r8 are dead until stock POP,
 # r3 is restored by POP and r0 overwritten by stock return. Keep r1,r2,r5,r9,r12.
 h=b.code('prep_start104',[
  'str.w r8,[r3,#0x108]','str r5,[r3]',state,'ldr r6,[r4,#56]','cbnz r6,active_stamp','b plain_start',
  'active_stamp:','mrs r8,apsr','ldr r7,[r4,#48]',f'movw r0,#{TAG}','cmp r7,r0','bne start_flags','.hword 0xf3ef,0x8610','cpsid i',
  'ldr r7,[r4,#56]','cmp r7,#1','bne unlock_start',
  'movs r7,#1','str r7,[r4,#52]','movs r7,#0','str r7,[r4,#56]',
  'mov r7,sp','ldr r0,[r4,#68]','cmp r7,r0','bne reject',
  '.hword 0xf3ef,0x8705','ldr r0,[r4,#44]','cmp r7,r0','bne reject',
  f'ldr r7,={e1.TRANSPORT:#x}','ldrb r7,[r7]','cbnz r7,reject',
  f'ldr r7,={e1.TIMER_READY:#x}','ldrb r7,[r7]','cmp r7,#1','bne reject',
  f'ldr r7,={e1.SENSOR_READY:#x}','ldrb r7,[r7]','cmp r7,#1','bne reject',
  f'ldr r7,={e1.GRTC:#x}','ldrd r0,r3,[r7]',
  'tst.w r3,#0xc0000000','bne reject','ldr r7,[r4,#64]','tst.w r7,#0xc0000000','bne reject',
  'ldr r7,[r4,#60]','subs r0,r0,r7','ldr r7,[r4,#64]','sbcs r3,r7','lsls r3,#12','bne reject','cmp r0,#124','bhi reject',
  'ldrh r7,[r4,#26]','cbz r7,prep_min','ldrh r3,[r4,#22]','cmp r0,r3','bhs prep_last',
  'prep_min:','strh r0,[r4,#22]','prep_last:','strh r0,[r4,#20]','ldrh r3,[r4,#24]',
  'cmp r0,r3','it hi','strhhi r0,[r4,#24]','adds r7,#1','strh r7,[r4,#26]','b finish_start',
  'reject:','ldr r7,[r4,#40]','adds r7,#1','str r7,[r4,#40]','movs r7,#0','str r7,[r4,#36]',
  'finish_start:','movs r7,#0','str r7,[r4,#52]',
  'unlock_start:','.hword 0xf386,0x8810','start_flags:','msr apsr_nzcvq,r8','plain_start:',f'b.w #{START+6:#x}', '.ltorg'])
 b.branch(START,h,'consume exact entry anchor after native SPI START')
''' +src[z:]
module=types.ModuleType('w104_prep')
module.__file__=str(LAB/'prep104.py')
exec(compile(src,module.__file__,'exec'),module.__dict__)
build=module.build
def packet(op=0x96,action=0,nonce=0x12345678):
 return bytes([0,0,0,8,1,op,0,module.OP])+struct.pack('<IH',nonce,module.MAGIC+action)+bytes(50)
if __name__=='__main__':
 b,im=build();print('PASS in-memory; free proven pool',sum(z-a for a,z in b.pools))

