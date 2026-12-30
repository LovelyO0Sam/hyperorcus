"""ORCUS ZERO W65. Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig.
Passive telemetry only. No capture setup.
"""
import sys,types,json,struct,tempfile
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import Builder,Arm,S,T,M,patched_image,assemble,ROOT,sha,Image
import phase_obs_firmware as e1
from superlamzu.patch import check_external_recipe_entries,recipe_events
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
OP=0x70
MAGIC=0x7047
SCHEMA=0x0146
META=[0x230074e4,0x230074e0,0x23006bec,0x2300db30,0x230074d0,0x230074d4,0x230074dc]
D=M.STATE
INIT=0xe0805ea
IRQ=0xe07b1d4
CC=0xe07b232
ALLOC=0xe07c270
TAG=0x7031
def protected():
 return [(S.flash_source(a),S.flash_source(a)+n) for a,n in ((0x23004c6c,8),(0x23004d42,28),(0x23004d7a,2))]+[(a+2,a+530) for a in S.RECIPES.FLASH_RECIPES[:3]]+[(a,a+4) for a in (M.GROUP1,INIT,IRQ,CC,ALLOC,S.WRITE,0xe06d7dc,0xe06dcfe)]
def install(b):
 assert D%4==0 and D+72<=M.QUEUE2+298 and D>=M.QUEUE2+106
 def patch(site,expected,name,ops):
  assert b.image.get(site,4).hex()==expected,(hex(site),b.image.get(site,4).hex())
  h=b.code(name,ops+['.ltorg'])
  (b.bl if site==INIT else b.branch)(site,h,name+' tap')
 state=f'ldr r4,={D:#x}'
 tag=['ldrh r0,[r4,#48]',f'movw r1,#{TAG}','cmp r0,r1']
 patch(INIT,'f3f7e7ff','init65',['push {r4,r5,r6,lr}','mov r4,r0','bl #0xe0745bc','cmp r4,#2','bne done',state,
 'movs r1,#0','str r1,[r4,#48]','movs r2,#72','clear:','subs r2,#4','str r1,[r4,r2]','bne clear',f'movw r1,#{TAG}','str r1,[r4,#48]','done:','pop {r4,r5,r6,pc}'])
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
 # Original IRQ's callback is executed only after END and BUSY checks.
 spi_site=0xe06d7dc
 assert b.image.get(spi_site,4).hex()=='11789847'
 # Sample software SOF age from a coherent mailbox, not a hardware-captured edge.
 pools=list(b.pools); a,z=pools.pop();assert z-a>=488;cut=z-128;b.pools=[(cut,z)]
 phase=b.code('phase_age69',[
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,bad',
  'ldr r5,[r4,#56]','cbz r5,bad','tst r5,#1','bne bad','dmb sy',
  'ldrd r1,r2,[r4,#60]','ldr r8,[r4,#68]','dmb sy','ldr r0,[r4,#56]','cmp r0,r5','bne bad',
  'orr.w r0,r2,r7','lsrs r0,#30','bne bad',
  'subs.w r1,r6,r1','sbc.w r2,r7,r2','lsls r2,#12','bne bad','cmp r1,#124','bhi bad',
  'ldr r0,[r4,#16]','cbz r0,min_set','ldrh r2,[r4,#10]','cmp r1,r2','bhs min_done',
  'min_set:','strh r1,[r4,#10]','min_done:','strh r1,[r4,#8]',
  'ldrh r2,[r4,#12]','cmp r1,r2','it hi','strhhi r1,[r4,#12]',*inc(16),
  'str r8,[r4,#40]','lsrs r1,#4','movs r0,#1','lsls r0,r1','ldr r1,[r4,#44]','orrs r1,r0','str r1,[r4,#44]','bx lr',
  'bad:','ldrh r0,[r4,#14]','movw r1,#65535','cmp r0,r1','it lo','addlo r0,#1','strh r0,[r4,#14]','bx lr','.ltorg'])
 b.pools=sorted(pools+[(a,cut)]+b.pools)
 observe=b.code('spi_end_sample',[
   'push.w {r4-r8,lr}',state,'movs r0,#1','strb r0,[r4,#52]',clock,'ldrd r6,r7,[r5]',
   'push {r3,r12}',f'bl #{phase:#x}','pop {r3,r12}',*inc(4),'strd r6,r7,[r4,#20]',
   'movs r0,#0','strb r0,[r4,#52]',
   'ldr r0,[sp,#24]','ldr r1,[sp,#28]','ldr r2,[sp,#32]','blx r3',
   'pop.w {r4-r8,lr}','ldr r4,[sp,#12]','add sp,#16',f'b.w #{spi_site+4:#x}', '.ltorg'])
 entry=b.code('spi_end_entry',['ldrb r1,[r2]','push {r0,r1,r2,r4}',state,*tag,'bne plain',
  f'ldr r0,={e1.SENSOR_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne plain',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne plain',
  *inc(0),
  # Reject unknown DMA pointers and callbacks without dereferencing them.
  'ldr r0,[sp]','ldr r2,=0x2fc0e815','cmp r0,r2','bne plain',
  'ldr r0,=0xe07eee1','cmp r3,r0','bne plain',
  'ldr r1,[sp,#4]','cmp r1,#6','beq candidate','cmp r1,#8','bne plain',
  'candidate:','ldr r0,=0x2300bb7c','ldr r0,[r0]','ldr r2,=0x2fc0e800','cmp r0,r2','bne plain',
  'ldrb r0,[r0]','cmp r0,#0x16','bne plain','cmp r1,#6','bne eight',
  *inc(28),'b motion_count','eight:',*inc(32),'motion_count:',
  'ldr r0,[r4,#28]','ldr r2,[r4,#32]','adds r0,r2','tst r0,#63','bne plain',f'b.w #{observe:#x}',
  'plain:','pop {r0,r1,r2,r4}','blx r3',f'b.w #{spi_site+4:#x}', '.ltorg'])
 b.branch(spi_site,entry,'native SPI callback sparse profiling')
 # Original TIMER130 COMPARE0 IRQ has already verified EVENTS_COMPARE0==1.
 # Replay the original event-clear store before passively tagging a launch opportunity.
 TIMER_EDGE=0xe06dcfe
 assert b.image.get(TIMER_EDGE,4).hex()=='c3f84051'
 timer=b.code('timer_stamp70',[
  'str.w r5,[r3,#0x140]','push.w {r0-r4,r12}','mrs r12,apsr',state,*tag,'bne done',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#0','bne invalid',
  f'ldr r0,={e1.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne invalid',
  'ldr r0,=0x2300e1f1','ldrb r0,[r0]','cmp r0,#0','bne invalid',
  'ldr r0,[r4,#56]','adds r0,#1','orr r0,r0,#1','str r0,[r4,#56]','dmb sy',
  'ldr r0,=0x5f99c770','ldrd r1,r2,[r0]','strd r1,r2,[r4,#60]',
  *inc(36),'str r0,[r4,#68]','ldr r0,[r4,#56]','adds r0,#1','dmb sy','str r0,[r4,#56]','b done',
  'invalid:','movs r0,#0','str r0,[r4,#56]',
  'done:','msr apsr_nzcvq,r12','pop.w {r0-r4,r12}',f'b.w #{TIMER_EDGE+4:#x}', '.ltorg'])
 b.branch(TIMER_EDGE,timer,'passive stock timer IRQ timestamp')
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
 for index,entry in enumerate(S.RECIPES.FLASH_RECIPES[:3]):
  pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
  assert pairs[262:]==bytes.fromhex('c000fe007f0740407f00') and all(x<128 for x in pairs[:262:2])
  # Keep stock prologue and final RMW / bank restore; only pack the first constant writes.
  start=entry+2;tail=start+66*8
  assert b.image.get(entry,2)==bytes.fromhex('13b5') and b.image.get(tail,6)==bytes.fromhex('0c217f20e7f7')
  b.add_pool(start+40,tail)
  table=b.alloc('stock_pairs'+str(index),pairs[:132],4)
  loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
     f'ldr r2,={table+132:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
  assert len(loop)<=40
  b.edit(start,loop,'unchanged stock register sequence')
 install(b)
 # E1 SYSCOUNTER read bracket, E2/E3 fixed software metadata. Invalid GET returns A3.
 active=e1.SAMPLE[e1.SAMPLE.index('active:'):]
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}','ldrb r0,[r4,#5]','cmp r0,#0x96','bne.w stock',
      'ldrb r0,[r4,#7]',f'cmp r0,#{OP}','bne.w stock','ldrb r0,[r4,#4]','cmp r0,#1','bne.w fail',
      'ldrb r0,[r4,#2]','ldrb r1,[r4,#6]','orrs r0,r1','bne.w fail',
      'ldrb r0,[r4,#3]','cmp r0,#8','bne.w fail','ldr r0,[r4,#8]','cmp r0,#0','beq.w fail',
      'ldrh r0,[r4,#12]',f'movw r1,#{MAGIC}','subs r0,r1','cmp r0,#1','bhi.w fail','mov r5,r0',
      'bl active','cmp r0,#1','bne.w fail',
      'cmp r5,#0','beq primary',f'bl #{b.symbols["stats"]:#x}','cmp r0,#1','bne.w fail','b finish','primary:',f'ldr r7,={e1.GRTC:#x}','ldrd r2,r3,[r7]',f'tst.w r3,#{e1.FLAGS:#x}','bne.w fail',
      f'ldr r6,={e1.GPIO:#x}','ldr r5,[r6,#12]','ubfx r5,r5,#8,#1','ldrd r0,r1,[r7]',
      f'tst.w r1,#{e1.FLAGS:#x}','bne.w fail','ubfx r3,r3,#0,#20','ubfx r1,r1,#0,#20',
      'subs r7,r0,r2','sbcs.w r12,r1,r3','lsls.w r12,r12,#12','bne.w fail','cmp r7,#8','bhi.w fail',
      'orr.w r3,r3,r5,lsl #20','strd r2,r3,[r4,#16]','str r0,[r4,#24]',
      'ldr r0,[r6,#16]','str r0,[r4,#28]','ldr r0,[r6,#160]','str r0,[r4,#32]']
 for i,addr in enumerate(META):
  ops+=[f'ldr r5,={addr:#x}']
  ops+=['ldrh r0,[r5]','ldrb.w r1,[r5,#140]','orr.w r0,r0,r1,lsl #16'] if i==3 else ['ldr r0,[r5]']
  ops+=[f'str r0,[r4,#{36+4*i}]']
 ops+=['finish:','bl active','cmp r0,#1','bne fail',f'movw r0,#{SCHEMA}','strh r0,[r4,#14]',
       'movs r0,#58','strb r0,[r4,#3]','movs r0,#0xa0','b reply',
       'fail:','movs r0,#0','strb r0,[r4,#3]','movs r0,#0xa3',
       'reply:','strb r0,[r4]','pop.w {r0-r7,r12,pc}',
       'stock:','pop.w {r0-r7,r12,lr}','push.w {r4,r5,r6,r7,r8,lr}',f'b.w #{M.GROUP1+4:#x}',*active]
 handler=b.code('read_only',ops)
 assert b.image.get(M.GROUP1,8)==bytes.fromhex('2de9f041ac4c6379')
 b.branch(M.GROUP1,handler,'W65 fixed GET only')
 assert all(any(a<=p<z for a,z in protected()) for p in b.changes)
 return b,patched_image(b)
def packet(nonce=0x12345678):
 return bytes([0,0,0,8,1,0x96,0,OP])+struct.pack('<IH',nonce,MAGIC)+bytes(50)
if __name__=='__main__':
 b,im=build();print(b.allocations)
 with Arm(im,layout=S.LAYOUT) as m:
  for a in (e1.GPIO,e1.GRTC&~4095):m.uc.mem_map(a,4096)
  for a in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\1')
  m.uc.mem_write(M.PACKET,packet());m.run(M.GROUP1)
  print(bytes(m.uc.mem_read(M.PACKET,64)).hex())

