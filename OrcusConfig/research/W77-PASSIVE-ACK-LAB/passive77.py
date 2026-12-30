"""W77 passive pre-sequence ACK telemetry; no radio MMIO writes, no actuator."""
from pair import S,M
import phase_obs_firmware as e1
from phase_rf_closedloop import R_TIMER
SITE=0x23003840
SEQ=0x23007bf2
NOMINAL=0x23007d08
MODE=0x23007d00
RATE=0x23007bec
STATUS=0x23007d01
NAMES=('tagged_crc','sequence_match','link_ready','phase_range','native_owner','native_compares','events_clear','dynamic_zero')
def install_loop(b,D,TAG):
 def inc(n):
  return [f'ldrb r0,[r5,#{n}]','cmp r0,#255','it lo','addlo r0,#1',f'strb r0,[r5,#{n}]']
 ops=['push.w {r0-r7,r12,lr}','mrs r7,apsr',f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne.w done','adds r5,#76',
  'ldrb.w r0,[r4,#0x146]','cmp r0,#5','bne.w done','ldrb.w r0,[r4,#0x148]','cmp r0,#0xa8','bne.w done','ldrb.w r0,[r4,#0x149]','cmp r0,#0xd9','bne.w done',*inc(0),
  f'ldr r0,={SEQ:#x}','ldrb r0,[r0]','ldrb.w r1,[r4,#0x147]','eor.w r0,r0,r1,lsr #1','tst r0,#1','bne seq_done',*inc(1),'seq_done:',
  f'ldr r0,={e1.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w done',f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cbz r1,done_near','ldrb r1,[r0,#2]','cbz r1,done_near','ldrb.w r1,[r0,#0x186]','cmp r1,#8','bne.w done',f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne.w done',f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w done',*inc(2),'b phase','done_near:','b.w done','phase:',
  'ldrb.w r0,[r4,#0x14a]','cmp r0,#24','blo phase_done','cmp r0,#96','bhi phase_done',*inc(3),'phase_done:',
  f'ldr r0,={NOMINAL:#x}','ldrh r0,[r0]','cmp r0,#125','bne.w done',f'ldr r0,={MODE:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w done',f'ldr r0,={RATE:#x}','ldrb r0,[r0]','cmp r0,#128','bne.w done',f'ldr r0,={STATUS:#x}','ldrb r0,[r0]','cmp r0,#0','bne.w done',*inc(4),
  f'ldr r6,={R_TIMER:#x}']
 for off,value in ((0x510,5),(0x200,8),(0x508,0),(0x54c,125),(0x548,108),(0x544,109),(0x554,78),(0x558,115)):
  ops += [f'ldr.w r0,[r6,#{off}]',f'cmp r0,#{value}','bne.w done']
 ops += ['ldr.w r0,[r6,#0x304]','and r0,r0,#0x480000','cmp.w r0,#0x480000','bne.w done',*inc(5),'ldr.w r0,[r6,#0x14c]','ldr.w r1,[r6,#0x158]','orrs r0,r1','bne events_done',*inc(6),'events_done:','ldr.w r0,[r6,#0x540]','ldr.w r1,[r6,#0x550]','orrs r0,r1','bne done',*inc(7),
  'done:','msr apsr_nzcvq,r7','pop.w {r0-r7,r12,lr}',f'ldr r8,={SEQ:#x}','ldrb.w r0,[r4,#0x147]','ldr.w pc,=0x23003849','.ltorg']
 h=b.code('passive_ack77',ops)
 M._veneer(b,SITE,h,'dff8088294f84701','W77 CRC-valid pre-sequence passive ACK telemetry')
 return {'passive':h}