"""W75 passive receiver feedback tap. No actuator/CC/SPU writes."""
from itertools import product
import struct

SITE=0x23003998
PREIMAGE='94f84831a82b86d0'
def tap(b,M,S,TAG,D,transport):
    # Separate 48-byte wirelessly populated snapshot at D+76.
    # Only the explicit RF ARM flag permits collection. No MMIO or ACK modification.
    rb=D+76
    code=b.code('rf_observe75',[
        'ldrb.w r3,[r4,#0x148]','cmp r3,#0xa8','bne ordinary',
        'push.w {r0-r2,r4-r7,lr}',f'ldr r5,={D:#x}',
        'ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne out',
        'adds r5,#76','ldr r0,[r5]','cmp r0,#1','bne out',
        f'ldr r0,={transport:#x}','ldrb r0,[r0]','cmp r0,#1','bne out',
        f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cmp r1,#0','beq out',
        'ldrb r1,[r0,#2]','cmp r1,#0','beq out','ldrb.w r1,[r0,#0x186]','cmp r1,#8','bne out',
        f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne out',
        f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne out',
        'add.w r4,r4,#0x140','ldrb r0,[r4,#6]','cmp r0,#6','bne out',
        'ldrb r0,[r4,#9]','cmp r0,#0xde','bne out','.hword 0xf3ef,0x8210','cpsid i','ldr r0,[r5]','cmp r0,#1','bne unlock',
        'ldrb r0,[r4,#12]','cmp r0,#0x5c','bne bad',
        'ldrb r6,[r4,#10]','cmp r6,#124','bhi bad',
        'ldrb r7,[r4,#11]','tst r7,#1','bne bad',
        # Only one aligned store publishes the last stamp/phase. A valid bit distinguishes first stamp 0.
        'ldr r0,[r5,#16]','lsls r1,r0,#15','bpl seed',
        'uxtb r1,r0','subs r1,r7,r1','uxtb r1,r1','cbz r1,duplicate',
        'cmp r1,#14','bhi discontinuity',
        'ldr r0,[r5,#4]','adds r0,#1','str r0,[r5,#4]','b seed',
        'duplicate:','ldr r0,[r5,#8]','adds r0,#1','str r0,[r5,#8]','b unlock',
        'discontinuity:','ldr r0,[r5,#20]','adds r0,#1','str r0,[r5,#20]',
        'seed:','orr.w r0,r7,r6,lsl #8','orr r0,r0,#0x10000','str r0,[r5,#16]','b unlock',
        'bad:','ldr r0,[r5,#12]','adds r0,#1','str r0,[r5,#12]',
        'unlock:','.hword 0xf382,0x8810','out:','pop.w {r0-r2,r4-r7,lr}','cmp r3,#0xa8','ldr.w pc,=0x230038af',
        'ordinary:','ldr.w pc,=0x230039a1','.ltorg'])
    M._veneer(b,SITE,code,PREIMAGE,'W75 passive A8 receiver feedback monitor')
    return code

def get_ops(D,TAG):
    # 48 bytes, copy only while PRIMASK is saved; no peripheral access.
    return ['push {r4-r7,lr}',f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne bad_get','adds r5,#76','adds r4,#16',
            '.hword 0xf3ef,0x8710','cpsid i','movs r6,#0','copy_rf:',
            'ldr r0,[r5,r6]','str r0,[r4,r6]','adds r6,#4','cmp r6,#48','blo copy_rf',
            '.hword 0xf387,0x8810','movs r0,#1','pop {r4-r7,pc}','bad_get:','movs r0,#0','pop {r4-r7,pc}','.ltorg']



TX_SITE=0x230043a8
TX_PREIMAGE='022293422270a270'
def tx_request(b,M,TAG,D,transport):
    # R27 does NOT tag stock 0x02 motion; it needs its known 0xe2
    # relative-motion request. Same bytes, same length, same seq and flags.
    # Explicit experiment only; max 8192 fresh encoder calls after ARM.
    code=b.code('rf_request75',[
        'movs r2,#2','strb r2,[r4]','push {r0,r1,r5,r6}',
        f'ldr r5,={D:#x}','ldrh r0,[r5,#48]',f'movw r1,#{TAG}','cmp r0,r1','bne plain',
        'adds r5,#76','ldr r0,[r5]','cmp r0,#1','bne plain',
        'ldr r6,[r5,#24]','cmp r6,#0','beq plain',
        f'ldr r0,={transport:#x}','ldrb r0,[r0]','cmp r0,#1','bne plain',
        f'ldr r0,={M.RADIO_STATE:#x}','ldrb r1,[r0,#1]','cmp r1,#0','beq plain',
        'ldrb r1,[r0,#2]','cmp r1,#0','beq plain','ldrb.w r1,[r0,#0x186]','cmp r1,#8','bne plain',
        f'ldr r0,={M.TICKS:#x}','ldrb r0,[r0]','cmp r0,#8','bne plain',
        f'ldr r0,={M.DIVIDER:#x}','ldrb r0,[r0]','cmp r0,#1','bne plain',
        '.hword 0xf3ef,0x8110','cpsid i','ldr r0,[r5]','cmp r0,#1','bne tx_unlock','ldr r6,[r5,#24]','cbz r6,tx_unlock','subs r6,#1','str r6,[r5,#24]','movs r2,#0xe2','strb r2,[r4,#2]','tx_unlock:','.hword 0xf381,0x8810',
        'plain:','strb r2,[r4,#2]','movs r2,#2','pop {r0,r1,r5,r6}',
        'cmp r3,r2','ldr.w pc,=0x230043b1','.ltorg'])
    M._veneer(b,TX_SITE,code,TX_PREIMAGE,'W75 bounded R27 relative motion diagnostic request')
    return code


