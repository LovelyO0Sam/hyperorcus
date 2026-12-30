"""R28 receiver-local diagnostic using ONLY R27's existing stamp and two halfwords.
No new RAM, no phase actuator, no packet format change, no device I/O.
GRTC high bits above bit 47 are rejected rather than truncated.
"""
from r28 import *
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
HOST_SITE=0xe0b2f72
HOST_STOCK=0xe0b2f76
HOST_REJECT=0xe0b2ee2
HOST_RETURN=0xe0b2f8c
DIAG=EPOCH_META
def raw_sof():
 return assemble(['strh.w r3,[r2,#0x368]','push.w {r0-r4,lr}',f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]',
   'lsrs r0,r3,#16','beq store','movs r2,#0','movs r3,#0',
   'store:','.hword 0xf3ef,0x8410','cpsid i',f'ldr r0,={STAMP:#x}','str r2,[r0]',
   f'ldr r1,={EPOCH_HI16:#x}','strh r3,[r1]','.hword 0xf384,0x8810','pop.w {r0-r4,pc}','.ltorg'],SERVICE)
def tag_ops():
 return ['ldr r3,[r1,#2]','cmp r2,#11','beq motion','cmp r2,#7','bne exit',
   'motion:','uxtb r3,r3','cmp r3,#2','beq valid','cmp r3,#0xe2','bne exit',
   'valid:',f'ldr r0,={DIAG:#x}','ldrb r0,[r0]','tst r0,#128','beq exit',
   f'b.w #{EPOCH_CORE:#x}','exit:','pop {r3,r4,r5,pc}','.ltorg']
def reader():
 return assemble(['push.w {r6,r7,ip,lr}', '.hword 0xf3ef,0x8c10','cpsid i',
   f'ldr r0,={STAMP:#x}','ldr r1,[r0]',f'ldr r0,={EPOCH_HI16:#x}','ldrh r6,[r0]',
   '.hword 0xf38c,0x8810','cbz r1,exit',f'ldr r0,={GRTC:#x}','ldrd r2,r3,[r0]',
   f'b.w #{EPOCH_TAIL:#x}','exit:','b #0x2300384c','.ltorg'],EPOCH_CORE)
def record_ops():
 return [f'ldr r0,={DIAG:#x}','ldrh r1,[r0]','lsls r3,r1,#24','bpl exit','lsrs r1,#8','cmp r1,#255','beq exit',
   'adds r1,#1','orr.w r2,r2,r1,lsl #8','cmp r1,#255','it lo','addlo r2,#128','strh r2,[r0]',
   'exit:','b #0x2300384c','.ltorg']
def tail(record):
 return assemble(['lsrs.w ip,r3,#16','bne exit','subs r2,r2,r1','sbc.w r3,r3,r6',
    'cbnz r3,exit','add r1,r1,r2',f'ldr r3,={R_TIMER:#x}','movs r5,#1','str r5,[r3,#0x54]',
    'ldr.w r5,[r3,#0x554]','ldr r0,[r0]','subs r0,r0,r1','cmp r0,#2','bhi exit','subs r5,#8',
    'cmp r5,#56','bhi exit','subs r2,r2,r5','cmp r2,#124','bhi exit',f'b.w #{record:#x}',
    'exit:','pop.w {r6,r7,ip,lr}','pop {r3,r4,r5,pc}','.ltorg'],EPOCH_TAIL)
def host_ops():
 return ['cmp r3,#0x95','beq old95','cmp r3,#0xf7','bne reject',
    'ldrh r3,[r4,#2]','cmp.w r3,#0x700','bne reject',
    'ldrh r3,[r4,#6]','movw r2,#0x2852','cmp r3,r2','bne reject',
    'ldr r3,[r4,#8]','lsrs r3,#8','ldrb r2,[r4,#12]','orrs r3,r2','beq reject',
    'ldrb r3,[r4,#8]','cmp r3,#2','bhi reject',
    '.hword 0xf3ef,0x8610','cpsid i',f'ldr r1,={DIAG:#x}','ldrh r0,[r1]',
    'cmp r3,#1','bne not_arm','movs r0,#255','strh r0,[r1]',
    'b read',
    'not_arm:','cmp r3,#2','bne read','bic r0,r0,#128','strh r0,[r1]',
    'read:','.hword 0xf386,0x8810','strb r0,[r4,#13]','lsrs r0,#8','strb r0,[r4,#14]',
    'movs r3,#9','strb r3,[r4,#3]',f'b.w #{HOST_RETURN:#x}',
    'old95:',f'b.w #{HOST_STOCK:#x}','reject:',f'b.w #{HOST_REJECT:#x}','.ltorg']
def plan():
 sof=raw_sof();tag_a=R.CALLBACK_RAM+2+len(sof);tag=assemble(tag_ops(),tag_a)
 host_ram=(tag_a+len(tag)+3)&~3;host=assemble(host_ops(),R.flash_source(host_ram))
 read=reader();rec_a=(EPOCH_CORE+len(read)+3)&~3;rec=assemble(record_ops(),rec_a)
 t=tail(rec_a)
 print(dict(sof=len(sof),tag=len(tag),host=len(host),total=host_ram+len(host)-R.CALLBACK_RAM,read=len(read),record=len(rec),read_record=rec_a+len(rec)-EPOCH_CORE,tail=len(t)))
 return sof,tag_a,tag,host_ram,host,read,rec_a,rec,t
if __name__=='__main__':plan()



def build_r28():
 old=load()['receiver_cpurad']
 sof,tag_a,tag,host_a,host,read,rec_a,rec,t=plan()
 assert host_a+len(host)<=R.CALLBACK_RAM+208 and rec_a+len(rec)<=EPOCH_CORE+88 and len(t)<=78
 callback=bytearray(old.get(R.CALLBACK,208))
 def place(buf,base,adr,data):
  off=adr-base;assert off>=0 and off+len(data)<=len(buf);buf[off:off+len(data)]=data
 place(callback,R.CALLBACK_RAM,R.CALLBACK_RAM+2,sof)
 place(callback,R.CALLBACK_RAM,tag_a,tag)
 place(callback,R.CALLBACK_RAM,host_a,host)
 core=bytearray(old.get(R.flash_source(EPOCH_CORE),88))
 place(core,EPOCH_CORE,EPOCH_CORE,read);place(core,EPOCH_CORE,rec_a,rec)
 assert old.get(HOST_SITE,4)==assemble(['cmp r3,#0x95',f'bne #{HOST_REJECT:#x}'],HOST_SITE)
 # Exact old branch target from R27; redirect to compact R28 tag.
 ack=old.get(R.flash_source(0x23002870),80);prev=R.CALLBACK_RAM+2+len(sof_full())
 inst=[i for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(ack,0x23002870)
       if i.mnemonic=='b.w' and i.op_str==f'#{prev:#x}']
 assert len(inst)==1
 site=inst[0].address;off=site-0x23002870
 ack=ack[:off]+assemble([f'b.w #{tag_a:#x}'],site)+ack[off+4:]
 edits=[(R.CALLBACK,bytes(callback)),(R.flash_source(EPOCH_CORE),bytes(core)),(R.flash_source(EPOCH_TAIL),t),
        (R.flash_source(0x23002870),ack),(HOST_SITE,assemble([f'b.w #{R.flash_source(host_a):#x}'],HOST_SITE))]
 new=replace(old,edits)
 assert old.entry==new.entry and set(old.mem)==set(new.mem)
 allowed=[(a,a+len(v)) for a,v in edits]
 assert all(any(a<=k<z for a,z in allowed) for k,x in old.mem.items() if new.mem[k]!=x)
 return old,new,dict(host=R.flash_source(host_a),tag=tag_a,rec=rec_a,edits=[(hex(a),len(v)) for a,v in edits])

