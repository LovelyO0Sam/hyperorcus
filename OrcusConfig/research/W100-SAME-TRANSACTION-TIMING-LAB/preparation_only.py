"""W100 alternative: measure native entry-to-START preparation only.
Remove callback observer completely, keeping stock IRQ/callback path byte-identical.
An independent complementary measurement to W99, not a combined transaction.
"""
import types
from same_transaction import src,LAB
def once(a,b):
 global src
 assert src.count(a)==1,(a,src.count(a))
 src=src.replace(a,b)
a=src.index(' # Original IRQ\'s callback')
z=src.index(' # Per invocation stack timestamp',a)
src=src[:a]+src[z:]
once('0xe06d7dc,0xe06dcb8,0xe06dc34,0xe06dc46)','0xe06dcb8,0xe06dc34,0xe06dc46)')
# Avoid even a passive entry timestamp for an already-busy native transfer.
once("f'ldr r0,={e1.GRTC:#x}','ldrd r0,r1,[r0]','strd r0,r1,[sp,#16]'",
     "'ldr r0,=0x2300e1f1','ldrb r0,[r0]','cbnz r0,entry_done',f'ldr r0,={e1.GRTC:#x}','ldrd r0,r1,[r0]','strd r0,r1,[sp,#16]'")
# Choose sparse input by budget ordinal (callback counts now intentionally unused).
once("'ldr r0,[r2,#28]','ldr r1,[r2,#32]','adds r0,r1','adds r0,#1','tst r0,#63','bne entry_done'",
     "'ldr r0,[r2,#36]','tst r0,#63','bne entry_done'")
a=src.index(' # Replay original END clear and START')
z=src.index(' # Carry forward the W60',a)
src=src[:a]+''' # Observe same invocation after original END-clear and START, without changing native SPI/IRQ behavior.
 START=0xe06dcb8
 assert b.image.get(START,6).hex()=='c3f808811d60'
 h=b.code('prep_stamp100',[
  'str.w r8,[r3,#0x108]','str r5,[r3]','push.w {r0-r4,r12}','mrs r12,apsr',state,*tag,'bne done',
  'ldr r0,[r4,#36]','cbz r0,done','movs r1,#1','str r1,[r4,#52]','subs r0,#1','str r0,[r4,#36]',
  'cmp r6,#0x16','bne unlock','ldr r0,[sp,#16]','cmp r0,#7','beq six','cmp r0,#9','bne unlock',
  *inc(32),'b length_ok','six:',*inc(28),'length_ok:',
  'ldr r0,[r4,#36]','ands r0,r0,#63','cmp r0,#63','bne unlock',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,prep_bad',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne prep_bad',
  f'ldr r0,={e1.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne prep_bad',
  'ldr r0,[sp,#32]','cmp r0,#1','bne prep_bad',
  f'ldr r0,={e1.GRTC:#x}','ldrd r1,r2,[r0]','ldrd r0,r3,[sp,#24]',
  'tst.w r2,#0xc0000000','bne prep_bad','tst.w r3,#0xc0000000','bne prep_bad',
  'subs r1,r1,r0','sbcs r2,r3','lsls r2,#12','bne prep_bad','cmp r1,#124','bhi prep_bad',
  'ldrh r2,[r4,#26]','cbz r2,prep_min','ldrh r0,[r4,#22]','cmp r1,r0','bhs prep_last',
  'prep_min:','strh r1,[r4,#22]','prep_last:','strh r1,[r4,#20]',
  'ldrh r0,[r4,#24]','cmp r1,r0','it hi','strhhi r1,[r4,#24]',
  'adds r2,#1','strh r2,[r4,#26]','b unlock','prep_bad:',*inc(40),
  'unlock:','movs r0,#0','str r0,[r4,#52]','done:','msr apsr_nzcvq,r12','pop.w {r0-r4,r12}',f'b.w #{START+6:#x}', '.ltorg'])
 b.branch(START,h,'passive same invocation SPI preparation timestamp')
''' +src[z:]
module=types.ModuleType('w100_prep_only')
module.__file__=str(LAB/'preparation_only.py')
exec(compile(src,module.__file__,'exec'),module.__dict__)
build=module.build
if __name__=='__main__':
 b,im=build();print('PASS in-memory prep-only build, free proven pool',sum(z-a for a,z in b.pools))

