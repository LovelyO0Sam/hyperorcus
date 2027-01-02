"""W281: gate skip reason buckets (schema 0x025c).

W280 counts a gate beat lost to recovery as a skip (HW+82) at the
next schedule, preserving close = release + skip + pending, but
the skip total carries no cause. W281 partitions that same skip
total by the last late event recorded for the lost beat:

- bucket 0 (HW+148) other: no late force-release was recorded
  for the beat (lost to recovery / never published / phase 1).
- bucket 1 (HW+149) late close: the close segment (phase 2) was
  late and the guard force-released at capture+48.
- bucket 2 (HW+150) late release: the release segment (phase 3)
  was late and force-released at capture+48.
- bucket 3 (HW+151) extreme late: capture+48 exceeded 1920 and
  the force-release was capped to 96 into the next cycle.

The guard records the reason in HW+143 (the W280 reserved
skip-streak byte) when it force-releases a gate segment; the
reason is cleared with pending when the release END is counted
(NEXT strh at HW+142 covers both bytes) and at every schedule
(edge strh sets pending=1, reason=0) and at arm. If the beat
then completes, no bucket moves: buckets count only beats that
are actually lost, so bucket sum == skip total until a bucket
saturates. Buckets are saturating bytes (255 max); the u16 skip
total and the B5 identity are unchanged, and after saturation
the bucket sum is a lower bound, never an overcount. Arm resets
the bucket word with the other gate counters (one epoch).

Exposure: delivery page4 word7 switches from HW word30
(HW+120..123 watchdog/queue/stale bytes) to HW word37
(HW+148..151 buckets). The adaptive sampling stage refinement
that read HW+121 from word7 therefore degrades to
first/second-address unknown on W281; the missed-stage byte
(HW+42, word6) is unchanged. Gate sampling shows the four
bucket deltas. Adaptive/continuous behavior is otherwise
W280 verbatim; reason recording runs only on the gate
force-release path, which adaptive/continuous never take.
"""
import recipe276, recipe280

share_tails = recipe280.share_tails
consumer = recipe280.consumer
producer = recipe280.producer
TX = recipe280.TX
NEXT = recipe280.NEXT
AFTER_READ = []

# Bucket indices in HW+148..151; HW+143 holds the pending reason.
OTHER, LATE_CLOSE, LATE_RELEASE, EXTREME = 0, 1, 2, 3


def bucket_for(phase, capture_plus_48):
    """Reason recorded for a force-released gate segment."""
    if capture_plus_48 > 1920:
        return EXTREME
    return phase - 1 if phase in (2, 3) else OTHER


def install(b,fix_pop=False):
    # recipe280.install with the lost-beat skip partitioned into
    # the HW+148..151 saturating bucket bytes by HW+143 reason.
    # r1 is dead at edge entry (store280 reloads it); r0 kind and
    # r2 period stay live. Reason is only ever written 0..3 by
    # the guard/arm/edge/NEXT paths, so no clamp is needed.
    edge = recipe276.install(b,fix_pop=fix_pop)
    return b.code('edge281', [
        'cmp r2,#128', 'blo gate281', f'b.w #{edge:#x}',
        'gate281:',
        'ldrb r3,[r6,#78]', 'cbz r3,fresh281',
        'ldrh r3,[r6,#18]', 'adds r3,#1', 'strh r3,[r6,#18]',
        'ldrb r3,[r6,#79]', 'adds r3,#84',
        'ldrb r1,[r6,r3]', 'cmp r1,#255', 'it lo', 'addlo r1,#1',
        'strb r1,[r6,r3]',
        'fresh281:', 'movs r3,#1', 'strh r3,[r6,#78]',
        'ldr r3,[r4,#116]', 'adds r3,#1', 'str r3,[r4,#116]',
        'cmp r0,#1', 'beq motion281',
        'ldrb r3,[r6,#80]', 'adds r3,#1', 'strb r3,[r6,#80]',
        f'cmp r3,#{recipe280.STALL_LIMIT}', 'blo normal281',
        'movs r3,#0', 'strb r3,[r6,#80]',
        'ldrh.w r3,[r4,#138]', 'adds r3,#1', 'strh.w r3,[r4,#138]',
        'movw r0,#320', 'movs r3,#3', 'b store281',
        'motion281:', 'movs r3,#0', 'strb r3,[r6,#80]',
        'normal281:', 'cmp r2,#92', 'it hi', 'movhi r2,#92',
        'movw r0,#1856', 'sub.w r0,r0,r2,lsl #4', 'movs r3,#2',
        'store281:', 'ldr r1,=0x5f9a354c', 'str r0,[r1]',
        'movw r0,#256', 'str r0,[r1,#4]', 'bx lr', '.ltorg'])


def guard(b, route):
    # recipe280.guard with the force-release reason recorded in
    # HW+143. Everything else, including the B1 Thumb-bit fix,
    # B2 force-release values and B5 skip counting, is verbatim.
    b.code('abort263', ['bx lr'])
    b.code('deadline256', ['bx lr'])
    return b.code('deadline281', [
        'cmp r3,#3', 'bhi ok274',
        'ldr r5,=0x5f9a3000', 'ldr r2,[r5,#0x554]', 'movs r0,#1',
        'str r0,[r5,#84]', 'dsb sy',
        'movs r0,#8', 'mov r12,r0',
        'poll:', 'ldr r0,[r5,#0x554]', 'cmp r0,r2', 'bne ready',
        'subs.w r12,r12,#1', 'bne poll',
        'ready:', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
        'cbnz r6,wrapped_j', 'ldr r2,[r5,#0x148]', 'cbnz r2,wrapped_j',
        'cmp r0,#1984', 'blo in_time', 'cbnz r3,wrapped_j',
        'b rescue278',
        'wrapped_j:', 'b wrapped',
        'ok_j:', 'b ok274',
        'in_time:', 'cbz r3,ok_j', 'cmp r0,#1616', 'beq count274',
        'ldrb r2,[r4,#1]', 'cbz r2,check274',
        'movw r2,#1616', 'str r2,[r5,#0x554]',
        'check274:', f'ldr r2,={route:#x}', 'ldrb r2,[r2,r3]',
        'add r5,r2',
        'ldr r6,[r5,#0x540]', 'adds r0,#48', 'cmp r0,r6', 'bls ok274',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo ordinary',
        'b late274',
        'ordinary:', 'ldr r2,[r4,#124]', 'lsls r2,#16',
        'bpl ordinary_old',
        # Late gate segment: force-release as W280 and record why
        # (phase2 close -> 1, phase3 release -> 2, phase1 -> 0,
        # capped extreme -> 3) for the skip bucket if this beat
        # is then lost before its release END.
        'cmp r0,#1920', 'bhi extreme281',
        'subs r2,r3,#1', 'b reason281',
        'extreme281:', 'movs r2,#3', 'movs r0,#96',
        'reason281:', 'strb.w r2,[r4,#143]',
        'ldr r2,=0x5f9a354c', 'str r0,[r2]',
        'movs r3,#3', 'bx lr',
        'ordinary_old:', 'cmp r3,#3', 'beq release', 'cmp r3,#1',
        'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]',
        'bx lr',
        'late274:', 'subs r2,r0,r6',
        'cmp r2,#36', 'bls keep274',
        'movs r2,#0', 'strb r2,[r4,#40]', 'movs r2,#1', 'strb r2,[r4,#42]',
        'ldrh r2,[r4,#138]', 'adds r2,#1', 'strh r2,[r4,#138]',
        'keep274:', 'adr r12,keep_cont', 'adds r12,#1', 'b inc82',
        'keep_cont:', 'movw r2,#1956', 'cmp r0,r2', 'bhs early274',
        'adds r0,#16', 'cmp r0,#1984', 'it hi', 'movhi r0,#1920',
        'str r0,[r5,#0x540]', 'bx lr',
        'early274:', 'movs r0,#96', 'str r0,[r5,#0x540]', 'bx lr',
        'count274:', 'mov r12,lr', 'b inc82',
        'ok274:', 'bx lr',
        'wrapped:', 'adr r12,wrap_cont', 'adds r12,#1', 'b inc82',
        'wrap_cont:', 'cbz r3,rescue278', 'cmp r0,#1616', 'beq ok274',
        'b check274',
        'classic:', 'cmp r3,#0', 'beq ok274', 'b check274',
        'rescue278:', 'cmp r0,#512', 'bhi near_end278',
        'adds r0,#96', 'b set278',
        'near_end278:', 'cmp r0,#1984', 'blo ok274', 'movs r0,#96',
        'set278:', 'str r0,[r5,#0x540]', 'bx lr',
        'inc82:', 'ldr r2,[r4,#124]', 'lsls r2,#8', 'bmi inc82_do',
        'lsls r2,#8', 'bpl inc82_do', 'bx r12',
        'inc82_do:', 'ldrh r2,[r4,#82]', 'adds r2,#1',
        'strh r2,[r4,#82]', 'bx r12', '.ltorg'])


def delivery(b):
    # recipe276.delivery with word7 = HW word37 (skip buckets
    # HW+148..151) instead of HW word30 (HW+120..123).
    assert b.image.u32(0xe06ecc8) == 0x2300e02a
    return b.code('delivery264', [
        'push {r7,lr}',
        'ldr r6,=0x23024000', 'adr r2,table',
        f'bl #{b.symbols["snapshot_words"]:#x}',
        'ldr r2,=0x2300e02e', 'ldrh r0,[r2]', 'strh r0,[r1]',
        'ldrh r0,[r2,#2]', 'strh r0,[r1,#2]',
        '.hword 0xf387,0x8810', 'pop {r7,pc}', '.ltorg', '.align 2',
        'table:', '.byte 11,0,1,13,27,25,2,10,37,34,35,31'])
