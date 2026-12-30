"""Receiver-local passive phase audit. R27 baseline only; offline candidate."""
from pathlib import Path
import sys,struct,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W75-R27-WIRELESS-AUDIT'))
from audit import load
from pair import *
from phase_rf_closedloop import R_TIMER

COUNT=0x23007ff9
PHASE=0x23007d79
HOST=0xe0b2ec4
PACK=0x23007a38
# Native R27 uses the adjacent two-byte tails for its 52-bit SOF epoch.
# These single bytes are the retired ABS flag and other queue padding.
assert PHASE==0x23007afc+12+25*25 and COUNT==PHASE+640

def sof_raw():
    return assemble(['strh.w r3,[r2,#0x368]','push.w {r0-r6,lr}',
       f'ldr r0,={GRTC:#x}','ldrd r2,r4,[r0]','lsrs r0,r4,#30','bne invalid',
       'ubfx r4,r4,#0,#20','ubfx r5,r4,#16,#4','bfi r5,r3,#4,#8',
       'orr r5,r5,#0x1000','b store','invalid:','movs r2,#0','movs r4,#0','movs r5,#0',
       'store:','.hword 0xf3ef,0x8610','cpsid i',f'ldr r0,={STAMP:#x}','str r2,[r0]',
       f'ldr r1,={EPOCH_HI16:#x}','strh r4,[r1]',f'ldr r1,={EPOCH_META:#x}','strh r5,[r1]',
       '.hword 0xf386,0x8810','pop.w {r0-r6,pc}','.ltorg'],SERVICE)

def tag_ops():
    return ['ldr r3,[r1,#2]','cmp r2,#11','beq motion','cmp r2,#7','bne exit',
            'motion:','uxtb r3,r3','cmp r3,#2','beq valid','cmp r3,#0xe2','bne exit',
            'valid:',f'ldr r0,={PHASE:#x}','ldrb r0,[r0]','tst r0,#128','beq exit',
            f'b.w #{EPOCH_CORE:#x}','exit:','pop {r3,r4,r5,pc}','.ltorg']

def record_ops():
    return ['.hword 0xf3ef,0x8710','cpsid i',f'ldr r0,={PHASE:#x}','ldrb r1,[r0]','tst r1,#128','beq restore',
       f'ldr r3,={COUNT:#x}','ldrb r1,[r3]','cmp r1,#255','beq restore',
       'adds r1,#1','strb r1,[r3]','cmp r1,#255','it lo','orrlo r2,r2,#128','strb r2,[r0]',
       'restore:','.hword 0xf387,0x8810','pop.w {r6,r7,ip,lr}','pop {r3,r4,r5,pc}','.ltorg']

def host_ops():
    return ['push {r4,r5,r6,lr}',f'ldr r4,={PACK:#x}','ldrb r3,[r4,#5]','cmp r3,#0xf7','bne native',
       'ldrb r3,[r4,#2]','cmp r3,#0','bne reject','ldrb r3,[r4,#3]','cmp r3,#7','bne reject',
       'ldrh r3,[r4,#6]','movw r2,#0x2852','cmp r3,r2','bne reject',
       'ldr r3,[r4,#8]','lsrs r3,#8','ldrb r2,[r4,#12]','orrs r3,r2','beq reject',
       'ldrb r3,[r4,#8]','cmp r3,#2','bhi reject',
       '.hword 0xf3ef,0x8610','cpsid i',f'ldr r1,={PHASE:#x}',f'ldr r2,={COUNT:#x}',
       'cmp r3,#1','bne not_arm','movs r0,#255','strb r0,[r1]','movs r0,#0','strb r0,[r2]','b read',
       'not_arm:','cmp r3,#2','bne read','ldrb r0,[r1]','ands r0,r0,#127','strb r0,[r1]',
       'read:','ldrb r0,[r1]','strb r0,[r4,#13]','ldrb r0,[r2]','strb r0,[r4,#14]',
       '.hword 0xf386,0x8810','movs r3,#9','strb r3,[r4,#3]','pop {r4,r5,r6,pc}',
       'reject:','movs r3,#0xa3','strb r3,[r4]','pop {r4,r5,r6,pc}',
       'native:',f'b.w #{HOST+4:#x}','.ltorg']

def phase_tail(record):
    return assemble(['lsrs.w ip,r3,#30','bne exit','ubfx r3,r3,#0,#20','subs r2,r2,r1','sbc.w r3,r3,r6',
      'cbnz r3,exit','add r1,r1,r2',f'ldr r3,={R_TIMER:#x}','movs r5,#1','str r5,[r3,#0x54]',
      'ldr.w r5,[r3,#0x554]','ldr r0,[r0]','subs r0,r0,r1','cmp r0,#2','bhi exit','subs r5,#8',
      'cmp r5,#56','bhi exit','subs r2,r2,r5','cmp r2,#124','bhi exit',f'b.w #{record:#x}',
      'exit:','pop.w {r6,r7,ip,lr}','pop {r3,r4,r5,pc}','.ltorg'],EPOCH_TAIL)

def layout():
    # Existing callback plus its literal pool only, all accesses in the original R27 image ranges.
    sof=sof_raw();tag_a=R.CALLBACK_RAM+2+len(sof)
    tag=assemble(tag_ops(),tag_a)
    record_a=(tag_a+len(tag)+3)&~3
    record=assemble(record_ops(),record_a)
    print('SOF',len(sof),'tag',len(tag),'record',len(record),'callback end',hex(record_a+len(record)),'limit',hex(R.CALLBACK_RAM+208))
    host_a=(record_a+len(record)+3)&~3
    host=assemble(host_ops(),R.flash_source(host_a))
    print('host',len(host),'total',host_a+len(host)-R.CALLBACK_RAM)
    print('tail',len(phase_tail(record_a)))
    return sof,tag_a,tag,record_a,record,host_a,host

if __name__=='__main__':layout()
