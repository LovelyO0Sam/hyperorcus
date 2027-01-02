"""W266: phase-locked motion has priority over register probes on both links."""
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS


def share_tails(b, target):
    # The first five stock recipes end with the same 68-byte RMW/return.
    # check_external_recipe_entries has already excluded interior entries.
    # A zero inline return displacement in pack255 selects the first copy.
    # Check decoded operands too: PC-relative BL encodings differ by site.
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    def tail(addr):
        ins = list(dis.disasm(b.image.get(addr,68),addr))
        assert ins[-1].address == addr+66 and ins[-1].mnemonic == 'pop'
        assert not any('pc' in i.op_str for i in ins[:-1])
        return [(i.mnemonic,i.op_str) for i in ins]
    assert target.RECIPES.RECIPE_SIZES[:5] == (1112,)*5
    ends = [entry+1044 for entry in target.RECIPES.FLASH_RECIPES[:5]]
    b.common_tail, *b.shared_tails = ends
    assert all(tail(a)==tail(b.common_tail) for a in b.shared_tails)


def producer(b):
    # IRQ421 only. HW+104 = depth, 88 = oldest, 128 = spare (inside
    # the boot-cleared block, below LEG at 160). Never overwrite a live
    # burst. Under pressure an empty sample need not displace motion.
    return b.code('enqueue266',[
        'cmp r6,#2','bhs done','ldrd r0,r1,[r5]',
        'cbz r6,first','tst r0,#0x8000','beq done',
        'strd r0,r1,[r4,#128]','b pend',
        'first:','strd r0,r1,[r4,#88]',
        'uxtb r0,r0','movw r2,#0x707','orr r0,r2,r0,lsl #16','str r0,[r4,#12]',
        'pend:','adds r6,#1','strb r6,[r4,#104]',
        'ldr r2,=0xe000e234','movs r0,#4','str r0,[r2]',
        'done:','bx lr','.ltorg'])


def consumer(b):
    # IRQ418 enters with PRIMASK set, caller's r3 holds the previous mask.
    # Copy before unmasking. Preserve the native six-byte layout at sp+1.
    # A lift can carry the previous (or undefined) signed XY. Keep its
    # bookkeeping, never replay those counts as a fresh on-surface sample.
    return b.code('dequeue266',[
        'ldrd r0,r1,[r4,#88]','tst r0,#0x800','beq valid',
        'bic r0,r0,#0xff000000','movs r1,#0',
        'valid:','bic r0,r0,#0x800','strd r0,r1,[sp]',
        'ldrb r0,[r4,#104]','subs r0,#1','strb r0,[r4,#104]','beq done',
        'ldrd r0,r1,[r4,#128]','strd r0,r1,[r4,#88]',
        'ldr r2,=0xe000e234','movs r0,#4','str r0,[r2]',
        'done:','bx lr','.ltorg'])


def elastic(b,miss):
    # r0 = capture+48, r5 addresses the selected channel. A 16-tick
    # extension on late transfers leaves publishing slack. Keep CS across
    # the two halves of a probe. Never let a delayed probe run unbounded.
    return b.code('elastic266',[
        'ldrb r2,[r4,#1]','cbnz r2,started',
        'cmp r0,#544','bhi drop','adds r0,#32','str r0,[r5,#0x540]',
        'adds r0,#252','str r0,[r5,#0x53c]',
        'adds r0,#252','str r0,[r5,#0x534]','bx lr',
        'started:','adds r0,#16','cmp r3,#2','beq address',
        'cmp r3,#1','beq write',
        'ldrb r2,[r4,#121]','cbnz r2,late',
        'cmp r0,#832','bhi drop','b save',
        'write:','cmp r0,#1088','bhi drop','b save',
        'address:','cmp r0,#1504','bhi drop',
        'addw r2,r0,#252','str r2,[r5,#0x53c]','b save',
        'late:','cmp r0,#1760','bhi drop',
        'save:','str r0,[r5,#0x540]','bx lr',
        'drop:','ldr r0,=0x5f938004','movs r2,#128','str r2,[r0]',
        'movs r0,#0','str r0,[r4,#64]',f'b.w #{miss:#x}', '.ltorg'])


def guard(b,route,polls=4):
    # r1 SPIM, r3 next phase, r4 HW, r6 sticky wrap for auxiliary ENDs.
    # No unsaved high registers. Leave recovery (5/6) entirely alone.
    miss=b.code('abort263',[
        'lsls r2,r3,#16','str r2,[r4,#40]','movs r3,#0',
        'strb r3,[r4,#80]','ldrh r0,[r4,#82]','adds r0,#1',
        'strh r0,[r4,#82]','bx lr'])
    slide=elastic(b,miss)
    # At a wrap, never slide an old auxiliary pair into the next beat.
    # Retarget the *single* disabled CC0 publisher before DMA is committed.
    # Phase 0 disarms it and restores 32 on END. No second software START.
    rescue=b.code('rescue266',[
        'cmp r0,#512','bhi near_end','adds r0,#96','b set',
        'near_end:','cmp r0,#1920','blo done','movs r0,#96',
        'set:','str r0,[r5,#0x540]',
        'done:','bx lr'])
    return b.code('deadline256',[
        'cmp r3,#3','bhi ok',
        'ldr r5,=0x5f9a3000','ldr r2,[r5,#0x554]','movs r0,#1','str r0,[r5,#84]','dsb sy',
        # Wait a bounded number of peripheral reads for the cross-domain
        # capture. CC5 is idle between probes, with END unsubscribed.
        f'movs r0,#{polls}','mov r12,r0',
        'poll:','ldr r0,[r5,#0x554]','cmp r0,r2','bne ready',
        'subs.w r12,r12,#1','bne poll',
        'ready:','ldrb r2,[r4,#126]','cmp r2,#128','blo classic',
        'cbnz r6,wrapped','ldr r2,[r5,#0x148]','cbnz r2,wrapped',
        # A data END serviced just before CLEAR is still a valid observation.
        'cmp r0,#1920','blo in_time','cbnz r3,wrapped',f'b.w #{rescue:#x}',
        'in_time:','cbz r3,ok',
        'cmp r0,#1616','beq failed',
        # Phase zero immediately runs slew208, which resets CC5 itself.
        'ldrb r2,[r4,#1]','cbz r2,check',
        'movw r2,#1616','str r2,[r5,#0x554]','b check',
        'wrapped:','mov r6,lr',f'bl #{rescue:#x}','mov lr,r6',
        'failed:','movs r3,#4','mov.w r0,#2048',f'b.w #{slide:#x}',
        'classic:','cbz r3,ok',
        'check:',f'ldr r2,={route:#x}','ldrb r2,[r2,r3]','add r5,r2',
        'ldr r2,[r5,#0x540]','adds r0,#48','cmp r0,r2','bls ok',
        'ldrb r2,[r4,#126]','cmp r2,#128','blo ordinary',f'b.w #{slide:#x}',
        'ordinary:','cmp r3,#3','beq release','cmp r3,#1','mov.w r3,#0',
        'it eq','strbeq r3,[r4,#80]','bx lr',
        'release:','cmp r0,#1856','it ls','strls r0,[r5,#0x540]',
        'ok:','bx lr','.ltorg'])
