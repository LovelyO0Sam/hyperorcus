"""Three timed bank-7 probes on both SOF and ACK. HW+40..43 hold
previous late, early, middle, late. HW+64..67 are signed score (16),
signed run (8), sector (8). +121 probe index, +122 lost observations.
+82..83 count deadline skips modulo 65536. +123 pending U write.
Only the adaptive path owns these slots. Leave FIFO +108 untouched.
"""
import recipe243

# Reject a late auxiliary launch BEFORE publishing its DPPI link. CC5 was
# detached and saved by stamp210. Slew takes its own fresh service stamp.
# On a miss release CS (even between halves), invalidate all observations,
# retry the U write next time and return straight to the 7-byte descriptor.
# W261 field data (both transports: 辅助跳过 ~1/tick, 偏早/偏晚 0 across
# whole sessions, 有效标记 0.0%, phase byte stuck at 0) proves the naive
# "now+48 >= deadline" compare skips phase 1 permanently on hardware: the
# probe triggers (352..1520, 22-95 us of the period) sit EARLIER than the
# arming moment (read END after CC5=1616 ~101 us + ISR latency), so the
# unsigned compare reads the next-period firing as "too late" and the
# skip resets r3 to 0, abandoning the whole tick. The offline harness
# stages CC5=169+delay stamps that never land in the wrap window, so
# every suite passed while the mouse skipped every launch.
# W261 form: skip only when the trigger fires within 48 ticks in the same
# period (0 <= deadline-now < 48) or has already wrapped past now within
# this period AND no later phase can still run. On a miss ADVANCE to the
# next phase (r3+1) instead of resetting to 0 - phase 2/3 triggers
# (54/70 us) stay reachable when the phase 1 U-write window is missed -
# and only abandon (r3=0) when no phase 1..3 trigger fits any more.
# W262 field data: enabling SensorLock froze the whole mouse within one
# tick of the lock byte reaching 128 (driver: 诊断命令发送失败, HID
# SetFeature dead - the MCU was in a hardfault, not busy). The W261 guard
# rewrite kept the W260 structure but moved the timer base from r5 to r7,
# and r7 is NOT in the takeover ISR's save set (push {r0-r6,lr} at hw_isr
# entry, pop {r0-r6,pc} at every exit; r7-r11 are callee-saved by the
# interrupted firmware and untouched everywhere else on the ISR path -
# recipe253's r7 users save it with their own push {r3-r7}). The gate
# (HW+126 >= 128, r3 in 1..3) passes on every locked tick, so the first
# tick after engage loaded 0x5f9a3000 into the interrupted context's r7
# and the main loop crashed on its next r7 dereference. The offline
# harness never stages or checks r7, so all 22 guard cases passed while
# the device bricked on enable. W262 restores r5 (dead at the guard call
# site - advance loads it fresh, and the field-proven W256-W260 guard
# already used it inside the save set) and a regression case now poisons
# r7-r11 around every guard run.
def guard(b,route,w261=False):
    if w261:
        # Miss tail: shared abandon body, tail-called (b.w) so its bx lr
        # returns straight to advance. The old GPIO disarm write
        # (0x5f938004 <- 128) is dropped: reaching here requires ALL of
        # CC[1]/CC[4]/CC[3] to sit within 48 ticks of now - on hardware
        # that means an ISR 53+ us after the read END, which the watchdog
        # (16 misses) fires long before - so the disarm's state clear is
        # unreachable there, and the harness never stages it either.
        miss=b.code('guard256_miss',[
            'movs r3,#0','str r3,[r4,#40]','strb r3,[r4,#80]',
            'ldrh r0,[r4,#82]','adds r0,#1','strh r0,[r4,#82]','bx lr'])
        # Main block, sized to the proven 62-byte slot. Wrap-aware
        # skip-advance: a trigger below now (fires next period) or within
        # 48 ticks (no setup margin) moves to the next phase instead of
        # abandoning the tick - phase 2/3 triggers (54/70 us) stay
        # reachable when the phase 1/2 windows are missed, which is the
        # field-proven every-tick skip of W256-W260.
        return b.code('deadline256',[
            'cbz r3,ok','cmp r3,#3','bhi ok','ldrb r0,[r4,#126]','cmp r0,#128','blo ok',
            'ldr r5,=0x5f9a3000',
            'loop:','movs r0,#1','str r0,[r5,#0x54]',
            f'ldr r2,={route:#x}','ldrb r2,[r2,r3]','ldr r0,[r5,#0x554]',
            'add.w r2,r2,#0x540','ldr r2,[r5,r2]','subs r0,r2,r0',
            'bcc next','cmp r0,#48','blo next','b ok',
            'next:','adds r3,#1','cmp r3,#3','bls loop',
            f'b.w #{miss:#x}','ok:','bx lr','.ltorg'])
    return b.code('deadline256',[
        'cbz r3,ok','cmp r3,#3','bhi ok','ldrb r0,[r4,#126]','cmp r0,#128','blo ok',
        'ldr r5,=0x5f9a3000','movs r0,#1','str r0,[r5,#84]',
        f'ldr r2,={route:#x}','ldrb r2,[r2,r3]','ldr r0,[r5,#0x554]',
        'adds r0,#48','add r5,r2','ldr r2,[r5,#0x540]','cmp r0,r2','blo ok',
        'ldr r0,=0x5f938004','movs r2,#128','str r2,[r0]',
        'movs r3,#0','str r3,[r4,#40]','strb r3,[r4,#80]',
        'ldrh r0,[r4,#82]','adds r0,#1','strh r0,[r4,#82]',
        'ok:','bx lr','.ltorg'])


# CC4/CC3 read pairs at 22/36, 54/68 and 81..98/+14 us.
# Put the optional U write in the idle space AFTER the first marker.
def next_ops(middle):
    return [
        'ldrb r0,[r4,#126]','cmp r0,#128','blo ordinary_write',
        'cmp r3,#3','bne inc_phase',
        'ldr r0,=0x2fc0e814','ldrb r0,[r0]','ldrb r2,[r4,#121]',
        'add r5,r4,r2','strb r0,[r5,#41]','cmp r2,#2','bhs last_probe',
        'adds r2,#1','strb r2,[r4,#121]','movs r3,#2',
        'cmp r2,#1','bne final_slot','ldrb r0,[r4,#123]','cbz r0,no_write','movs r3,#1',
        'no_write:',f'movw r2,#{middle+224}','b program_pair',
        'final_slot:','ldr r2,[r4,#112]',
        'program_pair:','ldr r0,=0x5f9a354c','str r2,[r0]','subs r2,#224','str r2,[r0,#4]','b next_done',
        'last_probe:','movs r3,#0','b next_done','ordinary_write:']+recipe243.NEXT

NEXT=next_ops(864)

def install(b,late=False,schedule=None):
    if schedule:
        early,write,acquire,target=schedule.EARLY,schedule.WRITE,schedule.ACQUIRE,schedule.TARGET
    else:
        early,write,acquire,target=864 if late else 352,720,1520,1664
    return b.code('edge256',[
        'ldrb r1,[r4,#81]','cbnz r1,paired',
        'seed:','and r1,r2,#127','b discard',
        'paired:','cbz r0,discard','ldrb r3,[r4,#106]','cbnz r3,discard',
        'cmp r0,#2','bne usable','ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]','b usable',
        'discard:','movs r0,#0','str r0,[r4,#40]','str r0,[r4,#64]',
        'strb r0,[r4,#122]','b center',
        'usable:','ldrb r0,[r4,#40]','ldrb r5,[r4,#41]','ldrb r6,[r4,#43]',
        'strb r6,[r4,#40]',
        # Accept exactly one change among the four endpoints. Intermediate
        # third values or a return to the previous byte cannot cast a vote.
        'cbz r0,stale','cbz r6,stale','cmp r0,#255','beq stale',
        'cmp r6,#255','beq stale','cmp r0,r6','beq stale',
        'ldrb r3,[r4,#42]','cmp r5,r0','bne lag',
        'cmp r3,r0','beq near','cmp r3,r6','bne stale','movs r3,#2','b positive',
        'near:','movs r3,#3',
        'positive:','movs r5,#1','ldr r0,[r4,#76]','adds r0,#1','str r0,[r4,#76]','b vote',
        'lag:','cmp r5,r6','bne stale','cmp r3,r6','bne stale',
        'movs r3,#1','rsbs r5,r3,#0','ldr r0,[r4,#116]','adds r0,#1','str r0,[r4,#116]','b vote',
        # No fresh direction. Hold the learned center, then try the user
        # seed before dropping the history completely at twenty misses.
        'stale:','ldrb r3,[r4,#122]','adds r3,#1','strb r3,[r4,#122]',
        'cmp r3,#20','bhs seed','cmp r3,#1','bne drift',
        # A single dropout during a saturated run can coast for one poll.
        'ldrsb r0,[r4,#66]','cmp r0,#0','it mi','rsbmi r0,r0,#0','cmp r0,#6','bne center',
        'ldrb r2,[r4,#80]','cbz r2,center','b schedule',
        'drift:','cmp r3,#7','blo center',
        'subs r2,#128','cmp r1,r2','it hi','subhi r2,#2','b clamp',
        'vote:','movs r0,#0','strb r0,[r4,#122]',
        'ldrb r0,[r4,#127]','ands r6,r0,#7','beq center',
        # A crossing between sectors 1 and 2 straddles early, opposite
        # the intended lock boundary (3/1). Reacquire from the user U.
        'ldrb r0,[r4,#67]','strb r3,[r4,#67]','cbz r0,track',
        # Only boost a far transition after a preceding valid observation.
        'cmp r3,#2','it eq','addeq r6,#4',
        'adds r0,r0,r3','cmp r0,#3','bne track',
        # Asymmetric because only sector 2 adds a large positive drive.
        'subs r1,r2,#128','cmp r3,#1','ite eq','addeq r1,#6','subne r1,#2','movs r0,#0','b run',
        'track:','ldrsh r0,[r4,#64]',
        'run:','ldrsb r2,[r4,#66]','muls r2,r5','it mi','movmi r2,#0',
        'adds r2,#1','cmp r3,#2','beq weight',
        'cmp r2,#2','bhi weight','cmp r6,#1','it hi','subhi r6,#1',
        'weight:','cmp r2,#6','blo single','movs r2,#6',
        'add r0,r0,r5,lsl #1','adds r0,r0,r5',
        'single:','muls r2,r5','strb r2,[r4,#66]',
        'ldrb r3,[r4,#127]','ands r3,r3,#248','it eq','moveq r3,#40',
        'adds r0,r0,r5','ite mi','rsbmi r2,r0,#0','movpl r2,r0',
        'cmp r2,r3','blo hold','adds r1,r1,r5','movs r0,#0',
        'hold:','strh r0,[r4,#64]',
        'cmp r1,#80','it lo','movlo r1,#80','cmp r1,#105','it hi','movhi r1,#105',
        'mla r2,r5,r6,r1',
        'clamp:','cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b schedule',
        'center:','mov r2,r1',
        # Shift both halves of the last read by 32 ticks per commanded
        # offset. Bound this prediction independently of the user's gain.
        'schedule:','ldr r0,[r4,#4]','cmp r0,#3','bhs ready',
        # Give the first three polls one U of extra acquisition margin.
        'ldrb r3,[r4,#127]','lsls r3,#29','beq ready','cmp r1,#80','it hi','subhi r2,r1,#1',
        'ready:','strb r1,[r4,#81]','ldrb r0,[r4,#80]',
        'movs r3,#0','strb r3,[r4,#121]','cbz r0,nominal',
        'adds r3,r0,r2','sub r3,r3,r1,lsl #1','ssat r3,#3,r3',
        'nominal:',f'movw r1,#{target}','sub r1,r1,r3,lsl #5',
        # Keep the target stationary for the first sixteen motion bursts.
        'ldr r3,[r4,#4]','cmp r3,#16','it lo',f'movwlo r1,#{acquire}','str r1,[r4,#112]',
        'ldr r1,=0x5f9a3544',f'movw r3,#{write}','str r3,[r1]',
        f'movw r3,#{early}','str r3,[r1,#12]','adds r3,#224','str r3,[r1,#8]',
        'subs r0,r0,r2','strb r0,[r4,#123]','movs r3,#2','strb r2,[r4,#80]',
        'ldr r0,=0x2fc0e809','strb r2,[r0]','bx lr','.ltorg'])
