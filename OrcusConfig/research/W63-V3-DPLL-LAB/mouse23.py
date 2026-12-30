from pair import *
# Separate specialization avoids changing the W16B build. All replacements
# match individual assembled instructions, and fail if the source moves.
# 56 transport, 57 mode, 58 slot countdown, 59 streak, 60 last stamp,
# 61 direction, 62 cooldown, 63 age, 64 observations, 68/72 +/- corrections,
# 76 last phase, 77 reference valid, 78-79 reserved.
def swap(s,before,after):
    indices=[i for i in range(len(s)) if s[i:i+len(before)]==before]
    assert len(indices)==1,(before,indices)
    i=indices[0];s[i:i+len(before)]=after

# Called by the timer ISR. r4 is the session, r5 timer, r6 stage.
# Window bits: 56,74,84 us. Pre/post must be low/high with fresh motion.
def window(b):
 ops=[
    'push {r3}','.hword 0xf3ef,0x8310','cpsid i',
    'movs r2,#25','strb r2,[r4,#91]',
    'ldrb r1,[r4,#37]','cmp r1,#0','bne.w reset',
    # Stuck line during nonzero motion. A stationary mouse cannot trip this.
    'cmp r0,#1','bhi.w invalid_level','ldrb r1,[r4,#87]','cmp r1,#1','bhi.w invalid_level','cmp r1,r0','bne edge','ldrb r1,[r4,#88]',
    'rsbs r0,r0,#0','lsrs r0,r0,#29','cmp r1,r0','bne.w reset',
    'ldrb r1,[r4,#89]','and r1,r1,#240','adds r1,#16','cmp r1,#240','bls.w save',
    'movs r1,#1','strb r1,[r4,#16]','movs r1,#240','b.w save',
    'edge:','cmp r0,#1','bne reset',
    # Track must qualify EACH window, including center/budget renewal.
    # Probe remains observational. Local RF lead, RF feedback and wired
    # SOF trim must be settled before accumulating sensor votes.
    'ldrb r1,[r4,#86]','cmp r1,#3','bne warm',
    'ldrb r1,[r4,#56]','cbnz r1,rf_window',
    'ldrb r1,[r4,#35]','cmp r1,#0','bne reset','ldr.w r1,[r5,#0x540]','cmp r1,#125','bne reset','b eligible',
    'rf_window:','ldrb r1,[r4,#77]','cmp r1,#1','bne reset',
    'ldrb r1,[r4,#63]','cmp r1,#8','bhi reset',
    'ldrb r1,[r4,#85]','cmp r1,#1','bne reset',
    # A previous lead acquisition is not evidence that this slot is settled.
    'ldrb r1,[r4,#82]','adds r1,#1','uxtb r1,r1','cmp r1,#2','bhi reset',
    'ldrb r1,[r4,#62]','cmp r1,#0','bne reset',
    'ldrb r1,[r4,#76]','ldrb r0,[r4,#80]','subs r1,r1,r0','adds r1,#2','cmp r1,#4','bhi reset',
    'eligible:',
    'ldrb r1,[r4,#90]','cbz r1,warm','and r0,r1,#31','cmp r0,#24','bhs warm',
    'adds r1,#1','strb r1,[r4,#90]','b reset','warm:',
    # Two consecutive center observations are required for budget renewal.
    'ldrb r1,[r4,#88]','cmp r1,#6','bne outside','ldrb r1,[r4,#89]',
    'cmp r1,#15','beq centered','movs r1,#15','b.w save',
    'centered:','movs r1,#0','strb r1,[r4,#90]','b reset',
    'outside:','movs r2,#26','cmp r1,#4','beq vote','cmp r1,#7','bne reset','subs r2,#2',
    'vote:','ldrb r1,[r4,#90]','and r0,r1,#31','cmp r0,r2','beq repeat','bic r1,r1,#31','orrs r1,r2','strb r1,[r4,#90]',
    'movs r1,#1','b save','repeat:','ldrb r1,[r4,#89]','cmp r1,#8','it hs','movhs r1,#0','adds r1,#1','cmp r1,#8','blo save',
    # Bound an uncalibrated feedback sign to four single-frame pulses
    # until two consecutive center windows (110) are observed.
    'ldrb r1,[r4,#86]','cmp r1,#3','bne count_vote',
    'ready:','ldrb r1,[r4,#90]','lsrs r1,r1,#5','cmp r1,#4','bhs reset',
    'strb r2,[r4,#91]','b reset', # reserve the pulse; count only on commit
    'count_vote:',
    'subs r2,#24','adds r1,r4,r2','adds r1,#28',
    'ldrh r0,[r1]','adds r0,#1','lsrs r2,r0,#16','it eq','strheq r0,[r1]',
    'b reset','invalid_level:','movs r1,#16','strb r1,[r4,#88]','reset:','movs r1,#0','save:','strb r1,[r4,#89]','.hword 0xf383,0x8810','pop {r3}','bx lr']
 # Rebase the private FLAG pointer inside its existing PRIMASK region;
 # most phase fields become short low-offset Thumb loads/stores.
 import re
 ops=[re.sub(r'\[r4,#(\d+)\]',lambda m:f'[r4,#{int(m.group(1))-64}]',op).replace('add.w r1,r4,#92','add.w r1,r4,#28') for op in ops]
 ops[3:3]=['ldrb r1,[r4,#12]','subs r1,#1','ldrb r2,[r4,#16]','orrs r1,r2','ldrb r2,[r4,#37]','orrs r1,r2','adds r4,#64']
 # Preserve the combined eligibility across nominal-reservation initialization.
 ops[ops.index('adds r4,#64')]='add.w r4,r4,#64'
 ops[ops.index('movs r2,#25')]='mov.w r2,#25'
 i=ops.index('strb r2,[r4,#27]');ops[i+1:i+4]=['bne reset']
 i=ops.index('.hword 0xf383,0x8810');ops.insert(i,'subs r4,#64')
 ops=[op.replace('b.w save','b save').replace('bls.w save','bls save').replace('bne.w reset','bne reset').replace('bhi.w invalid_level','bhi invalid_level') for op in ops]
 # Neither extended waveform contributes votes. Keep RF excluded until
 # the next epoch compare is actually published under PRIMASK.
 ops[3:3]=['ldrb r1,[r4,#91]','cmp r1,#128','blo ordinary',
           'bic r1,r1,#4','cmp r1,#130','beq skip_vote',
           'movs r1,#1','strb r1,[r4,#16]',
           'skip_vote:','adds r4,#64','b reset','ordinary:']
 return b.code('w23_window',ops)

def extras(b,s):
 if b is None:
    # Allow precisely three U writes, only during the additional stage.
    i=s.index('movw r0,#0x40c0')+3
    s[i-1:i]=['beq ctrl',f'ldr r0,={FLAG:#x}','ldrb r0,[r0,#86]','cmp r0,#2','blo native',f'ldr r0,={FLAG:#x}',
         'ldrb r0,[r0,#13]','cmp r0,#2','bne native','uxtb r0,r6','cmp r0,#0xc2','bne native',
         'lsrs r0,r6,#8','subs r0,#24','cmp r0,#2','bhi native']
    return
 # Shared CPURAD-only link invalidation, no MMIO writes. Preserve an
 # already-claimed pulse until its timer completion; cancel merely voted U.
 lost=b.code('w29_rf_invalidate',[
    'push {r2,r3}','.hword 0xf3ef,0x8210','cpsid i','movs r0,#0','strb r0,[r4,#77]','strb r0,[r4,#81]',
    'strb r0,[r4,#85]','strb r0,[r4,#58]','strb r0,[r4,#59]',
    'strb r0,[r4,#61]','strh r0,[r4,#78]','ldrb r1,[r4,#86]','cmp r1,#3','ittt eq','ldrbeq r1,[r4,#89]','andeq r1,r1,#240','strbeq r1,[r4,#89]',
    'movs r0,#16','strb r0,[r4,#63]',
    'ldrb r1,[r4,#86]','cmp r1,#1','beq keep_histogram',
    'ldrb r1,[r4,#91]','cmp r1,#128','it lo','movlo r1,#25',
    'strb r1,[r4,#91]','keep_histogram:','.hword 0xf382,0x8810','pop {r2,r3}','bx lr'])
 win=window(b)
 swap(s,['cmp r6,#5','bhi.w stop'],['cmp r6,#8','bhi.w stop'])
 swap(s,['.byte 46,50,91,96,106'],['.byte 46,50,91,96,106,56,74,84'])
 swap(s,['cmp r6,#5','beq wrap','cmp r6,#2','beq second'],[
    'cmp r6,#5','beq.w wrap','cmp r6,#2','beq.w second','cmp r6,#6','blo addr',
    'ldrb r7,[r4,#86]','cmp r7,#2','blo.w stop',
    'ldr r0,=0x5f93800c','ldr r0,[r0]','ubfx r0,r0,#8,#1',
    'ldrb r1,[r4,#88]','add r0,r0,r1,lsl #1','strb r0,[r4,#88]',
    'cmp r6,#6','bne sample','movs r7,#74','ldrb r1,[r4,#91]',
    'cmp r1,#25','beq.w rearm','cmp r1,#129','beq gate_close','cmp r1,#133','bne.w stop','gate_close:','movw r0,#0x40c0','movs r1,#1','b launch',
    'sample:','movs r7,#84','cmp r6,#7','beq.w rearm','movs r6,#2','movs r7,#91','b.w rearm','addr:'])
 swap(s,['second:'],['second:','ldrb r0,[r4,#86]','cmp r0,#2','blo plain','add.w r7,r4,#64',
    'mov.w r0,#0','strb r0,[r7,#24]','beq probe_close','ldrb r2,[r7,#27]',
    # Debt wins even with stale feedback, exhausted budget or a trimmed period.
    'cmp r2,#25','bne extended_check','nominal_close:','movw r0,#0x40c0','extended_launch:','movs r1,#1','movs r7,#56','movs r6,#5','b launch','extended_check:','cmp r2,#131','beq restore_u',
    'cmp r2,#24','beq pulse','cmp r2,#26','bne.w stop',
    'pulse:','ldrb r1,[r7,#22]','cmp r1,#3','bne no_pulse',
    # Claim before checking the other actuator. RF takes a tiny IRQ-
    # protected claim before setting its cooldown; neither can overtake
    # a committed sensor pulse. No mask covers any SPI operation.
    'movs r1,#128','strb r1,[r7,#27]',
    'ldrb r1,[r7,#26]','lsrs r1,r1,#5','cmp r1,#4','bhs no_pulse',
    'ldrb r1,[r4,#56]','cbnz r1,radio_pulse','ldrb r1,[r4,#35]','cbnz r1,no_pulse','ldr.w r1,[r5,#0x540]','cmp r1,#125','bne no_pulse','b allow_pulse','radio_pulse:',
    f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#2]','cbz r1,rf_lost',
    'ldrb r1,[r0,#1]','cbz r1,rf_lost',
    'ldrb.w r1,[r0,#0x186]','cmp r1,#8','bne rf_lost',
    'ldrb r1,[r7,#13]','cmp r1,#1','bne no_pulse',
    'ldrb r1,[r4,#63]','cmp r1,#8','bhi no_pulse',
    'ldrb r1,[r7,#21]','cmp r1,#1','bne no_pulse',
    'ldrb r1,[r7,#18]','adds r1,#1','uxtb r1,r1','cmp r1,#2','bhi no_pulse',
    'ldrb r1,[r4,#62]','cbnz r1,no_pulse',
    'ldrb r1,[r7,#12]','ldrb r0,[r7,#16]','subs r1,r1,r0','adds r1,#2','cmp r1,#4','bhi no_pulse',
    'allow_pulse:','ldrb r1,[r7,#26]','lsrs r1,r1,#5','adds r1,#1',
    'orr r1,r2,r1,lsl #5','strb r1,[r7,#26]',
    'mov r0,r2','b commit','rf_lost:',f'bl #{lost:#x}',
    'no_pulse:','b probe_close',
    'restore_u:','movs r1,#132','strb r1,[r7,#27]','movs r0,#25',
    'commit:','lsls r0,r0,#8','adds r0,#0xc2','b extended_launch','probe_close:','movs r0,#25','strb r0,[r7,#27]','b nominal_close','plain:'])
 swap(s,['ldrb r1,[r4,#87]'],['ldrb r1,[r4,#86]','cmp r1,#2','blo count',f'bl #{win:#x}','ldrb r0,[r4,#16]','cmp r0,#0','bne.w stop','b no_post','count:','ldrb r1,[r4,#87]'])
 swap(s,['beq first'],['beq.w first'])

class Integrated(Builder):
 def alloc(self,name,data_bytes,alignment=2):
    # Bracket the timing group in worker context as well as on each frame.
    if name in ('w16_apply_table','w16_restore_table'):
        gate=bytes.fromhex('007f0700 00404100 04404100')
        d=bytes(data_bytes)
        if name=='w16_apply_table':
            assert d[24:28]==bytes.fromhex('007f0600') and d[-12:-8]==gate[:4]
            data_bytes=d[:24]+gate+d[24:-12]+d[-8:]
        else:
            assert d[:12]==bytes.fromhex('007f0700 02400500 03400500') and d[56:60]==bytes.fromhex('007f0000')
            data_bytes=gate+d[12:56]+d[:12]+d[56:]
    return super().alloc(name,data_bytes,alignment)

 def code(self,name,source):
    if not name.startswith('w16_'):return super().code(name,source)
    # The intermediate W16 unsplit timer vector is replaced by split_timer_replay.
    # Keep its symbol but reclaim the unreachable step in the original pool.
    if name=='w16_lab_timer_step':return super().code(name,['bx lr'])
    s=list(source)
    if name=='w16_lab_init':swap(s,['movs r2,#64'],['movs r2,#96'])
    if name=='w16_request_mode':
        s=[op.replace('{r4,r5,r6,lr}','{r3-r7,lr}').replace('{r4,r5,r6,pc}','{r3-r7,pc}') for op in s]
        swap(s,['cmp r5,#1','bhi no'],[
          'movs r3,#0','cmp r5,#11','blo plain_mode','cmp r5,#16','bhi plain_mode',
          'cmp r5,#14','bls shadow','subs r5,#4','movs r3,#3','b normalize',
          'shadow:','cmp r5,#12','bls sense','subs r5,#2','movs r3,#2','b normalize',
          'sense:','movs r3,#1','normalize:',
          'subs r5,#10','cmp r5,#2','it eq','cmpeq r3,#3','it eq','moveq r5,#3','plain_mode:','movs r7,#64','cmp r5,#3','bls known','cmp r5,#40','blo.w no',
          'cmp r5,#96','bhi.w no','mov r7,r5','movs r5,#3','known:'])
        swap(s,['ldrb r0,[r0]','cmp r0,#0','bne no'],[
          'ldrb r0,[r0]','cmp r5,#1','ite eq','moveq r6,#0','movne r6,#1',
          'cmp r0,r6','bne.w no'])
        swap(s,['str r0,[r4,#36]'],['str r0,[r4,#36]']+
             # Cold session setup. Clear the same ten aligned words.
             ['movs r2,#56','clear_phase:','str r0,[r4,r2]','adds r2,#4','cmp r2,#96','blo clear_phase']+
             ['cmp r3,#3','itt eq','moveq r2,#25','strbeq r2,[r4,#91]','cmp r6,#0','it eq','moveq r1,#0','strb r1,[r4,#84]','strb r3,[r4,#86]','strb r7,[r4,#80]','strb r6,[r4,#56]','strb r5,[r4,#57]','strh r0,[r4,#28]'])
        # A second start can alias another detector after transport
        # normalization. Only idle accepts start. OFF remains idempotent.
        swap(s,['already:','ldrb r0,[r4]','cmp r0,#1','beq yes',
                'ldrb r0,[r4,#40]','cmp r0,#1','beq yes','b no'],['already:','b no'])
    if name in ('w16_lab_spi_prepare','w16_capture_worker','w16_apply_worker',
                'w16_native_worker_request','w16_lab_timer_arm','w16_split_timer_step',
                'w16_split_data_resume','w16_sof_observe'):
        reg='r1' if name in ('w16_lab_timer_arm','w16_split_data_resume') else 'r0'
        p=s.index(f'ldr {reg},={motion.TRANSPORT:#x}')+2
        if s[p].startswith('cbnz'):
            dest=s[p].split(',')[1];s[p:p+1]=[f'cmp {reg},#0',f'bne.w {dest}']
        assert s[p]==f'cmp {reg},#0'
        # r3 can hold a live SPI address. Keep it intact across the comparison.
        s[p:p+1]=['push {r3}',f'ldr r3,={FLAG+56:#x}','ldrb r3,[r3]',
                  f'cmp {reg},r3','pop {r3}']
    # Snapshot selection can leave the sensor pointed at a nonzero bank
    # before any setting has changed. Mark that ownership before capture;
    # a failed capture with no valid snapshot can recover Bank 0 alone.
    if name=='w16_capture_worker':
        i=s.index('cbz r0,capfail')
        # The preceding pair is LDR table / BL runner, validated by shape.
        assert s[i-2].startswith('ldr r0,=') and s[i-1].startswith('bl #')
        s[i-2:i-2]=['movs r1,#1','strb r1,[r4,#2]']
        swap(s,['strb r0,[r4,#1]','pop {r4,pc}'],['strb r0,[r4,#1]','movs r1,#0','strb r1,[r4,#2]','pop {r4,pc}'])
        swap(s,['cbnz r0,fail','movs r0,#1','strb r0,[r4,#2]'],['movs r1,#0','cmp r0,#0','it ne','strbne r1,[r4,#2]'])
    if name=='w16_restore_worker':
        swap(s,['ldrb r0,[r4,#1]','cbz r0,fail'],['ldrb r0,[r4,#1]','cbz r0,bank_only'])
        swap(s,['cbz r0,fail','movs r1,#0','strb r1,[r4,#1]'],['cbz r0,fail','success:','movs r1,#0','strb r1,[r4,#1]'])
        swap(s,['pop {r4,pc}','fail:'],['pop {r4,pc}','bank_only:','ldrb r0,[r4,#2]','cmp r0,#1','bne fail','movs r0,#127','movs r1,#0',f'ldr r2,={S.WRITE|1:#x}','blx r2','cmp r0,#1','beq success','fail:'])
    if name=='w16_runtime_restore':
        swap(s,['ldrb r0,[r4,#1]','cmp r0,#1','bne pending'],[])
    if name=='w16_native_worker_request':
        swap(s,['cpsid i','ldrb r0,[r4,#1]','cmp r0,#1','bne lockout'],['cpsid i','ldrb r0,[r4,#2]','cmp r0,#1','bne lockout'])
    if name=='w16_lab_spi_prepare':
        # The owned raw SPI TX buffer has 20 bytes before the RX buffer.
        # Fill both aligned dummy words while preparing the one-byte address.
        # Existing resume used exactly these same words; no new memory range.
        swap(s,['str r0,[r3,#4]','strb r0,[r3,#8]'],['str r0,[r3,#4]','str r0,[r3,#8]'])
    if name=='w16_split_data_resume':
        from split_burst_replay import tx,rx,TIMER
        # The actual address-END snapshot is owner=1, stage=4, done=0,
        # expected=8, fault=0, SOF=1, split=2 in every supported mode.
        # Word checks are stronger than the original four byte checks and
        # reduce hot-path branches. Mask out the unrelated raw-sum byte.
        swap(s,['ldrb r1,[r0,#12]','cmp r1,#1','bne fail','ldrb r1,[r0,#18]',
          'cmp r1,#2','bne fail','ldrb r1,[r0,#16]','cmp r1,#0','bne fail',
          'ldrb r1,[r0,#15]','cmp r1,#8','bne fail'],[
          'ldr r1,[r0,#12]','ldr r2,=0x08000401','cmp r1,r2','bne fail',
          'ldr r1,[r0,#16]','ubfx r1,r1,#0,#24','ldr r2,=0x020100','cmp r1,r2','bne fail'])
        # Sole installed caller is the compare-stage handler, which tests
        # transport before calling. The final transport check below protects
        # the actual launch. Remove the duplicated middle check, not either
        # boundary check; exclusive owner/BUSY/STOPPED guards are retained.
        swap(s,[f'ldr r1,={motion.TRANSPORT:#x}','ldrb r1,[r1]','push {r3}',
          f'ldr r3,={FLAG+56:#x}','ldrb r3,[r3]','cmp r1,r3','pop {r3}','bne fail'],[])
        # Preserve all initial ownership and STOPPED checks. Move the timer
        # capture/gap check after pointer and length programming, immediately
        # before taking the data-transfer ownership and clearing STOPPED.
        timing=[f'ldr r2,={TIMER:#x}','movs r1,#1','str r1,[r2,#0x48]',
          'ldr.w r1,[r2,#0x548]','cmp r1,#96','blo fail','cmp r1,#97','bhi fail',
          'ldrh r2,[r0,#24]','adds r2,#2','cmp r1,r2','blo fail']
        swap(s,timing,[])
        swap(s,['movs r1,#3','strb r1,[r0,#18]',f'ldr r1,={tx+4:#x}',
          'mov.w r2,#0xffffffff','str r2,[r1]','str r2,[r1,#4]'],[f'ldr r1,={tx+4:#x}'])
        # Only the final ownership validation, time capture and START need
        # to exclude a competing software interrupt; descriptor setup remains
        # outside. No loops, calls or waiting with IRQs masked. Restore the
        # entry PRIMASK on every return path, including already-masked entry.
        swap(s,['movs r1,#0','str.w r1,[r3,#0x108]','str.w r1,[r3,#0x104]'],
          ['movs r1,#0','str.w r1,[r3,#0x108]',
           '.hword 0xf3ef,0x8c10','cpsid i',
           'ldrb r1,[r0,#16]','cbnz r1,fail_masked','ldrb r1,[r0,#18]','cmp r1,#2','bne fail_masked',
           f'ldr r1,={motion.TRANSPORT:#x}','ldrb r1,[r1]','ldrb r2,[r0,#56]','cmp r1,r2','bne fail_masked',
           f'ldr r2,={TIMER:#x}','ldr.w r1,[r2,#0x140]','cbnz r1,fail_masked']+
          [op.replace(' fail',' fail_masked') for op in timing[1:]]+
          ['movs r1,#3','strb r1,[r0,#18]','movs r1,#0','str.w r1,[r3,#0x104]'])
        swap(s,['str r1,[r3]','mov r0,r1','bx lr','fail:'],[
          'str r1,[r3]','.hword 0xf38c,0x8810','mov r0,r1','bx lr',
          'fail_masked:','.hword 0xf38c,0x8810','fail:'])
    if name=='w16_lab_frame_done':
        # First length-verified short END completes U, second completes
        # gate close. Only the pair advances Track telemetry; both claim
        # states and the completed marker keep RF exclusion until wrap. Budget remains
        # charged for an attempted write, including timeouts/short transfers.
        swap(s,['control:','movs r3,#1','strb r3,[r2,#14]','bx lr'],[
          # Reject a pending period or next compare at every short END,
          # including nominal opens/closes. No extra capture channel.
          'control:',
          f'ldr r0,={M.TIMER_READY:#x}','ldrb r0,[r0]','cmp r0,#1','bne fault',
          f'ldr r0,={M.TIMER:#x}','ldr.w r1,[r0,#0x140]','ldr.w r0,[r0,#0x144]',
          'orrs r0,r1','bne fault',
          'ldrb r3,[r2,#91]','cmp r3,#128','blo control_done',
          'ldrb r0,[r2,#86]','cmp r0,#3','bne control_done',
          'cmp r3,#128','beq u_end',
          'cmp r3,#132','beq u_end','cmp r3,#133','beq u_end','cmp r3,#129','bne control_done',
          'ldrb r3,[r2,#90]','and r3,r3,#31','subs r3,#24','cmp r3,#0','beq count_u','cmp r3,#2','bne fault',
          'count_u:','movs r1,#130','strb r1,[r2,#91]','add.w r0,r2,#92','add r0,r3',
          'ldrh r3,[r0]','adds r3,#1','lsrs r1,r3,#16','it eq','strheq r3,[r0]',
          'b control_done','u_end:','adds r3,#1','strb r3,[r2,#91]',
          'control_done:','movs r3,#1','strb r3,[r2,#14]','bx lr'])
    if name=='w16_split_final_done':
        # Confirm the sensor still belongs to the same transport and the
        # report timer remains initialized before reading timer registers.
        swap(s,['push {r4-r6,lr}'],['push {r4-r6,lr}',
          f'ldr r4,={M.TIMER_READY:#x}','ldrb r3,[r4]','cmp r3,#1','bne amount_fail',
          f'ldr r4,={motion.TRANSPORT:#x}','ldrb r3,[r4]','ldrb r5,[r2,#56]','cmp r3,r5','bne amount_fail'])
        # On a valid, non-lifted sample, loss of the normal-mode bit must
        # request restore AFTER the last valid native motion is accounted.
        # Preserve the original fail-closed observation/quality/length tests.
        swap(s,['tst r3,#4','beq fail'],[
          'tst r3,#4','bne mode_ok','movs r3,#1','strb r3,[r2,#16]',
          'ldrb r3,[r0]','mode_ok:'])
        # Use the documented raw sum as a second freshness hint, NOT as an
        # exposure counter. Offset 19 is unused in the 96-byte state.
        swap(s,['cmp r4,r5','bne new_quality','ldrb r5,[r2,#37]'],[
          'cmp r4,r5','bne new_quality','ldrb r6,[r0,#7]','ldrb r5,[r2,#19]',
          'cmp r6,r5','bne new_quality','ldrb r5,[r2,#37]'])
        swap(s,['new_quality:','movs r5,#1','strb r4,[r2,#36]'],[
          'new_quality:','movs r5,#1','strb r4,[r2,#36]','ldrb r6,[r0,#7]','strb r6,[r2,#19]'])
        # A valid completed sample can be entered exactly once even if the
        # compare event won the race. But its phase no longer counts as
        # on-time. Latch the fault and let the existing worker restore.
        # Read existing timer events only; do not consume another CC task.
        swap(s,['bhs fail','movs r3,#0','strb r3,[r2,#15]'],[
          'bhs fail','push {r4,lr}',f'ldr r4,={M.TIMER:#x}',
          'ldr.w r3,[r4,#0x140]','ldr.w r4,[r4,#0x144]','orrs r3,r4','bne late_done',
          'ldrb r3,[r2,#13]','cmp r3,#5','beq timely_done',
          'late_done:','movs r3,#1','strb r3,[r2,#16]',
          'timely_done:','pop {r4,lr}','movs r3,#0','strb r3,[r2,#15]'])
        # rx+4 is aligned; native destination is rx+1. Source/destination
        # overlap, so load both words BEFORE any store. The middle store
        # lands at rx+4 (aligned); all other destination writes are bytes.
        # No new unaligned word access, no extra SPI bus access.
        swap(s,['mov r5,r0','movs r6,#8','copy:','ldrb r3,[r4],#1','strb r3,[r5],#1','subs r6,#1','bne copy'],[
          'ldmia r4!,{r3,r5}',
          'strb r3,[r0]','lsrs r3,#8','strh r3,[r0,#1]','lsrs r3,#16',
          'orr.w r3,r3,r5,lsl #8','str.w r3,[r0,#3]','lsrs r5,#24','strb r5,[r0,#7]'])
        swap(s,['inactive:','ldrh r6,[r2,#38]'],[
          'inactive:','tst r3,#128','it eq','moveq r5,#1',
          'ldrh r6,[r2,#38]'])
    if name=='w16_split_timer_step':
        # This handler already holds FLAG in r4; r1 is dead until the next
        # timer capture. Avoid a literal lookup and an unnecessary stack pair.
        swap(s,['push {r3}',f'ldr r3,={FLAG+56:#x}','ldrb r3,[r3]','cmp r0,r3','pop {r3}'],
               ['ldrb r1,[r4,#56]','cmp r0,r1'])
        # P0.08 level bracket only. No GPIO configuration or read during normal mode.
        swap(s,['movw r0,#0x1616'],[
          'ldrb r0,[r4,#86]','cbz r0,no_pre','ldr r0,=0x5f93800c','ldr r0,[r0]',
          'ubfx r0,r0,#8,#1','strb r0,[r4,#87]','no_pre:','movw r0,#0x1616'])
        swap(s,['wrap:'],['wrap:','ldrb r0,[r4,#86]','cbz r0,no_post',
          'ldr r0,=0x5f93800c','ldr r0,[r0]','ubfx r0,r0,#8,#1','ldrb r1,[r4,#87]',
          'add r0,r0,r1,lsl #1','add.w r1,r4,#88','add r1,r1,r0,lsl #1',
          'ldrh r0,[r1]','adds r0,#1','lsrs r2,r0,#16','it eq','strheq r0,[r1]','no_post:'])
    if name=='w16_sof_hook':
        swap(s,['mov r0,r3'],[f'ldr r0,={FLAG+56:#x}','ldrb r0,[r0]','cmp r0,#0',
           'bne skip_usb','mov r0,r3'])
        swap(s,['msr apsr_nzcvq,r4'],['skip_usb:','msr apsr_nzcvq,r4'])
    if name=='w16_sof_observe':
        # Set the local counter target to 0..5 at the radio boundary. This
        # advances all five sensor compares together, preserving SPI gaps.
        swap(s,['cmp r1,#8','bgt.w fault'],[
          'ldrb r0,[r4,#56]','cbz r0,wired_phase','ldrb r0,[r4,#84]','subs r1,r1,r0','strb r1,[r4,#82]',
          'wired_phase:','cmp r1,#8','bgt.w fault'])
        # W17 cadence governs re-evaluation only. Keep freshness on every slot.
        swap(s,['movs r0,#1','str r0,[r5,#0x4c]'],[
          'ldrb r0,[r4,#56]','cbz r0,measure','ldrb r0,[r4,#58]','cbz r0,measure',
          'subs r0,#1','strb r0,[r4,#58]','movs r0,#0','strb r0,[r4,#35]','b out',
          'measure:','movs r0,#1','str r0,[r5,#0x4c]'])
        swap(s,['trim:'],['trim:','ldrb r2,[r4,#56]','cbz r2,store_trim',
          # Acquire the requested integer phase before entering the 1 dead band.
          'ldrb r2,[r4,#85]','cbnz r2,cadence','cmp r1,#0','bne approach',
          'movs r2,#1','strb r2,[r4,#85]','b cadence','approach:',
          'ite gt','movgt r0,#1','movle r0,#255','cadence:',
          'cmp r1,#0','it lt','rsblt r1,r1,#0','movs r2,#8','lsrs r2,r1',
          'strb r2,[r4,#58]','store_trim:'])
    if name=='w16_group1_control':
        # W33 is distinguished from W16 before attempting a write.
        swap(s,['cmp r2,#81','bne stock'],['cmp r2,#86','bne.w stock'])
        swap(s,['cmp r2,#3','bne reject','ldrb r0,[r4,#8]'],[
          'movs r1,#3','cmp r2,#3','beq arg','cmp r2,#4','bne.w reject',
          'ldrb r0,[r4,#8]','cmp r0,#2','blo.w reject','ldrb r1,[r4,#9]','cmp r1,#5','bhi.w reject',
          'arg:','ldrb r0,[r4,#8]'])
        swap(s,['movs r0,#18'],['movs r0,#50'])
        swap(s,['.hword 0xf386,0x8810'],[
          # Status 4 can mean either a clean failure or unresolved Bank 0.
          # Export a nonzero fault only when restore ownership is still live.
          'ldrb r0,[r5,#42]','cmp r0,#4','bne version','ldrb r0,[r5,#2]','cbz r0,version',
          'movs r0,#2','strb r0,[r4,#11]','version:',
          'movs r0,#63','strb r0,[r4,#24]','ldrb r0,[r5,#57]','strb r0,[r4,#25]',
          'adds r5,#64','ldrh r0,[r5,#12]','strh r0,[r4,#26]',
          'ldr r0,[r5,#0]','str r0,[r4,#28]','ldr r0,[r5,#4]','str r0,[r4,#32]',
          'ldr r0,[r5,#8]','str r0,[r4,#36]','ldrh r0,[r5,#14]','strh r0,[r4,#40]',
          'ldrh r0,[r5,#16]','strh r0,[r4,#42]','ldrh r0,[r5,#18]','strh r0,[r4,#44]',
          'ldrb r0,[r5,#20]','strb r0,[r4,#46]',
          'ldrb r0,[r5,#22]','strb r0,[r4,#47]',
          'ldr r0,[r5,#24]','str r0,[r4,#48]','ldr r0,[r5,#28]','str r0,[r4,#52]',
          'subs r5,#64','.hword 0xf386,0x8810'])
    if name=='w16_lab_spi_prepare':extras(None,s)
    if name=='w16_split_timer_step':
        extras(self,s)
        # IRQ 0x86 (USB, encoded priority 0x80) can interrupt the stock
        # TIMER130 IRQ (0xe0). Serialize the small descriptor-launch
        # sequence with BASEPRI_MAX, preserving the inherited mask. The
        # same core's original SPI routine already uses BASEPRI_MAX 0x60.
        swap(s,['launch:','movs r2,#0','strb r2,[r4,#14]','strb r1,[r4,#15]','ldr.w r8,=0xe06dc35','blx r8','cmp r0,#1','bne failed_start'],[
             'launch:','.hword 0xf3ef,0x8811','movs r2,#0x80','.hword 0xf382,0x8812','isb sy',
             'ldrb r2,[r4,#12]','cbz r2,launch_cancel','ldrb r2,[r4,#16]','cbnz r2,launch_cancel',
             'movs r2,#0','strb r2,[r4,#14]','strb r1,[r4,#15]','bl #0xe06dc34','b launch_unlock',
             'launch_cancel:','movs r0,#0','launch_unlock:','.hword 0xf388,0x8811','isb sy','cmp r0,#1','bne failed_start'])
        # Publish the next compare and owner stage atomically, independently
        # of SPI completion. If the higher-priority fault already revoked
        # compare ownership, do not resurrect its stage or CC register.
        pub=self.code('w41_publish_compare',[
           'ldrb r1,[r4,#12]','subs r1,#1','bne done','ldrb r1,[r4,#16]','cbnz r1,done',
           'ldr.w r1,[r5,#0x140]','cbnz r1,done','strb r6,[r4,#13]','str.w r7,[r5,#0x544]',
           'cmp r6,#1','bne done','ldrb r2,[r4,#91]',
             'cmp r2,#130','beq check_detector','cmp r2,#134','bne done',
             'check_detector:','ldrb r0,[r4,#86]','cmp r0,#3','bne done','cmp r2,#130','beq debt',
             # Do not apply accumulated RF error from the extended waveform
             # immediately after restore. Keep reference freshness and cooldown.
             'movs r2,#0','strb r2,[r4,#59]','strh r2,[r4,#78]',
             # Budget > 0, low bits 0..23 count qualified windows after restore.
             'ldrb r2,[r4,#90]','bic r2,r2,#31','strb r2,[r4,#90]',
             'movs r2,#25','b settled','debt:','movs r2,#131',
             'settled:','strb r2,[r4,#91]','done:','bx lr'])
        cap=self.code('w43_capture',['movs r3,#1','str r3,[r5,#0x48]','ldr.w r3,[r5,#0x548]','bx lr'])
        delta=self.code('w55_capture_delta',['movs r3,#1','str r3,[r5,#0x48]','ldr.w r3,[r5,#0x548]','ldr.w r2,[r5,#0x544]','subs r3,r3,r2','cmp r3,#1','bx lr'])
        swap(s,['adds r6,#1','strb r6,[r4,#13]','str.w r7,[r5,#0x544]','b out'],['adds r6,#1',f'bl #{pub:#x}','b out'])
        swap(s,['movs r0,#46','str.w r0,[r5,#0x544]','movs r0,#1','strb r0,[r4,#13]','b out'],['movs r7,#46','movs r6,#1',f'bl #{pub:#x}','b out'])
        # Keep compare deadline capture and CC publication in the same
        # bounded critical section. Preserve the original entry mask even
        # on timeout, then let the existing abort/restore path run.
        swap(s,['rearm:','movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','adds r1,#1','cmp r1,r7','bhs.w stop',
                'adds r6,#1',f'bl #{pub:#x}','b out'],[
                'rearm:','.hword 0xf3ef,0x8810','cpsid i','movs r0,#1','str r0,[r5,#0x48]',
                'ldr.w r1,[r5,#0x548]','adds r1,#1','cmp r1,r7','bhs rearm_late',
                'adds r6,#1',f'bl #{pub:#x}','.hword 0xf388,0x8810','b out',
                'rearm_late:','.hword 0xf388,0x8810','b stop'])
        # Short encodings, all destinations within verified branch range.
        for op in ('beq.w second','b.w rearm'):
            s[:]=[x.replace('.w','') if x==op else x for x in s]
        # Late conditional branches can use 16-bit encodings.
        i=s.index('data:')
        s[i:]=[x.replace('.w','') if x in ('bne.w stop','bhi.w stop') else x for x in s[i:]]
        # Early zero checks keep their predicate but share near_stop.
        swap(s,['ldrb r0,[r4,#16]','cmp r0,#0','bne.w stop'],['ldrb r0,[r4,#16]','cbnz r0,near_stop'])
        swap(s,['ldr.w r0,[r5,#0x140]','cmp r0,#0','bne.w stop'],['ldr.w r0,[r5,#0x140]','cbnz r0,near_stop'])
        swap(s,['ldrb r0,[r4,#14]','cmp r0,#1','bne.w stop'],['ldrb r0,[r4,#14]','cmp r0,#1','bne near_stop'])
        swap(s,['ldrb r0,[r4,#15]','cmp r0,#0','bne.w stop'],['ldrb r0,[r4,#15]','cmp r0,#0','bne near_stop'])
        # Share native TIMER CAPTURE2 and current-compare check in two
        # independently verified fragments. Keep r0/r1 (SPI args) intact.
        swap(s,['movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','subs r1,r1,r2','cmp r1,#1','bhi.w stop'],
               [f'bl #{delta:#x}','bhi.w stop'])
        swap(s,['ldrb r2,[r4,#16]','cbnz r2,launch_cancel','movs r2,#0'],
               ['ldrb r2,[r4,#16]','cbnz r2,launch_cancel',f'bl #{delta:#x}','bhi launch_cancel',
                'ldr.w r2,[r5,#0x140]','cbnz r2,launch_cancel','movs r2,#0'])
        swap(s,['cpsid i','movs r0,#1','str r0,[r5,#0x48]','ldr.w r1,[r5,#0x548]','adds r1,#1','cmp r1,r7','bhs rearm_late'],
               ['cpsid i',f'bl #{cap:#x}','adds r3,#1','cmp r3,r7','bhs rearm_late'])
        # The adjacent done and expected fields form an aligned halfword.
        swap(s,['ldrb r0,[r4,#14]','cmp r0,#1','bne near_stop','ldrb r0,[r4,#15]','cmp r0,#0','bne near_stop'],
               ['ldrh r0,[r4,#14]','cmp r0,#1','bne near_stop'])
        # Wrap and ordinary rearm both publish under the same mask, with
        # pending CC0 checked immediately before stage/compare writes.
        # Wrap targets the next epoch's 46 us, not the current epoch's
        # deadline. The existing early stage capture and pending-period check
        # are retained; no software IRQ may intervene during publication.
        swap(s,['rearm:','.hword 0xf3ef,0x8810','cpsid i',f'bl #{cap:#x}','adds r3,#1','cmp r3,r7','bhs rearm_late',
                'adds r6,#1',f'bl #{pub:#x}','.hword 0xf388,0x8810','b out',
                'rearm_late:','.hword 0xf388,0x8810','b stop'],[
                'rearm:','adds r6,#1','publish:','.hword 0xf3ef,0x8810','cpsid i',f'bl #{cap:#x}','cmp r6,#1','beq wrap_time',
                'adds r3,#1','cmp r3,r7','bhs rearm_late','b publish_now',
                'wrap_time:','cmp r3,#106','blo rearm_late','publish_now:',f'bl #{pub:#x}','.hword 0xf388,0x8810','cbnz r1,stop','b out',
                'rearm_late:','.hword 0xf388,0x8810','b stop'])
        swap(s,['movs r7,#46','movs r6,#1',f'bl #{pub:#x}','b out'],
               ['movs r7,#46','movs r6,#1','b publish'])
        # Keep the same predicates using verified short branches and
        # compact aligned reads. Retain exact timer code-pool placement.
        swap(s,['ldr r0,=0x2300e1f1','ldrb r0,[r0]','cmp r0,#0','bne.w stop'],
               ['ldr r0,=0x2300e1f1','ldrb r0,[r0]','cmp r0,#0','bne near_stop'])
        swap(s,['ldrb r7,[r4,#86]','cmp r7,#2','blo.w stop'],
               ['ldrb r7,[r4,#86]','cmp r7,#2','blo near_stop'])
        swap(s,['ldrb r6,[r4,#13]','cmp r6,#1','blo.w stop','cmp r6,#8','bhi.w stop','adr r2,offsets','subs r0,r6,#1'],
               ['ldrb r6,[r4,#13]','subs r0,r6,#1','cmp r0,#7','bhi.w stop','adr r2,offsets'])
        swap(s,['ldrb r0,[r4,#16]','cbnz r0,near_stop','ldrb r0,[r4,#17]','cmp r0,#1','bne.w stop'],
               ['ldrh r0,[r4,#16]','cmp r0,#256','bne.w stop'])
        # Read P0.08 then immediately capture its conservative upper time
        # bound. An invalid observation is encoded as 16 (not a level).
        # During the three-point window it survives both subsequent shifts;
        # in pre/post it is explicitly rejected before any vote or histogram.
        seq=['ldr r0,=0x5f93800c','ldr r0,[r0]','ubfx r0,r0,#8,#1']
        assert sum(s[j:j+3]==seq for j in range(len(s)))==3
        for j in reversed([j for j in range(len(s)) if s[j:j+3]==seq]):
            # Only pre-address read has a later final time/epoch guard.
            if s[j+3:j+5]==['strb r0,[r4,#87]','no_pre:']:continue
            s[j:j+3]=['bl read_motion']
        swap(s,['count:','ldrb r1,[r4,#87]','add r0,r0,r1,lsl #1'],
               ['count:','ldrb r1,[r4,#87]','orr r2,r0,r1','cmp r2,#1','bhi no_post','add r0,r0,r1,lsl #1'])
        # No fallthrough: the timer function returns before the helper.
        j=s.index('offsets:')
        assert s[j-1]=='.balign 4'
        s[j-1:j-1]=['read_motion:','push {r1,lr}']+seq+[f'bl #{delta:#x}','bhi bad_observation',
                    'ldr.w r2,[r5,#0x140]','cbz r2,sample_done','bad_observation:','movs r0,#16','sample_done:','pop {r1,pc}']
        # Use the nearby failure trampoline for early guard branches to
        # retain the already verified code pool; do not change predicates.
        cut=s.index('cmp r6,#4')
        s[:cut]=[op.rsplit(' ',1)[0].replace('.w','')+' near_stop' if op.endswith(' stop') and op.startswith('b') else op for op in s[:cut]]
        s[cut:cut]=['b after_near_stop','near_stop:','b stop','after_near_stop:']

    return super().code(name,s)

def install_feedback(b):
 # Only an idle A8 already accepted by the native peer-sequence gate reaches
 # this discriminator. No pending command, queue pop, or sequence toggle.
 code=b.code('w23_idle_feedback',[
  'ldrb.w r2,[r4,#0x148]','cmp r2,#0xaa','beq.w aa',
  'cmp r2,#0xa8','bne.w ordinary','push.w {r0-r7,ip,lr}',
  f'ldr r5,={FLAG:#x}','ldrb r0,[r5]','cmp r0,#1','bne.w drop',
  'ldrb r0,[r5,#57]','cmp r0,#2','blo.w drop','ldrb r0,[r5,#16]','cmp r0,#0','bne.w drop',
  'ldrb r0,[r5,#34]','cmp r0,#1','bne.w drop','ldrb r0,[r5,#12]','cmp r0,#1','bne.w drop',
  f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w drop',
  f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne.w drop',
  f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne.w drop',
  f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#2]','cmp r1,#0','beq.w link_lost',
  'ldrb r1,[r0,#1]','cmp r1,#0','beq.w link_lost','ldrb.w r1,[r0,#0x186]','cmp r1,#8','bne.w link_lost',
  'ldrb.w r0,[r4,#0x146]','cmp r0,#6','bne.w drop',
  'ldrb.w r0,[r4,#0x149]','cmp r0,#0xde','beq address_marker','cmp r0,#0xdb','bne.w drop','movs r0,#2','b marker_ok','address_marker:','movs r0,#1','marker_ok:','mov ip,r0',
  'ldrb.w r0,[r4,#0x14c]','cmp r0,#0x5c','bne.w drop',
  'ldrb.w r6,[r4,#0x14a]','cmp r6,#124','bhi.w drop',
  'cmp ip,#1','bne phase_normalized','adds r6,#16','cmp r6,#125','it hs','subhs r6,#125','phase_normalized:',
  'ldrb r0,[r5,#81]','cmp r0,#0','beq source','cmp r0,ip','bne.w drop',
  'source:','strb ip,[r5,#81]','ldrb.w r7,[r4,#0x14b]','ldrb r0,[r5,#77]','cmp r0,#0','beq seed',
  'ldrb r0,[r5,#60]','subs r0,r7,r0','uxtb r0,r0','cmp r0,#1','blo.w drop',
  'cmp r0,#15','bhi.w drop',
  'ldrb r1,[r5,#63]','subs r0,r0,r1','adds r0,#1','cmp r0,#2','bhi.w reject_stamp',
  # Reject isolated phase discontinuities. Reacquire on a later fresh window.
  'ldrb r1,[r5,#76]','subs r1,r6,r1','cmp r1,#62','it gt','subgt r1,#125','cmn r1,#62','it lt','addlt r1,#125','adds r1,#12','cmp r1,#24','bls confirm',
  'reject_stamp:','ldrb r1,[r5,#83]','cmp r1,#255','it lo','addlo r1,#1','strb r1,[r5,#83]',
  'b.w link_lost',
  'seed:','movs r0,#0','strb r0,[r5,#59]','strh r0,[r5,#78]','movs r0,#2','b valid',
  'confirm:','movs r0,#1',
  'valid:','strb r7,[r5,#60]','strb r6,[r5,#76]','strb r0,[r5,#77]','mov ip,r0',
  'movs r0,#0','strb r0,[r5,#63]','ldr r0,[r5,#64]','adds r0,#1','str r0,[r5,#64]','cmp ip,#2','beq.w drop',
  # While U is claimed, keep valid timestamps but do not integrate
  # errors across a non-nominal gate. The atomic claim guard remains.
  'ldrb r0,[r5,#86]','cmp r0,#3','bne rf_integrate','ldrb r0,[r5,#91]','cmp r0,#128','bhs.w dead','rf_integrate:',
  # Signed circular error: positive lateness needs one shorter RF period.
  'ldrb r0,[r5,#80]','subs r6,r6,r0','cmp r6,#62','it gt','subgt r6,#125','cmn r6,#62','it lt','addlt r6,#125',
  'adds r0,r6,#1','cmp r0,#2','bls.w dead',
  'cmp r6,#0','ite lt','movlt r7,#1','movge r7,#255',
  'ldrb r0,[r5,#61]','cmp r0,r7','beq same',
  'strb r7,[r5,#61]','movs r0,#0','strb r0,[r5,#59]','strh r0,[r5,#78]',
  'same:','ldrb r0,[r5,#59]','adds r0,#1','cmp r0,#3','it hi','movhi r0,#3','strb r0,[r5,#59]',
  'ldrsh r1,[r5,#78]','adds r1,r1,r6','ssat r1,#8,r1','strh r1,[r5,#78]',
  'cmp r0,#3','blo drop','adds r1,#11','cmp r1,#22','bls drop',
  'ldrb r0,[r5,#62]','cmp r0,#0','bne drop','ldrb r0,[r5,#57]','cmp r0,#3','bne drop',
  'ldr r0,=0x23007d08','ldrh r0,[r0]','cmp r0,#125','bne drop',
  f'ldr r0,={R_TIMER:#x}','ldr.w r1,[r0,#0x54c]','cmp r1,#125','bne drop',
  'ldr r0,=0x23007d00','ldrb r0,[r0]','cmp r0,#1','bne drop',
  'adds r0,r6,#4','cmp r0,#8','ite ls','movls r0,#48','movhi r0,#20',
  '.hword 0xf3ef,0x8110','cpsid i','ldrb r2,[r5,#12]','cmp r2,#1','bne claim_busy','ldrb r2,[r5,#16]','cbnz r2,claim_busy','ldrb r2,[r5,#77]','cmp r2,#1','bne claim_busy','ldrb r2,[r5,#91]','cmp r2,#128','bhs claim_busy',
  'strb r0,[r5,#62]','.hword 0xf381,0x8810','b claimed',
  'claim_busy:','.hword 0xf381,0x8810','b dead','claimed:','movs r0,#0','strb r0,[r5,#58]','strb r0,[r5,#59]','strh r0,[r5,#78]',
  'cmp r7,#1','ite eq','addeq r1,r5,#68','addne r1,r5,#72',
  'ldr r0,[r1]','adds r0,#1','str r0,[r1]',
  'sxtb r7,r7','adds r7,#125','str r7,[sp,#8]',
  'pop.w {r0-r7,ip,lr}','ldr.w pc,=0x23003873',
  'dead:','movs r0,#0','strb r0,[r5,#59]','strh r0,[r5,#78]','b drop',
  'link_lost:','mov r4,r5',f"bl #{b.symbols['w29_rf_invalidate']:#x}",
  'drop:','pop.w {r0-r7,ip,lr}','ldr.w pc,=0x230038af',
  'aa:','ldr.w pc,=0x23003861','ordinary:','ldr.w pc,=0x23003999','.ltorg'])
 site=0x23003856
 assert b.image.get(S.flash_source(site),10)==bytes.fromhex('94f84821aa2a40f09c80')
 b.edit(site,assemble(['ldr.w pc,[pc,#4]','nop'],site)+struct.pack('<I',code|1),'W33 idle ACK phase detector')
 return code

def tx_fast(b,im):
 # Port the W17 queue/packer fast paths, preserving stock's header write.
 from phase_queue_w12 import candidate,TX,MF
 from phase_dispatch_w13 import checked
 tmp=candidate(im,True)
 pack=assemble(['strb.w r1,[sp,#12]','ldr r2,[sp,#4]','str.w r2,[sp,#13]',
                'ldr r2,[sp,#8]','str.w r2,[sp,#17]','b #0x230043a8'],0x23004384)
 hot=assemble(['cmp r2,#4','beq word','cmp r2,#1','b.w #0x23004396',
               'word:','ldr r3,[r1]','str r3,[r0]'],0x23004ce4)
 tail=assemble(['bne other','ldrb r3,[r1]','strb r3,[r0]','b.w #0x23004cf2',
                'other:','bl #0x23006860','b.w #0x23004cf2'],0x23004396)
 assert (len(pack),len(hot),len(tail))==(18,14,18)
 tmp=checked(tmp,S.LAYOUT,MF,[(0x23004384,pack+tail),(0x23004ce4,hot)])
 for a,n in [(TX,80),(0x23004384,36)]:
    b.edit(a,tmp.get(MF(a),n),'W33 TX fast paths and stock motion header')

def mouse():
 with patch.object(minimal,'Builder',Integrated):
    b,im,fn,wrappers=build_lifecycle()
 tx_fast(b,im)
 # Complete snapshots; 5x6 within same 32B allocation; no added RAM.
 from phase_motion_queue_candidate import edits as queue_edits
 # M1 uses one native status read for both Boolean flags. Merge it
 # with the full-sample queue; do not stack overlapping writes.
 from phase_mouse_motion_candidate import new_code as single_status,SITE
 producer=bytearray(single_status(im,0xe087d84))
 ptr=0x0e07ef24-SITE;arg=0x0e07ef30-SITE
 assert producer[ptr:ptr+2]==bytes.fromhex('ff23') and producer[arg:arg+2]==bytes.fromhex('01a9')
 producer[ptr:ptr+2]=assemble('ldr r3,[pc,#0x30]',SITE+ptr)
 producer[arg:arg+2]=bytes.fromhex('0199')
 changes=queue_edits(im,False)
 assert changes.pop(0x0e07ef26) and changes.pop(0x0e07ef32)
 changes[SITE]=bytes(producer)
 # Separate data area in the already reserved ring-2 tail. Earlier base
 # uses 96 bytes of the original 176-byte state allowance.
 from phase_motion_queue_candidate import INIT,BUF
 tail=FLAG+96
 assert tail%4==0 and M.QUEUE2+10+8*12<=FLAG and tail+48<=M.QUEUE2+298
 assert im.u32(0xe07f2cc)==BUF
 assert im.get(0xe0745dc,22)==bytes.fromhex('16bf1821082211714ff00c0104fb00f008bf83f85822')
 changes[INIT]=bytes.fromhex('08230622')
 changes[0xe07f2cc]=struct.pack('<I',tail)
 for address,blob in changes.items():
    b.edit(address,blob,'W59 eight full snapshots in separately bounded queue2 tail')
 # Every entry to the allocation error epilogue precedes any successful
 # third allocation. Its output byte can still name an unrelated live
 # route. Roll back the two saved local handles only, retain original status.
 assert im.get(0xe07c2ee,32).hex()=='59466868fff7dffe51467868fff7dbfe00f0e9fa98f800104068fff7d4fe4e46'
 branch=assemble(['b #0xe07c30c','nop'],0xe07c2fe)
 assert branch.hex()=='05e000bf'
 b.edit(0xe07c2fe,branch,'W51 avoid releasing stale GPPI channel on allocation failure')
 # Wired worker's first peek must follow the BUSY acquire-load. Same
 # exact native LDA and branch span; callback and driver ownership unchanged.
 wired=0xe06e0dc
 assert im.get(wired,18)==bytes.fromhex('012001a91af086fb60b1084bd3e8af3f43b9')
 assert im.u32(0xe06e108)==0x2300d398
 code=assemble(['ldr r3,[pc,#0x28]'],wired)+im.get(0xe06e0e8,4)+assemble(['cbnz r3,#0xe06e100','movs r0,#1','add r1,sp,#4','bl #0xe0887f0','cbz r0,#0xe06e100'],wired+6)
 assert code.hex()=='0a4bd3e8af3f6bb9012001a91af082fb40b1'
 b.edit(wired,code,'W35 wired USB worker checks BUSY before peeking')
 slot=b.code('w23_slot',[
    'push.w {r0-r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r1,[r4]','cmp r1,#1','bne native',
    'ldrb r1,[r4,#56]','cmp r1,#1','bne native',
    f'ldr r2,={M.RADIO_STATE:#x}','ldrb r1,[r2,#2]','cbz r1,lost',
    'ldrb r1,[r2,#1]','cbz r1,lost','ldrb.w r1,[r2,#0x186]',
    'cmp r1,#8','bne lost','ldrb r1,[r4,#62]','cbz r1,age','subs r1,#1','strb r1,[r4,#62]',
    'age:','ldrb r1,[r4,#63]','cmp r1,#15','bhi tick','beq stale','adds r1,#1','strb r1,[r4,#63]',
    'b tick','stale:',f"bl #{b.symbols['w29_rf_invalidate']:#x}",
    'tick:','ldrh r0,[r4,#28]','adds r0,#1',f"bl #{fn['sof']:#x}",'b native',
    'lost:',f"bl #{b.symbols['w29_rf_invalidate']:#x}",
    'native:','pop.w {r0-r4,lr}','push.w {r3-r11,lr}',f'ldr r4,={M.RADIO_STATE:#x}',
    'ldrb r3,[r4,#2]',f'ldr.w pc,={M.SLOT+9:#x}','.ltorg'])
 M._veneer(b,M.SLOT,slot,'2de9f84faa4ca378','W33 guarded radio reference')
 idle=b.code('w23_idle_request',[
    'push {r2,r3}','movs r3,#0xa8','strb r3,[r0,#2]','movs r3,#7','strb r3,[r0]',
    f'ldr r2,={FLAG:#x}','ldrb r3,[r2]','cmp r3,#1','bne done',
    'ldrb r3,[r2,#57]','cmp r3,#2','blo done','ldrb r3,[r2,#16]','cbnz r3,done',
    'ldrb r3,[r2,#34]','cmp r3,#1','bne done',
    'movs r3,#0x5b','strb r3,[r0,#3]','movs r3,#0xd6','strb r3,[r0,#4]',
    'movs r3,#0x20','strb r3,[r0,#5]','b ret',
    'done:','ldrb r3,[r0,#3]','cmp r3,#0x5b','bne ret','movs r3,#0','strb r3,[r0,#3]',
    'ret:','pop {r2,r3}','movs r3,#7','movs r0,#1','bx lr','.ltorg'])
 M._veneer(b,0x23004440,idle,'a823837007230370','W33 opt-in observation request')
 # Preserve native flags and length. Bits 3/4 are left clear for relative motion.
 marker=b.code('w23_motion_tag',[
    'push {r0,r1}',f'ldr r0,={FLAG:#x}','movs r2,#2','strb r2,[r4]',
    'ldrb r1,[r0]','cmp r1,#1','bne plain','ldrb r1,[r0,#57]','cmp r1,#2','blo plain',
    'ldrb r1,[r0,#16]','cbnz r1,plain','ldrb r1,[r0,#34]','cmp r1,#1','bne plain',
    'ldrb r1,[r0,#12]','cmp r1,#1','bne plain','movs r2,#0xe2',
    'plain:','strb r2,[r4,#2]','movs r2,#2','pop {r0,r1}','cmp r3,r2',
    'ldr.w pc,=0x230043b1','.ltorg'])
 M._veneer(b,0x230043a8,marker,'022293422270a270','W33 request phase with motion')
 fn['slot']=slot
 fn['feedback']=install_feedback(b)
 # Protect fixed 12-byte radio ring record capacity before native copy.
 # Existing full and null-pointer branches remain. r0=0 on this entry.
 guard=b.code('w60_ring_push_bounds',[
    'subs r3,r2,#1','cmp r3,#11','bhi refuse',
    '.hword 0xf3ef,0x8811','movs r3,#0x60','ldr.w pc,=0x23004c75',
    'refuse:','ldr.w pc,=0x23004cbd','.ltorg'])
 site=0x23004c6c
 before=im.get(S.flash_source(site),8)
 assert before==bytes.fromhex('32b3eff311886023'),before.hex()
 M._veneer(b,site,guard,before.hex(),'W60 validate native ring copy size 1..12')
 # Length-coded dequeue has 11 bytes of data after its 1B header.
 # Snapshot the already calculated slot address and length once; malformed
 # head is safely consumed with a false return, output untouched.
 site=0x23004d42;end=0x23004d5e
 old_read=im.get(S.flash_source(site),end-site)
 ins=list(md.disasm(old_read,site))
 assert ins[0].mnemonic=='ldrb.w' and ins[-1].mnemonic=='bl' and ins[-1].op_str=='#0x23006860'
 read=assemble(['ldrb.w r1,[lr,#0xa]','cmp r1,#11','bhi invalid',
                'strb r1,[r2]','mov r2,r1','add.w r1,lr,#11','bl #0x23006860','movs r7,#1','b #0x23004d5e','invalid:','movs r7,#0'],site)
 assert len(read)<=end-site and (end-site-len(read))%2==0
 b.edit(site,read+bytes.fromhex('00bf')*((end-site-len(read))//2),'W61 bounded length-coded dequeue')
 assert im.get(S.flash_source(0x23004d7a),2)==bytes.fromhex('0120')
 b.edit(0x23004d7a,assemble('mov r0,r7',0x23004d7a),'W61 return false for discarded malformed head')

 from split_timer_replay import TIMER_PTR
 assert patched_image(b).u32(TIMER_PTR)==(b.symbols['w16_runtime_irq_service']|1)
 fn['conditional_track']=True
 fn['passive_probe']=True # metadata for offline replay only
 return b,patched_image(b),fn,wrappers
if __name__=='__main__':print(mouse()[0].pools)






