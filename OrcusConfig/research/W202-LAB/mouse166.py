"""ORCUS ZERO W166 offline candidate. Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig.
W166 identity and sync on distinct commands. Private motion queue paths, unchanged shared kernel and SPI launch.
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
SCHEMA=0x0166
META=[0x230074e4,0x230074e0,0x23006bec,0x2300db30,0x230074d0,0x230074d4,0x230074dc]
def build():
 sys.path.insert(0,str(LAB))
 import firmware87
 return firmware87.build()
def integrate(b,sync_handler):
 # Pack the remaining constant writes only in recipes with a verified original tail.
 old=set(b.changes)
 allowed=set()
 recipe_tables={}
 for entry in S.RECIPES.FLASH_RECIPES[:3]:
  pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
  start=entry+2+66*8;tail=entry+2+130*8+2
  assert b.image.get(tail,4).hex()=='9c217920'
  allowed.update(range(start,tail))
  b.add_pool(start+40,tail)
  key=bytes(pairs[132:260])
  if key in recipe_tables: table=recipe_tables[key]
  else:
   table=b.alloc('tail'+hex(entry),pairs[132:260],4);recipe_tables[key]=table
  loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
    f'ldr r2,={table+128:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
  assert len(loop)<=40
  b.edit(start,loop,'recipe tail')
 # E1 SYSCOUNTER read bracket, E2/E3 fixed software metadata. Invalid GET returns A3.
 active=e1.SAMPLE[e1.SAMPLE.index('active:'):]
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}','ldrb r0,[r4,#5]','cmp r0,#0x96','bne.w stock',
      'ldrb r0,[r4,#7]',f'cmp r0,#{OP}','bne.w stock','ldrb r0,[r4,#4]','cmp r0,#1','bne.w fail',
      'ldrb r0,[r4,#2]','ldrb r1,[r4,#6]','orrs r0,r1','bne.w fail',
      'ldrb r0,[r4,#3]','cmp r0,#8','bne.w fail','ldr r0,[r4,#8]','cmp r0,#0','beq.w fail',
      'ldrh r0,[r4,#12]',f'movw r1,#{MAGIC}','subs r5,r0,r1','cmp r5,#0','bne.w fail',
      'bl active','cmp r0,#1','bne.w fail',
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
       'stock:','pop.w {r0-r7,r12,lr}',f'b.w #{sync_handler:#x}',*active,
      '.ltorg']
 print(len(assemble(ops,b.pools[0][0])),b.pools,file=sys.stderr)
 handler=b.code('identity161',ops)
 # Shared queue enqueue site only. Preserve forward byte access including overlaps.
 site=0xe06e9f2
 assert b.image.get(site,4).hex()=='19f003fe'
 code=['cmp r2,#16','beq exact','b.w #0xe0885fc','exact:']
 for j in range(16):
  code.extend([f'ldrb r3,[r1,#{j}]',f'strb r3,[r0,#{j}]'])
 code.extend(['adds r1,#16','mov r2,r1','add.w r3,r0,#15','cmp r1,r2','bx lr'])
 from capstone import Cs as Dis,CS_ARCH_ARM as AA,CS_MODE_THUMB as TT
 CsLocal=lambda:Dis(AA,TT)
 import phase_motion_queue_candidate as q
 from fifo import patch
 b.pools.sort(key=lambda s:s[0]-s[1])
 extra=patch(b,q)

 fast=b.code('forward16',code)
 assert [(i.mnemonic,i.op_str) for i in CsLocal().disasm(assemble(code,fast)[:8],fast)]==[('cmp','r2, #0x10'),('beq',f'#{fast+8:#x}'),('b.w','#0xe0885fc')]
 b.edit(site,assemble([f'bl #{fast:#x}'],site),'16-byte forward queue copy, byte access order preserved')
 assert b.image.get(M.GROUP1,8)==bytes.fromhex('2de9f041ac4c6379')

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
  b.edit(loc,raw,'W166 original private button/auxiliary record initialization')
 # Preserve both queue index reads and both length reads. Derive source from
 # the second slot base. Return directly after invoking the W127 byte copier.
 peek=0x23002dc0
 flash=S.flash_source(peek)
 assert flash==0x0e08b6d8
 assert b.image.get(flash,72).hex()=='38b503460846d1b14ff4207253430d4de9184a78a2b91922cc7802fb04342c44247b00f8024bc97802fb01340e3312fb01312c44227b294403f032fd012038bd0020fce7bcbb0023'
 assert b.image.u32(S.flash_source(0x23006864))==0xe0885fd
 body=assemble(['add r4,r5','ldrb r2,[r4,#12]','add.w r1,r4,#14','ldr r3,[pc,#4]','blx r3','movs r0,#1','pop {r3,r4,r5,pc}',f'.word {fast|1}','movs r0,#0','pop {r3,r4,r5,pc}'],peek+44)
 assert len(body)==24 and body[16:20]==struct.pack('<I',fast|1)
 # Null destination still returns zero, with original stack restored.
 null=assemble(['cbz r1,#0x23002dfa'],peek+6)
 assert len(null)==2 and next(d.disasm(null,peek+6)).op_str=='r1, #0x23002dfa'
 b.edit(flash+6,null,'peek null exit')
 b.edit(flash+44,body,'W166 reuse verified forward16 in queue peek')
 # W167: new allocations also reuse pools freed by omitted wireless feedback code.
 # Two additional recipe tails. Keep the preexisting allocations fixed.
 for entry in S.RECIPES.FLASH_RECIPES[3:5]+S.RECIPES.FLASH_RECIPES[6:7]:
  pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
  start=entry+2+66*8;tail=entry+1044
  assert b.image.get(tail,4).hex()=='9c217920' and all(v<128 for v in pairs[132:260:2])
  b.add_pool(start+40,tail)
  key=bytes(pairs[132:260])
  if key in recipe_tables: table=recipe_tables[key]
  else:
   table=b.alloc('extended'+hex(entry),pairs[132:260],4);recipe_tables[key]=table
  loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
     f'ldr r2,={table+128:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
  assert len(loop)<=40
  b.edit(start,loop,'recipe tail watchdog')
 from watchdog import install
 install(b)
 # W167: replace the W166 route/bus snapshot with the extended hardware pages.
 # W167: clear the recovery-suppression byte at every fresh motion SPI start.
 tramp=b.code('spi_start_clear',['ldr r3,=0x23024000','movs r12,#0','strb.w r12,[r3,#0x20]',
   'push.w {r3,r4,r5,r6,r7,r8,sb,lr}','b.w #0xe06dc38','.ltorg'])
 b.branch(0xe06dc34,tramp,'W167 clear recovery flag on new SPI start')
 # Retain W201 table layout. Compact only the remaining 64 literal
 # register writes after the sixth recipe's original RMW.
 start=0xe0876b4
 tail=start+64*8
 assert b.image.get(tail,4).hex()=='9c217920'
 pairs=recipe_events(b.image,0xe087486,target=S.RECIPES,runner=S.run)
 assert all(x<128 for x in pairs[134:262:2])
 table=start+40
 loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
     f'ldr r2,={table+128:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
 assert len(loop)<=40
 b.edit(start,loop,'sixth recipe constant writes')
 b.edit(table,pairs[134:262],'sixth recipe data')
 b.add_pool(table+128,tail)
 b.pools.append(b.pools.pop(b.pools.index((table+128,tail))))
 from hw167 import install_hw
 install_hw(b,handler,handler,active,None)
 image=patched_image(b)
 return b,image
def packet(nonce=0x12345678,page=0):
 return bytes([0,0,0,8,1,0x96,0,OP])+struct.pack('<IH',nonce,MAGIC+page)+bytes(50)
if __name__=='__main__':
 b,im=build();b.write(LAB/"W188.hex")
 with Arm(im,layout=S.LAYOUT) as m:
  for a in (e1.GPIO,e1.GRTC&~4095):m.uc.mem_map(a,4096)
  for a in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\1')
  m.uc.mem_write(M.PACKET,packet());m.run(M.GROUP1)
  print(bytes(m.uc.mem_read(M.PACKET,64)).hex())





