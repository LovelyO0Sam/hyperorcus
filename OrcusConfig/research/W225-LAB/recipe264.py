"""W264. Two complete per-poll probes and one optional write.

All compares in 16 MHz ticks. The last data launch must allow for a
long IRQ delay BEFORE the next CC0. CC0 has no deadline guard itself.
"""
import recipe243, recipe263

# Little endian HW+124 holds the watchdog and three config bytes.
# Test adaptive (bit 23) and gate (bit 15) in one aligned load.
AFTER_READ=['ldr r0,[r4,#124]', 'lsls r0,#8','bmi continuous',
            'lsls r0,#8','bpl continuous']+recipe263.AFTER_READ[6:]
AFTER_READ.remove("subs r0,#80")
AFTER_READ[AFTER_READ.index("addw r0,r0,#576")]="addw r0,r0,#416"


EARLY, WRITE, TARGET = 400, 904, 1628
assert min(WRITE-(EARLY+252),TARGET-5*36-252-WRITE) >= 252
assert 1991+32-(TARGET+180)-57 >= 158

def elastic(b,miss):
    # Only slide an unstarted early pair. r0 = service + 48, r5 = TIMER
    # + CC4 offset. At the limit, CC1=1080 and late address >=1196.
    # No late stand-alone dummy byte, no waiting inside the ISR.
    return b.code('elastic264',[
        'ldrb r2,[r4,#1]','cbnz r2,drop',
        'cmp r0,#544','bhi drop','adds r0,#32','str r0,[r5,#0x540]',
        'adds r0,#252','str r0,[r5,#0x53c]',
        'adds r0,#252','str r0,[r5,#0x534]','bx lr',
        'drop:','ldr r0,=0x5f938004','movs r2,#128','str r2,[r0]',
        'movs r0,#0','str r0,[r4,#64]',f'b.w #{miss:#x}', '.ltorg'])

def install(b,clamp=5,clamp_hi=None,carryover=False,keep_center=False,slim=False,fix_pop=False):
    # clamp bounds the late side (r3 >= -clamp, TARGET <= 1628+36*clamp);
    # clamp_hi optionally widens the early side (r3 <= clamp_hi).
    # slim (W276): r7 = HW+96 base so byte accesses at HW+96..127
    # use narrow encodings (edge 390B -> 376B measured). Leaf function, single exit, so
    # push/pop {r7} preserves the caller's register; no calls are
    # made with the temporarily misaligned stack.
    if clamp_hi is None: clamp_hi=clamp
    streak=4
    ops=[
        # recipe242 passes 0 for rejection, 1 for motion, 2 for no motion.
        'ldrb r1,[r4,#81]','cbnz r1,paired','and r1,r2,#127','b discard',
        'paired:','cbz r0,discard','ldrb r3,[r4,#106]','cbnz r3,discard',
        'cmp r0,#2','bne usable','ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]','b usable',
        'discard:','movs r0,#0','str r0,[r4,#40]','str r0,[r4,#64]',
        'strb r0,[r4,#122]','b center',
        'usable:','ldrb r0,[r4,#40]','ldrb r5,[r4,#41]','ldrb r6,[r4,#43]',
        *( ['ldrb r3,[r4,#42]','cbz r3,keep_end','movs r3,#0',
            'strb r3,[r4,#42]','strb r3,[r4,#40]','b stale_cnt',
            'keep_end:'] if carryover else []),
        'strb r6,[r4,#40]',
        # Only a single transition with valid endpoints can vote.
        'stale_cnt:','ldrb r3,[r4,#122]','adds r3,#1','strb r3,[r4,#122]',
           'cbz r0,stale','cbz r6,stale',
        'cmp r0,#255','beq stale','cmp r6,#255','beq stale',
        'cmp r0,r6','beq repeat',
        'cmp r5,r0','bne maybe_late','movs r5,#1','ldr r0,[r4,#76]','adds r0,#1','str r0,[r4,#76]','b vote',
        'maybe_late:','cmp r5,r6','bne stale','movs r5,#1','rsbs r5,r5,#0',
        'ldr r0,[r4,#116]','adds r0,#1','str r0,[r4,#116]','b vote',
        # A sustained loss of timing evidence can put the learned center
        # outside the capture range. Re-seed from the user's validated U.
        # Only coast across two *identical valid* triples after a sustained
        # correction. Never vote, integrate or extend the stale timeout.
        # Both +4 and -4 are 4 mod 8, unique among the bounded streaks.
        'repeat:','cmp r5,r6','bne stale','cmp r3,#2','bhi stale',
           'ldrb r0,[r4,#66]','and r0,r0,#7','cmp r0,#4','bne center',
           'ldrb r2,[r4,#80]','b schedule','stale:','cmp r3,#12',
        'blo center',*([] if keep_center else ['and r1,r2,#127']),'b discard',
        'vote:','movs r3,#0','strb r3,[r4,#122]',
        'ldrb r3,[r4,#127]','ands r6,r3,#7','beq center',
        'ands r3,r3,#248','it eq','moveq r3,#40',
        # Successive same-direction votes indicate frequency error.
        # Saturate the streak, weight those votes by four and add one U
        # of acquisition gain. W254 doubles those four points on return.
        'ldrsh r2,[r4,#66]','muls r2,r5','it mi','movmi r2,#0','adds r2,#1',
        'ldrsh r0,[r4,#64]',f'cmp r2,#{streak}','blo single',
        # A large clock step can walk all the way around both windows.
        # Favor acquisition back toward the configured seed on sustained
        # evidence only. No preference at the seed or on short reversals.
        # (center - seed) * sign < 0 means the direction is toward seed.
        'ldrb r2,[r4,#126]','subs r2,#128','subs r2,r1,r2','muls r2,r5',
           'it mi','addmi r0,r0,r5,lsl #2',
        f'movs r2,#{streak}','adds r6,#1','add r0,r0,r5,lsl #1','adds r0,r0,r5',
        'single:','muls r2,r5','strh r2,[r4,#66]',
        'adds r0,r0,r5','ite mi','rsbmi r2,r0,#0','movpl r2,r0',
        'cmp r2,r3','blo hold','adds r1,r1,r5','movs r0,#0',
        'cmp r1,#80','it lo','movlo r1,#80','cmp r1,#105','it hi','movhi r1,#105',
        'hold:','strh r0,[r4,#64]','mla r2,r5,r6,r1',
        'cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b schedule',
        'center:','mov r2,r1',
        'schedule:','strb r1,[r4,#81]','ldrb r0,[r4,#80]',
        'movs r3,#0','strb r3,[r4,#121]','cbz r0,nominal',
        'adds r3,r0,r2','sub r3,r3,r1,lsl #1',f'cmp r3,#{clamp_hi}','it gt',f'movgt r3,#{clamp_hi}',f'cmn r3,#{clamp}','it lt',f'movlt r3,#-{clamp}',
        'nominal:',f'movw r1,#{TARGET}','movs r5,#36','mls r1,r3,r5,r1','str r1,[r4,#112]',
        'ldr r1,=0x5f9a3544',f'movw r3,#{WRITE}','str r3,[r1]',
        f'movw r3,#{EARLY}','str r3,[r1,#12]','adds r3,#252','str r3,[r1,#8]',
        'subs r0,r0,r2','strb r0,[r4,#123]','movs r3,#2','strb r2,[r4,#80]',
        'ldr r0,=0x2fc0e809','strb r2,[r0]','bx lr','.ltorg']
    if slim:
        import re
        def narrow(op):
            m = re.fullmatch(r'(ldrb|strb) (r\d+),\[r4,#(\d+)\]', op)
            if m and 96 <= int(m[3]) <= 127:
                return f'{m[1]} {m[2]},[r7,#{int(m[3]) - 96}]'
            return op
        # W291 fix_pop: push lr too so pop {r7,pc} returns to
        # lr with sp balanced; push {r7} alone popped the
        # caller's stack word as pc (saved r0 in the ISR).
        ops = [('push {r7,lr}' if fix_pop else 'push {r7}'),
               'addw r7,r4,#96'] + [narrow(op) for op in ops]
        assert ops[-2] == 'bx lr'
        ops[-2] = 'pop {r7,pc}'
    return b.code('edge276' if slim else 'edge264', ops)

# 0 -> early address -> data -> [U] -> late address -> data -> 0.
# The 0x07 address and dummy share CS. HW+121 resets on each motion.
NEXT = [
    'ldrb r0,[r4,#126]', 'cmp r0,#128', 'blo ordinary_write',
    'cmp r3,#3', 'bne inc_phase',
    'ldr r0,=0x2fc0e814', 'ldrb r0,[r0]', 'ldrb r2,[r4,#121]',
    'cbnz r2,last_probe', 'strb r0,[r4,#41]',
    'movs r3,#2', 'strb r3,[r4,#121]',
    'ldrb r0,[r4,#123]', 'cbz r0,no_write', 'movs r3,#1',
    'no_write:', 'ldr r2,[r4,#112]', 'ldr r0,=0x5f9a354c',
    'str r2,[r0]', 'subs r2,#252', 'str r2,[r0,#4]', 'b next_done',
    'last_probe:', 'strb r0,[r4,#43]', 'movs r3,#0', 'b next_done',
    'ordinary_write:'] + recipe243.NEXT


def delivery(b):
    # Snapshot page 4 only. No hot-path writes. The native helper at
    # 0xe06ecac receives (submit_result,1) and updates two uint16 counters.
    # These are local RF API returns, not over-the-air acknowledgements.
    assert b.image.u32(0xe06ecc8)==0x2300e02a
    # State, reads, decoded, dispatch, wraps, realign, marker state, pair index,
    # END stamp, service stamp, page8 settings/watchdog, RF ok|busy
    return b.code('delivery264',[
        'push {r7,lr}', '.hword 0xf3ef,0x8710','cpsid i',
        'ldr r6,=0x23024000', 'adr r2,table', f'bl #{b.symbols["snapshot_words"]:#x}',
        'ldr r2,=0x2300e02e','ldrh r0,[r2]','strh r0,[r1]',
        'ldrh r0,[r2,#2]','strh r0,[r1,#2]',
        '.hword 0xf387,0x8810','pop {r7,pc}', '.ltorg', '.align 2','table:',
        '.byte 11,0,1,13,27,25,2,10,30,14,15,31'])
