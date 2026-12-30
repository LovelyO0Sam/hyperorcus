"""Passive phase qualification census + conservative circular shadow estimator.
No wireless timer actuator. Only known GRTC reads and bounded RAM counters.
"""
from pair import S,M
import phase_obs_firmware as e1
SITE=0x23003840
SEQ=0x23007bf2
PAGE1=('tagged','seq_match','link','range','index','clock','step','time')
PAGE2=('linear_votes','shadow_clock','shadow_step','shadow_time','circular_votes','phase_min','phase_max','phase_last')

def install_loop(b,D,TAG):
 def inc(k):return [f'ldrb r0,[r5,#{k}]','cmp r0,#255','it lo','addlo r0,#1',f'strb r0,[r5,#{k}]']
 # r5 state; r6 phase; r7 index. GRTC read only. Strict W79 path reproduced without actuator.
 strict=b.code('strict80',[
  'cmp r6,#24','blo.w clear','cmp r6,#96','bhi.w clear',*inc(3),'cmp r7,#4','blo.w clear','tst r7,#3','bne.w clear',*inc(4),
  'ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','lsrs r2,r1,#16','bne.w clear','push {r0,r1}',*inc(5),'pop {r0,r1}',
  'ldrb r2,[r5,#16]','cmp r2,#0','beq seed','cmp r7,r2','beq done','subs r2,r7,r2','cmp r2,#4','bne seed','push {r0,r1}',*inc(6),'pop {r0,r1}',
  'ldrd r2,r3,[r5,#8]','subs r2,r0,r2','sbc.w r3,r1,r3','cmp r3,#0','bne seed','cmp r2,#200','blo seed','movw r3,#2000','cmp r2,r3','bhi seed','push {r0,r1}',*inc(7),'pop {r0,r1}',
  'ldrb r2,[r5,#17]','subs r2,r6,r2','adds r2,#12','cmp r2,#24','bhi seed','push {r0,r1}',*inc(20),'pop {r0,r1}',
  'seed:','strd r0,r1,[r5,#8]','strb r7,[r5,#16]','strb r6,[r5,#17]','b done','clear:','movs r0,#0','strb r0,[r5,#16]','done:','bx lr','.ltorg'])
 # Separate circular shadow: permits gaps of 4..16 and wraps, never applies phase corrections.
 shadow=b.code('shadow80',[
  'cmp r6,#124','bhi clear','cmp r7,#4','blo clear','tst r7,#3','bne clear','ldr r0,=0x5f99c770','ldrd r0,r1,[r0]','lsrs r2,r1,#16','bne clear','push {r0,r1}',*inc(21),'pop {r0,r1}',
  'ldrb r2,[r5,#44]','cmp r2,#0','beq seed','cmp r7,r2','beq done','subs r2,r7,r2','cmp r2,#4','blo seed','cmp r2,#16','bhi seed','tst r2,#3','bne seed','push {r0,r1,r2,r3}',*inc(22),'pop {r0,r1,r2,r3}',
  'movs r3,#50','mul r3,r2,r3','movw r12,#500','mul r12,r2,r12','push {r3,r12}','ldrd r2,r3,[r5,#36]','subs r2,r0,r2','sbc.w r3,r1,r3','cmp r3,#0','bne pop_seed','pop {r3,r12}','cmp r2,r3','blo seed','cmp r2,r12','bhi seed','push {r0,r1}',*inc(23),'pop {r0,r1}',
  'ldrb r2,[r5,#45]','subs r2,r6,r2','it mi','rsbmi r2,r2,#0','cmp r2,#62','it hi','rsbhi r2,r2,#125','cmp r2,#12','bhi seed','push {r0,r1}',*inc(32),'pop {r0,r1}','b seed','pop_seed:','add sp,#8',
  'seed:','strd r0,r1,[r5,#36]','strb r7,[r5,#44]','strb r6,[r5,#45]','b done','clear:','movs r0,#0','strb r0,[r5,#44]','done:','bx lr','.ltorg'])
 ops=['ldrb.w r0,[r4,#0x146]','eor.w r0,r0,#5','cbz r0,slow','b.w replay','slow:','push.w {r0-r7,r12,lr}','mrs r3,apsr','push {r3,r4}',f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne.w done','adds r5,#76',
  'ldrb.w r0,[r4,#0x148]','cmp r0,#0xa8','bne.w done','ldrb.w r0,[r4,#0x149]','cmp r0,#0xd9','bne.w done',
  'ldrb.w r6,[r4,#0x14a]','ldrb.w r7,[r4,#0x14b]','ldrb r0,[r5]','cbnz r0,range','strb r6,[r5,#33]','strb r6,[r5,#34]','range:','ldrb r0,[r5,#33]','cmp r6,r0','it lo','strblo r6,[r5,#33]','ldrb r0,[r5,#34]','cmp r6,r0','it hi','strbhi r6,[r5,#34]','strb r6,[r5,#35]',*inc(0),
  f'ldr r0,={SEQ:#x}','ldrb r0,[r0]','ldrb.w r1,[r4,#0x147]','eor.w r0,r0,r1,lsr #1','tst r0,#1','bne clear',*inc(1),
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#1','bne clear',f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cbz r1,clear','ldrb r1,[r0,#2]','cbz r1,clear','ldrb.w r1,[r0,#0x186]','cmp r1,#8','beq rate','cmp r1,#4','bne clear','rate:',f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne clear',f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne clear',*inc(2),f'bl #{strict:#x}',f'bl #{shadow:#x}','b done',
  'clear:','movs r0,#0','strb r0,[r5,#16]','strb r0,[r5,#44]','done:','pop {r3,r4}','msr apsr_nzcvq,r3','pop.w {r0-r7,r12,lr}','replay:',f'ldr r8,={SEQ:#x}','ldrb.w r0,[r4,#0x147]','ldr.w pc,=0x23003849','.ltorg']
 h=b.code('passive80',ops);M._veneer(b,SITE,h,'dff8088294f84701','W80 pre-sequence diagnostic census only')
 return {'passive':h}