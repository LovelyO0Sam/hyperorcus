"""Bounded CPU-only stack-headroom observer; no extra stack usage beyond stock prologue.
No physical results. Existing stock SPI transaction and callback not modified.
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
once('SCHEMA=0x0299','SCHEMA=0x0101')
once('MAGIC=0x7947','MAGIC=0x7b47')
once('TAG=0x7931','TAG=0x7b31')
once('0xe06d7dc,0xe06dcb8)','0xe06dc34)')
a=src.index(' # Original IRQ\'s callback')
z=src.index(' # Carry forward the W60',a)
src=src[:a]+''' # Stock entry push is replayed; its saved r4-r9 supply all scratch.
 ENTRY=0xe06dc34
 assert b.image.get(ENTRY,4).hex()=='2de9f843'
 h=b.code('stack_entry101',[
  'push.w {r3-r9,lr}',state,'ldr r5,[r4,#36]','cbnz r5,armed','b restore',
  'armed:','mrs r9,apsr','ldr r5,[r4,#48]',f'movw r6,#{TAG}','cmp r5,r6','bne flags',
  # Do not attempt even diagnostic PRIMASK write in unprivileged Thread mode.
  '.hword 0xf3ef,0x8605','cmp r6,#0','bne privileged',
  '.hword 0xf3ef,0x8614','tst r6,#1','bne flags','privileged:',
  '.hword 0xf3ef,0x8810','cpsid i', # preserve existing PRIMASK, only bounded RAM update
  'ldr r5,[r4,#36]','cbz r5,unlock','movs r6,#1','str r6,[r4,#52]',
  'subs r5,#1','str r5,[r4,#36]','ands r5,r5,#15','cmp r5,#15','bne finish_sample',
  'ldr r5,[r4]','adds r5,#1','str r5,[r4]',
  # IPSR and CONTROL classify the current architectural SP selection.
  '.hword 0xf3ef,0x8505','cmp r5,#0','beq thread',
  'movs r6,#1','b use_msp',
  'thread:','.hword 0xf3ef,0x8514','tst r5,#2','bne use_psp',
  'movs r6,#2','use_msp:','.hword 0xf3ef,0x870a','b assess',
  'use_psp:','movs r6,#4','.hword 0xf3ef,0x870b',
  'assess:','cmp r7,#0','beq invalid','mov r5,sp','cmp r5,r7','blo invalid',
  'tst r7,#3','bne invalid','subs r5,r5,r7','movw r7,#65535','cmp r5,r7','bhi invalid',
  'ldr r7,[r4,#4]','adds r7,#1','str r7,[r4,#4]','str r5,[r4,#40]',
  'ldr r7,[r4,#44]','orrs r7,r6','str r7,[r4,#44]',
  'cmp r6,#4','beq psp',
  'ldr r7,[r4,#16]','cbz r7,msp_min','ldr r6,[r4,#8]','cmp r5,r6','bhs msp_max',
  'msp_min:','str r5,[r4,#8]','msp_max:','ldr r6,[r4,#28]','cmp r5,r6','it hi','strhi r5,[r4,#28]',
  'adds r7,#1','str r7,[r4,#16]','b finish_sample',
  'psp:','ldr r7,[r4,#20]','cbz r7,psp_min','ldr r6,[r4,#12]','cmp r5,r6','bhs psp_max',
  'psp_min:','str r5,[r4,#12]','psp_max:','ldr r6,[r4,#32]','cmp r5,r6','it hi','strhi r5,[r4,#32]',
  'adds r7,#1','str r7,[r4,#20]','b finish_sample',
  'invalid:','ldr r5,[r4,#24]','adds r5,#1','str r5,[r4,#24]',
  'finish_sample:','movs r5,#0','str r5,[r4,#52]',
  'unlock:','.hword 0xf388,0x8810','flags:','msr apsr_nzcvq,r9',
  'restore:','ldr r4,[sp,#4]','ldr r5,[sp,#8]','ldr r6,[sp,#12]','ldr r7,[sp,#16]','ldr r8,[sp,#20]','ldr r9,[sp,#24]',
  f'b.w #{ENTRY+4:#x}', '.ltorg'])
 b.branch(ENTRY,h,'native stack-headroom telemetry, no extra stack')
''' +src[z:]
module=types.ModuleType('w101_stack_probe');module.__file__=str(LAB/'stack_probe101.py')
exec(compile(src,module.__file__,'exec'),module.__dict__)
build=module.build
def packet(op=0x96,action=0,nonce=0x12345678):
 return bytes([0,0,0,8,1,op,0,module.OP])+struct.pack('<IH',nonce,module.MAGIC+action)+bytes(50)
if __name__=='__main__':
 b,im=build();print('PASS in-memory, free proven code space',sum(z-a for a,z in b.pools))

