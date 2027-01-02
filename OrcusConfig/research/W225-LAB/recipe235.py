"""W235 only. HW+64/68/72 = busy/miss/hit, +76 = Q15 bias/residue,
+80/81 = scheduled U / activity TTL / +82 boost TTL. HW+125..127 = END target/base/gain."""
INIT=['ldr r1,=0x015a2000','str r1,[r4,#124]']
RESET=['movs r1,#32','str.w r1,[r2,#0x540]','movw r1,#800','str.w r1,[r2,#0x544]',
       'movs r1,#0','str r1,[r4,#80]','str r1,[r4,#76]']
TX=['movs r0,#22','str r0,[r1]','movs r0,#0','str r0,[r1,#4]',
    'movs r0,#194','str r0,[r1,#8]']
DMA=['cmp r3,#5','beq bank7','cmp r3,#1','beq period','movs r2,#7','b program',
     'period:','adds r0,#8','b program','bank7:','adds r0,#28']
DEADZONE=['ldrb r6,[r4,#125]','subs r0,r0,r6','it mi','addmi r0,#125',
          'cmp r0,#2','bls commit','cmp r0,#123','bhs commit','cmp r0,#62','bhi later']

def protocol(b,copy,packed=False,legacy=False,legacy_save=0,page8_240=False,atomic=False,gate=False,adaptive=False,words13=False,idle=False):
    # The first table byte is the word count; snapshot_words reads it.
    # W250 appends a 13th word (HW word 29 = gate stall depth/flags).
    get=b.code('cfg_get8',['ldr r6,=0x23024000','adr r2,table',f'b.w #{copy:#x}',
        '.ltorg','.align 2','table:',
        # W250: entry 4 repointed from HW word 16 (busy counter, unused by
        # the driver) to word 29 = HW+116 live gate stall depth. The reply
        # stays 12 words / 58 bytes - the HID report cannot carry 13.
        ('.byte 12,31,0,1,24,29,17,18,19,20,9,13,40' if words13 else
         '.byte 12,31,0,1,24,16,17,18,19,20,9,13,40' if page8_240 else '.byte 12,31,0,1,2,16,17,18,19,20,9,13,30')])
    set8=b.code('cfg_set8',[
        *(['push {r3,lr}'] if legacy_save else []),
        'ldr r2,=0x23024000','ldrb r0,[r4,#14]',*(['and r5,r0,#127','cmp r5,#125'] if gate else ['cmp r0,#125']),'bhs bad',
        'ldrb r1,[r4,#15]',
        *(['cmp r1,#128','blo normal','cmp r0,#128','blo bad','normal:',
           'and r5,r1,#127','subs r5,#80','cmp r5,#25','bhi bad'] if adaptive else
          ['subs r1,#80','cmp r1,#25','bhi bad','adds r1,#80']),
        'ldrb r5,[r4,#16]',*(['and r6,r5,#7','cmp r6,#4'] if packed else ['cmp r5,#4']),'bhi bad',
        'orr r1,r0,r1,lsl #8','orr r1,r1,r5,lsl #16','lsls r1,#8',
        '.hword 0xf3ef,0x8310','cpsid i','ldrb r0,[r2]',
        *(['cbnz r0,locked'] if adaptive else ['ldr r5,[r2,#112]','orrs r0,r5','bne locked']),
        # W242 stages both words in callee-saved registers. Commit only
        # after the stock NVM wrapper succeeds; r2 is caller-saved.
        *(['mov r5,r1','ldrb r6,[r4,#18]','cmp r6,#4','bhi locked',
           'ldrb r0,[r4,#17]',('tst r0,#0x03' if idle else 'tst r0,#0x13'),'bne locked',
           'and r1,r0,r0,lsr #1','tst r1,#0x44','bne locked',
           'orr r6,r0,r6,lsl #8',
           'ldrh r0,[r2,#160]','cmp r0,r6','beq commit',
           'mov r0,r6',f'bl #{legacy_save:#x}','cbnz r0,locked','ldr r2,=0x23024000',
           'commit:','strh r6,[r2,#160]','str r5,[r2,#124]'] if atomic else ['str r1,[r2,#124]']),
        *(['ldrb r0,[r4,#17]','strb r0,[r2,#0xa0]','ldrb r0,[r4,#18]','strb r0,[r2,#0xa1]'] if legacy and not atomic else []),
        *([f'bl #{legacy_save:#x}','cbnz r0,locked'] if legacy_save and not atomic else []),
        'movs r0,#1','b out',
        'locked:','movs r0,#0','out:','.hword 0xf383,0x8810',
        *(['pop {r3,pc}'] if legacy_save else ['bx lr']),
        'bad:','movs r0,#0',*(['pop {r3,pc}'] if legacy_save else ['bx lr']),'.ltorg'])
    return get,set8

def controller(b):
    # Called after snapshot. Re-read live RX even when IRQ418 still owns the slot.
    # Q15 integral correction, one-sided saturation limited to +/-gain U.
    return b.code('control235',[
        'ldr r1,=0x2300d398','ldrb r0,[r1]','cbz r0,sample',
        'ldr r0,[r4,#64]','adds r0,#1','str r0,[r4,#64]',
        'sample:','ldrb r2,[r4,#126]','ldr r1,=0x2fc0e814',
        'ldrb r0,[r1,#2]','orr r0,#8','cmp r0,#191','bne idle',
        'ldrb r0,[r1,#1]','tst r0,#8','bne idle',
        'ldrsh r3,[r4,#76]','tst r0,#128','beq empty',
        'ldr r0,[r4,#72]','adds r0,#1','str r0,[r4,#72]',
        'movs r0,#4','adds r3,#1','b update',
        'empty:','ldrb r0,[r4,#81]','cbz r0,idle','subs r0,#1',
        'ldr r1,[r4,#68]','adds r1,#1','str r1,[r4,#68]','sub r3,#1280','movs r1,#14','strb r1,[r4,#82]',
        'update:','strb r0,[r4,#81]','ssat r3,#16,r3','strh r3,[r4,#76]',
        'ldrb r1,[r4,#127]','ldrh r0,[r4,#78]','mla r0,r3,r1,r0',
        'ubfx r3,r0,#0,#15','strh r3,[r4,#78]',
        'ldrb r3,[r4,#82]','cbz r3,dither','subs r3,#1','strb r3,[r4,#82]',
        'subs r2,r2,r1','b clamp','dither:','add r2,r2,r0,asr #15','clamp:',
        'cmp r2,#80','it lo','movlo r2,#80','cmp r2,#105','it hi','movhi r2,#105','b choose',
        'idle:','movs r0,#0','strb r0,[r4,#81]','strb r0,[r4,#82]','str r0,[r4,#76]',
        'choose:','movs r3,#0','ldrb r0,[r4,#80]','cmp r0,r2','beq done',
        'strb r2,[r4,#80]','ldr r0,=0x2fc0e809','strb r2,[r0]','movs r3,#1',
        'done:','bx lr','.ltorg'])
