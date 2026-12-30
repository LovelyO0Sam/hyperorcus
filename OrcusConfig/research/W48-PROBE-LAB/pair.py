"""Qiye-Theideamaker / ViperV4Pro-OpenConfig derivative. Offline only."""
import sys,struct,hashlib,json,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LAB=HERE.parent/'W16-SPI-ADAPTER-LAB'
sys.path[:0]=[str(LAB),str(ROOT)]
import minimal_build_replay as minimal
from minimal_build_replay import Builder,FLAG,M,motion,Arm,S,T,assemble,patched_image
from lifecycle_replay import build_lifecycle
from ORCUS import package as P,receiver as R
from superlamzu.hexfile import Image
from phase_rapid_w17 import replace,hid,RF,md
from phase_rf_closedloop import NativeHarness,R_TIMER,PACKET,M_SEQ,R_SEQ,RX_STATE,RX_ACK,QUEUE
from unittest.mock import patch
from unicorn import UC_HOOK_MEM_WRITE
SEVEN=Path(r'C:\Program Files\7-Zip\7z.exe')
PREV=ROOT/'release/W17-R15-RADIO-LAB'
GRTC=0x5f99c770
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def baseline():
    src=PREV/'CRYSTAL-8K-R15-RECEIVER-ONLY.exe'
    assert sha(src)=='c9d3e90f5e712c2e91d3fe38858a7028881501b6beb57ba1b39c67ff0023d61e'
    roles=P.PACKAGES['receiver']['roles']
    raw=P._run(SEVEN,'x','-so',str(src),P.PAYLOAD,cwd=HERE)
    data=P._payload(raw,{*P.SUPPORT_FILES,*(T.IMAGES[k].filename for k in roles)})
    with tempfile.TemporaryDirectory(dir=HERE) as d:
        p=Path(d)/'r15.hex'
        p.write_bytes(data[T.IMAGES['receiver_cpurad'].filename])
        assert sha(p)=='e71f0c96b97bb56dec048f649628bf3a8cee3b5eb1a9ca984d653f1f607c96a7'
        return Image(p)

STAMP=R.STATE-4
CAP=RF(0x2300371c)
EARLY=R.IRQ+24
CLOSE=RF(0x2300381c)
SERVICE=R.CALLBACK+2
IDLE=0x230028ac
SETUP=0xe0b1b50
DPPI=0x53022000
RADIO=0x5302c000
CRC_SITE=0x23002ffa
CRC_RAM=0x2300371c
LATCH=0x23007d7a # old ABS X coordinate, retired only in the C variant

def crc_code():
    # Replace LDR.W with a branch, preserving LR and live condition flags
    # across the following IT NE. Never clear the native radio event.
    return assemble(['push {r0,r1,r5,r6}','ldr.w r3,[r2,#0xe0c]',
      'mrs r5,apsr',f'ldr r6,={GRTC:#x}','ldrd r0,r1,[r6]',
      'lsrs r1,r1,#30','bne reject','cmp r3,#1','bne reject',
      'ldr.w r6,[r2,#0x22c]','cmp r6,#1','bne reject',
      'orr r0,r0,#0x8000','b save','reject:','movs r0,#0',
      'save:',f'ldr r6,={LATCH:#x}','strh r0,[r6]','msr apsr_nzcvq,r5',
      'pop {r0,r1,r5,r6}',f'b.w #{CRC_SITE+4:#x}','.ltorg'],CRC_RAM)

def sof_code():
    # R3 is DSTS.SOFFN from the native UBFX. Retain the original store.
    a=SERVICE
    # One aligned word: low 23 GRTC bits, bit 23 valid, high byte SOFFN.
    # A radio IRQ can see the previous or new complete sample, never a mixed pair.
    return assemble(['push {r0-r4,lr}','strh.w r3,[r2,#0x368]',f'ldr r0,={GRTC:#x}','ldrd r2,r4,[r0]',f'ldr r1,={STAMP:#x}',
      'ldr r0,[r1]','lsrs r4,#30','bne invalid','ubfx r2,r2,#0,#23',
      'lsrs r4,r0,#24','subs r4,r3,r4','uxtb r4,r4','cmp r4,#1','bne pack',
      'lsls r4,r0,#9','cbz r4,pack','subs r0,r2,r0','ubfx r0,r0,#0,#23','subs r0,#117',
      'cmp r0,#16','bhi pack','subs r0,#8','bls marked','lsls r4,r3,#28',
      'it eq','subeq r0,#1','subs r2,r2,r0','marked:',
      'orr r2,r2,#0x800000','b pack','invalid:','movs r2,#0',
      'pack:','bfi r2,r3,#24,#8','str r2,[r1]','pop {r0-r4,pc}','.ltorg'],a)


def receiver_short(old,hardware=False):
    irq=sof_code()
    code=irq
    addr=R.CALLBACK_RAM+2+len(code)
    # Marker is confined to bits 5..7 of type 2. No lease or prior idle
    # packet is required. Native config ACKs still bypass the idle builder.
    # Reclaim the old ACK builder's redundant length stores; preserve the
    # native AA, queue test and peek paths and the same stack frame.
    ack=assemble(['push {r3,r4,r5,lr}','mov r4,r0',
      'ldr r3,=0x2300456a','ldrb r2,[r3,#1]','cbz r2,queue',
      'movs r2,#0xaa','strb r2,[r4,#2]','ldrb r2,[r3]','strb r2,[r4,#3]',
      'movs r3,#3','b done','queue:','movs r0,#1','bl #0x230038dc','cbz r0,empty',
      'movs r2,#5','movs r0,#1','adds r1,r4,#2','bl #0x23003870','movs r3,#6',
      'done:','strb r3,[r4]','pop {r3,r4,r5,pc}',
      'empty:','movs r3,#0xa8','strb r3,[r4,#2]','movs r3,#2','strb r3,[r4]',
      'cmp r7,#1','bne done','ldrb.w r0,[r4,#154]','cmp r0,#128','bne done',
      'sub.w r1,r4,#64','ldrb r2,[r1]',f'b.w #{addr:#x}','.ltorg'],0x23002870)
    assert len(ack)<=80,len(ack)
    start=[
      'ldr r3,[r1,#2]','cmp r2,#11','beq motion','cmp r2,#7','bne exit',
      'ldr r2,=0x20d65ba8','cmp r2,r3','beq matched',
      'motion:','uxtb r3,r3','cmp r3,#0xe2','bne exit',
      'matched:',f'ldr r0,={STAMP:#x}','ldr r1,[r0]','lsls r2,r1,#8','bpl exit',
      'lsrs r2,r1,#24','lsls r2,r2,#30','bne exit']
    stamp=[f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]','lsrs r3,r3,#30','bne exit',
           'subs r2,r2,r1','ubfx r2,r2,#0,#23','cmp r2,#124','bhi exit']
    if hardware:
        # Read once, reject samples older than 32 us before reducing modulo 125.
        stamp=stamp[:4]+[f'ldr r5,={LATCH:#x}','ldrh r0,[r5]','strh r3,[r5]',
          'lsls r3,r0,#16','bpl exit','mov r5,r2','subs r2,r2,r0','ubfx r2,r2,#0,#15',
          'cmp r2,#32','bhi exit','subs r2,r5,r2']+stamp[4:]
    # The standard receiver compares packet-end timing. For the proven stock
    # Nordic 4 Mbit mode the extra four bytes cost 8 us. Normalize to len7.
    # If radio mode is not the observed stock mode, or the corrected phase
    # crosses an epoch, suppress only feedback, keeping ordinary ACKs intact.
    if not hardware:
        # Original radio ADDRESS DPPI clears the 1 MHz TIMER020. After the
        # same packet has passed native CRC/RXMATCH/new-sequence, snapshot
        # the already-owned native capture 5. No new channel/lease/RAM.
        # This is an ADDRESS estimate, not a pure hardware GRTC timestamp.
        start[-3:]=['lsls r2,r1,#7','bmi exit'] # sample every other microframe
        stamp=[f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]','lsrs r3,r3,#30','bne exit',
          f'ldr r3,={R_TIMER:#x}','movs r5,#1','str r5,[r3,#0x54]','ldr.w r5,[r3,#0x554]',
          'ldr r0,[r0]','subs r0,r0,r2','cmp r0,#2','bhi exit',
          'subs r5,#8','cmp r5,#56','bhi exit','subs r2,r2,r5','subs r2,r2,r1',
          'ubfx r2,r2,#0,#23','cmp r2,#124','bhi exit']
    idle=assemble(start+stamp+[
      'movs r0,#0xdb' if hardware else 'movs r0,#0xde','strb r0,[r4,#3]',
      'strb r2,[r4,#4]','lsrs r1,r1,#24','strb r1,[r4,#5]',
      'movs r0,#0x5c','strb r0,[r4,#6]','movs r0,#6','strb r0,[r4]',
      'exit:','pop {r3,r4,r5,pc}','.ltorg'],addr)
    block=assemble(['bx lr'],R.CALLBACK)+code+idle
    assert len(block)<=208,(len(block),len(code),len(idle))
    assert old.get(RF(IDLE),4)==bytes.fromhex('a823a370')
    assert old.get(EARLY,4)==bytes.fromhex('a2f86833')
    assert old.get(0xe0b1bae,2)==bytes.fromhex('1380')
    edits=[(0xe0b1bae,assemble(['str r3,[r2]'],0xe0b1bae)),(R.CALLBACK,block),(EARLY,assemble([f'bl #{SERVICE:#x}'],EARLY)),
           (R.IRQ_PATCH,assemble(['movs r3,#5','ldr r2,[r4,#16]'],R.IRQ_PATCH)),(RF(0x23002870),ack)]
    if hardware:
        tap=crc_code()
        assert len(tap)<=88 and old.get(RF(CRC_SITE),4)==bytes.fromhex('d2f80c3e')
        edits.append((RF(CRC_SITE),assemble([f'b.w #{CRC_RAM:#x}'],CRC_SITE)))
        # R21C accepts W23 relative reports only. Retire the ABS differencer,
        # including both tag producers, without touching the queue core.
        for a in (0x23001f90,0x23001fb6):
            edits.append((RF(a),assemble(['bl #0x230017a0'],a)))
        edits.extend([(RF(0x230037f4),assemble(['movs r2,#0','strb r2,[r1,#14]'],0x230037f4)),
          (RF(0x23003810),assemble(['b.w #0x23001ce2','movs r2,#8','b.w #0x230018bc'],0x23003810)),
          (CAP,tap)])
    else:
        # Skip the position load and merge on relative reports.
        edits.append((RF(0x23003820),assemble(['cbz r7,#0x2300383a','ldrh r6,[r4,#2]',
            'ldrh r1,[r4,#4]','orr.w r6,r6,r1,lsl #16'],0x23003820)))
    return replace(old,edits)
# R26 relative-only candidate: same qualified native ADDRESS feedback, full
# GRTC epoch. The old ABS-capable R25 remains intact as rollback.
EPOCH_HI16=0x23007d7a # prior ABS X halfword: r5=0x23007d79, offset 1
EPOCH_META=0x23007ffa # prior ABS Y halfword: r5 offset 0x281
EPOCH_CORE=0x2300371c
EPOCH_TAIL=0x2300381a

def sof_full():
    # Low 32 bits in original SOF stamp word, high 20 in retired ABS
    # halfwords plus the 8-bit frame and validity. Native startup clears
    # STAMP, which is an explicit zero-invalid marker even if ABS RAM persists.
    return assemble(['push.w {r0-r7,ip,lr}','strh.w r3,[r2,#0x368]',f'ldr r0,={GRTC:#x}',
      'ldrd r2,r4,[r0]',f'ldr r1,={STAMP:#x}',f'ldr r5,={EPOCH_HI16:#x}',f'ldr r6,={EPOCH_META:#x}',
      'lsrs r7,r4,#30','bne invalid','ubfx r4,r4,#0,#20','ldr r0,[r1]','cbz r0,seed',
      'ldrh r7,[r6]','ubfx ip,r7,#4,#8','sub.w ip,r3,ip','uxtb ip,ip','cmp ip,#1','bne seed',
      'and r7,r7,#15','ldrh.w ip,[r5]','orr.w r7,ip,r7,lsl #16','subs r0,r2,r0',
      'sbc.w r7,r4,r7','cbnz r7,seed','subs r0,#117','cmp r0,#16','bhi seed',
      'subs r0,#8','bls marked','lsls.w ip,r3,#28','it eq','subeq r0,#1',
      'subs r2,r2,r0','sbc r4,r4,#0','marked:','movs r7,#1','b pack',
      'seed:','movs r7,#0','b pack','invalid:','movs r2,#0','movs r4,#0','movs r7,#0',
      'pack:','ubfx ip,r4,#16,#4','bfi ip,r3,#4,#8','orr.w ip,ip,r7,lsl #12',
      '.hword 0xf3ef,0x8710','cpsid i','str r2,[r1]','strh r4,[r5]','strh.w ip,[r6]',
      '.hword 0xf387,0x8810','pop.w {r0-r7,ip,pc}','.ltorg'],SERVICE)

def receiver_r26(old,hardware=False):
    if hardware:return receiver_short(old,True) # comparator remains offline-only
    sof=sof_full();addr=R.CALLBACK_RAM+2+len(sof)
    tag=assemble(['ldr r3,[r1,#2]','cmp r2,#11','beq motion','cmp r2,#7','bne exit',
      'ldr r2,=0x20d65ba8','cmp r2,r3','beq matched','motion:','uxtb r3,r3','cmp r3,#0xe2','bne exit',
      'matched:',f'b.w #{EPOCH_CORE:#x}','exit:','pop {r3,r4,r5,pc}','.ltorg'],addr)
    block=assemble(['bx lr'],R.CALLBACK)+sof+tag
    assert len(block)<=208,len(block)
    read=assemble(['push.w {r6,r7,ip,lr}', '.hword 0xf3ef,0x8c10','cpsid i',
      f'ldr r0,={STAMP:#x}','ldr r1,[r0]',f'ldr r0,={EPOCH_HI16:#x}','ldrh r6,[r0]',
      f'ldr r0,={EPOCH_META:#x}','ldrh r7,[r0]','.hword 0xf38c,0x8810',
      'cbz r1,exit','tst r7,#0x1000','beq exit','lsls r0,r7,#27','bmi exit',
      'and r0,r7,#15','orr.w r6,r6,r0,lsl #16','ubfx r7,r7,#4,#8',f'ldr r0,={GRTC:#x}',
      'ldrd r2,r3,[r0]',f'b.w #{EPOCH_TAIL:#x}','exit:','pop.w {r6,r7,ip,lr}',
      'pop {r3,r4,r5,pc}','.ltorg'],EPOCH_CORE)
    tail=assemble(['lsrs.w ip,r3,#30','bne exit','ubfx r3,r3,#0,#20','subs r2,r2,r1','sbc.w r3,r3,r6',
      'cbnz r3,exit','add r1,r1,r2',f'ldr r3,={R_TIMER:#x}','movs r5,#1','str r5,[r3,#0x54]',
      'ldr.w r5,[r3,#0x554]','ldr r0,[r0]','subs r0,r0,r1','cmp r0,#2','bhi exit','subs r5,#8',
      'cmp r5,#56','bhi exit','subs r2,r2,r5','cmp r2,#124','bhi exit','movs r0,#0xde','strb r0,[r4,#3]',
      'strb r2,[r4,#4]','strb r7,[r4,#5]','movs r0,#0x5c','strb r0,[r4,#6]','movs r0,#6','strb r0,[r4]',
      'exit:','pop.w {r6,r7,ip,lr}','pop {r3,r4,r5,pc}','.ltorg'],EPOCH_TAIL)
    assert len(read)<=88 and len(tail)<=0x23003868-EPOCH_TAIL,(len(read),len(tail))
    # Reuse the previously proven ordinary ACK builder, changing only its
    # tail branch to the new tag entry. The R25 normal ACK path is otherwise identical.
    short=receiver_short(old)
    ack=short.get(RF(0x23002870),80);prev=R.CALLBACK_RAM+2+len(sof_code())
    oldjump=assemble([f'b.w #{prev:#x}'],0x230028b8)
    # Find exact branch address rather than relying on literal layout.
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    inst=[i for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(ack,0x23002870)
          if i.mnemonic=='b.w' and i.op_str==f'#{prev:#x}']
    assert len(inst)==1,[(i.address,i.mnemonic,i.op_str) for i in inst]
    site=inst[0].address;offset=site-0x23002870
    ack=ack[:offset]+assemble([f'b.w #{addr:#x}'],site)+ack[offset+4:]
    edits=[(0xe0b1bae,assemble(['str r3,[r2]'],0xe0b1bae)),(R.CALLBACK,block),
      (EARLY,assemble([f'bl #{SERVICE:#x}'],EARLY)),
      (R.IRQ_PATCH,assemble(['movs r3,#5','ldr r2,[r4,#16]'],R.IRQ_PATCH)),(RF(0x23002870),ack),
      (CAP,read),(RF(EPOCH_TAIL),tail)]
    # Identical retirement of the two legacy ABS producer calls and the
    # ABS-only differencer from the already-tested R25 comparator image.
    for addr2 in (0x23001f90,0x23001fb6):edits.append((RF(addr2),assemble(['bl #0x230017a0'],addr2)))
    edits.extend([(RF(0x230037f4),assemble(['movs r2,#0','strb r2,[r1,#14]'],0x230037f4)),
      (RF(0x23003810),assemble(['b.w #0x23001ce2','movs r2,#8','b.w #0x230018bc'],0x23003810))])
    return replace(old,edits)

USB_HEAD=0x23001a0c

def receiver(old,hardware=False):
    image=receiver_r26(old,hardware)
    if hardware:return image  # preserve the offline comparison image
    # Move the existing acquire-load + busy branch before the queue peek.
    # A completion popping the final in-flight head can otherwise make a
    # previously peeked report stale before the worker sees BUSY=0.
    assert image.get(RF(USB_HEAD),18)==bytes.fromhex('3146022000f01ef998b15e4bd3e8af3f7bb9')
    assert image.u32(RF(0x23001b90))==0x23007a7c
    code=assemble(['ldr r3,[pc,#0x180]'],USB_HEAD)+image.get(RF(0x23001a18),4)+assemble(['cbnz r3,#0x23001a3e','mov r1,r6','movs r0,#2','bl #0x23001c50','cbz r0,#0x23001a3e'],USB_HEAD+6)
    assert len(code)==18 and code.hex()=='604bd3e8af3fa3b93146022000f01af978b1'
    return replace(image,[(RF(USB_HEAD),code)])

if __name__=='__main__':
 print('SOF',len(sof_full()));receiver(baseline());receiver(baseline(),True)
