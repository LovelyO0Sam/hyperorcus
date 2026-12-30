"""Experimental same-transaction observer, in-memory only. Per-invocation stack
timestamp, not stale global IRQ anchor. No new external MMIO writes."""
import sys,types
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W99-PASSIVE-REARM-LAB'))
from bounded_observer import src
def once(a,b):
 global src
 assert src.count(a)==1,(a,src.count(a))
 src=src.replace(a,b)
once('SCHEMA=0x0299','SCHEMA=0x0100')
once('MAGIC=0x7947','MAGIC=0x7a47')
once('TAG=0x7931','TAG=0x7a31')
once('0xe06d7dc,0xe06dcb8)','0xe06d7dc,0xe06dcb8,0xe06dc34,0xe06dc46)')
# Existing stats words 20,24,40 now hold preparation stats, not absolute timestamps/anchor.
once("'str r8,[r4,#40]','lsrs r1,#4'","'lsrs r1,#4'")
once("*inc(4),'strd r6,r7,[r4,#20]',","*inc(4),")
# Prepare per-invocation stack frame. All normal returns branch to original common POP.
a=src.index(' # Replay original END clear and START')
entry=''' # Per invocation stack timestamp used only during armed, sampled native motion operations.
 entry=0xe06dc34;exit=0xe06dc46
 assert b.image.get(entry,4).hex()=='2de9f843' and b.image.get(exit,4).hex()=='bde8f883'
 h=b.code('start_entry100',[
  'push.w {r3-r9,lr}','sub sp,#16','push.w {r0-r2,r12}','mrs r12,apsr',
  'movs r2,#0','str r2,[sp,#24]',
  f'ldr r2,={D:#x}','ldr r2,[r2,#36]','cbz r2,entry_done',
  'cmp r0,#0x16','bne entry_done','cmp r1,#6','beq entry_length','cmp r1,#8','bne entry_done',
  'entry_length:',f'ldr r2,={D:#x}','ldrh r0,[r2,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne entry_done',
  'ldr r0,[r2,#28]','ldr r1,[r2,#32]','adds r0,r1','adds r0,#1','tst r0,#63','bne entry_done',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,entry_done',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne entry_done',
  f'ldr r0,={e1.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne entry_done',
  f'ldr r0,={e1.GRTC:#x}','ldrd r0,r1,[r0]','strd r0,r1,[sp,#16]','movs r0,#1','str r0,[sp,#24]',
  'entry_done:','msr apsr_nzcvq,r12','pop.w {r0-r2,r12}',f'b.w #{entry+4:#x}', '.ltorg'])
 b.branch(entry,h,'same invocation passive preparation start')
 h=b.code('start_exit100',['add sp,#16','pop.w {r3-r9,pc}'])
 b.branch(exit,h,'original shared return, discard local timestamp')
'''
src=src[:a]+entry+src[a:]
# At sampled post-START observation, preserve both timestamps before computing prep delta.
once("'strd r1,r2,[r4,#60]',\n  'ldr r0,[r4,#56]'",
 ''''strd r1,r2,[r4,#60]',
  'ldr r0,[sp,#32]','cmp r0,#1','bne prep_bad','ldrd r0,r3,[sp,#24]',
  'tst.w r2,#0xc0000000','bne prep_bad','tst.w r3,#0xc0000000','bne prep_bad',
  'subs r1,r1,r0','sbcs r2,r3','lsls r2,#12','bne prep_bad','cmp r1,#124','bhi prep_bad',
  'ldrh r2,[r4,#26]','cbz r2,prep_min','ldrh r0,[r4,#22]','cmp r1,r0','bhs prep_last',
  'prep_min:','strh r1,[r4,#22]','prep_last:','strh r1,[r4,#20]',
  'ldrh r0,[r4,#24]','cmp r1,r0','it hi','strhhi r1,[r4,#24]',
  'adds r2,#1','strh r2,[r4,#26]','b prep_finish','prep_bad:',*inc(40),
  'prep_finish:','ldr r0,[r4,#56]' ''')
module=types.ModuleType('w100_same_transaction')
module.__file__=str(LAB/'same_transaction.py')
exec(compile(src,module.__file__,'exec'),module.__dict__)
build=module.build
if __name__=='__main__':
 b,im=build();print('PASS in-memory same-transaction candidate; free proven pool',sum(z-a for a,z in b.pools))
