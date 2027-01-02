"""W253/W254 dual marker controller, shared by wired SOF and Crystal ACK.

HW+40..43 previous late/early/late/pair index, +64..67 signed 16-bit
balance and direction streak. +108 belongs to fifo.dispatch, not the PLL.
+112 is the late CC3 compare (manual arm has no boot worker). +80..83
and the two raw direction counters retain the W252 layout. +122 counts
unusable marker pairs (the old service stamp is absent since W248).
"""
import recipe243
from pair import assemble


def axis_guard(b):
    # Stock 1.10 sets 00:5B to 40 after sensor reset and queue reset.
    # Keep the factory value. Never negate motion based on a guessed sign.
    guard=b.code('axis253',[
        'push {r2-r4,lr}','movs r4,#2',
        'retry:','movs r0,#127','movs r1,#0','bl #0xe06dae0','cbz r0,fail',
        'movs r0,#91','movs r1,#64','bl #0xe06dae0','cbz r0,fail',
        'movs r0,#91','mov r1,sp','bl #0xe06db50','cbz r0,fail',
        'ldrb r0,[sp]','cmp r0,#64','beq ok',
        'fail:','subs r4,#1','bne retry','movs r0,#0','pop {r2-r4,pc}',
        'ok:','movs r0,#1','pop {r2-r4,pc}'])
    for site in (0xe07f1ac,0xe07f8b6):
        expected=assemble(['movs r1,#64','movs r0,#91','bl #0xe06dae0'],site-4)
        assert b.image.get(site-4,8)==expected
        b.bl(site,guard,'W253 retry and verify stock axis write')
    return guard


def sync_enter(axis,legacy_apply,wr,gate278=False,gate280=False,fix293=False):
    # hw_arm_a passes the HW base in r4. Retain it through the table loop
    # so adaptive mode uses the requested period even before the first ISR.
    # 0D:48 belongs to the stock profile. Reject pending profile writes at
    # 0x2300ded8 or an occupied SPI bus at 0x2300e1ec before bank selection.
    # W293: gate280 U selection pushed occupied 138B from
    # the cbnz (range +126); Keystone silently truncated
    # it into the not_ready check, so W280-W292 ignored
    # an occupied SPI BUSY and wrote the sync table
    # anyway. cmp/bne reaches (+2B).
    return [
        'push {r3-r7,lr}','ldr r7,=0x2300df78','ldr r0,[r7]',
        *(['cmp r0,#0','bne occupied'] if fix293 else ['cbnz r0,occupied']),
        'movs r0,#1','str r0,[r7]','dsb sy',
        'ldrb r0,[r7,#628]','cbnz r0,not_ready',
        'ldr r0,[r7,#-160]','cbnz r0,not_ready',
        'ldr r1,=0x2300bb80','ldr r0,[r1]','cbz r0,not_ready',
        'ldr r0,[r1,#4]','cbz r0,not_ready',
        f'ldr r6,={wr|1:#x}','adr r5,tab_cfg',
        'loop:','ldrb r0,[r5]','cmp r0,#255','beq finish',
        'ldrb r1,[r5,#1]','cmp r0,#0x42','bne send',
        *(['ldr r3,[r4,#124]','lsls r3,#8','bmi use_seed280',
           'lsls r3,#8','bpl send','movs r1,#91','b send',
           'use_seed280:','ubfx r2,r3,#24,#7','mov r1,r2']
          if gate280 else
          ['ldr r3,[r4,#124]','ubfx r2,r3,#16,#7','lsls r3,#16',
           'bpl send','mov r1,r2']
          if gate278 else
          ['ldrb r2,[r4,#126]','subs r2,#128','it hs','movhs r1,r2']),
        'send:','blx r6','cbz r0,fail','adds r5,#2','b loop',
        'finish:',f'bl #{axis:#x}','cbz r0,fail',
        'movs r0,#127','movs r1,#7','blx r6','cbz r0,fail',
        f'bl #{legacy_apply:#x}','cbz r0,fail','pop {r3-r7,pc}',
        'fail:','adr r0,tab_cfg','cmp r5,r0','beq first_failed',
        'movs r0,#127','movs r1,#0','blx r6','cbz r0,restore_failed',
        'bl #0xe07f348','cbz r0,restore_failed','movs r0,#0x14','b release_gate',
        'restore_failed:','movs r0,#0x15','b release_gate',
        'first_failed:','movs r0,#0x12','b release_gate',
        'not_ready:','movs r0,#0x13','release_gate:','movs r1,#0','str r1,[r7]','pop {r3-r7,pc}',
        'occupied:','movs r0,#0x16','pop {r3-r7,pc}','.ltorg',
        'tab_cfg:','.byte 0x7f,6, 0x53,1, 0x62,1, 0x6d,0x8f, 0x6e,0x70, 0x7f,7, 0x42,0x19, 0x7f,0, 0x7f,7, 0x40,0x40, 0xff']


# Keep tSRAD at 160 ticks by moving BOTH halves of the second probe.
NEXT=[
    'ldrb r0,[r4,#126]','cmp r0,#128','blo ordinary_write',
    'cmp r3,#3','bne inc_phase',
    'ldr r0,=0x2fc0e814','ldrb r0,[r0]','ldrb r2,[r4,#43]',
    'cbnz r2,last_probe','strb r0,[r4,#41]','movs r3,#2','strb r3,[r4,#43]',
    'ldr r0,=0x5f9a354c','ldr r2,[r4,#112]','str r2,[r0]',
    'subs r2,#160','str r2,[r0,#4]','b next_done',
    'last_probe:','strb r0,[r4,#42]','movs r3,#0','b next_done',
    'ordinary_write:']+recipe243.NEXT


def install(b, *, coast=False):
    # W254 places the nominal split 61 us apart and moves the late
    # marker 8.5 us farther from the next motion burst.
    # CC1 -> early address still leaves 71 ticks after a 57-tick write.
    write, early, late = (272,400,1376) if coast else (320,512,1512)
    streak = 4 if coast else 6
    return b.code('edge254' if coast else 'edge253',[
        # recipe242 passes 0 for rejection, 1 for motion, 2 for no motion.
        'ldrb r1,[r4,#81]','cbnz r1,paired','and r1,r2,#127','b discard',
        'paired:','cbz r0,discard','ldrb r3,[r4,#106]','cbnz r3,discard',
        'cmp r0,#2','bne usable','ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]','b usable',
        'discard:','movs r0,#0','str r0,[r4,#40]','str r0,[r4,#64]',
        'strb r0,[r4,#122]','b center',
        'usable:','ldrb r0,[r4,#40]','ldrb r5,[r4,#41]','ldrb r6,[r4,#42]',
        'strb r6,[r4,#40]','strb r5,[r4,#82]','strb r6,[r4,#83]',
        # Only a single transition with valid endpoints can vote.
        *(['ldrb r3,[r4,#122]','adds r3,#1','strb r3,[r4,#122]',
           'cbz r0,stale','cbz r6,stale'] if coast else
          ['cmp r0,r6','beq stale','cbz r0,stale','cbz r6,stale']),
        'cmp r0,#255','beq stale','cmp r6,#255','beq stale',
        *(['cmp r0,r6','beq repeat'] if coast else []),
        'cmp r5,r0','bne maybe_late','movs r5,#1','ldr r0,[r4,#76]','adds r0,#1','str r0,[r4,#76]','b vote',
        'maybe_late:','cmp r5,r6','bne stale','movs r5,#1','rsbs r5,r5,#0',
        'ldr r0,[r4,#116]','adds r0,#1','str r0,[r4,#116]','b vote',
        # A sustained loss of timing evidence can put the learned center
        # outside the capture range. Re-seed from the user's validated U.
        # Only coast across two *identical valid* triples after a sustained
        # correction. Never vote, integrate or extend the stale timeout.
        # Both +4 and -4 are 4 mod 8, unique among the bounded streaks.
        *(['repeat:','cmp r5,r6','bne stale','cmp r3,#2','bhi stale',
           'ldrb r0,[r4,#66]','and r0,r0,#7','cmp r0,#4','bne center',
           'ldrb r2,[r4,#80]','b schedule','stale:','cmp r3,#12'] if coast else
          ['stale:','ldrb r0,[r4,#122]','adds r0,#1','strb r0,[r4,#122]','cmp r0,#12']),
        'blo center','and r1,r2,#127','b discard',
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
        *(['ldrb r2,[r4,#126]','subs r2,#128','subs r2,r1,r2','muls r2,r5',
           'it mi','addmi r0,r0,r5,lsl #2'] if coast else []),
        f'movs r2,#{streak}','adds r6,#1','add r0,r0,r5,lsl #1','adds r0,r0,r5',
        'single:','muls r2,r5','strh r2,[r4,#66]',
        'adds r0,r0,r5','ite mi','rsbmi r2,r0,#0','movpl r2,r0',
        'cmp r2,r3','blo hold','adds r1,r1,r5','movs r0,#0',
        'cmp r1,#80','it lo','movlo r1,#80','cmp r1,#105','it hi','movhi r1,#105',
        'hold:','strh r0,[r4,#64]','mla r2,r5,r6,r1',
        'cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b schedule',
        'center:','mov r2,r1',
        # Lead the detector by the last two commanded offsets. W254 uses
        # 36 ticks per U for damping, not a measured sensor period.
        # Bound the moving compare even for saturated gains and center steps.
        'schedule:','strb r1,[r4,#81]','ldrb r0,[r4,#80]',
        'movs r3,#0','strb r3,[r4,#43]','cbz r0,nominal',
        'adds r3,r0,r2','sub r3,r3,r1,lsl #1','ssat r3,#4,r3',
        'nominal:',f'movw r1,#{late+160}',('movs r5,#36' if coast else 'movs r5,#24'),'mls r1,r3,r5,r1','str r1,[r4,#112]',
        'ldr r1,=0x5f9a3544',f'movw r3,#{write}','str r3,[r1]',
        *([f'adds r3,#{early-write}','str r3,[r1,#12]','adds r3,#160','str r3,[r1,#8]'] if coast else
          [f'movw r3,#{early+160}','str r3,[r1,#8]',f'movw r3,#{early}','str r3,[r1,#12]']),
        'movs r3,#2','cmp r0,r2','beq done',
        'strb r2,[r4,#80]','ldr r0,=0x2fc0e809','strb r2,[r0]','movs r3,#1',
        'done:','bx lr','.ltorg'])

def protect_rf_sum(b):
    # The native 1.10 callback adds carried RF motion at 0x2300e040/3e
    # to the current X/Y halfwords, then truncates. Saturate like its
    # normal accumulator. Each input is halfword aligned, not word aligned.
    site=0xe072f46
    assert b.image.get(site,20).hex()=='304a3388128813442f4a338012883b8813443b80'
    assert b.image.u32(0xe073008)==0x2300e040 and b.image.u32(0xe07300c)==0x2300e03e
    add=b.code('rf_sum253',[
        'ldrsh r2,[r0]','ldrsh r3,[r0,#-4]','add r3,r2',
        'ssat r3,#16,r3','strh r3,[r0]','bx lr'])
    code=assemble(['mov r0,r6',f'bl #{add:#x}','mov r0,r7',f'bl #{add:#x}',
                   'b #0xe072f5a'],site)
    assert len(code)<=20
    b.edit(site,code,'W253 signed RF carry saturation')
