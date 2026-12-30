"""ORCUS ZERO W106. Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig.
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
MAGIC=0x7e47
SCHEMA=0x0106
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
 start=entry+2;tail=start+66*8
 assert b.image.get(entry,2)==bytes.fromhex('13b5') and b.image.get(tail,6)==bytes.fromhex('0c217f20e7f7')
 b.add_pool(start+40,tail)
 table=b.alloc('stock_pairs',pairs[:132],4)
 loop=assemble([f'ldr r4,={table:#x}','again:','ldrb r0,[r4],#1','ldrb r1,[r4],#1',f'bl #{S.WRITE:#x}',
    f'ldr r2,={table+132:#x}','cmp r4,r2','bne again','movs r4,#0',f'b.w #{tail:#x}','.ltorg'],start)
 assert len(loop)<=40
 b.edit(start,loop,'unchanged stock register sequence')
 # E1 SYSCOUNTER read bracket, E2/E3 fixed software metadata. Invalid GET returns A3.
 active=e1.SAMPLE[e1.SAMPLE.index('active:'):]
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}','ldrb r0,[r4,#5]','cmp r0,#0x96','bne.w stock',
      'ldrb r0,[r4,#7]',f'cmp r0,#{OP}','bne.w stock','ldrb r0,[r4,#4]','cmp r0,#1','bne fail',
      'ldrb r0,[r4,#2]','ldrb r1,[r4,#6]','orrs r0,r1','bne fail',
      'ldrb r0,[r4,#3]','cmp r0,#8','bne fail','ldr r0,[r4,#8]','cmp r0,#0','beq fail',
      'ldrh r0,[r4,#12]',f'movw r1,#{MAGIC}','subs r5,r0,r1','cmp r5,#1','bhi fail',
      'bl active','cmp r0,#1','bne fail',
      'cbz r5,primary','add.w r5,r4,#16','ldr r6,=0x2300ddd8','ldmia r6!,{r0-r2}','stmia r5!,{r0-r2}','ldr r6,=0x2300dbac','ldmia r6!,{r0-r3}','stmia r5!,{r0-r3}','ldr r6,=0x23006c30','ldmia r6!,{r0-r3}','stmia r5!,{r0-r3}','ldr r6,=0x2300f377','ldrb r0,[r6]','ldrb r1,[r6,#1]','orr.w r0,r0,r1,lsl #8','str r0,[r5]','b finish','primary:',f'ldr r7,={e1.GRTC:#x}','ldrd r2,r3,[r7]',f'tst.w r3,#{e1.FLAGS:#x}','bne fail',
      f'ldr r6,={e1.GPIO:#x}','ldr r5,[r6,#12]','ubfx r5,r5,#8,#1','ldrd r0,r1,[r7]',
      f'tst.w r1,#{e1.FLAGS:#x}','bne fail','ubfx r3,r3,#0,#20','ubfx r1,r1,#0,#20',
      'subs r7,r0,r2','sbcs.w r12,r1,r3','lsls.w r12,r12,#12','bne fail','cmp r7,#8','bhi fail',
      'orr.w r3,r3,r5,lsl #20','strd r2,r3,[r4,#16]','str r0,[r4,#24]',
      'ldr r0,[r6,#16]','str r0,[r4,#28]','ldr r0,[r6,#160]','str r0,[r4,#32]']
 ops+=['ldr r5,=0x230074d0','ldr r0,[r5,#20]','ldr r1,[r5,#16]','ldr r2,=0x23006bec','ldr r2,[r2]',
       'str r0,[r4,#36]','str r1,[r4,#40]','str r2,[r4,#44]','ldr r6,=0x2300db30',
       'ldrh r0,[r6]','ldrb.w r1,[r6,#140]','orr.w r0,r0,r1,lsl #16','str r0,[r4,#48]',
       'ldr r0,[r5]','ldr r1,[r5,#4]','ldr r2,[r5,#12]','str r0,[r4,#52]','str r1,[r4,#56]','str r2,[r4,#60]']
 ops+=['finish:','bl active','cmp r0,#1','bne fail',f'movw r0,#{SCHEMA}','strh r0,[r4,#14]',
       'movs r0,#58','strb r0,[r4,#3]','movs r0,#0xa0','b reply',
       'fail:','movs r0,#0','strb r0,[r4,#3]','movs r0,#0xa3',
       'reply:','strb r0,[r4]','pop.w {r0-r7,r12,pc}',
       'stock:','pop.w {r0-r7,r12,lr}','push.w {r4,r5,r6,r7,r8,lr}',f'b.w #{M.GROUP1+4:#x}',*active]
 handler=b.code('read_only',ops)
 assert b.image.get(M.GROUP1,8)==bytes.fromhex('2de9f041ac4c6379')
 b.branch(M.GROUP1,handler,'W106 fixed GET only')
 assert all(start<=p<tail or M.GROUP1<=p<M.GROUP1+4 for p in b.changes)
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



