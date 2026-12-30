"""R31 one-report same-software-SOF paired service diagnostic.
16-bit state: 0 idle, state1 armed, state2 pending, state3 done.
Pending: submit phase 7 bits and native completion counter low7.
Done: submit phase 7 bits + completion phase 7 bits or 125/126/127 reject reason.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'R30-USB-SERVICE-PHASE-LAB'))
from receiver30 import *
HERE=Path(__file__).resolve().parent
MAGIC31=0x3152
BUSY=0x23007a7c
STATS=0x23008b04

def sof31():
 return assemble(['strh.w r3,[r2,#0x368]','push.w {r0-r4,lr}',f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]','lsrs r0,r3,#16','beq store','movs r2,#0','movs r3,#0','store:','.hword 0xf3ef,0x8410','cpsid i',f'ldr r0,={STAMP:#x}','str r2,[r0]',f'ldr r1,={EPOCH_HI16:#x}','strh r3,[r1]',f'ldr r0,={DIAG:#x}','ldrh r1,[r0]','lsrs r2,r1,#14','cmp r2,#2','bne done','and r1,r1,#127','movw r2,#0xff80','orrs r1,r2','strh r1,[r0]','done:','.hword 0xf384,0x8810','pop.w {r0-r4,pc}','.ltorg'],SERVICE)

def head31():
 # Mode register r3: 0 successful submit or 1 motion completion.
 return assemble(['push.w {r0-r7,r12,lr}','mrs r6,apsr','.hword 0xf3ef,0x8710','cpsid i',f'ldr r1,={DIAG:#x}','ldrh r2,[r1]','lsrs r0,r2,#14','adds r3,#1','cmp r0,r3','bne exit',f'ldr r3,={STAMP:#x}','ldr r3,[r3]','cbz r3,exit',f'ldr r4,={EPOCH_HI16:#x}','ldrh r4,[r4]',f'ldr r12,={GRTC:#x}','ldrd r0,r5,[r12]','lsrs r12,r5,#16','bne exit',f'b.w #{TAIL:#x}','exit:','.hword 0xf387,0x8810','msr apsr_nzcvq,r6','pop.w {r0-r7,r12,pc}','.ltorg'],CODE)

def tail31():
 return assemble(['subs r0,r0,r3','sbc.w r5,r5,r4','cmp r5,#0','bne exit','cmp r0,#124','bhi exit',f'ldr r3,={STATS:#x}','ldrh r3,[r3,#10]','and r3,r3,#127','lsrs r4,r2,#14','cmp r4,#1','bne comp',f'ldr r4,={BUSY:#x}','ldr r4,[r4]','cmp r4,#1','bne exit','orr.w r0,r0,r3,lsl #7','orr r0,r0,#0x8000','strh r0,[r1]','b exit','comp:','ubfx r4,r2,#7,#7','adds r4,#1','and r4,r4,#127','cmp r3,r4','bne reject','and r2,r2,#127','cmp r0,r2','blo invalid','b result','reject:','and r2,r2,#127','movs r0,#126','b result','invalid:','movs r0,#125','result:','orr.w r0,r2,r0,lsl #7','orr r0,r0,#0xc000','strh r0,[r1]','exit:','.hword 0xf387,0x8810','msr apsr_nzcvq,r6','pop.w {r0-r7,r12,pc}','.ltorg'],TAIL)

def host31():
 return ['cmp r3,#0x95','beq old95','cmp r3,#0xf7','bne reject','ldrh r3,[r4,#2]','cmp.w r3,#0x700','bne reject','ldrh r3,[r4,#6]',f'movw r2,#{MAGIC31}','cmp r3,r2','bne reject','ldr r3,[r4,#8]','lsrs r3,#8','ldrb r2,[r4,#12]','orrs r3,r2','beq reject','ldrb r3,[r4,#8]','cmp r3,#2','bhi reject','.hword 0xf3ef,0x8610','cpsid i',f'ldr r1,={DIAG:#x}','ldrh r0,[r1]','cbz r3,read','movs r0,#0','cmp r3,#1','it eq','moveq.w r0,#0x4000','strh r0,[r1]','read:','.hword 0xf386,0x8810','strb r0,[r4,#13]','lsrs r0,#8','strb r0,[r4,#14]','movs r3,#9','strb r3,[r4,#3]',f'b.w #{HOST_RETURN:#x}','old95:',f'b.w #{HOST_STOCK:#x}','reject:',f'b.w #{HOST_REJECT:#x}','.ltorg']

def build31():
 _,r,layout=build30();sof=sof31();tag_a=R.CALLBACK_RAM+2+len(r28.raw_sof());newtag=R.CALLBACK_RAM+2+len(sof);tag=assemble(['pop {r3,r4,r5,pc}'],newtag);host_a=(newtag+len(tag)+3)&~3;host=assemble(host31(),R.flash_source(host_a));h=head31();t=tail31();print('SOF',len(sof),'host',len(host),'head',len(h),'tail',len(t),'callback leftover',R.CALLBACK_RAM+208-(host_a+len(host)));assert len(h)<=88 and len(t)<=LIMIT-TAIL
 # R30 radio builder already branches to original tag. Retarget it to a plain return.
 ack=r.get(R.flash_source(0x23002870),80);md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);edges=[i for i in md.disasm(ack,0x23002870) if i.mnemonic=='b.w' and i.op_str==f'#{tag_a:#x}'];assert len(edges)==1
 a=edges[0].address;off=a-0x23002870;ack=ack[:off]+assemble([f'b.w #{newtag:#x}'],a)+ack[off+4:]
 sa=(host_a+len(host)+1)&~1;sub=submit_wrapper(sa);da=(sa+len(sub)+3)&~3;done=done_wrapper(da,r.u32(R.flash_source(0x230018b0)));print('wrapper cb end',hex(da+len(done)),'limit',hex(R.CALLBACK_RAM+208));assert da+len(done)<=R.CALLBACK_RAM+208
 edits=[(SERVICE,sof),(R.flash_source(newtag),tag),(R.flash_source(host_a),host),(HOST_SITE,assemble([f'b.w #{R.flash_source(host_a):#x}'],HOST_SITE)),(R.flash_source(CODE),h),(R.flash_source(TAIL),t),(R.flash_source(sa),sub),(R.flash_source(da),done),(R.flash_source(SUB),assemble([f'b.w #{sa:#x}'],SUB)),(R.flash_source(DONE),assemble([f'b.w #{da:#x}'],DONE)),(R.flash_source(0x23002870),ack)]
 new=replace(r,edits);assert new.entry==r.entry and new.mem.keys()==r.mem.keys();return r,new,dict(edits=[(hex(a),len(v)) for a,v in edits],host=R.flash_source(host_a),submit=sa,completion=da)
if __name__=='__main__':print(build31()[2])