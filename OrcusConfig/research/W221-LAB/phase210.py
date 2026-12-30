"""W210 phase reference producer and TIMER131 slew. All offsets in existing HW state.
14 previous event, 18 reference, 24 sequence,25 source+1,26 valid,27 phase,
28 short count,2a long count,2c last frame count,78 stalled ticks,7c recoveries.
"""
from pair import M,assemble
import phase_obs_firmware as e
import struct

def install(b):
    # Producer runs under PRIMASK. r0=transport, r1=sequence, r2=reported phase.
    ref=b.code('ref208',[
      'ldr r3,=0x23024000','ldr r5,[r3,#0x30]','ldr r6,=0x57313637','cmp r5,r6','bne out',
      'ldrb r5,[r3]','cmp r5,#3','bne out',
      f'ldr r5,={e.TRANSPORT:#x}','ldrb r5,[r5]','cmp r5,r0','bne out',
      f'ldr r5,={M.TICKS:#x}','ldrb r5,[r5]','cmp r5,#8','bne bad',
      f'ldr r5,={M.DIVIDER:#x}','ldrb r5,[r5]','cmp r5,#1','bne bad',
      f'ldr r5,={e.GRTC:#x}','ldrd r5,r6,[r5]','lsrs r6,#20','bne bad',
      'ldr r6,[r3,#20]','subs r6,r5,r6',
      'ldrh r7,[r3,#36]','adds r0,#1',
      # Ignore short RF retransmissions without moving the cadence anchor
      # or dropping an unconsumed reference. Longer gaps still reseed.
      'orr r4,r1,r0,lsl #8','cmp r0,#2','bne update','cmp r4,r7','bne update',
      'cmp r6,#250','blo out','update:','str r5,[r3,#20]','strh r4,[r3,#36]',
      'lsrs r4,r7,#8','cmp r4,r0','bne seed','cmp r0,#1','beq wired',
      # R41 emits 0xE1 ACK every 4th SOF. A lost group need not invalidate the
      # valid reference; allow 4*n sequence steps with 500*n +/- 120 us spacing.
      # Both ACK sequence numbers were validated modulo four at ingress.
      'subs r1,r1,r7','uxtb r1,r1','cbz r1,seed','movs r4,#125','muls r4,r1',
      'subs r6,r6,r4','adds r6,#120','cmp r6,#240','bhi seed','b publish',
      'wired:','subs r6,#120','cmp r6,#10','bhi seed',
      'publish:','subs r5,r5,r2','str r5,[r3,#24]','strb r0,[r3,#38]','bx lr',
      'bad:','movs r0,#0','strh r0,[r3,#36]','seed:','movs r0,#0','strb r0,[r3,#38]',
      'out:','bx lr','.ltorg'])
    enter=['push.w {r0-r7,r12,lr}','.hword 0xf3ef,0x8c10','cpsid i']
    leave=['.hword 0xf38c,0x8810','pop.w {r0-r7,r12,lr}']
    sof=b.code('sof208',enter+['movs r0,#0','movs r1,#0','movs r2,#0',f'bl #{ref:#x}']+leave+['bx lr'])
    assert b.image.u32(0xe0897e4)==0xe080603
    b.edit(0xe0897e4,struct.pack('<I',sof|1),'W210 ordinary SOF callback')
    ack=b.code('ack208',[
      'ldrb.w r3,[r4,#0x148]','cmp r3,#0xa8','bne ordinary',
      'ldrb.w r3,[r4,#0x146]','cmp r3,#5','bne plain',
      'ldrb.w r3,[r4,#0x149]','cmp r3,#0xe1','bne plain',
      *enter,'ldrb.w r1,[r4,#0x14b]','tst r1,#3','bne drop',
      'ldrb.w r2,[r4,#0x14a]','cmp r2,#124','bhi drop',
      # W221: the former RADIO_STATE gate (bytes +0/+1/+2) is removed. Field
      # telemetry showed no_ref rejecting almost every phase-0 END, and only
      # the E1 frame format, the clock divider and the ref208 cadence rule have
      # verified meaning. ref208 still rejects stale/duplicate/unclocked ACKs.
      'movs r0,#1',f'bl #{ref:#x}',
      # Restore PRIMASK and registers, then rejoin the stock A8 branch at
      # 0x230038ae (Thumb-bit address). Stock also routes A8 frames there, so
      # the E1 interception never removes stock processing.
      'drop:','.hword 0xf38c,0x8810','pop.w {r0-r7,r12,lr}','ldr.w pc,=0x230038af',
      'plain:','movs r3,#0xa8','cmp r3,#0xa8','ldr.w pc,=0x230038af',
      'ordinary:','ldr.w pc,=0x230039a1','.ltorg'])
    M._veneer(b,0x23003998,ack,'94f84831a82b86d0','R41 ACK observer')
    # Consume at phase 0 END, well before CLEAR. Never change radio timing.
    # Experimental END target 32 us after reference. RF turnaround is uncalibrated.
    # IRQ421 saves r5:r6 for the GRTC pair across wrap/length/DMA setup.
    # Only phase 0 captures the raw END latch. CC5 publisher remains disarmed until phase 4.
    b.code('stamp210',[
      'ldr r2,=0x5f9a3000','movs r0,#0','str.w r0,[r2,#0xd4]','dsb sy',
      'ldr.w r0,[r2,#0x554]','str r0,[r4,#56]','bx lr','.ltorg'])
    # W212's deferred service capture is merged into slew208 to keep the
    # jitter-cancelling GRTC/service pairing while freeing a code pool.
    # Phase 1 publisher is live before correction arithmetic.
    slew=b.code('slew208',[
      'push {r7,lr}','.hword 0xf3ef,0x8310','cpsid i',
      # Transport change policy (W221):
      #  * state 4 is a transition marker: never reset on it.
      #  * wired (0) latches the new state without reset; stock firmware
      #    completes the wireless->wired USB switch itself.
      #  * RF (1) after a wired arm is the direction that used to hang; run
      #    the stock full reset path (power prep + reset reason + AIRCR),
      #    which also lets the USB/radio domains re-enumerate cleanly.
      'ldr r3,=0x2300e707','ldrb r0,[r3]','ldrb r1,[r4,#0x69]',
      'cmp r0,#0','bne chk_rf',
      'and r1,r1,#0xf8','strb r1,[r4,#0x69]','b ok',
      'chk_rf:','cmp r0,#1','bne ok',
      'and r1,r1,#7','cmp r1,#1','beq ok',
      'bl #0xe07085c',
      'ok:',
      'ldr r2,=0x5f9a3000','movs r0,#1','str r0,[r2,#0x54]',
      f'ldr r3,={e.GRTC:#x}','ldrd r5,r6,[r3]',
      'ldr.w r0,[r2,#0x554]','str r0,[r4,#60]',
      'mov.w r0,#1616','str.w r0,[r2,#0x554]',
      'mov r7,r5','mov r12,r6','ldrd r6,r0,[r4,#56]',
      'movw r2,#1997',
      'orr r1,r6,r0,lsl #16','str r1,[r4,#84]',
      'ldrb r5,[r4,#38]','movs r1,#0','strb r1,[r4,#38]','strb r1,[r4,#122]',
      'ldrb r1,[r4,#0x6a]','cmp r1,#0','mov.w r1,#64','bne count',
      'adds r1,#2','cbz r6,count','adds r1,#2','cmp r6,#1616','beq count',
      'adds r1,#2','cmp r6,#32','blo count','adds r1,#2','cmp r6,#255','bhi count',
      # The deferred 16 MHz capture cancels ISR latency jitter when GRTC is
      # converted back by (service+8)>>4. Reject only captures that cannot
      # belong to this phase-0 END (half of the shortest 1991-tick cycle),
      # instead of a 192-tick latency threshold that wireless contention trips.
      'adds r1,#2','subs r0,r0,r6','cmp r0,#996','bhs count','strb r6,[r4,#122]',
      'adds r1,#2','cbz r5,count','adds r1,#2','lsrs.w r12,r12,#20','bne count',
      'adds r1,#2',f'ldr r6,={e.TRANSPORT:#x}','ldrb r6,[r6]','adds r6,#1','cmp r6,r5','bne count',
      'adds r0,#8','lsrs r0,#4','subs r0,r7,r0','adds r1,#2',
      # The reference may have arrived after END but before service. Keep
      # it for exactly the next opportunity if within the service window.
      'ldr r6,[r4,#20]','subs r6,r6,r0','cbz r6,ready','cmp r6,#63','bhi ready',
      'strb r5,[r4,#38]','b commit','ready:','ldr r6,[r4,#24]','subs r0,r0,r6','cmp r0,#249','bls accepted',
      'count:','ldrh r0,[r4,r1]','adds r0,#1','strh r0,[r4,r1]','b commit','accepted:',
      'cmp r0,#125','it hs','subhs r0,#125','strb r0,[r4,#39]',
      'cmp r0,#30','blo later','cmp r0,#34','bls commit','cmp r0,#94','bhi later',
      'subs r2,#6','ldrh r0,[r4,#40]','adds r0,#1','strh r0,[r4,#40]','b commit',
      'later:','adds r2,#6','ldrh r0,[r4,#42]','adds r0,#1','strh r0,[r4,#42]',
      'commit:','ldr r1,=0x5f9a3548','str r2,[r1]','.hword 0xf383,0x8810','pop {r7,pc}','.ltorg'])
    return slew

def watchdog(b):
    # IRQ418 opportunities, including real TIMER130 ticks. Check again masked.
    return b.code('stall208',[
      'push {r0-r4,lr}','mov r4,r2','.hword 0xf3ef,0x8310','cpsid i',
      'ldrb r0,[r4]','cmp r0,#3','bne out','ldr r0,[r4,#4]','ldr r1,[r4,#44]',
      'str r0,[r4,#44]','cmp r0,r1','bne progress','ldrb r0,[r4,#120]','adds r0,#1',
      'strb r0,[r4,#120]','cmp r0,#16','blo out',
      'ldr r1,=0x5f9a5000','ldr.w r0,[r1,#0x108]','cbnz r0,pend',
      'ldr.w r0,[r1,#0x104]','cbnz r0,pend','ldrb r0,[r4,#33]','cbnz r0,reset',
      # Only force a STOP handshake for a transfer with STARTED and no END.
      # Keep waiting for STOPPED. Never release DMA ownership on timeout.
      'ldr.w r0,[r1,#0x100]','cbz r0,restart','ldr r2,=0x5f9a3000','movs r0,#1','str r0,[r2,#4]','dsb sy',
      'ldr.w r2,[r1,#0x108]','cbnz r2,late','strb r0,[r4,#33]','str r0,[r1,#4]','b record',
      'late:','ldr r2,=0x5f9a3000','str r0,[r2]','b pend','restart:',
      # START is idempotent while counting. No forced DMA or bank change.
      'ldr r1,=0x5f9a3000','ldr.w r0,[r1,#0x200]','cmp r0,#4','bne reset',
      'movs r0,#1','str r0,[r1]','b record',
      'pend:','ldr r1,=0xe000e234','movs r0,#32','str r0,[r1]',
      'record:','ldr r0,[r4,#124]','adds r0,#1','str r0,[r4,#124]',
      'reset:','movs r0,#0','str r0,[r4,#36]','progress:','movs r0,#0','strb r0,[r4,#120]',
      'out:','.hword 0xf383,0x8810','pop {r0-r4,pc}','.ltorg'])


