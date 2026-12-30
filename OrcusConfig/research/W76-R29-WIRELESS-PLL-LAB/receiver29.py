"""R29 bounded receiver-to-mouse software phase feedback prototype."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'R28-LOCAL-PHASE-LAB'))
import r28_v2 as r28
from r28_v2 import *
from unittest.mock import patch
EMIT=0x23003858
EXIT=0x2300384c
MARKER=0xd9
def record29():
 return [f'ldr r0,={DIAG:#x}','ldrh r1,[r0]','lsls r3,r1,#24','bpl exit','lsrs r1,#8','cmp r1,#255','beq exit',
    'adds r1,#1','orr.w r3,r2,r1,lsl #8','cmp r1,#255','it lo','addlo r3,#128','strh r3,[r0]',
    'lsls r3,r1,#30',f'beq #{EMIT:#x}','exit:',f'b #{EXIT:#x}','.ltorg']
def emit29():
 return assemble([f'movs r0,#{MARKER}','strb r0,[r4,#3]','strb r2,[r4,#4]','strb r1,[r4,#5]',
     'movs r0,#5','strb r0,[r4]',f'b #{EXIT:#x}'],EMIT)
def host29():
 return [op.replace('0x2852','0x2952') for op in r28_host()]
r28_host=r28.host_ops
def build29():
 with patch.object(r28,'record_ops',record29),patch.object(r28,'host_ops',host29):
  r27,r,layout=r28.build_r28()
 code=emit29();assert len(code)<=0x23003868-EMIT
 # R28 tail ends before this explicit retired ABS pool; no current entry overlap.
 assert len(r28.tail(layout['rec']))<=EMIT-EPOCH_TAIL
 rec=assemble(record29(),layout['rec'])
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
 branches=[i for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(rec,layout['rec']) if i.mnemonic=='beq' and i.op_str==f'#{EMIT:#x}']
 assert len(branches)==1
 old=r
 new=replace(r,[(R.flash_source(EMIT),code)])
 assert new.entry==old.entry and new.mem.keys()==old.mem.keys()
 layout['emit']=EMIT;layout['emit_bytes']=len(code)
 return r27,new,layout
if __name__=='__main__':print(build29()[2])
