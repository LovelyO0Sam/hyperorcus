"""R39 receiver: R38 bounded SOF lease + CRCOK hardware RF capture (R17C port).

Adds the R17C optional CRCOK capture setup at the old TIMER131 init area
(0xE0B1B50) and replaces the software TASKS_CAPTURE[5]/CC5 RF timestamp in
R38 tail with hardware CC7 capture (RADIO PUBLISH_CRCOK -> DPPIC020 ch3 ->
TIMER020 SUBSCRIBE_CAPTURE[7]).  If the setup checks fail, CC7 stays zero and
tail rejects the sample (no RF feedback); the stock link is untouched.
"""
from receiver37 import *

SETUP=0xe0b1b50
DPPI=0x53022000
RADIO=0x5302c000
FREE=0x230040c0
CH=0x80000003

def setup_code():
    # Same guarded CRCOK setup as W19/R17C: only claim DPPIC020 ch3 when the
    # allocation bitmap/CHEN/publish/subscribe/prescaler checks all pass.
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

def tail39(exit):
    # Replace software TASKS_CAPTURE[5]/CC5 with hardware CC7 (CRCOK capture).
    # CC7=0 (setup failed) or out-of-range value is rejected by the same
    # subs/cmp range check that guarded CC5.
    return assemble([
      f'ldr r1,={R_TIMER:#x}','ldr.w r3,[r1,#0x55c]','movs r7,#1','str.w r7,[r1,#0x55c]',
      'subs r3,#8','cmp r3,#56',f'bhi #{exit:#x}',
      'subs r2,r2,r3','it cc','addcc r2,r5','cmp r2,#124',f'bhi #{exit:#x}',
      'lsrs r6,#8','adds r6,#1','orr.w r3,r2,r6,lsl #8','cmp r6,#255','it lo','addlo r3,#128','strh r3,[r0]',
      'lsls r3,r6,#30',f'bne #{exit:#x}',f'movs r3,#{MARKER}','strb r3,[r4,#3]','strb r2,[r4,#4]','strb r6,[r4,#5]','movs r3,#5','strb r3,[r4]',f'b #{exit:#x}','.ltorg'],EPOCH_TAIL)

def plan39():
    s=sof();a=R.CALLBACK_RAM+2+len(s);g=tag(a);h=host(a+len(g));c=head()
    x=EPOCH_CORE+c.index(bytes.fromhex('87f31088'));t=tail39(x)
    if len(t)<78:t=t+b'\x00\xbf'*((78-len(t))//2)
    u=setup_code()
    print('sof/tag/host/total',len(s),len(g),len(h),len(s)+len(g)+len(h)+2,'head/tail/setup',len(c),len(t),len(u))
    return s,a,g,h,c,t,u

def build39():
    old,base,_=build30()
    s,a,g,h,c,t,u=plan39()
    assert 2+len(s)+len(g)+len(h)<=208 and len(c)<=88 and len(t)<=78 and len(u)<=148
    site=0x230028b8
    assert old.get(R.flash_source(site),4)==assemble([f'b.w #{R.CALLBACK_RAM+2+len(r28.raw_sof()):#x}'],site)
    end=R.flash_source(a+len(g))
    edits=[(SERVICE,s+g+h),(R.flash_source(site),assemble([f'b.w #{a:#x}'],site)),(HOST_SITE,assemble([f'b.w #{end:#x}'],HOST_SITE)),(R.flash_source(EPOCH_CORE),c),(R.flash_source(EPOCH_TAIL),t),(SETUP,u)]
    new=replace(old,edits)
    assert new.mem.keys()==base.mem.keys() and new.entry==base.entry
    allowed=[(p,p+len(q)) for p,q in edits]+[(R.flash_source(site),R.flash_source(site)+4) for site in (SUB,DONE)]
    assert all(any(lo<=k<hi for lo,hi in allowed) for k,x in new.mem.items() if base.mem[k]!=x)
    return old,new,dict(tag=a,host=end,sizes=[len(i) for i in (s,g,h,c,t,u)],marker=MARKER,setup=SETUP)

if __name__=='__main__':
    old,new,layout=build39();print(layout)
