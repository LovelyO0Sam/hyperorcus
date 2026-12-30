"""W78 queued one-direction extension at the native clear boundary.
Only CC3 changes by +1 tick. All other compare registers are untouched.
"""
from pair import S,M
from phase_rf_closedloop import R_TIMER
import phase_obs_firmware as e1
ACK_SITE=0x23003998
REC_SITE=0x23004a5c
NOMINAL=0x23007d08
MODE=0x23007d00
RATE=0x23007bec
STATUS=0x23007d01

def install_loop(b,D,TAG):
 # Pack only in three already-proven recipe pools; choose order to avoid fragmentation.
 preferred={'rf_owner78':0xe087240,'rf_boundary78':0xe087240,'rf_link76':0xe087af4,'rf_apply78':0xe0876b4,'rf_restore78':0xe086de8,'rf_restore_fault79':0xe0860e0,'rf_vote76':0xe087af4,'rf_entry76':0xe087af4}
 def place(name,ops):
  pools=b.pools;matches=[i for i,(_,end) in enumerate(pools) if end==preferred[name]];assert len(matches)==1,(name,pools)
  i=matches[0];b.pools=[pools[i]]
  try:
   addr=b.code(name,ops);pools[i]=b.pools[0];return addr
  finally:b.pools=pools
 # r4=state; r6=expected period; r5=timer pointer; scratch r0,r1.
 gates=[]
 for addr,kind,value in ((NOMINAL,'ldrh',125),(MODE,'ldrb',1),(RATE,'ldrb',128),(STATUS,'ldrb',0)):
  gates += [f'ldr r0,={addr:#x}',f'{kind} r0,[r0]',f'cmp r0,#{value}','bne bad']
 gates += [f'ldr r5,={R_TIMER:#x}','ldr.w r0,[r5,#0x54c]','cmp r0,r6','bne bad']
 for off,value in ((0x510,5),(0x200,8),(0x508,0),(0x548,108),(0x544,109),(0x554,78),(0x558,115)):
  gates += [f'ldr.w r0,[r5,#{off}]',f'cmp r0,#{value}','bne bad']
 gates += ['ldr.w r0,[r5,#0x304]','and r0,r0,#0x480000','cmp.w r0,#0x480000','bne bad','movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg']
 owner=place('rf_owner78',gates)
 link=place('rf_link76',[
    f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#1','bne bad',f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cbz r1,bad','ldrb r1,[r0,#2]','cbz r1,bad','ldrb.w r1,[r0,#0x186]','cmp r1,#8','beq rate','cmp r1,#4','bne bad','rate:',
    f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne bad',f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne bad','movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg'])
 # Apply after original boundary routine; queue expires after 250 us. Never shorten current slot.
 post=place('rf_apply78',[
   'push {r3,lr}', 'ldr r0,[r4,#40]','cmp r0,#0','beq.w done','movs r0,#0','str r0,[r4,#40]','ldrb r0,[r4,#45]','cmp r0,#255','it lo','addlo r0,#1','strb r0,[r4,#45]','movs r7,#1',
   'ldr r0,[r4,#16]','cmp r0,#0','bne.w fail','ldr r0,[r4,#24]','cmp r0,#8','bhs fail',
   'movs r7,#2',f'bl #{link:#x}','cmp r0,#1','bne fail','movs r7,#3','ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','ldrd r2,r3,[r4,#4]','subs r0,r0,r2','sbc.w r1,r1,r3','cmp r1,#0','bne fail','cmp r0,#250','bhi fail',
   'movs r7,#4','movs r6,#125',f'bl #{owner:#x}','cmp r0,#1','bne fail','movs r7,#5','ldr.w r0,[r5,#0x14c]','ldr.w r1,[r5,#0x158]','orrs r0,r1','bne fail',
   'movs r7,#6','ldr.w r0,[r5,#0x540]','ldr.w r1,[r5,#0x550]','orrs r0,r1','cmp r0,#255','it hi','movhi r0,#255','strb r0,[r4,#46]','cmp r0,#123','bhi fail',
   'movs r0,#126','str r0,[r4,#16]','str.w r0,[r5,#0x54c]','ldr r0,[r4,#24]','adds r0,#1','str r0,[r4,#24]','b done','fail:','strb r7,[r4,#47]','ldr r0,[r4,#32]','adds r0,#1','str r0,[r4,#32]','done:','pop {r3,pc}','.ltorg'])
 # Restore previous one-tick extension before stock observes CC3. No other compare writes.
 fault=place('rf_restore_fault79',['ldr r0,[r4,#36]','adds r0,#1','str r0,[r4,#36]','pop {r3,pc}'])
 pre=place('rf_restore78',[
   'push {r3,lr}','ldr r6,[r4,#16]','cmp r6,#126','bne done',f'bl #{owner:#x}','cbnz r0,restore','movs r6,#125',f'bl #{owner:#x}','cbz r0,fail','b restored',
   'restore:','movs r0,#125','str.w r0,[r5,#0x54c]','restored:','movs r0,#0','str r0,[r4,#16]','ldr r0,[r4,#28]','adds r0,#1','str r0,[r4,#28]','b done',
   'fail:',f'b.w #{fault:#x}','done:','pop {r3,pc}','.ltorg'])
 # Share wrapper for pre and post: preserve all flags/regs and PRIMASK; one stock call in between.
 own=place('rf_boundary78',[
   'push.w {r0-r7,r12,lr}','mrs r7,apsr',f'ldr r4,={D:#x}','ldrh r0,[r4,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne no_pre','adds r4,#76','ldr r0,[r4,#16]','cbz r0,no_pre','.hword 0xf3ef,0x8310','cpsid i','push {r3,r7}',f'bl #{pre:#x}','pop {r3,r7}','.hword 0xf383,0x8810','no_pre:','msr apsr_nzcvq,r7','pop.w {r0-r7,r12,lr}',
   'bl stock','push.w {r0-r7,r12,lr}','mrs r7,apsr',f'ldr r4,={D:#x}','ldrh r0,[r4,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne no_post','adds r4,#76','ldr r0,[r4,#40]','cbz r0,no_post','.hword 0xf3ef,0x8310','cpsid i','push {r3,r7}',f'bl #{post:#x}','pop {r3,r7}','.hword 0xf383,0x8810','no_post:','msr apsr_nzcvq,r7','pop.w {r0-r7,r12,lr}',f'ldr r3,={M.RADIO_STATE:#x}','ldrb r3,[r3,#2]','ldr.w pc,=0x23004a65','stock:','ldr.w pc,=0x23004069','.ltorg'])
 M._veneer(b,REC_SITE,own,'fff704fb304b9b78','W78 native CC3 pre-restore / post-queue')
 # ACK only records consecutive early phase votes. No MMIO writes here. Eight extensions per boot.
 core=place('rf_vote76',[
   'ldrb.w r6,[r4,#0x14a]','cmp r6,#24','blo.w clear','cmp r6,#96','bhi.w clear','ldrb.w r7,[r4,#0x14b]','cmp r7,#4','blo.w clear','tst r7,#3','bne.w clear',
   'ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','lsrs r2,r1,#16','bne.w clear','ldrb r2,[r5]','cmp r2,#0','beq.w seed','cmp r7,r2','beq.w drop','blo.w new_epoch','subs r2,r7,r2','cmp r2,#4','bne.w seed',
   'ldrd r2,r3,[r5,#4]','subs r2,r0,r2','sbc.w r3,r1,r3','cmp r3,#0','bne.w seed','cmp r2,#200','blo.w seed','movw r3,#2000','cmp r2,r3','bhi.w seed','ldrb r2,[r5,#1]','subs r2,r6,r2','adds r2,#12','cmp r2,#24','bhi.w seed',
   'strd r0,r1,[r5,#4]','strb r7,[r5]','strb r6,[r5,#1]','ldr r0,[r5,#20]','adds r0,#1','str r0,[r5,#20]','cmp r6,#62','blo early','movs r0,#0','strb r0,[r5,#2]','b.w drop',
   'early:','ldrb r1,[r5,#2]','adds r1,#1','cmp r1,#3','it hi','movhi r1,#3','strb r1,[r5,#2]','cmp r1,#3','blo.w drop','ldr r1,[r5,#16]','ldr r2,[r5,#40]','orrs r1,r2','bne.w drop','ldr r1,[r5,#24]','cmp r1,#8','bhs.w drop','ldr r1,[r5,#12]','subs r1,r7,r1','cmp r1,#20','blo.w drop',
   'str r7,[r5,#12]','ldrb r0,[r5,#44]','cmp r0,#255','it lo','addlo r0,#1','strb r0,[r5,#44]','movs r0,#0','strb r0,[r5,#2]','movs r0,#1','str r0,[r5,#40]','b.w drop',
   'new_epoch:','cmp r7,#8','bhi.w seed','ldrd r2,r3,[r5,#4]','subs r2,r0,r2','sbc.w r3,r1,r3','cmp r3,#0','bne.w seed','movw r3,#2000','cmp r2,r3','bls.w seed','movs r2,#0','str r2,[r5,#12]',
   'seed:','strd r0,r1,[r5,#4]','strb r7,[r5]','strb r6,[r5,#1]','movs r2,#0','str r2,[r5,#40]','strh r2,[r5,#2]','b.w drop','clear:','movs r0,#0','str r0,[r5]','str r0,[r5,#4]','str r0,[r5,#8]','str r0,[r5,#40]',
   'drop:','pop.w {r0-r7,r12,lr}','cmp r3,#0xa8','ldr.w pc,=0x230038af','.ltorg'])
 obs=place('rf_entry76',[
   'ldrb.w r3,[r4,#0x148]','cmp r3,#0xa8','bne ordinary','push.w {r0-r7,r12,lr}',f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne drop','adds r5,#76','ldrb.w r0,[r4,#0x146]','cmp r0,#5','bne drop','ldrb.w r0,[r4,#0x149]','cmp r0,#0xd9','bne drop',f'bl #{link:#x}','cmp r0,#1','bne clear',f'b.w #{core:#x}','clear:','movs r0,#0','str r0,[r5]','str r0,[r5,#40]','drop:','pop.w {r0-r7,r12,lr}','cmp r3,#0xa8','ldr.w pc,=0x230038af','ordinary:','ldr.w pc,=0x230039a1','.ltorg'])
 M._veneer(b,ACK_SITE,obs,'94f84831a82b86d0','W78 bounded early-vote queue')
 return dict(ack=obs,restore=own,compare=owner)