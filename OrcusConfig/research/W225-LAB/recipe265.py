"""W265. Deadline-guard capture hardening and same-period read relaunch.

W256-W263 field data (both transports: auxiliary skips ~2/beat, valid
markers 0.0%, lock never engaged, wireless reads 5315 Hz against 8029 Hz
wired) points at two structural defects that the offline harness masked.

1. The deadline guard re-captures CC5 with a task write and reads the
   capture register a few instructions later. The capture completes in
   the 16 MHz timer domain, so the 320 MHz CPU can observe the previous
   value: the 1616 sentinel slew leaves in CC5 after every phase-0
   service. A stale sentinel reads as "now", 1664 after the margin, and
   every auxiliary compare (400..1628) sits in the past, so every launch
   was skipped on hardware. stamp210 never showed the race because it
   reads the END capture that settled microseconds earlier, and slew
   spaces its read with a GRTC access. The guard now does the same: dsb
   after the task write, a GRTC read as the settle spacer, one retry
   when the sentinel survives, and CC5 re-poisoned after every guard so
   the next guard's race window is always distinguishable. A confirmed
   capture failure records skip stage 4 (driver: 捕获) and takes the
   bounded miss, so reads stay at 8000 Hz exactly like the W263
   degradation but the failure is visible in the sampling.

2. wrap() already detects a CC0 that fired while an auxiliary
   transaction was still in flight and abandons the beat. The flag now
   survives into advance: a phase-0 launch whose CC0 already fired is
   re-aimed at capture+40 ticks (bounded 1960), so the displacement read
   still completes in the same period. The late END stamp is one of the
   values slew already rejects for phase correction.
"""
import recipe263
from pair import assemble

SENTINEL = 1616
GRTC = 0x5F99C770


def capture_now(settle=True):
    """Capture CC5 with the field-proven stamp210/slew spacing."""
    spacer = ['ldr r2,=%d' % GRTC, 'ldr r2,[r2]'] if settle else []
    return ['movs r0,#1', 'str r0,[r5,#0x54]', 'dsb sy', *spacer,
            'ldr r0,[r5,#0x554]']


def guard(b, route, elastic=None):
    # r0 = captured counter + margin (passed to elastic). r2 = attempt
    # count then route byte then compare value. r12 = sentinel, r5 =
    # TIMER base. r1 (SPIM) and r3 (phase) stay live for the caller.
    # One block, two entries: capture failure stores stage 4 (driver:
    # 捕获) and the elastic drop stores the abandoned phase. Both share
    # the score clear, U reissue and skip count.
    tail = b.code('abort265', [
        'movs r0,#4', 'lsls r0,#16', 'str r0,[r4,#40]', 'b shared',
        'miss:', 'lsls r2,r3,#16', 'str r2,[r4,#40]',
        'shared:', 'movs r3,#0', 'strb r3,[r4,#80]',
        'ldrh r0,[r4,#82]', 'adds r0,#1', 'strh r0,[r4,#82]', 'bx lr'])
    fail = tail
    miss = tail + len(assemble(
        ['movs r0,#4', 'lsls r0,#16', 'str r0,[r4,#40]', 'b #16'], 0))
    retry = elastic(b, miss) if elastic else 0
    return b.code('deadline265', [
        'cbz r3,ok', 'cmp r3,#3', 'bhi ok',
        'ldr r5,=0x5f9a3000', 'movw r12,#1616', 'movs r2,#2',
        'cap:', 'movs r0,#1', 'str r0,[r5,#0x54]', 'dsb sy',
        'ldr r0,=%d' % GRTC, 'ldr r0,[r0]',
        'ldr r0,[r5,#0x554]',
        'cmp r0,r12', 'bne ready',
        'subs r2,#1', 'bne cap',
        'b.w #%s' % hex(fail),
        'ready:',
        # Re-poison CC5 so the next guard's race window can only observe
        # the sentinel, never an earlier beat capture.
        'str r12,[r5,#0x554]',
        'ldr r2,={:#x}'.format(route), 'ldrb r2,[r2,r3]',
        'adds r0,#{:d}'.format(recipe263.MARGIN),
        'add r5,r2', 'ldr r2,[r5,#0x540]',
        'cmp r0,r2', 'bls ok',
        'ldrb r2,[r4,#126]', 'cmp r2,#128', 'bhs abort',
        # Never start a late classic pause. A release must still run
        # even when the pause END arrived after its planned compare.
        'cmp r3,#3', 'beq release', 'cmp r3,#1', 'mov.w r3,#0',
        'it eq', 'strbeq r3,[r4,#80]', 'bx lr',
        'release:', 'cmp r0,#1856', 'it ls', 'strls r0,[r5,#0x540]', 'bx lr',
        'abort:', *( ['b.w #%s' % hex(retry)] if retry else
            ['ldr r0,=0x5f938004', 'movs r2,#128', 'str r2,[r0]',
             'movs r0,#0', 'str r0,[r4,#64]', 'b #%s' % hex(miss)]),
        'ok:', 'bx lr', '.ltorg'])
