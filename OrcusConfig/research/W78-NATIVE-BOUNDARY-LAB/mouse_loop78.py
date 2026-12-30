"""Bounded R29-tag receiver-driven phase experiment on W76.
Existing native TIMER020 IRQ owns compares. No exposure writes.
"""
from pathlib import Path
from pair import S,M,assemble
from phase_rf_closedloop import R_TIMER
import phase_obs_firmware as e1
ACK_SITE=0x23003998
REC_SITE=0x23004a5c
NOMINAL=0x23007d08
MODE=0x23007d00
RATE=0x23007bec
STATUS=0x23007d01
# D+76: sequence, last phase, vote, direction; +80 low GRTC, +84 high;
# +88 previous correction sequence, +92 owned period; +96 votes accepted;
# +100 total corrections, +104 restored, +108 guard failures;
# +112 quarantined restore failures.
def install_loop(b,D,TAG):
 state=D+76
 # Compare expected current period, all companion compares, and native radio owner.
 # r6=expected period; r5=timer base; r0-r3 scratch. Returns r0=1 only if intact.
 g=b.code('rf_compare76',[
   f'ldr r5,={R_TIMER:#x}','ldr.w r0,[r5,#0x510]','cmp r0,#5','bne bad','ldr.w r0,[r5,#0x200]','cmp r0,#8','bne bad','ldr.w r0,[r5,#0x508]','cmp r0,#0','bne bad','ldr.w r0,[r5,#0x54c]','cmp r0,r6','bne bad',
   'ldr.w r0,[r5,#0x548]','subs r1,r6,#17','cmp r0,r1','bne bad',
   'ldr.w r0,[r5,#0x544]','subs r1,r6,#16','cmp r0,r1','bne bad',
   'ldr.w r0,[r5,#0x554]','subs r1,r6,#47','cmp r0,r1','bne bad',
   'ldr.w r0,[r5,#0x558]','subs r1,r6,#10','cmp r0,r1','bne bad',
   'movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg'])
 # A small helper changes only native compare values, keeping dynamic CC0/CC4 untouched.
 # Caller holds original PRIMASK, verified nominal/ownership. r6=target period, r5 timer.
 w=b.code('rf_write76',[
   'str.w r6,[r5,#0x54c]','subs r0,r6,#17','str.w r0,[r5,#0x548]',
   'subs r0,r6,#16','str.w r0,[r5,#0x544]','subs r0,r6,#47','str.w r0,[r5,#0x554]',
   'subs r0,r6,#10','str.w r0,[r5,#0x558]','bx lr','.ltorg'])
 # Explicit debt clear only after native restore or verified own restore.
 own=b.code('rf_restore76',[
   'push.w {r0-r7,r12,lr}','mrs r7,apsr',f'ldr r4,={D:#x}','ldrh r0,[r4,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne out',
   'adds r4,#76','ldr r6,[r4,#16]','cmp r6,#124','beq eligible','cmp r6,#126','bne out',
   'eligible:','.hword 0xf3ef,0x8310','cpsid i','push {r3,r7}',
   f'ldr r0,={NOMINAL:#x}','ldrh r0,[r0]','cmp r0,#125','bne superseded',
   f'ldr r0,={MODE:#x}','ldrb r0,[r0]','cmp r0,#1','bne superseded',
   f'ldr r0,={RATE:#x}','ldrb r0,[r0]','cmp r0,#128','bne superseded',
   f'ldr r5,={R_TIMER:#x}','ldr.w r0,[r5,#0x54c]','cmp r0,#125','it eq','moveq r6,#125','cmp r0,r6','bne fault',
   f'ldr r0,={STATUS:#x}','ldrb r0,[r0]','cmp r0,#0','bne fault',
   f'bl #{g:#x}','cmp r0,#1','bne fault','cmp r6,#125','beq native_restored','movs r6,#125',f'bl #{w:#x}',
   'native_restored:','movs r0,#0','str r0,[r4,#16]','ldr r0,[r4,#28]','adds r0,#1','str r0,[r4,#28]','b unlock',
   'superseded:','movs r0,#0','str r0,[r4,#16]','b fault',
   'fault:','ldr r0,[r4,#36]','adds r0,#1','str r0,[r4,#36]',
   'unlock:','pop {r3,r7}','.hword 0xf383,0x8810',
   'out:','msr apsr_nzcvq,r7','pop.w {r0-r7,r12,lr}',
   'bl stock_restore',f'ldr r3,={M.RADIO_STATE:#x}','ldrb r3,[r3,#2]','ldr.w pc,=0x23004a65','stock_restore:','ldr.w pc,=0x23004069','.ltorg'])
 M._veneer(b,REC_SITE,own,'fff704fb304b9b78','W76 restore at actual CC3 IRQ post-native')
 # Core ACK gate: distinct length/marker; only paired 8K native state and 3 fresh same-direction observations.
 # No new MMIO writes until native compare/event gate passes. 8 corrections max per receiver epoch.
 link=b.code('rf_link76',[
    f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#1','bne bad',
    f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cmp r1,#0','beq bad','ldrb r1,[r0,#2]','cmp r1,#0','beq bad',
    'ldrb.w r1,[r0,#0x186]','cmp r1,#8','bne bad',
    f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne bad',
    f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne bad',
    'movs r0,#1','bx lr','bad:','movs r0,#0','bx lr','.ltorg'])
 apply=b.code('rf_apply76',[
   'mov r4,r5','cmp r0,#1','ite eq','moveq r7,#126','movne r7,#124',
   '.hword 0xf3ef,0x8310','cpsid i','push {r3,r6,r7,lr}',
   # Verify native nominal/owner and pending state again while masked.
   f'bl #{link:#x}','cmp r0,#1','bne.w unlock_fail',
   f'ldr r0,={NOMINAL:#x}','ldrh r0,[r0]','cmp r0,#125','bne.w unlock_fail',
   f'ldr r0,={MODE:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w unlock_fail',
   f'ldr r0,={RATE:#x}','ldrb r0,[r0]','cmp r0,#128','bne.w unlock_fail',
   f'ldr r0,={STATUS:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w unlock_fail',
   'movs r6,#125',f'bl #{g:#x}','cmp r0,#1','bne.w unlock_fail',
   'ldr.w r0,[r5,#0x304]','and r0,r0,#0x480000','cmp.w r0,#0x480000','bne.w unlock_fail','ldr.w r0,[r5,#0x14c]','ldr.w r1,[r5,#0x158]','orrs r0,r1','bne.w unlock_fail','ldr.w r0,[r5,#0x540]','ldr.w r1,[r5,#0x550]','orrs r0,r1','cmp r0,#75','bhi.w unlock_fail',
   'str r7,[r4,#16]','mov r6,r7',f'bl #{w:#x}',
   'ldrb r0,[r4]','str r0,[r4,#12]','ldr r0,[r4,#24]','adds r0,#1','str r0,[r4,#24]',
   'movs r0,#0','strb r0,[r4,#2]','b.w unlock',
   'unlock_fail:','ldr r0,[r4,#32]','adds r0,#1','str r0,[r4,#32]',
   'unlock:','pop {r3,r6,r7,lr}','.hword 0xf383,0x8810','bx lr','.ltorg'
])
 core=b.code('rf_vote76',[
   'ldrb.w r6,[r4,#0x14a]','cmp r6,#24','blo.w clear','cmp r6,#96','bhi.w clear',
   'ldrb.w r7,[r4,#0x14b]','cmp r7,#4','blo.w clear','tst r7,#3','bne.w clear',
   'ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','lsrs r2,r1,#16','bne.w clear',
   'ldrb r2,[r5]','cmp r2,#0','beq.w seed','cmp r7,r2','beq.w drop',
   'blo.w new_epoch','subs r2,r7,r2','cmp r2,#4','bne.w seed',
   'ldrd r2,r3,[r5,#4]','subs r2,r0,r2','sbc.w r3,r1,r3','cmp r3,#0','bne.w seed',
   'cmp r2,#200','blo.w seed','movw r3,#2000','cmp r2,r3','bhi.w seed',
   'ldrb r2,[r5,#1]','subs r2,r6,r2','adds r2,#12','cmp r2,#24','bhi.w seed',
   'strd r0,r1,[r5,#4]','strb r7,[r5]','strb r6,[r5,#1]','ldr r0,[r5,#20]','adds r0,#1','str r0,[r5,#20]',
   'cmp r6,#62','blo.w early','cmp r6,#66','bhi.w late','movs r0,#0','strb r0,[r5,#2]','b.w drop',
   'early:','movs r0,#1','b.w dir','late:','movs r0,#255',
   'dir:','ldrb r1,[r5,#3]','cmp r0,r1','beq.w same','strb r0,[r5,#3]','movs r1,#0','strb r1,[r5,#2]',
   'same:','ldrb r1,[r5,#2]','adds r1,#1','cmp r1,#3','it hi','movhi r1,#3','strb r1,[r5,#2]','cmp r1,#3','blo.w drop',
   'ldr r1,[r5,#16]','cmp r1,#0','bne.w drop','ldr r1,[r5,#24]','cmp r1,#8','bhs.w drop',
   'ldr r1,[r5,#12]','subs r1,r7,r1','cmp r1,#20','blo.w drop',
   f'bl #{apply:#x}','b.w drop',
   'new_epoch:','cmp r7,#8','bhi.w seed','ldrd r2,r3,[r5,#4]','subs r2,r0,r2','sbc.w r3,r1,r3','cmp r3,#0','bne.w seed','movw r3,#2000','cmp r2,r3','bls.w seed','movs r2,#0','str r2,[r5,#12]','str r2,[r5,#24]',
   'seed:','strd r0,r1,[r5,#4]','strb r7,[r5]','strb r6,[r5,#1]','movs r2,#0','strh r2,[r5,#2]','b.w drop',
   'clear:','movs r0,#0','str r0,[r5]','str r0,[r5,#4]','str r0,[r5,#8]',
   'drop:','pop.w {r0-r7,r12,lr}','cmp r3,#0xa8','ldr.w pc,=0x230038af',
   '.ltorg'])
 obs=b.code('rf_entry76',[
   'ldrb.w r3,[r4,#0x148]','cmp r3,#0xa8','bne ordinary',
   'push.w {r0-r7,r12,lr}',f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne drop',
   'adds r5,#76','ldrb.w r0,[r4,#0x146]','cmp r0,#5','bne drop','ldrb.w r0,[r4,#0x149]','cmp r0,#0xd9','bne drop',
   f'bl #{link:#x}','cmp r0,#1','bne clear',f'b.w #{core:#x}',
   'clear:','movs r0,#0','str r0,[r5]',
   'drop:','pop.w {r0-r7,r12,lr}','cmp r3,#0xa8','ldr.w pc,=0x230038af',
   'ordinary:','ldr.w pc,=0x230039a1','.ltorg'])
 M._veneer(b,ACK_SITE,obs,'94f84831a82b86d0','W76 bounded receiver-assisted software phase')
 return dict(ack=obs,restore=own,compare=g,write=w)







