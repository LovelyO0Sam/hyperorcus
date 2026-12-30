"""ORCUS ZERO W131 offline candidate. Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig.
One nonce-bound diagnostic GET. No IRQ, SPI hook, experiment state or capture task.
"""
import sys,types,json,struct,tempfile
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import Builder,Arm,S,T,M,patched_image,assemble,ROOT,sha,Image
import phase_obs_firmware as e1
from superlamzu.patch import check_external_recipe_entries,recipe_events
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
OP=0x7a
MAGIC=0x7f4a
SCHEMA=0x0131
META=[0x230074e4,0x230074e0,0x23006bec,0x2300db30,0x230074d0,0x230074d4,0x230074dc]
def build():
 f=T.IMAGES['mouse']
 assert sha(f.path)==f.sha256
 target=types.SimpleNamespace(NAME=T.NAME,STOCK=f.path,BASE=f.base,SP=f.initial_sp,RESET=f.reset_vector,SPAN=f.span,flash_source=S.flash_source,PROTECTED_SOURCES=tuple(x.path for x in T.IMAGES.values()))
 b=Builder(f.path,target=target)
 check_external_recipe_entries(b.image,target=S.RECIPES)
 entry=S.RECIPES.FLASH_RECIPES[0]
 pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
 assert pairs[262:]==bytes.fromhex('c000fe007f0740407f00') and all(x<128 for x in pairs[:262:2])
 # Keep stock prologue and final RMW / bank restore; only pack the first constant writes.
 start=entry+2;tail=start+130*8+2
 assert b.image.get(entry,2)==bytes.fromhex('13b5') and b.image.get(tail,8)==bytes.fromhex('9c217920e7f7e9fb')
 b.add_pool(start+40,tail)
 table=b.alloc('stock_pairs',pairs[:260],4)
 loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
    f'ldr r2,={table+260:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
 assert len(loop)<=40
 b.edit(start,loop,'unchanged stock register sequence')
 # E1 SYSCOUNTER read bracket, E2/E3 fixed software metadata. Invalid GET returns A3.
 active=e1.SAMPLE[e1.SAMPLE.index('active:'):]
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}','ldrb r0,[r4,#5]','cmp r0,#0x96','bne.w stock',
      'ldrb r0,[r4,#7]',f'cmp r0,#{OP}','bne.w stock','ldrb r0,[r4,#4]','cmp r0,#1','bne.w fail',
      'ldrb r0,[r4,#2]','ldrb r1,[r4,#6]','orrs r0,r1','bne.w fail',
      'ldrb r0,[r4,#3]','cmp r0,#8','bne.w fail','ldr r0,[r4,#8]','cmp r0,#0','beq.w fail',
      'ldrh r0,[r4,#12]',f'movw r1,#{MAGIC}','subs r5,r0,r1','cmp r5,#2','bhi.w fail',
      'bl active','cmp r0,#1','bne.w fail',
      'cmp r5,#0','beq.w primary','cmp r5,#2','beq.w samples',
      # Refuse even the fixed readback if the stock route cannot be identified.
      'bl owned','cmp r0,#1','bne.w fail',
      'ldr r6,=0x5f922504','ldr r0,[r6]','str r0,[r4,#16]',
      'ldr r6,=0x5f9b1504','ldr r0,[r6]','str r0,[r4,#20]',
      'ldr r6,=0x5f9b21c8','ldr r0,[r6]','str r0,[r4,#24]',
      'ldr r6,=0x5f934094','ldr r0,[r6]','str r0,[r4,#28]',
      'ldr r6,=0x5f934524','ldr r0,[r6]','str r0,[r4,#32]','ldr r0,[r6,#4]','str r0,[r4,#36]','ldr r0,[r6,#8]','str r0,[r4,#40]',
      'ldr r6,=0x2300ddd8','ldmia r6!,{r0-r2}','str r0,[r4,#44]','str r1,[r4,#48]','str r2,[r4,#52]',
      'ldr r6,=0x2300db5e','ldrh r0,[r6]','str r0,[r4,#56]',
      'ldr r6,=0x2300f377','ldrb r0,[r6]','ldrb r1,[r6,#1]','orr.w r0,r0,r1,lsl #8','str r0,[r4,#60]',
      'bl owned','cmp r0,#1','bne.w fail','b finish',
      # Short unprivileged sampling window. No waits, interrupts remain untouched.
      'samples:',f'ldr r6,={e1.GPIO+12:#x}',f'ldr r7,={e1.GRTC:#x}','movs r5,#16',
      'sample:','ldrd r0,r1,[r7]',f'tst.w r1,#{e1.FLAGS:#x}','bne.w fail','ldr r2,[r6]','mov r12,r1','ldrd r1,r3,[r7]',
      f'tst.w r3,#{e1.FLAGS:#x}','bne.w fail','subs r1,r1,r0','sbcs.w r3,r3,r12','lsls r3,#12','bne.w sample_bad_delta','cmp r1,#8','bhi.w sample_bad_width',
      'ubfx r2,r2,#8,#1','lsls r0,r0,#5','orr.w r0,r0,r1,lsl #1','orrs r0,r2',
      'sample_store:','str r0,[r4,r5]','adds r5,#4','cmp r5,#64','blo sample','b finish',
      'sample_bad_width:','movs r0,#30','b sample_store','sample_bad_delta:','movs r0,#62','b sample_store',
      'primary:',f'ldr r7,={e1.GRTC:#x}','ldrd r2,r3,[r7]',f'tst.w r3,#{e1.FLAGS:#x}','bne.w fail',
      f'ldr r6,={e1.GPIO:#x}','ldr r5,[r6,#12]','ubfx r5,r5,#8,#1','ldrd r0,r1,[r7]',
      f'tst.w r1,#{e1.FLAGS:#x}','bne.w fail','ubfx r3,r3,#0,#20','ubfx r1,r1,#0,#20',
      'subs r7,r0,r2','sbcs.w r12,r1,r3','lsls.w r12,r12,#12','bne.w fail','cmp r7,#8','bhi.w fail',
      'orr.w r3,r3,r5,lsl #20','strd r2,r3,[r4,#16]','str r0,[r4,#24]',
      'ldr r0,[r6,#16]','str r0,[r4,#28]','ldr r0,[r6,#160]','str r0,[r4,#32]']
 ops+=['ldr r5,=0x230074d0','ldr r0,[r5,#20]','ldr r1,[r5,#16]','ldr r2,=0x23006bec','ldr r2,[r2]',
       'str r0,[r4,#36]','str r1,[r4,#40]','str r2,[r4,#44]','ldr r6,=0x2300db30',
       'ldrh r0,[r6]','ldrb.w r1,[r6,#140]','orr.w r0,r0,r1,lsl #16','str r0,[r4,#48]',
       'ldr r0,[r5]','ldr r1,[r5,#4]','ldr r2,[r5,#12]','str r0,[r4,#52]','str r1,[r4,#56]','str r2,[r4,#60]']
 ops+=['finish:','bl active','cmp r0,#1','bne.w fail',f'movw r0,#{SCHEMA}','strh r0,[r4,#14]',
       'movs r0,#58','strb r0,[r4,#3]','movs r0,#0xa0','b reply',
       'fail:','movs r0,#0','strb r0,[r4,#3]','movs r0,#0xa3',
       'reply:','strb r0,[r4]','pop.w {r0-r7,r12,pc}',
       'stock:','pop.w {r0-r7,r12,lr}','push.w {r4,r5,r6,r7,r8,lr}',f'b.w #{M.GROUP1+4:#x}',*active,
      'owned:','ldr r6,=0x230074d0','ldr r0,[r6]','cmp r0,#31','bne refuse',
      'ldr r0,[r6,#4]','ldr r1,=0x7fffffff','cmp r0,r1','bne refuse',
      'ldr r0,[r6,#12]','cmp r0,#9','bne refuse','ldr r0,[r6,#20]','cmp r0,#251','bne refuse',
      'ldr r6,=0x2300ddd8','ldmia r6!,{r0-r2}','ldr r3,=0xe089dd4','cmp r0,r3','bne refuse',
      'subs r3,#48','cmp r1,r3','bne refuse','ldr r3,=0xffff02','cmp r2,r3','bne refuse',
      'ldr r6,=0x2300db5e','ldrh r0,[r6]','lsrs r0,#13','cmp r0,#5','bne refuse',
      'ldr r6,=0x2300dbb8','ldr r0,[r6]','ldr r1,=0x00420048','cmp r0,r1','bne refuse',
      'movs r0,#1','bx lr','refuse:','movs r0,#0','bx lr','.ltorg']
 print(len(assemble(ops,b.pools[0][0])),b.pools,file=sys.stderr)
 handler=b.code('read_only',ops)
 # Shared queue enqueue site only. Preserve forward byte access including overlaps.
 site=0xe06e9f2
 assert b.image.get(site,4).hex()=='19f003fe'
 code=['cmp r2,#16','beq exact','b.w #0xe0885fc','exact:']
 for j in range(16):
  code.extend([f'ldrb r3,[r1,#{j}]',f'strb r3,[r0,#{j}]'])
 code.extend(['adds r1,#16','mov r2,r1','add.w r3,r0,#15','cmp r1,r2','bx lr'])
 from capstone import Cs as Dis,CS_ARCH_ARM as AA,CS_MODE_THUMB as TT
 CsLocal=lambda:Dis(AA,TT)
 fast=b.code('forward16',code)
 assert [(i.mnemonic,i.op_str) for i in CsLocal().disasm(assemble(code,fast)[:8],fast)]==[('cmp','r2, #0x10'),('beq',f'#{fast+8:#x}'),('b.w','#0xe0885fc')]
 b.edit(site,assemble([f'bl #{fast:#x}'],site),'16-byte forward queue copy, byte access order preserved')
 assert b.image.get(M.GROUP1,8)==bytes.fromhex('2de9f041ac4c6379')
 b.branch(M.GROUP1,handler,'W131 versioned fixed GET')
 # Inline the exact stock acquire-load instruction at two pre-CS callsites.
 # No relaxed load, no change to the generic helper, no extra flash area.
 # LR has already been saved by the function prologue; all exits POP {...,pc}.
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 helper=0x0e080468
 inline=b.image.get(helper,4)
 assert [(i.mnemonic,i.op_str) for i in d.disasm(b.image.get(helper,6),helper)]==[('lda','r0, [r0]'),('bx','lr')]
 for p in (0x0e06dc3e,0x0e06dc5c):
  assert [(i.mnemonic,i.op_str) for i in d.disasm(b.image.get(p,4),p)]==[('bl',f'#{helper:#x}')]
  b.edit(p,inline,'pre-CS acquire load inlined; memory ordering unchanged')
 # Native ordinary USB producer type 3 uses an ABI-aligned 16-byte private
 # stack record. The original memset clears sp+1..sp+15 then overwrites sp+0
 # immediately; these four aligned stores clear the whole local record.
 # No published/shared memory is written earlier; preserve CMP's NZCV.
 u=0x23002af4
 f=S.flash_source(u)
 assert f==0x0e08b40c and b.image.get(f,12).hex()=='0f2200210df1010003f03cff'
 assert b.image.get(S.flash_source(0x23006978),8).hex()=='5ff800f04b86080e'
 assert b.image.get(f+12,6).hex()=='03238df80030'
 raw=assemble(['movs r3,#0','str r3,[sp]','str r3,[sp,#4]','str r3,[sp,#8]','str r3,[sp,#12]','cmp r3,r3'],u)
 assert len(raw)==12
 b.edit(f,raw,'ordinary HID record: aligned private stack initialization')
 # Same proven private 16-byte stack initializer; type byte is overwritten
 # by stock code before publish in both paths. No queue or ownership change.
 aux={0x23002a58:(0x0e08b370,'0f2200210df1010003f08aff'),0x23002ac6:(0x0e08b3de,'0f2200210df1010003f053ff')}
 assert raw.hex()=='002300930193029303939b42'
 for rt,(loc,before) in aux.items():
  assert S.flash_source(rt)==loc and b.image.get(loc,12).hex()==before
  b.edit(loc,raw,'W131 original private button/auxiliary record initialization')
 # Blocking k_msgq_get may return a cancellation/error, notably when a
 # publisher purges the queue; return to wait instead of stale motion callback.
 # Preserve stock 8x4 queue, worker stack and callback pointer/global sample.
 # r4 is no longer a cached sample address in the private non-returning
 # worker; it remains ABI callee-saved. Callback takes the same r0 pointer.
 import phase_motion_queue_candidate as q
 assert b.image.get(q.THREAD,q.THREAD_END-q.THREAD)==q.OLD_THREAD
 assert tuple(b.image.u32(x) for x in (q.THREAD_END,q.THREAD_END+4,q.THREAD_END+8))==(q.Q,q.CALLBACK,q.SAMPLE)
 payload=assemble(['push {r0,r1,r4,r5,r6,lr}','ldr r6,[pc,#0x20]','ldr r5,[pc,#0x20]','wait:',
    'mov.w r3,#-1','mov r2,r3','mov r0,r6','add r1,sp,#4','bl #0xe07d494',
    'cmp r0,#0','bne wait','ldr r3,[r5]','cmp r3,#0','beq wait',
    'ldr r0,[pc,#12]','blx r3','b wait'],q.THREAD)
 assert len(payload)==q.THREAD_END-q.THREAD and payload.hex()=='73b5084e084d4ff0ff331a46304601a9fef78efa0028f6d12b68002bf3d003489847f0e7'
 b.edit(q.THREAD,payload,'motion worker ignores failed native queue get')
 # Preserve both queue index reads and both length reads. Derive source from
 # the second slot base. Return directly after invoking the W127 byte copier.
 peek=0x23002dc0
 flash=S.flash_source(peek)
 assert flash==0x0e08b6d8 and fast==0x0e086288
 assert b.image.get(flash,72).hex()=='38b503460846d1b14ff4207253430d4de9184a78a2b91922cc7802fb04342c44247b00f8024bc97802fb01340e3312fb01312c44227b294403f032fd012038bd0020fce7bcbb0023'
 assert b.image.u32(S.flash_source(0x23006864))==0xe0885fd
 body=assemble(['add r4,r5','ldrb r2,[r4,#12]','add.w r1,r4,#14','ldr r3,[pc,#4]','blx r3','movs r0,#1','pop {r3,r4,r5,pc}',f'.word {fast|1}','movs r0,#0','pop {r3,r4,r5,pc}'],peek+44)
 assert len(body)==24 and body[16:20]==struct.pack('<I',fast|1)
 # Null destination still returns zero, with original stack restored.
 null=assemble(['cbz r1,#0x23002dfa'],peek+6)
 assert len(null)==2 and next(d.disasm(null,peek+6)).op_str=='r1, #0x23002dfa'
 b.edit(flash+6,null,'peek null exit')
 b.edit(flash+44,body,'W131 reuse verified forward16 in queue peek')
 assert all(flash<=p<flash+68 or site<=p<site+4 or start<=p<tail or M.GROUP1<=p<M.GROUP1+4 or 0xe06dc3e<=p<0xe06dc42 or 0xe06dc5c<=p<0xe06dc60 or f<=p<f+12 or any(loc<=p<loc+12 for loc,_ in aux.values()) or q.THREAD<=p<q.THREAD_END for p in b.changes)
 return b,patched_image(b)
def packet(nonce=0x12345678,page=0):
 return bytes([0,0,0,8,1,0x96,0,OP])+struct.pack('<IH',nonce,MAGIC+page)+bytes(50)
if __name__=='__main__':
 b,im=build();print(b.allocations)
 with Arm(im,layout=S.LAYOUT) as m:
  for a in (e1.GPIO,e1.GRTC&~4095):m.uc.mem_map(a,4096)
  for a in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\1')
  m.uc.mem_write(M.PACKET,packet());m.run(M.GROUP1)
  print(bytes(m.uc.mem_read(M.PACKET,64)).hex())





