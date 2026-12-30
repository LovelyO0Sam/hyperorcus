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
CAP=R.CALLBACK+2
IDLE=0x230028ac
SETUP=0xe0b1b50
DPPI=0x53022000
RADIO=0x5302c000
FREE=0x230040c0
CH=0x80000003
def setup_code():
    # Dedicated hardware variant only. Reserve for the lifetime of this boot.
    # Startup calls here after TIMER020 init, before native channels 0..2.
    return assemble([
      'push {r4-r6,lr}','.hword 0xf3ef,0x8610','cpsid i',
      f'ldr r0,={R_TIMER:#x}',f'ldr r1,={RADIO:#x}',f'ldr r2,={DPPI:#x}',
      f'ldr r3,={FREE:#x}','ldr r4,[r3]','tst r4,#8','beq out',
      'ldr.w r5,[r2,#0x500]','tst r5,#8','bne out',
      'ldr.w r5,[r1,#0x32c]','cbnz r5,out','ldr.w r5,[r0,#0xdc]','cbnz r5,out',
      'ldr.w r5,[r0,#0xd8]','cbnz r5,out',
      'ldr.w r5,[r0,#0x304]','tst r5,#0xc00000','bne out',
      'ldr.w r5,[r0,#0x200]','cmp r5,#8','bne out',
      'ldr.w r5,[r0,#0x510]','cmp r5,#5','bne out',
      'ldr.w r5,[r0,#0x1d8]','cbnz r5,out','ldr.w r5,[r0,#0x1dc]','cbnz r5,out',
      'bic r4,r4,#8','str r4,[r3]',f'ldr r5,={CH:#x}',
      'str.w r5,[r0,#0xdc]','str.w r5,[r1,#0x32c]','movs r5,#8','str.w r5,[r2,#0x504]',
      'dsb','strb.w r5,[r3,#0x6dd]','out:','.hword 0xf386,0x8810','pop {r4-r6,pc}','.ltorg'],SETUP)

def receiver(old,hardware=False):
    irq=assemble([
      'push {r0,r1}',f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]',f'ldr r1,={STAMP:#x}',
      'lsrs r3,r3,#30','it ne','movne r2,#0','bne save','ldrh r0,[r1]',
      'ubfx r2,r2,#0,#15','subs r0,r2,r0','ubfx r0,r0,#0,#15',
      'subs r0,#117','cmp r0,#16','it ls','orrls r2,r2,#0x8000',
      'save:','strh r2,[r1]','pop {r0,r1}',
      'movs r3,#5','ldr r2,[r4,#16]','bx lr','.ltorg'],CAP)
    addr=R.CALLBACK_RAM+2+len(irq)
    # Marker is confined to bits 5..7 of type 2. No lease or prior idle
    # packet is required. Native config ACKs still bypass the idle builder.
    # Reclaim the old ACK builder's redundant length stores; preserve the
    # native AA, queue test and peek paths and the same stack frame.
    ack=assemble(['push {r3,r4,r5,lr}','mov r4,r0','movs r5,#1',
      'ldr r3,=0x2300456a','ldrb r2,[r3,#1]','cbz r2,queue',
      'movs r2,#0xaa','strb r2,[r4,#2]','ldrb r2,[r3]','strb r2,[r4,#3]',
      'movs r3,#3','b done','queue:','mov r0,r5','bl #0x230038dc','cbz r0,empty',
      'movs r2,#5','mov r0,r5','adds r1,r4,#2','bl #0x23003870','movs r3,#6',
      'done:','strb r3,[r4]','pop {r3,r4,r5,pc}',
      'empty:','movs r3,#0xa8','strb r3,[r4,#2]','movs r3,#2','strb r3,[r4]',
      'ldrb.w r0,[r4,#154]','cmp r0,#128','bne done',
      'sub.w r1,r4,#64','ldrb r2,[r1]',f'b.w #{addr:#x}','.ltorg'],0x23002870)
    assert len(ack)<=80,len(ack)
    start=[
      'ldr r3,[r1,#2]','cmp r2,#11','beq motion','cmp r2,#7','bne exit',
      'ldr r2,=0x19d65ba8','cmp r2,r3','beq matched',
      'motion:','uxtb r3,r3','cmp r3,#0x62','bne exit',
      'matched:',f'ldr r0,={STAMP:#x}','ldrh r1,[r0]','lsls r2,r1,#16','bpl exit',
      'tst r1,#0x180','bne exit']
    stamp=[f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]','lsrs r3,r3,#30','bne exit',
           'subs r2,r2,r1','ubfx r2,r2,#0,#15','cmp r2,#124','bhi exit']
    if hardware:
        # CC7 latched by CRCOK. CC6 samples timer at the GRTC read.
        # Reject resets, late reads, no latch and incompatible subscription.
        stamp=['ldrb r3,[r0,#17]','cmp r3,#8','bne exit',f'ldr r5,={R_TIMER:#x}','ldr.w r0,[r5,#0xdc]',f'ldr r3,={CH:#x}',
          'cmp r0,r3','bne exit','movs r3,#1','str r3,[r5,#0x58]']+stamp+[
          'ldr.w r0,[r5,#0x55c]','str.w r3,[r5,#0x55c]','cbz r0,exit','ldr.w r3,[r5,#0x558]',
          'subs r3,r3,r0','cmp r3,#32','bhi exit','subs r2,r2,r3','it mi','addmi r2,#125']
    idle=assemble(start+stamp+[
      'movs r0,#0xd7' if hardware else 'movs r0,#0xd6','strb r0,[r4,#3]',
      'strb r2,[r4,#4]','lsrs r1,r1,#4','strb r1,[r4,#5]',
      'movs r0,#0x5c','strb r0,[r4,#6]','movs r0,#6','strb r0,[r4]',
      'exit:','pop {r3,r4,r5,pc}','.ltorg'],addr)
    block=assemble(['bx lr'],R.CALLBACK)+irq+idle
    assert len(block)<=208,(len(block),len(irq),len(idle))
    assert old.get(RF(IDLE),4)==bytes.fromhex('a823a370')
    edits=[(R.CALLBACK,block),(R.IRQ_PATCH,assemble([f'bl #{CAP:#x}'],R.IRQ_PATCH)),
           (RF(0x23002870),ack)]
    if hardware:
        setup=setup_code()
        assert len(setup)<=148,len(setup)
        edits.append((SETUP,setup))
    return replace(old,edits)

if __name__=='__main__':
 print(len(setup_code()))
 receiver(baseline(),True)




