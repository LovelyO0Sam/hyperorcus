"""R33 passive successful-USB-submit / motion-completion phase census.
Uses existing R29 SOF stamp and same 16-bit state. No RF feedback, no timer writes.
"""
from pathlib import Path
import sys,struct,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W76-R29-WIRELESS-PLL-LAB'))
from receiver29 import *
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
SUB=0x23001ed2
DONE=0x23001860
CODE=EPOCH_CORE
TAIL=EPOCH_TAIL
LIMIT=0x23003868
MAGIC=0x3352

def head30():
 return assemble(['push.w {r0-r7,r12,lr}',f'ldr r1,={DIAG:#x}','ldrh r2,[r1]','ubfx r0,r2,#7,#1','cbz r0,fast_exit','mrs r6,apsr','.hword 0xf3ef,0x8710','cpsid i','ldrh r2,[r1]','lsls r0,r2,#24','bpl exit','lsrs r0,r2,#14','cmp r0,r3','bne exit',f'ldr r3,={STAMP:#x}','mov r12,r3','ldr r3,[r3]','cbz r3,exit',f'ldr r4,={EPOCH_HI16:#x}','ldrh r4,[r4]',f'ldr r5,={GRTC:#x}','ldrd r0,r5,[r5]',f'b.w #{TAIL:#x}','exit:','.hword 0xf387,0x8810','msr apsr_nzcvq,r6','fast_exit:','pop.w {r0-r7,r12,pc}','.ltorg'],CODE)

def tail30():
 return assemble(['lsrs r2,r5,#16','bne exit','subs r0,r0,r3','sbcs r5,r4','bne exit','ldrh r2,[r1]','cmp r0,#124','bhi exit','ubfx r3,r2,#8,#6','adds r3,#1','and r2,r2,#0xc000','orr.w r2,r2,r3,lsl #8','orrs r2,r0','cmp r3,#63','it lo','orrlo r2,r2,#128','strh r2,[r1]','str.w r5,[r12]','exit:','.hword 0xf387,0x8810','msr apsr_nzcvq,r6','fast_exit:','pop.w {r0-r7,r12,pc}','.ltorg'],TAIL)

def submit_wrapper(a):
 return assemble(['push {r3,lr}','movs r3,#0',f'bl #{CODE:#x}','pop.w {r3,lr}','ldrh r3,[r2,#6]','adds r3,#1',f'b.w #{SUB+4:#x}'],a)

def done_wrapper(a,literal):
 return assemble(['push {r3,lr}','movs r3,#1',f'bl #{CODE:#x}','pop.w {r3,lr}',f'ldr r7,={literal:#x}','movs r0,#2',f'b.w #{DONE+4:#x}','.ltorg'],a)

def host30():
 # Retain original op95 path and exact nonce/target bounds. 0 read, 1 submit arm, 2 stop, 3 completion arm.
 return ['cmp r3,#0x95','beq old95','cmp r3,#0xf7','bne reject','ldrh r3,[r4,#2]','cmp.w r3,#0x700','bne reject','ldrh r3,[r4,#6]',f'movw r2,#{MAGIC}','cmp r3,r2','bne reject','ldr r3,[r4,#8]','lsrs r3,#8','ldrb r2,[r4,#12]','orrs r3,r2','beq reject','ldrb r3,[r4,#8]','cmp r3,#5','bhi reject','cmp r3,#4','beq reject','.hword 0xf3ef,0x8610','cpsid i',f'ldr r1,={DIAG:#x}','ldrh r0,[r1]','tst r3,#1','beq not_arm','lsrs r0,r3,#1','lsls r0,#14','orr r0,r0,#255','strh r0,[r1]','b read','not_arm:','cmp r3,#2','bne read','bic r0,r0,#128','strh r0,[r1]','read:','.hword 0xf386,0x8810','strb r0,[r4,#13]','lsrs r0,#8','strb r0,[r4,#14]','movs r3,#9','strb r3,[r4,#3]',f'b.w #{HOST_RETURN:#x}','old95:',f'b.w #{HOST_STOCK:#x}','reject:',f'b.w #{HOST_REJECT:#x}','.ltorg']

def build30():
 _,r,layout=build29();tag_a=layout['tag'];host_a=R.CALLBACK_RAM+2+len(r28.raw_sof())+8 # ordinary A8 ACK builder observation, never emits tag
 # R29 tag called after original ACK builder with existing saved r3,r4,r5,lr; never emits tag.
 tag=assemble(['movs r3,#2',f'bl #{CODE:#x}','pop {r3,r4,r5,pc}'],tag_a);assert len(tag)==8;host=assemble(host30(),R.flash_source(host_a));assert host_a+len(host)<=R.CALLBACK_RAM+208
 h=head30();tail=tail30();print('head',len(h),'tail',len(tail),'host',len(host),'host_end',hex(host_a+len(host)));assert len(h)<=88
 sa=(TAIL+len(tail)+1)&~1;sub=submit_wrapper(sa);da=(host_a+len(host)+3)&~3;literal=r.u32(R.flash_source(0x230018b0));done=done_wrapper(da,literal)
 print('wrappers',hex(sa),len(sub),hex(da),len(done),'end',hex(da+len(done)),'literal',hex(literal))
 assert sa+len(sub)<=LIMIT and da+len(done)<=R.CALLBACK_RAM+208
 assert r.get(R.flash_source(SUB),4)==assemble(['ldrh r3,[r2,#6]','adds r3,#1'],SUB)
 assert r.get(R.flash_source(DONE),4)==assemble(['ldr r7,[pc,#0x4c]','movs r0,#2'],DONE)
 edits=[(R.flash_source(tag_a),tag),(R.flash_source(host_a),host),(HOST_SITE,assemble([f'b.w #{R.flash_source(host_a):#x}'],HOST_SITE)),(R.flash_source(CODE),h),(R.flash_source(TAIL),tail),(R.flash_source(sa),sub),(R.flash_source(da),done),(R.flash_source(SUB),assemble([f'b.w #{sa:#x}'],SUB)),(R.flash_source(DONE),assemble([f'b.w #{da:#x}'],DONE))]
 for a,v in edits:assert len(v)>0
 new=replace(r,edits);assert new.entry==r.entry and new.mem.keys()==r.mem.keys()
 return r,new,dict(edits=[(hex(a),len(v)) for a,v in edits],host=R.flash_source(host_a),submit=sa,completion=da,head=len(h),tail=len(tail),no_rf_tags=True)
if __name__=='__main__':print(build30()[2])