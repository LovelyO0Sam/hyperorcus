"""ORCUS H20 0.0.1.9 wired-only, sampled phase controller. Timer counts are us."""
from superlamzu.advanced import addr

# Extra bytes after the native LOCK state in the unused queue tail.
# 0 lead (0 off), 1 state, 2 SOF timestamp, 4 SPI timestamp, 6 observed lead,
# 8/10 event counters, 12/14 consumed, 16 last controlled stock period,
# 18 missing SOFs, 19 ticks, 20 last programmed interval, 22 last USB frame.
# 24 actual SPIM prescaler, 25 reserved, 26 bits 12..27 of peripheral base.
OFFSET = 128
SIZE = 28
USB, SPI, POST = 0x0E078374, 0x0E06DCB8, 0x0E06DD06


def helper():
    # Called inside SLZ1 group 1 after global profile validation.
    return [
        'add.w r1,r7,#128',
        'cmp r5,#0x96','beq usbget','cmp r0,#3','bne reject',
        'ldrb r2,[r4,#8]','cmp r2,#0','beq usbset','cmp r2,#16','blo reject',
        'cmp r2,#110','bhi reject',
        'usbset:','.hword 0xf3ef,0x8c10','cpsid i',
        'strb r2,[r1]','movs r3,#0','strb r3,[r1,#1]','strb r3,[r1,#18]',
        'ldr r3,[r1,#8]','str r3,[r1,#12]','.hword 0xf38c,0x8810','b usbcopy',
        'usbget:','cmp r0,#2','bne reject',
        'usbcopy:','.hword 0xf3ef,0x8c10','cpsid i',
        'movs r3,#0','add r2,r4,#8','usbc:','ldrb r0,[r1,r3]','strb r0,[r2,r3]',
        'adds r3,#1','cmp r3,#28','blo usbc','.hword 0xf38c,0x8810',
        'movs r0,#30','bx lr','reject:','movs r0,#0','bx lr',
    ]


def install(b,M):
    state = M.STATE + OFFSET
    for a,expected in (
        (USB,'a2f868330023cde90b33'),(SPI,'c3f808811d6089f31188'),(POST,'194a194913780978'),
        (0xe0782e0,'88383c80'),(0xe072a9c,'684b5b6833b1d3f843301bb1'),
        (0xe08a551,'bdef070e'),(0xe07eff2,'06211620eef71dfe'),
        (0xe06d94e,'10bd2822d5e7'),(0xe08f61c,'00509a5f')):
        M._check(b,a,expected)

    def hook(site, name, code):
        entry=b.code(name,code)
        b.branch(site,entry,name)

    def guard():
        # Both byte flags are within a Thumb SUBW of the state base.
        # No extra loads or scratch registers before the timer capture.
        for flag in (M.native_lock.TRANSPORT, M.TIMER_READY):
            if not 0 <= state-flag <= 4095:
                raise ValueError('Wired flag outside SUBW range')
        return [*addr('r0',state),'ldrb r1,[r0]','cbz r1,out',
                f'subw r1,r0,#{state-M.native_lock.TRANSPORT}','ldrb r1,[r1]','cbnz r1,out',
                f'subw r1,r0,#{state-M.TIMER_READY}','ldrb r1,[r1]','cmp r1,#1','bne out']

    # No call, no SPI transaction or busy wait in the USB ISR. Preserve the
    # native 14-bit DSTS frame store. Choose one microframe per report.
    hook(USB,'zero_sof_stamp',[
        'strh.w r3,[r2,#0x368]','push {r0-r3}',*guard(),
        'ldrb r1,[r0,#19]',
        'cbz r1,out','muls r3,r1','tst r3,#7','bne out',
        *addr('r2',M.TIMER),'movs r1,#1','str r1,[r2,#0x4c]',
        'ldr.w r1,[r2,#0x54c]','strh r1,[r0,#2]',
        'ldr r3,[sp,#12]','strh r3,[r0,#22]',
        'ldrh r1,[r0,#8]','adds r1,#1','strh r1,[r0,#8]',
        'out:','pop {r0-r3}',f'b.w #{USB+4:#x}'])
    # Replay EVENTS_END clear and TASKS_START exactly once. Capture immediately
    # after native motion DMA launch, before BASEPRI is restored.
    hook(SPI,'zero_spi_stamp',[
        'str.w r8,[r3,#0x108]','str r5,[r3]','push {r0-r3}',*guard(),
        # guard() leaves TIMER_READY == 1 in r1.
        *addr('r2',M.TIMER),'str r1,[r2,#0x48]',
        'ldr.w r1,[r2,#0x548]','strh r1,[r0,#4]',
        'ldr.w r1,[r3,#0x52c]','strb r1,[r0,#24]','lsrs r1,r3,#12','strh r1,[r0,#26]',
        'ldrh r1,[r0,#10]','adds r1,#1','strh r1,[r0,#10]',
        'out:','pop {r0-r3}',f'b.w #{SPI+6:#x}'])

    # Timer auto-clears at COMPARE0. Only schedule future compares shortly
    # after the clear. Keep the wireless native split / legacy paths untouched.
    hook(POST,'zero_sof_trim',[
        'push {r0-r7}',*addr('r4',state),'ldrb r5,[r4]','ldrh r0,[r4,#16]',
        'orrs r0,r5','beq.w done',
        '.hword 0xf3ef,0x8710','cpsid i',
        *addr('r0',M.native_lock.TRANSPORT),'ldrb r0,[r0]','cmp r0,#0','bne.w skip',
        *addr('r0',M.TIMER_READY),'ldrb r1,[r0]','cmp r1,#1','bne.w skip',
        'ldrb r1,[r0,#1]','strb r1,[r4,#19]',
        *addr('r6',M.TIMER),'ldr.w r0,[r6,#0x200]','cmp r0,#1','bne.w skip',
        'sub.w r0,r4,#84','ldrh r2,[r0]',
        'mov r3,r2','cmp r2,#115','bne regular','movs r3,#125',
        'regular:','mul r0,r3,r1','cmp.w r0,#1000','bne.w skip',
        'cmp r1,#8','bhi.w skip','subs r0,r1,#1','tst r1,r0','bne.w skip',
        # Never claim an unfamiliar compare (e.g. during a transport transition).
        'ldr.w r0,[r6,#0x540]','cmp r0,r2','beq known',
        'subs r0,r3','adds r0,#8','cmp r0,#15','bhi.w skip','known:',
        'movs r0,#0','cmp r5,#0','beq restore',
        *addr('r1',M.DIVIDER),'ldrb r1,[r1]','cmp r1,#1','mov.w r0,#4','bne restore',
        'ldr r1,[r4,#8]','ldr r0,[r4,#12]','str r1,[r4,#12]','eors r1,r0',
        'lsrs r0,r1,#16','beq nospi','uxth r1,r1','cbz r1,missing',
        'movs r0,#0','strb r0,[r4,#18]',
        'ldrh r0,[r4,#2]','ldrh r1,[r4,#4]','subs r0,r1',
        # SOF was captured in the preceding interval. Remove the correction
        # already executed at this compare before scheduling the next one.
        'ldr.w r1,[r6,#0x540]','add r0,r3','subs r0,r1','cmp r0,#0',
        'it mi','addmi r0,r3','cmp r0,r3','it hs','subhs r0,r3',
        'strh r0,[r4,#6]','subs r0,r5','lsrs r1,r3,#1',
        'cmp r0,r1','it gt','subgt r0,r3','rsbs r1,r1,#0',
        'cmp r0,r1','it lt','addlt r0,r3',
        # Ignore one tick of timestamp quantization in either direction.
        'adds r1,r0,#1','cmp r1,#2','it ls','movls r0,#0',
        'ssat r0,#4,r0','add r3,r0','adds r0,#3','cmp r0,#6',
        'ite ls','movls r0,#6','movhi r0,#2','b active',
        'missing:','ldrb r1,[r4,#18]','adds r1,#1','cmp r1,#4','bhs stale',
        'strb r1,[r4,#18]','ldrh r0,[r4,#16]','cmp r0,#0','beq stale',
        'movs r0,#1','b active','stale:','movs r0,#1','b restore',
        'nospi:','movs r0,#3',
        'restore:','ldrh r1,[r4,#16]','cmp r1,#0','beq status',
        'mov r3,r2','movs r2,#0',
        'active:','movs r1,#1','str r1,[r6,#0x4c]','ldr.w r1,[r6,#0x54c]',
        'cmp r1,#80','bhs late','str.w r3,[r6,#0x540]',
        'strh r3,[r4,#20]','strh r2,[r4,#16]','b status',
        'late:','movs r0,#5','b status',
        'skip:','movs r0,#4','movs r1,#0','strh r1,[r4,#16]','strb r1,[r4,#19]',
        'status:','strb r0,[r4,#1]','.hword 0xf387,0x8810',
        'done:','pop {r0-r7}',*addr('r2',M.TICKS+1),*addr('r1',M.TICKS),
        f'b.w #{POST+4:#x}'])

