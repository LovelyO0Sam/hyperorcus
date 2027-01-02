"""W210 phase reference producer and TIMER131 slew. All offsets in existing HW state.
14 previous event, 18 reference, 24 sequence,25 source+1,26 valid,27 phase,
28 short count,2a long count,2c last frame count,78 stalled ticks,7c recoveries.
"""
from pair import M,assemble
import phase_obs_firmware as e
import struct

def install(b,corrected=False,probe=False,paired=False,r1=False,w236=False,w238=False,dup_fix=False,gate=False,clear_lift=False,strict_ref=False,ref_seed=False,slim284=False):
    # Producer runs under PRIMASK. r0=transport, r1=sequence, r2=reported phase.
    # W238 appends read-only rejection counters at 0x23024080 (free RAM above
    # stock's RAM end 0x230239A8) and stops long same-seq retransmissions from
    # moving the cadence anchor before they are discarded.
    ref_ops=[
      'ldr r3,=0x23024000','ldr r5,[r3,#0x30]','ldr r6,=0x57313637','cmp r5,r6','bne out',
      'ldrb r5,[r3]','cmp r5,#3','bne out',
      *(['ldr r5,=0x2300e70c','ldrb r6,[r5]','cmp r6,r0','bne out',
         'ldrb r6,[r5,#7]','cmp r6,#1','bne bad',
         'sub.w r5,r5,#0x518','ldrb r6,[r5]','cmp r6,#8','bne bad'] if slim284 else
        [f'ldr r5,={e.TRANSPORT:#x}','ldrb r5,[r5]','cmp r5,r0','bne out',
         f'ldr r5,={M.TICKS:#x}','ldrb r5,[r5]','cmp r5,#8','bne bad',
         f'ldr r5,={M.DIVIDER:#x}','ldrb r5,[r5]','cmp r5,#1','bne bad']),
      f'ldr r5,={e.GRTC:#x}','ldrd r5,r6,[r5]','lsrs r6,#20','bne bad',
      'ldr r6,[r3,#20]','subs r6,r5,r6',
      'ldrh r7,[r3,#36]','adds r0,#1',
      # Ignore short RF retransmissions without moving the cadence anchor
      # or dropping an unconsumed reference. W238 also ignores longer
      # same-sequence retransmissions (counted together) without moving
      # the cadence anchor.
      'orr r4,r1,r0,lsl #8','cmp r0,#2','bne update','cmp r4,r7','bne update',
      *(['movs r4,#0','b count_reject'] if w238 else (['b out'] if dup_fix else ['cmp r6,#250','blo out'])),
      'update:','str r5,[r3,#20]','strh r4,[r3,#36]',
      # Keep raw arrival for short retry rejection and IRQ service ordering.
      # Compare the reconstructed SOF times, including the first seed.
      *(['ldr r6,[r3,#24]','subs r5,r5,r2','str r5,[r3,#24]','subs r6,r5,r6'] if corrected else []),
      'lsrs r4,r7,#8','cmp r4,r0','bne seed','cmp r0,#1','beq wired',
      # R41 emits 0xE1 ACK every 4th SOF. A lost group need not invalidate the
      # valid reference; allow 4*n sequence steps with 500*n +/- 120 us spacing.
      # Both ACK sequence numbers were validated modulo four at ingress.
      'subs r1,r1,r7','uxtb r1,r1','cbz r1,seed','movs r4,#125','muls r4,r1',
      'subs r6,r6,r4','adds r6,#120','cmp r6,#240',('bhi cadence_fail' if w238 else 'bhi seed'),'b publish',
      'wired:',
      # W269: accept the first wired SOF while the cadence anchor is still
      # zero, so the reference loop can bootstrap (refs > 0, source USB
      # SOF). Without this the anchor is never stored on the seed path and
      # every subsequent SOF fails the cadence compare forever (field
      # telemetry: refs delta 0, source unknown, CC5 parked at 1616).
      *( ['ldr r4,[r3,#20]','cbz r4,publish'] if ref_seed else []),
      'subs r6,#120','cmp r6,#10','bhi seed',
      'publish:',*([] if corrected else ['subs r5,r5,r2','str r5,[r3,#24]']),'strb r0,[r3,#38]','bx lr',
      'bad:','movs r0,#0','strh r0,[r3,#36]','seed:','movs r0,#0','strb r0,[r3,#38]',
      'out:','bx lr',
    ]
    if strict_ref:
        ref_ops.insert(ref_ops.index('out:'),'strb r0,[r3,#84]')
    if w238:
        ref_ops += [
          'cadence_fail:','subs r6,#120','str r6,[r3,#0x9c]',
          'movs r4,#1',
          'count_reject:','add.w r5,r3,#0x80','ldr r6,[r5,r4,lsl #2]','adds r6,#1',
          'str r6,[r5,r4,lsl #2]','cmp r4,#0','beq out','b seed',
        ]
    ref=b.code('ref208',ref_ops+['.ltorg'])
    enter=['push.w {r0-r7,r12,lr}','.hword 0xf3ef,0x8c10','cpsid i']
    leave=['.hword 0xf38c,0x8810','pop.w {r0-r7,r12,lr}']
    sof=b.code('sof208',enter+['movs r0,#0','movs r1,#0','movs r2,#0',f'bl #{ref:#x}']+leave+['bx lr'])
    assert b.image.u32(0xe0897e4)==0xe080603
    b.edit(0xe0897e4,struct.pack('<I',sof|1),'W210 ordinary SOF callback')
    drop_ops=['drop:','.hword 0xf38c,0x8810','pop.w {r0-r7,r12,lr}']
    ack=b.code('ack208',[
      'ldrb.w r3,[r4,#0x148]','cmp r3,#0xa8','bne ordinary',
      'ldrb.w r3,[r4,#0x146]','cmp r3,#5','bne plain',
      'ldrb.w r3,[r4,#0x149]','cmp r3,#0xe1','bne plain',
      *enter,'ldrb.w r1,[r4,#0x14b]','tst r1,#3','bne drop',
      'ldrb.w r2,[r4,#0x14a]','cmp r2,#124','bhi drop',
      # W223: the former RADIO_STATE gate (bytes +0/+1/+2) is removed. Field
      # telemetry showed no_ref rejecting almost every phase-0 END, and only
      # the E1 frame format, the clock divider and the ref208 cadence rule have
      # verified meaning. ref208 still rejects stale/duplicate/unclocked ACKs.
      'movs r0,#1',f'bl #{ref:#x}',
      # Restore PRIMASK and registers, then rejoin the stock A8 branch at
      # 0x230038ae (Thumb-bit address). Stock also routes A8 frames there, so
      # the E1 interception never removes stock processing.
      *drop_ops,
      # At the stock A8 continuation r3 and condition codes must match cmp r3,#0xa8.
      *([] if corrected else ['ldr.w pc,=0x230038af']),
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
    slew_ops=[
      'push {r7,lr}','.hword 0xf3ef,0x8310','cpsid i',
      # Transport change policy (W223):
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
      'movw r0,#1616','str.w r0,[r2,#0x554]',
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
      # W233: remove the intentional CC0 shift from reconstructed END.
      # Read the active compare, not the PRBS bit retained after completion.
      *(['ldr r6,=0x5f9a3540','ldr r6,[r6]','tst r6,#64','it ne','subne r0,#4'] if paired else []),
      # The reference may have arrived after END but before service. Keep
      # it for exactly the next opportunity if within the service window.
      'ldr r6,[r4,#20]','subs r6,r6,r0','cbz r6,ready','cmp r6,#63','bhi ready',
      'strb r5,[r4,#38]','b commit','ready:','ldr r6,[r4,#24]','subs r0,r0,r6','cmp r0,#249','bls accepted',
      'count:',*([] if probe else ['ldrh r0,[r4,r1]','adds r0,#1','strh r0,[r4,r1]']),'b commit','accepted:',
      'cmp r0,#125','it hs','subhs r0,#125','strb r0,[r4,#39]',
      'cmp r0,#30','blo later','cmp r0,#34','bls commit','cmp r0,#94','bhi later',
      'subs r2,#6','ldrh r0,[r4,#40]','adds r0,#1','strh r0,[r4,#40]','b commit',
      'later:','adds r2,#6','ldrh r0,[r4,#42]','adds r0,#1','strh r0,[r4,#42]',
      'commit:','ldr r1,=0x5f9a3548','str r2,[r1]','.hword 0xf383,0x8810','pop {r7,pc}','.ltorg']
    if r1:
        import recipe235
        slew_ops[slew_ops.index('cmp r6,#255')]='cmp r6,#512'
        lo=slew_ops.index('cmp r0,#30')
        slew_ops[lo:slew_ops.index('subs r2,#6')]=['ldr r6,[r4,#96]','adds r6,#1','str r6,[r4,#96]']+recipe235.DEADZONE
        if gate: slew_ops.insert(slew_ops.index("ldrb r6,[r4,#125]")+1,"and r6,r6,#127")
        # r3 is reused for transport and GRTC. Preserve the incoming PRIMASK.
        slew_ops.insert(3,'push {r2,r3}')
        slew_ops.insert(slew_ops.index('.hword 0xf383,0x8810'),'pop {r2,r3}')
    if w236:
        # Preserve CC5 stamps at +56/60, use +84 and +40 for motion diagnostics.
        for start,end in [('orr r1,r6,r0,lsl #16','str r1,[r4,#84]'),
                          ('ldrh r0,[r4,#40]','strh r0,[r4,#40]'),
                          ('ldrh r0,[r4,#42]','strh r0,[r4,#42]')]:
            del slew_ops[slew_ops.index(start):slew_ops.index(end)+1]
    if probe:
        # No rejection counter addresses in W231. Keep all validity branches.
        slew_ops=[op for op in slew_ops if op not in ('mov.w r1,#64','adds r1,#2')]
    if gate:
        # RF references arrive every fourth poll. Reuse the accepted CC2
        # for at most three intervening reads, never increment accepted.
        # HW+84..87 is unused in W243 and zeroed by arm and realignment.
        # A reference newer than END is pending, not an accepted sample.
        slew_ops[slew_ops.index('strb r5,[r4,#38]')+1]='b count'
        i=slew_ops.index('count:')+1
        slew_ops[i:i+1]=[
            'ldrb r1,[r4,#37]','cmp r1,#2','bne write_cc',
            'ldrb r1,[r4,#84]','cbz r1,write_cc','subs r1,#1',
            'strb r1,[r4,#84]','ldrh r2,[r4,#86]','b write_cc']
        i=slew_ops.index('commit:')+1
        slew_ops[i:i]=['cmp r5,#2','ite eq','moveq r0,#3','movne r0,#0',
                       'strb r0,[r4,#84]','strh r2,[r4,#86]','write_cc:']
    if clear_lift:
        # The unsigned lower bound already rejects zero.
        slew_ops.remove('cbz r6,count')
        # Discard held RF correction immediately on lift. commit with
        # source zero clears the TTL without counting a reference.
        i=slew_ops.index('ldrb r1,[r4,#0x6a]')+1
        assert slew_ops[i:i+2]==['cmp r1,#0','bne count']
        slew_ops[i:i+2]=['cbz r1,on_surface','movs r5,#0','b commit','on_surface:']
    if strict_ref:
        # The previous-cycle pairing byte is not exported by page 8.
        slew_ops.remove('strb r1,[r4,#122]')
        slew_ops.remove('strb r6,[r4,#122]')
        # W248: only bridge ordinary missing RF slots. Invalid END stamps,
        # transport changes and stale references must cancel the held slew.
        i=slew_ops.index('movs r5,#0',slew_ops.index('cbz r1,on_surface'))
        slew_ops.insert(i,'invalidate:')
        for op in ('beq count','blo count','bhi count','bhs count','bne count'):
            slew_ops=[x if x!=op else op.replace('count','invalidate') for x in slew_ops]
        i=slew_ops.index('cbz r5,count')
        slew_ops.pop(i)
        i=slew_ops.index('cmp r6,r5')
        slew_ops.insert(i,'cbz r5,count')
        i=slew_ops.index('ldrb r1,[r4,#37]')
        slew_ops[i:i+2]=['cmp r6,#2','bne invalidate']
        # A deferred ACK needs the actual source in r6 at count too.
        i=slew_ops.index('b count')
        slew_ops.insert(i,'mov r6,r5')
        i=slew_ops.index('cmp r0,#249')
        slew_ops[i:i+2]=['movs r1,#130','cmp r5,#1','it ne','movne r1,#249','cmp r0,r1','bhi invalidate','b accepted']
        # 1616 is already outside [32,512]. Use unsigned (delta-1)
        # to defer only future arrivals 1..63 us after END.
        i=slew_ops.index('cmp r6,#1616')
        del slew_ops[i:i+2]
        i=slew_ops.index('cbz r6,ready')
        slew_ops[i:i+2]=['subs r6,#1','cmp r6,#62']
    return b.code('slew208',slew_ops)

GATE_FALLBACK=[
    # W250 gate/adaptive stall watchdog, inlined into stall208 just before
    # 'record:'. Only the sustained-stall paths (pend/late -> record) reach
    # it: stall208 runs it once per 16 consecutive TIMER130 ticks with no
    # p3 END (HW+120 saturated), i.e. once per ~2 ms of total sensor
    # silence. HW+116/117 count those events; the p3 END path clears
    # the streak on the first delivered END, so a growing streak means the
    # per-poll 07:40 pause/release writes stopped sensor tracking (field
    # report: gate and adaptive freeze the cursor). At 1024 events (~2 s, bit10 of the event counter)
    # the fallback clears the phase byte bit7, so the stock continuous
    # feedback owns the period again and the cursor always returns without
    # a power cycle; with the gate already off the byte write is inert.
    # The driver re-APPLY re-engages gate deliberately.
    'ldr r1,[r4,#116]','adds r1,#1','str r1,[r4,#116]',
    'lsls r0,r1,#21','bpl gw_pass',
    # Fire: clear the gate bit (word124 bit15 = HW+125 bit7) in one RMW.
    'ldr r0,[r4,#124]','bic r0,r0,#0x8000','str r0,[r4,#124]',
    'gw_pass:']

def watchdog(b, extended=False, tracking=False, slim284=False):
    # IRQ418 opportunities, including real TIMER130 ticks. Check again masked.
    stall_ops=[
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
      # HW+125/126 hold page 8 settings. Never carry into them on wrap.
      *(GATE_FALLBACK if tracking==250 else []),
      'record:','ldr r0,[r4,#124]','adds r0,#1',('strb r0,[r4,#124]' if extended else 'str r0,[r4,#124]'),
      'reset:','movs r0,#0','str r0,[r4,#36]',
      'progress:','movs r0,#0','strb r0,[r4,#120]',
      'out:']
    if slim284:
        # W284 pool reclaim (equivalent): TIMER = SPIM-0x2000 and
        # r1 holds SPIM at both TIMER literal loads.
        stall_ops=[op.replace('ldr r2,=0x5f9a3000','sub.w r2,r1,#0x2000')
                     .replace('ldr r1,=0x5f9a3000','sub.w r1,r1,#0x2000')
                   for op in stall_ops]
    return b.code('stall208',stall_ops+['.hword 0xf383,0x8810','pop {r0-r4,pc}','.ltorg'])
