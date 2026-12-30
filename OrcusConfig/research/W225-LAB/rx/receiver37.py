"""R41 per-packet software timestamp, continuous feedback, STOP sentinel 126. Same three verified code regions as R33."""
from pathlib import Path
import sys
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent.parent/'W83-R33-EPOCH-LAB'))
from receiver33fast import *
MAGIC=0x4152
MARKER=0xe1
# PHASE is a signed-age reference encoded as measured SOF separation, zero invalid.
assert PHASE+1==EPOCH_HI16 and COUNT==PHASE+640 and COUNT+1==DIAG
def sof():
 return assemble(['strh.w r3,[r2,#0x368]','push {r0-r7,lr}',f'ldr r0,={GRTC:#x}','ldrd r2,r4,[r0]',
  f'ldr r0,={STAMP:#x}',f'ldr r1,={PHASE-1:#x}','ldr r5,[r0]','ldrh r6,[r1,#2]',
  'ldrb.w r7,[r1,#641]','strb.w r3,[r1,#641]','adds r7,#1','uxtb r3,r3','subs r3,r3,r7','uxtb r3,r3',
  'lsrs r7,r4,#16','it ne','movne r2,#0',
  'movs r7,#0','strb r7,[r1,#1]','str r2,[r0]','strh r4,[r1,#2]',
  'cbz r5,invalid','subs r5,r2,r5','sbcs r4,r6','bne invalid','cbnz r3,invalid',
  'subs r6,r5,#120','cmp r6,#10','bls ok',
  'invalid:','movs r5,#0',
  'ok:','strb r5,[r1,#1]','pop {r0-r7,pc}','.ltorg'],SERVICE)
def tag(a):
 return assemble(['cmp r2,#7','beq motion','cmp r2,#11','bne out','motion:','ldrb r3,[r1,#2]','cmp r3,#2','beq go','cmp r3,#0xe2','bne out','go:',f'b #{EPOCH_CORE:#x}','out:','pop {r3-r5,pc}'],a)
def host(a):
 ops=[op.replace('0x2852','0x4152') for op in r28.host_ops()]
 ops[ops.index('cmp r3,#1'):ops.index('read:')]=['cbz r3,read','cmp r3,#1','ite eq','moveq r0,#255','movne r0,#126','strh r0,[r1]']
 ops[1]=f'beq.w #{HOST_STOCK:#x}'
 del ops[ops.index('old95:'):ops.index('reject:')]
 # Keystone misencodes this backward conditional branch. Encode Thumb T3 and verify the actual target.
 start=R.flash_source(a);code=assemble(ops,start);off=HOST_STOCK-(start+6)
 assert not off&1 and -(1<<20)<=off<(1<<20)
 hi=0xf000|((off>>20)&1)<<10|((off>>12)&63)
 lo=0x8000|((off>>18)&1)<<13|((off>>19)&1)<<11|((off>>1)&2047)
 code=code[:2]+struct.pack('<HH',hi,lo)+code[6:]
 ins=list(Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(code,start))
 assert ins[1].mnemonic=='beq.w' and ins[1].op_str==f'#{HOST_STOCK:#x}',ins[1].op_str
 assert {f'#{HOST_RETURN:#x}',f'#{HOST_REJECT:#x}'}<={i.op_str for i in ins if i.mnemonic=='b.w'}
 return code
# Consume the SOF reference once per eligible motion attempt, including failed captures.
def head():
 return assemble([f'ldr r0,={DIAG:#x}','push {r6,r7}',
 '.hword 0xf3ef,0x8710','cpsid i','ldrh r6,[r0]','uxtb r1,r6','cmp r1,#126','beq exit',
 f'subw r1,r0,#{DIAG-PHASE}','ldrb r5,[r1]','cbz r5,exit','movs r2,#0','strb r2,[r1]','ldrh.w r1,[r1,#1]',
 f'ldr r2,={STAMP:#x}','ldr r2,[r2]',f'ldr r3,={GRTC:#x}','mov lr,r3','ldrd r12,r3,[r3]',
 'cmp.w r3,#0x10000','bhs exit','subs.w r2,r12,r2','sbcs r3,r1','bne exit','cmp r2,#124',f'bls #{EPOCH_TAIL:#x}','exit:','.hword 0xf387,0x8810','pop {r6,r7}','out:','pop {r3-r5,pc}','.ltorg'],EPOCH_CORE)
def tail(exit):
 return assemble([f'ldr r1,={R_TIMER:#x}','movs r3,#1','str r3,[r1,#0x54]','ldr.w r3,[r1,#0x554]',
 'ldr.w r1,[lr]','sub.w r1,r1,r12','cmp r1,#2',f'bhi #{exit:#x}',
 'subs r3,#8','cmp r3,#56',f'bhi #{exit:#x}','subs r2,r2,r3','it cc','addcc r2,r5','cmp r2,#124',f'bhi #{exit:#x}',
 'sub.w r6,r0,#1','ldrb r6,[r6]','orr.w r3,r2,r6,lsl #8','adds r3,#128','strh r3,[r0]',
 'lsls r3,r6,#30',f'bne #{exit:#x}',f'movs r3,#{MARKER}','strb r3,[r4,#3]','strb r2,[r4,#4]','strb r6,[r4,#5]','movs r3,#5','strb r3,[r4]',f'b #{exit:#x}','.ltorg'],EPOCH_TAIL)
def plan():
 def slot(raw,size):
  assert len(raw)<=size and not len(raw)%2
  return raw+bytes.fromhex('00bf')*((size-len(raw))//2)
 s=slot(sof(),90);a=R.CALLBACK_RAM+2+len(s);g=tag(a);h=host(a+len(g));c=slot(head(),88);x=EPOCH_CORE+c.index(bytes.fromhex('87f31088'));t=slot(tail(x),78)
 print('sof/tag/host/total',len(s),len(g),len(h),len(s)+len(g)+len(h)+2,'head/tail',len(c),len(t))
 return s,a,g,h,c,t
if __name__=='__main__':plan()
def build37():
 # Remove R33 submit/completion hooks by restoring exactly the R29 common image.
 old,base,_=build30()
 s,a,g,h,c,t=plan()
 assert 2+len(s)+len(g)+len(h)<=208 and len(c)<=88 and len(t)<=78
 site=0x230028b8
 assert old.get(R.flash_source(site),4)==assemble([f'b.w #{R.CALLBACK_RAM+2+len(r28.raw_sof()):#x}'],site)
 end=R.flash_source(a+len(g))
 edits=[(SERVICE,s+g+h),(R.flash_source(site),assemble([f'b.w #{a:#x}'],site)),(HOST_SITE,assemble([f'b.w #{end:#x}'],HOST_SITE)),(R.flash_source(EPOCH_CORE),c),(R.flash_source(EPOCH_TAIL),t)]
 new=replace(old,edits)
 assert new.mem.keys()==base.mem.keys() and new.entry==base.entry
 allowed=[(p,p+len(q)) for p,q in edits]+[(R.flash_source(site),R.flash_source(site)+4) for site in (SUB,DONE)]
 assert all(any(lo<=k<hi for lo,hi in allowed) for k,x in new.mem.items() if base.mem[k]!=x)
 # R43. Rebuild on authenticated stock inputs, preserve 1.10 version data.
 import pair,hashlib
 root=Path(__file__).resolve().parents[2]/'DEEPSEEK-STOCK-LAB/v1.10/inputs'
 def checked(role,digest):
  path=root/(role+'.hex')
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
  im=pair.Image(path)
  original=pair.Image(pair.T.IMAGES[role].path)
  assert im.entry==original.entry and im.mem.keys()==original.mem.keys()
  return im,original
 app,baseapp=checked('receiver_cpuapp','d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1')
 assert app.mem==baseapp.mem
 stock,legacy=checked('receiver_cpurad','c174d9113ed525d817dd82282fb9d02282babfd1f259f374b8f1df4ff6e9b53a')
 assert {a for a,v in legacy.mem.items() if stock.mem[a]!=v}=={0xe0b3101}
 assert new.u32(0xe0b3100)==0x36000901 and stock.u32(0xe0b3100)==0x36000a01
 assert new.mem==pair.Image(Path(__file__).resolve().parents[2]/'W213-DIAG-LAB/rx/R41.hex').mem
 delta=[(a,bytes([v])) for a,v in new.mem.items() if v!=legacy.mem[a]]
 new=replace(stock,delta)
 assert new.u32(0xe0b3100)==0x36000a01
 # R43: native global HSFLL boot request 3 -> 0 (320 MHz); one byte only.
 sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
 from clock320 import patch_image, RECEIVER
 new=patch_image(new,replace,RECEIVER)
 return old,new,dict(tag=a,host=end,sizes=[len(i) for i in (s,g,h,c,t)],marker=MARKER)

