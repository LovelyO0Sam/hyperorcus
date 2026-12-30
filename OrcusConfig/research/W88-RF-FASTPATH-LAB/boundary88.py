"""W87 queued bidirectional correction at the native clear boundary.
Only CC3 changes by one tick. All other compare registers are untouched.
"""
from pair import S,M,assemble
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
 preferred={'rf_owner78':0xe087240,'rf_boundary78':0xe087af4,'rf_link76':0xe0876b4,'rf_apply78':0xe0876b4,'rf_restore78':0xe087240,'rf_vote76':0xe087af4,'rf_entry76':0xe087af4}
 def place(name,ops):
  pools=b.pools;matches=[i for i,(_,end) in enumerate(pools) if end==preferred[name]];assert len(matches)==1,(name,pools)
  i=matches[0];b.pools=[pools[i]]
  try:
   addr=b.code(name,ops);pools[i]=b.pools[0];return addr
  finally:b.pools=pools
 # r4=state; r6=expected period; r5=timer pointer; scratch r0,r1.
 assert STATUS==MODE+1 and MODE%2==0
 assert NOMINAL==MODE+8
 gates=[f'ldr r1,={MODE:#x}','ldrh r0,[r1,#8]','cmp r0,#125','bne bad','ldrh r0,[r1]','cmp r0,#1','bne bad']
 for addr,kind,value in ((RATE,'ldrb',128),):
  gates += [f'ldr r0,={addr:#x}',f'{kind} r0,[r0]',f'cmp r0,#{value}','bne bad']
 gates += [f'ldr r5,={R_TIMER:#x}','ldr.w r0,[r5,#0x54c]','cmp r0,r6','bne bad']
 for off,value in ((0x510,5),(0x200,8),(0x508,0),(0x548,108),(0x544,109),(0x554,78),(0x558,115)):
  gates += [f'ldr.w r0,[r5,#{off}]',f'cmp r0,#{value}','bne bad']
 gates += ['ldr.w r0,[r5,#0x304]','and r0,r0,#0x480000','cmp.w r0,#0x480000','bne bad','movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg']
 owner=place('rf_owner78',gates)
 link=place('rf_link76',[
    f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#1','bne bad',f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cbz r1,bad','ldrb r1,[r0,#2]','cbz r1,bad','ldrb.w r1,[r0,#0x186]','cmp r1,#8','beq rate','cmp r1,#4','bne bad','rate:',
    f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne bad',f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne bad','movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg'])
 # Apply after original boundary routine; queue expires after 80 us. Check CC3 and CC6 events before changing CC3.
 post=place('rf_apply78',[
   'push {r3,lr}', 'ldr r7,[r4,#40]','cbz r7,done','movs r0,#0','str r0,[r4,#40]','cmp r7,#124','beq valid','cmp r7,#126','bne fail','valid:',
   'ldr r0,[r4,#16]','cbnz r0,fail','ldr r0,[r4,#24]','cmp r0,#8','bhs fail',
   f'bl #{link:#x}','cbz r0,fail',
   'movs r6,#125',f'bl #{owner:#x}','cbz r0,fail','ldr.w r0,[r5,#0x14c]','ldr.w r1,[r5,#0x158]','orrs r0,r1','bne fail',
   'ldr.w r0,[r5,#0x540]','cmp r0,#115','bhi fail','ldr.w r1,[r5,#0x550]','cmp r1,#115','bhi fail',
   'ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','ldrd r2,r3,[r4,#4]','subs r0,r0,r2','sbcs r1,r3','bne fail','cmp r0,#80','bhi fail',
   'str r7,[r4,#16]','str.w r7,[r5,#0x54c]','ldr r0,[r4,#24]','adds r0,#1','str r0,[r4,#24]','b done','fail:','ldr r0,[r4,#32]','adds r0,#1','str r0,[r4,#32]','done:','pop {r3,pc}','.ltorg'])
 # Restore previous one-tick extension before stock observes CC3. No other compare writes.
 pre=place('rf_restore78',[
   'push {r3,lr}','ldr r6,[r4,#16]','cmp r6,#124','beq debt','cmp r6,#126','bne done','debt:',f'bl #{owner:#x}','cbnz r0,restore','movs r6,#125',f'bl #{owner:#x}','cbz r0,fail','b restored',
   'restore:','ldr.w r0,[r5,#0x14c]','cbnz r0,fail','ldr.w r0,[r5,#0x158]','cbnz r0,fail','movs r0,#125','str.w r0,[r5,#0x54c]','restored:','movs r0,#0','str r0,[r4,#16]','ldr r0,[r4,#28]','adds r0,#1','str r0,[r4,#28]','b done',
   'fail:','ldr r0,[r4,#36]','adds r0,#1','str r0,[r4,#36]','done:','pop {r3,pc}','.ltorg'])
 # Share wrapper for pre and post: preserve all flags/regs and PRIMASK; one stock call in between.
 # Stock IRQ zeroes r3 before the hook. Fast checks only read RAM and leave APSR untouched.
 assert b.image.get(S.flash_source(REC_SITE-6),6)==assemble(['movs r3,#0','str.w r3,[r4,#0x14c]'],REC_SITE-6)
 own=place('rf_boundary78',[
   f'ldr r3,={D:#x}','ldr r3,[r3,#92]','cbz r3,call','mov.w r3,#0','bl before',
   'call:','bl stock',f'ldr r3,={D:#x}','ldr r3,[r3,#116]','cbz r3,finish','bl after',
   'finish:',f'ldr r3,={M.RADIO_STATE:#x}','ldrb r3,[r3,#2]','ldr.w pc,=0x23004a65','stock:','ldr.w pc,=0x23004069',
   'before:','push.w {r0-r7,r12,lr}','mrs r7,apsr','movs r6,#16','b gate',
   'after:','push.w {r0-r7,r12,lr}','mrs r7,apsr','movs r6,#40',
   'gate:',f'ldr r4,={D:#x}','ldrh r0,[r4,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne done','adds r4,#76',
   '.hword 0xf3ef,0x8310','cpsid i','push {r3,r7}','cmp r6,#16','bne apply',f'bl #{pre:#x}','b resume','apply:',f'bl #{post:#x}','resume:','pop {r3,r7}','.hword 0xf383,0x8810','done:','msr apsr_nzcvq,r7','pop.w {r0-r7,r12,pc}','.ltorg'])
 M._veneer(b,REC_SITE,own,'fff704fb304b9b78','W87 native CC3 pre-restore / post-queue')
 # Reject a stale boundary that was already pending when the tag arrived.
 enqueue=b.code('enqueue85',[f'ldr r0,={R_TIMER:#x}','ldr.w r0,[r0,#0x14c]','cbnz r0,pending','str r3,[r5,#40]','pending:','bx lr','.ltorg'])
 # Invalid samples invalidate votes with impossible sequence 255. Retain last good time for restart guard.
 # Three same-direction votes, at most eight corrections per state initialization.
 core_ops=[
   'ldrb.w r6,[r4,#0x14a]','cmp r6,#124','bhi clear','cmp r6,#64','it hi','subhi r6,#125','cmn r6,#6','blt clear','ldrb.w r7,[r4,#0x14b]','cmp r7,#0','beq clear','tst r7,#3','bne clear',
   'ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','lsrs r2,r1,#16','bne clear','ldrb r2,[r5]','cmp r2,#0','beq seed','subs r2,r7,r2','beq drop','blo new_epoch','cmp r2,#4','bne seed',
   'ldrd r2,r3,[r5,#4]','subs r2,r0,r2','sbcs.w r3,r1,r3','bne seed','cmp.w r2,#400','blo seed','cmp.w r2,#600','bhi seed','ldrsb.w r2,[r5,#1]','subs r2,r6,r2','adds r2,#12','cmp r2,#24','bhi seed',
   'movs r2,#0','str r2,[r5,#40]','strd r0,r1,[r5,#4]','strb r7,[r5]','strb r6,[r5,#1]','movs r3,#126','cmp r6,#2','blt vote','cmp r6,#4','ble neutral','cmp r6,#12','bgt neutral','movs r3,#124',
   'vote:','ldrb r2,[r5,#3]','cmp r2,r3','beq same','strb r3,[r5,#3]','movs r1,#0','b count',
   'neutral:','movs r0,#0','strh r0,[r5,#2]','b drop',
   'same:','ldrb r1,[r5,#2]','count:','adds r1,#1','cmp r1,#3','it hi','movhi r1,#3','strb r1,[r5,#2]','blo drop','ldr r1,[r5,#16]','cmp r1,#0','bne drop','ldr r1,[r5,#24]','cmp r1,#8','bhs drop','ldr r1,[r5,#12]','subs r1,r7,r1','blo drop','cmp r1,#20','blo drop',
   'str r7,[r5,#12]','movs r0,#0','strb r0,[r5,#2]',f'bl #{enqueue:#x}','b drop',
   'new_epoch:','cmp r7,#16','bhi seed','ldrd r2,r3,[r5,#4]','subs r2,r0,r2','sbcs.w r3,r1,r3','bne seed','movw r3,#2000','cmp r2,r3','bls.w seed','movs r2,#0','str r2,[r5,#12]',
   'seed:','strd r0,r1,[r5,#4]','strb r7,[r5]','strb r6,[r5,#1]','movs r2,#0','str r2,[r5,#40]','strh r2,[r5,#2]','b drop','clear:','movs r0,#255','str r0,[r5]','movs r0,#0','str r0,[r5,#40]',
   'drop:','pop.w {r0-r7,r12,lr}','plain:','movs r3,#0xa8','cmp r3,#0xa8','ldr.w pc,=0x230038af','.ltorg']
 obs=place('rf_entry76',[
   'ldrb.w r3,[r4,#0x148]','cmp r3,#0xa8','bne ordinary','ldrb.w r3,[r4,#0x146]','eor.w r3,r3,#5','cbz r3,slow','mov.w r3,#0xa8','ldr.w pc,=0x230038af','slow:',
   'push.w {r0-r7,r12,lr}',f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne drop','adds r5,#76',
   'ldrb.w r0,[r4,#0x149]','cmp r0,#0xdd','bne drop',f'bl #{link:#x}','cbnz r0,vote_start','b clear',
   'ordinary:','ldr.w pc,=0x230039a1',*core_ops[core_ops.index('drop:'):-1],
   'vote_start:',*core_ops[:core_ops.index('drop:')],'b drop','.ltorg'])
 M._veneer(b,ACK_SITE,obs,'94f84831a82b86d0','W87 bounded bidirectional queue')
 return dict(ack=obs,restore=own,compare=owner)
