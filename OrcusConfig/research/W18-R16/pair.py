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

# Replace the dormant TIMER131 acquisition callback with passive GRTC sampling.
# 15 low bits + valid flag in the retired 16-bit acquisition counter.
# IRQ helper must preserve r0,r1,r4 and return stock r2,r3. RAM and flash
# executions use only PC-relative literals within their own copy.
STAMP=R.STATE-4
LEASE=R.STATE+13
CAP=R.CALLBACK+4
IDLE=0x230028ac
def receiver(old):
    irq=assemble([
      'push {r0,r1}',f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]',f'ldr r1,={STAMP:#x}',
      'tst.w r3,#0xc0000000','bne invalid','ldrh r0,[r1]',
      'ubfx r2,r2,#0,#15','subs r0,r2,r0','ubfx r0,r0,#0,#15',
      'subs r0,#117','cmp r0,#16','it ls','orrls r2,r2,#0x8000','b save',
      'invalid:','movs r2,#0','strb r2,[r1,#17]','save:','strh r2,[r1]',
      'ldrb r0,[r1,#17]','cbz r0,done','subs r0,#1','strb r0,[r1,#17]',
      'done:','pop {r0,r1}',
      'movs r3,#5','ldr r2,[r4,#16]','bx lr','.ltorg'],CAP)
    addr=R.CALLBACK_RAM+4+len(irq)
    assert addr%4==0
    # Native builder has already selected an empty ACK, never replace queue data.
    idle=assemble(['movs r3,#0xa8','strb r3,[r4,#2]','movs r3,#2','strb r3,[r4]',
      'ldr r0,=0x23004443','ldrb r0,[r0]','cmp r0,#128','bne exit',
      f'ldr r0,={STAMP:#x}',
      # Only a W18 idle uplink (unchanged length) can grant a short observation lease.
      f'ldr r1,={RX_STATE+0x109:#x}','ldrb r2,[r1]','cmp r2,#7','bne leased',
      'ldr r2,[r1,#2]','ldr r3,=0x18d65ba8','cmp r2,r3','bne leased',
      'movs r2,#255','strb r2,[r0,#17]','leased:','ldrb r2,[r0,#17]','cbz r2,exit',
      'ldrh r1,[r0]','lsls r2,r1,#16','bpl exit',
      # Thin to one time window in four to bound added airtime.
      'tst r1,#0x180','bne exit',f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]',
      'tst.w r3,#0xc0000000','bne exit','subs r2,r2,r1','ubfx r2,r2,#0,#15',
      'cmp r2,#124','bhi exit','movs r0,#0xd6','strb r0,[r4,#3]',
      'strb r2,[r4,#4]','lsrs r1,r1,#4','strb r1,[r4,#5]',
      'movs r0,#0x5b','strb r0,[r4,#6]','movs r0,#6','strb r0,[r4]',
      'exit:','pop {r3,r4,r5,pc}','.ltorg'],addr)
    block=assemble(['bx lr','nop'],R.CALLBACK)+irq+idle
    # Reset stamp and lease on the verified native reconnect path. r3=0 at hook.
    reset=R.CALLBACK+len(block)
    assert old.get(0xe0b1e5e,14).hex()=='0023064a1370064a137000f0f8f8'
    rel=block.rindex(struct.pack('<I',STAMP))-len(block)-4
    block+=assemble([f'ldr.w r2,[pc,#{rel}]','strh r3,[r2]','strb r3,[r2,#17]',
                     'b.w #0xe0b205c'],reset)
    assert len(block)<=R.CALLBACK_END-R.CALLBACK,len(block)
    assert old.get(RF(IDLE),4)==bytes.fromhex('a823a370')
    assert old.u32(R.VENEER+4)==R.CALLBACK_RAM|1
    return replace(old,[(R.CALLBACK,block),(0xe0b1e68,assemble([f'bl #{reset:#x}'],0xe0b1e68)),(R.IRQ_PATCH,assemble([f'bl #{CAP:#x}'],R.IRQ_PATCH)),
                        (RF(IDLE),assemble([f'b.w #{addr:#x}'],IDLE))])

if __name__=='__main__':print(hid.hash_image(receiver(baseline()),T.IMAGES['receiver_cpurad']))
