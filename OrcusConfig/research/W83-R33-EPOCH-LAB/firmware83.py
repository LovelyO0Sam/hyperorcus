"""ORCUS ZERO W83. Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig.
Opt-in wired software PLL with gap release. No capture setup.
"""
import sys,types,json,struct,tempfile
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W74-LONG-LEASE-LAB'))
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import Builder,Arm,S,T,M,patched_image,assemble,ROOT,sha,Image
import phase_obs_firmware as e1
from superlamzu.patch import check_external_recipe_entries,recipe_events
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
OP=0x76
MAGIC=0x7847
SCHEMA=0x0153
META=[0x230074e4,0x230074e0,0x23006bec,0x2300db30,0x230074d0,0x230074d4,0x230074dc]
D=M.STATE
INIT=0xe0805ea
IRQ=0xe07b1d4
CC=0xe07b232
ALLOC=0xe07c270
TAG=0x7631
def protected():
 return [(0xe0874ac,0xe0876b4)]+[(S.flash_source(a),S.flash_source(a)+n) for a,n in ((0x23004c6c,8),(0x23004d42,28),(0x23004d7a,2))]+[(a+2,a+530) for a in (S.RECIPES.FLASH_RECIPES[:5]+S.RECIPES.FLASH_RECIPES[6:7])]+[(a,a+4) for a in (M.GROUP1,INIT,IRQ,CC,ALLOC,S.WRITE,0xe06dd06,0xe078374,0xe06de64,0xe06d7dc)]+[(S.flash_source(a),S.flash_source(a)+8) for a in (0x23003998,0x23004a60,0x23003840)]
def install(b):
 assert D%4==0 and D+124<=M.QUEUE2+298 and D>=M.QUEUE2+106
 def patch(site,expected,name,ops):
  assert b.image.get(site,4).hex()==expected,(hex(site),b.image.get(site,4).hex())
  h=b.code(name,ops+['.ltorg'])
  (b.bl if site==INIT else b.branch)(site,h,name+' tap')
 state=f'ldr r4,={D:#x}'
 tag=['ldrh r0,[r4,#48]',f'movw r1,#{TAG}','cmp r0,r1']
 patch(INIT,'f3f7e7ff','init65',['push {r4,r5,r6,lr}','mov r4,r0','bl #0xe0745bc','cmp r4,#2','bne done',state,
 'movs r1,#0','str r1,[r4,#48]','movs r2,#124','clear:','subs r2,#4','str r1,[r4,r2]','bne clear',f'movw r1,#{TAG}','str r1,[r4,#48]','done:','pop {r4,r5,r6,pc}'])
 # Host GET: check the tag, reject writers in progress, copy then compare before publication.
 b.code('stats',['push {r4-r7,lr}',f'ldr r5,={D:#x}','ldr r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne bad',
 'ldr r0,[r5,#52]','cbnz r0,bad','adds r4,#16','movs r6,#0','copy:','ldr r7,[r5,r6]','str r7,[r4,r6]','adds r6,#4','cmp r6,#48','blo copy',
 'movs r6,#0','check:','ldr r7,[r5,r6]','ldr r0,[r4,r6]','cmp r7,r0','bne bad','adds r6,#4','cmp r6,#48','blo check','ldr r0,[r5,#52]','cbnz r0,bad',
 'ldr r0,[r5,#48]','cmp r0,r1','bne bad','movs r0,#1','pop {r4-r7,pc}','bad:','movs r0,#0','pop {r4-r7,pc}','.ltorg'])
 def inc(k):return [f'ldr r0,[r4,#{k}]','adds r0,#1',f'str r0,[r4,#{k}]']
 def duration(k):
  return ['ldrd r0,r1,[r5]','orr.w r12,r1,r7','lsrs.w r12,r12,#30','bne invalid','subs r0,r6','sbcs r1,r7','lsls r1,#12','bne invalid','movw r1,#65535','cmp r0,r1','bhs invalid',
       f'ldrh r1,[r4,#{k+2}]','cmp r0,r1','it hi','movhi r1,r0','orr.w r1,r0,r1,lsl #16',f'str r1,[r4,#{k}]','b skip','invalid:','movw r1,#65535',f'strh r1,[r4,#{k}]']
 clock=f'ldr r5,={e1.GRTC:#x}'

 # Native timer callback post-dispatch. No active writes without a short explicit lease.
 from controller_ops import CORE
 core=b.code('core71',CORE)
 POST=0xe06dd06;assert b.image.get(POST,4).hex()=='194a1949'
 period=b.code('timer_control71',[
  # Both scratch registers are replaced by stock literals at POST. No flag change.
  f'ldr r2,={D:#x}','ldrd r1,r2,[r2,#20]','cbnz r1,owned','cbnz r2,owned',
  f'ldr r2,={b.image.u32(0xe06dd6c):#x}',f'ldr r1,={b.image.u32(0xe06dd70):#x}',f'b.w #{POST+4:#x}',
  'owned:',
  'push.w {r0-r7,r12,lr}','mrs r5,apsr',state,*tag,'bne.w out',
  'ldrd r0,r1,[r4,#20]','orrs r0,r1','beq.w out',
  '.hword 0xf3ef,0x8710','cpsid i',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w no_hw',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w no_hw',
  f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne.w no_hw',
  'ldr r6,=0x5f9a2000','ldr.w r2,[r6,#0x540]',
  'ldr.w r0,[r6,#0x200]','cmp r0,#1','bne core_ineligible',
  'ldr.w r0,[r6,#0x304]','cmp.w r0,#0x10000','bne core_ineligible',
  'ldr.w r0,[r6,#0x54c]','cmp r0,#0','bne core_ineligible',
  'ldr.w r0,[r6,#0xcc]','cmp r0,#0','bne core_ineligible','ldr.w r0,[r6,#0x1cc]','cmp r0,#0','bne core_ineligible',
  # The mailbox writer cannot race here. No age is accepted on an odd/zero sequence.
  'ldr r0,[r4,#56]','cbz r0,warm','tst r0,#1','bne warm',
  # Limit to one correction per published SOF. A stopped TIMER can miss multiple publications.
  'ldr r1,[r4,#100]','subs r1,r0,r1','cmp r1,#2','bne stale','str r0,[r4,#100]',
  'ldr r12,=0x5f99c770','ldrd r0,r1,[r12]','ldr r12,[r4,#64]','orr.w r3,r1,r12','lsrs r3,#30','bne stale',
  'ldr r3,[r4,#60]','subs r0,r0,r3','sbc.w r1,r1,r12','lsls r1,#12','bne stale','cmp r0,#124','bhi stale',
  # Record coherent phase, then native timer capture uses only unused CC3; restore to zero.
  'str r0,[r4,#8]','ldr r1,[r4,#4]','adds r1,#1','str r1,[r4,#4]','movs r3,#3','b measure',
  'warm:','ldr r0,[r4,#24]','cbnz r0,stale','ldrb r0,[r4,#32]','cbz r0,stale','subs r0,#1','strb r0,[r4,#32]','b unlock',
  'stale:','movs r0,#0','movs r3,#1',
  'measure:','mov.w r12,#1','str.w r12,[r6,#0x4c]','ldr.w r1,[r6,#0x54c]','mov.w r12,#0','str.w r12,[r6,#0x54c]',
  f'bl #{core:#x}','cbz r0,unlock','cmp r0,r2','beq unlock','str.w r0,[r6,#0x540]','str r0,[r4,#16]',*inc(0),'b unlock',
  'core_ineligible:','movs r0,#0','movs r1,#60','movs r3,#0',f'bl #{core:#x}','b unlock',
  'no_hw:','movs r0,#0','str r0,[r4,#20]','movs r0,#6','str r0,[r4,#28]',
  'unlock:','.hword 0xf387,0x8810',
  'out:','msr apsr_nzcvq,r5','pop.w {r0-r7,r12,lr}',f'ldr r2,={b.image.u32(0xe06dd6c):#x}',f'ldr r1,={b.image.u32(0xe06dd70):#x}',f'b.w #{POST+4:#x}', '.ltorg'])
 b.branch(POST,period,'bounded native timer compare trial')
 # Any nonzero original rate request supersedes the controller, before stock writes its compare.
 RATE=0xe06de64;assert b.image.get(RATE,4).hex()=='88b10122'
 rate=b.code('native_rate_release71',[
  'cbz r0,zero','push {r0,r1,r4}',state,*tag,'bne keep','movs r0,#0','str r0,[r4,#20]','str r0,[r4,#24]','movs r0,#4','str r0,[r4,#28]',
  'keep:','pop {r0,r1,r4}','movs r2,#1',f'b.w #{RATE+4:#x}','zero:','bx lr','.ltorg'])
 b.branch(RATE,rate,'stock rate reconfiguration clears lease and debt')
 # Original USB IRQ bit 3 has already been acknowledged; preserve its DSTS.SOFFN store and flags.
 USB=0xe078374
 assert b.image.get(USB,4).hex()=='a2f86833'
 sof=b.code('sof_stamp69',[
  'strh.w r3,[r2,#0x368]','push.w {r0-r4,r12}','mrs r12,apsr',state,*tag,'bne done','ldrd r0,r1,[r4,#20]','orrs r0,r1','beq done',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne done',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne done',
  'ldr r0,[r4,#56]','adds r0,#1','orr r0,r0,#1','str r0,[r4,#56]','dmb sy',
  'ldr r0,=0x5f99c770','ldrd r1,r2,[r0]','str r3,[r4,#68]',
  # A new SOF can hide a long pause if TIMER was also halted. Compare full 52-bit epochs.
  'ldr r0,[r4,#56]','cmp r0,#1','beq publish',
  'ldr r3,[r4,#64]','orr.w r0,r3,r2','lsrs r0,#30','bne gap',
  'ldr r0,[r4,#60]','subs r0,r1,r0','sbc.w r3,r2,r3',
  'lsls r3,#12','bne gap','subs r0,#63','cmp r0,#124','bls publish',
  'gap:','movs r0,#0','str r0,[r4,#20]','movs r0,#7','str r0,[r4,#28]',
  'publish:','strd r1,r2,[r4,#60]',
  *inc(36),'ldr r0,[r4,#56]','adds r0,#1','dmb sy','str r0,[r4,#56]',
  'done:','msr apsr_nzcvq,r12','pop.w {r0-r4,r12}',f'b.w #{USB+4:#x}', '.ltorg'])
 b.branch(USB,sof,'passive software SOF timestamp; no peripheral writes')
 # During an owned active lease only, classify and sample original movement SPI callbacks.
 SPI=0xe06d7dc;assert b.image.get(SPI,4).hex()=='11789847'
 phase=b.code('spi_phase72',[
  'ldr r5,[r4,#56]','cbz r5,bad','tst r5,#1','bne bad','dmb sy',
  'ldrd r1,r2,[r4,#60]','dmb sy','ldr r0,[r4,#56]','cmp r0,r5','bne bad',
  'orr.w r0,r2,r7','lsrs r0,#30','bne bad','subs.w r1,r6,r1','sbc.w r2,r7,r2','lsls r2,#12','bne bad','cmp r1,#124','bhi bad',
  'ldrh r0,[r4,#46]','cbz r0,min_set','ldrh r2,[r4,#42]','cmp r1,r2','bhs min_done',
  'min_set:','strh r1,[r4,#42]','min_done:','strh r1,[r4,#40]','ldrh r2,[r4,#44]','cmp r1,r2','it hi','strhhi r1,[r4,#44]',
  'ldrh r0,[r4,#46]','movw r1,#65535','cmp r0,r1','it lo','addlo r0,#1','strh r0,[r4,#46]','bx lr',
  'bad:',*inc(12),'bx lr','.ltorg'])
 observe=b.code('spi_sample72',[
  'push.w {r4-r8,lr}',state,'movs r0,#1','strb r0,[r4,#52]',clock,'ldrd r6,r7,[r5]',
  'push {r3,r12}',f'bl #{phase:#x}','pop {r3,r12}','movs r0,#0','strb r0,[r4,#52]',
  'ldr r0,[sp,#24]','ldr r1,[sp,#28]','ldr r2,[sp,#32]','blx r3',
  'pop.w {r4-r8,lr}','ldr r4,[sp,#12]','add sp,#16',f'b.w #{SPI+4:#x}', '.ltorg'])
 spi=b.code('spi_entry72',[
  f'ldr r1,={D+20:#x}','ldr r1,[r1]','cbnz r1,active','ldrb r1,[r2]','blx r3',f'b.w #{SPI+4:#x}',
  'active:','ldrb r1,[r2]','push {r0,r1,r2,r4}',state,*tag,'bne plain',
  'ldr r0,[r4,#20]','cmp r0,#0','beq plain','ldr r0,[r4,#24]','cmp r0,#0','beq plain',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne plain',
  'ldr r0,[sp]','ldr r2,=0x2fc0e815','cmp r0,r2','bne plain',
  'ldr r0,=0xe07eee1','cmp r3,r0','bne plain',
  'ldr r1,[sp,#4]','cmp r1,#6','beq candidate','cmp r1,#8','bne plain',
  'candidate:','ldr r0,=0x2300bb7c','ldr r0,[r0]','ldr r2,=0x2fc0e800','cmp r0,r2','bne plain','ldrb r0,[r0]','cmp r0,#0x16','bne plain',
  *inc(72),'tst r0,#63','bne plain',f'b.w #{observe:#x}',
  'plain:','pop {r0,r1,r2,r4}','blx r3',f'b.w #{SPI+4:#x}', '.ltorg'])
 b.branch(SPI,spi,'measure actual motion callback while lease is active')
 # Carry forward the W60/W61 fixed ring limits before using the reserved tail.
 guard=b.code('push_bounds',['subs r3,r2,#1','cmp r3,#11','bhi refuse','.hword 0xf3ef,0x8811','movs r3,#0x60','ldr.w pc,=0x23004c75','refuse:','ldr.w pc,=0x23004cbd','.ltorg'])
 M._veneer(b,0x23004c6c,guard,'32b3eff311886023','W60 radio queue length check')
 site=0x23004d42
 assert b.image.get(S.flash_source(site),28).hex()=='9ef80a101170e1780cfb01320b331cfb01313244927a314401f081fd'
 read=assemble(['ldrb.w r1,[lr,#0xa]','cmp r1,#11','bhi invalid','strb r1,[r2]','mov r2,r1','add.w r1,lr,#11','bl #0x23006860','movs r7,#1','b #0x23004d5e','invalid:','movs r7,#0'],site)
 assert len(read)<=28 and b.image.get(S.flash_source(0x23004d7a),2).hex()=='0120'
 b.edit(site,read+bytes.fromhex('00bf')*((28-len(read))//2),'W61 bounded read')
 b.edit(0x23004d7a,assemble('mov r0,r7',0x23004d7a),'W61 return false when invalid')


def build():
 f=T.IMAGES['mouse']
 assert sha(f.path)==f.sha256
 target=types.SimpleNamespace(NAME=T.NAME,STOCK=f.path,BASE=f.base,SP=f.initial_sp,RESET=f.reset_vector,SPAN=f.span,flash_source=S.flash_source,PROTECTED_SOURCES=tuple(x.path for x in T.IMAGES.values()))
 b=Builder(f.path,target=target)
 check_external_recipe_entries(b.image,target=S.RECIPES)
 for index,entry in enumerate((S.RECIPES.FLASH_RECIPES[:5]+S.RECIPES.FLASH_RECIPES[6:7])):
  pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
  assert pairs[262:]==bytes.fromhex('c000fe017f0740407f00' if index==5 else 'c000fe007f0740407f00') and all(x<128 for x in pairs[:262:2])
  # Keep stock prologue and final RMW / bank restore; only pack the first constant writes.
  start=entry+2;tail=start+66*8
  assert b.image.get(entry,2)==bytes.fromhex('13b5') and b.image.get(tail,6)==bytes.fromhex('0c217f20e5f7' if index==5 else ('0c217f20e6f7' if index>=3 else '0c217f20e7f7'))
  b.add_pool(start+40,tail)
  table=b.alloc('stock_pairs'+str(index),pairs[:132],4)
  loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
     f'ldr r2,={table+132:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
  assert len(loop)<=40
  b.edit(start,loop,'unchanged stock register sequence')
 # Sixth recipe includes an initial native RMW; leave all of it and its first
 # write intact. Trace confirms subsequent 65 constant writes reach 0xe0876b4.
 entry=S.RECIPES.FLASH_RECIPES[5]
 assert entry==0xe087486
 pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
 start,tail=0xe0874ac,0xe0876b4
 assert pairs[:4]==bytes.fromhex('c0007f07') and all(x<128 for x in pairs[4:134:2])
 assert b.image.get(start,8).hex()=='41214020e6f7f4fa' or b.image.get(start,4).hex()=='41214020'
 assert b.image.get(tail,6).hex()=='0c217f20e6f7'
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
 rows=list(Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(b.image.get(start,tail-start),start))
 assert rows[-1].address+rows[-1].size==tail and sum(i.mnemonic=='bl' for i in rows)==65
 assert all((i.mnemonic in ('movs','bl') and (i.mnemonic!='bl' or i.op_str==f'#{S.WRITE:#x}')) or (i.mnemonic=='mov' and i.op_str=='r1, r4') for i in rows)
 b.add_pool(start+40,tail)
 table=b.alloc('stock_pairs_rmw_tail',pairs[4:134],4)
 loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
     f'ldr r2,={table+130:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
 assert len(loop)<=40;b.edit(start,loop,'unchanged native post-RMW constant write sequence')
 install(b)


 # One nonce-bound query plus explicit ARM/STOP (no peripheral operations in HID command handler).
 active=e1.SAMPLE[e1.SAMPLE.index('active:'):]
 arm=b.code('arm71',[
  'mov r5,r0',f'ldr r7,={D:#x}','ldr r0,[r7,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne reject',
  '.hword 0xf3ef,0x8610','cpsid i','ldrd r0,r1,[r7,#20]','orrs r0,r1','bne busy',
  'movs r0,#0','str r0,[r7,#56]','str r0,[r7,#100]','str r0,[r7,#0]','str r0,[r7,#4]','str r0,[r7,#8]','str r0,[r7,#12]','str r0,[r7,#16]','str r0,[r7,#36]','str r0,[r7,#40]','str r0,[r7,#44]','str r0,[r7,#72]',
  'movs r0,#1','str r0,[r7,#28]','movs r0,#4','str r0,[r7,#32]','strb r5,[r7,#33]','str r3,[r7,#20]','.hword 0xf386,0x8810','movs r0,#1','bx lr',
  'busy:','.hword 0xf386,0x8810','reject:','movs r0,#0','bx lr','.ltorg'])
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}','ldrb r0,[r4,#7]',f'cmp r0,#{OP}','bne.w stock',
      'ldrb r5,[r4,#5]','cmp r5,#0x96','beq header','cmp r5,#0x16','bne.w stock',
      'header:','ldrb r0,[r4,#4]','cmp r0,#1','bne fail','ldrb r1,[r4,#6]','cmp r1,#0','bne fail','ldrh r6,[r4,#12]','ldrh r0,[r4,#2]','cmp.w r0,#0x800','beq local','subs r0,#2','cmp.w r0,#0x800','bne fail','cmp r5,#0x96','bne fail',f'movw r1,#{MAGIC+9}','subs r1,r6,r1','cmp r1,#2','bhi fail','local:',
      'ldr r0,[r4,#8]','cmp r0,#0','beq fail',
      'cmp r5,#0x96','bne control',f'movw r0,#{MAGIC+1}','cmp r6,r0','bne rf_query',
      f'bl #{b.symbols["stats"]:#x}','cmp r0,#1','bne fail','movs r2,#58','b finish',
      'rf_query:',f'movw r0,#{MAGIC+9}','subs r6,r6,r0','cmp r6,#2','bhi fail','cmp r6,#0','bne diag_query',f'ldr r7,={D:#x}','ldrh r0,[r7,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne fail',
      '.hword 0xf3ef,0x8610','cpsid i','movs r0,#0','movs r1,#0','strd r0,r1,[r4,#16]','.hword 0xf386,0x8810','movs r2,#18','b finish',
      'diag_query:','mov r2,r6',f'ldr r7,={D:#x}','ldrh r0,[r7,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne fail','.hword 0xf3ef,0x8610','cpsid i','cmp r2,#1','bne diag_two','ldrd r0,r1,[r7,#76]','b diag_copy','diag_two:','ldr r0,[r7,#96]','ldr r1,[r7,#108]','diag_copy:','strd r0,r1,[r4,#16]','.hword 0xf386,0x8810','movs r2,#18','b finish',
      'control:',f'movw r0,#{MAGIC+2}','subs r6,r6,r0','cmp r6,#6','bhi fail','cmp r6,#1','beq stop',
      'mov r0,r6','cmp r0,#4','it hi','movhi r0,#3','cmp r0,#0','it ne','subne r0,#1','lsls r0,#3','ldr r1,=0x5a57514b','lsrs r1,r0','uxtb r0,r1','movw r3,#16384','cmp r6,#5','blo arm_go','beq soak','ldr r3,=14400000','b arm_go','soak:','ldr r3,=240000','b arm_go',
      'stop:',f'ldr r7,={D:#x}','ldr r0,[r7,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne fail','movs r0,#0','str r0,[r7,#20]','b ack',
      'arm_go:',f'bl #{arm:#x}','cmp r0,#1','bne fail','ack:','movs r2,#10',
      'finish:',f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','strb r2,[r4,#3]','movs r0,#0xa0','b reply',
      'fail:','movs r0,#0','strb r0,[r4,#3]','movs r0,#0xa3',
      'reply:','strb r0,[r4]','pop.w {r0-r7,r12,pc}',
      'stock:','pop.w {r0-r7,r12,lr}','push.w {r4,r5,r6,r7,r8,lr}',f'b.w #{M.GROUP1+4:#x}','.ltorg']
 handler=b.code('read_only',ops)
 assert b.image.get(M.GROUP1,8)==bytes.fromhex('2de9f041ac4c6379')
 b.branch(M.GROUP1,handler,'W65 fixed GET only')
 from passive83 import install_loop
 install_loop(b,D,TAG)
 assert all(any(a<=p<z for a,z in protected()) for p in b.changes)
 return b,patched_image(b)
def packet(nonce=0x12345678,kind='stats'):
 cmd,magic={'stats':(0x96,MAGIC+1),'arm':(0x16,MAGIC+2),'arm75':(0x16,MAGIC+2),'stop':(0x16,MAGIC+3),'arm81':(0x16,MAGIC+4),'arm87':(0x16,MAGIC+5),'arm90':(0x16,MAGIC+6),'soak':(0x16,MAGIC+7),'play':(0x16,MAGIC+8),'rfstats':(0x96,MAGIC+9)}[kind]
 return bytes([0,0,0,8,1,cmd,0,OP])+struct.pack('<IH',nonce,magic)+bytes(50)
if __name__=='__main__':
 b,im=build();print(b.allocations)
 with Arm(im,layout=S.LAYOUT) as m:
  for a in (e1.GPIO,e1.GRTC&~4095):m.uc.mem_map(a,4096)
  for a in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\1')
  m.uc.mem_write(M.PACKET,packet());m.run(M.GROUP1)
  print(bytes(m.uc.mem_read(M.PACKET,64)).hex())








