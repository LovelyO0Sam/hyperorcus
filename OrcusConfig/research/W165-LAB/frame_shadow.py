"""Offline Thumb port. The six compare slots, DMA and route flag are virtual only.
Never imported by the firmware builder. No pin mapping, sensor writes or DPPI claim."""
from test134 import *
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from unicorn import UC_HOOK_MEM_READ
import itertools
CODE=0x23024000
ROUTE=0x23023000
def execute():
 _,image=build()
 # ATK D controls read placement. The minimum also has to leave room after CC2.
 ops=['push {r4-r7,lr}',f'ldr r4,={M.TIMER:#x}',f'ldr r5,={spi:#x}',f'ldr r6,={ROUTE:#x}',
      'ldr r3,[r6]','movs r2,#0','str r2,[r6]','cmp r0,#12','blo.w bad','cmp r0,#108','bhi.w bad',
      'lsls r7,r0,#4','cmp r1,#0','bne switch','str r7,[r6,#4]']
 for j,v in enumerate([32,96,156,36,16,96]):
  ops+= [f'movs r2,#{v}']+(['add r2,r7'] if j>=3 else [])+[f'str.w r2,[r4,#{0x540+4*j}]']
 ops += [f'ldr r0,={tx:#x}','str.w r0,[r5,#0x73c]','movs r2,#2','str.w r2,[r5,#0x740]',
         'movs r0,#0','str.w r0,[r5,#0x708]','str.w r0,[r5,#0x108]','movs r0,#1','str.w r0,[r5,#0x74c]',
         'str r0,[r6]','pop {r4-r7,pc}',
         'switch:','cmp r3,#1','bne.w bad','ldr r3,[r6,#4]','cmp r3,r7','bne.w bad','ldr.w r2,[r5,#0x108]','cmp r2,#1','bne bad','ldr.w r2,[r5,#0x744]','cmp r2,#2','bne bad',
         'ldr.w r2,[r5,#0x73c]',f'ldr r3,={tx+4:#x}','cmp r2,r3','bne bad',
         'add.w r2,r7,#256','str.w r2,[r4,#0x548]','subs r7,#16']
 capture=['movs r2,#1','str r2,[r4,#0x40]','ldr.w r2,[r4,#0x540]','cmp r2,r7','bhs bad']
 ops += capture+['movs r2,#0','str.w r2,[r5,#0x108]','str.w r2,[r5,#0x74c]',
    f'ldr r2,={tx+8:#x}','str.w r2,[r5,#0x73c]',f'ldr r2,={rx:#x}','str.w r2,[r5,#0x704]',
    'movs r2,#9','str.w r2,[r5,#0x740]','str.w r2,[r5,#0x708]']+capture+[
    'movs r0,#2','str r0,[r6]']+capture+['pop {r4-r7,pc}','bad:','movs r0,#0','str r0,[r6]','pop {r4-r7,pc}','.ltorg']
 blob=assemble(ops,CODE)
 with Arm(image,layout=S.LAYOUT) as m:
  setup(m);m.uc.mem_write(CODE,blob);m.uc.mem_write(tx,bytes.fromhex('c041c0400000000016'+'ff'*8))
  def timing(uc,access,a,size,value,z):m.put32(a,next(times))
  m.add_hook(UC_HOOK_MEM_READ,timing,begin=M.TIMER+0x540,end=M.TIMER+0x540)
  total=accepted=0
  for delay,end,length,advance,late in itertools.product((11,12,16,32,64,108,109),(0,1),(1,2),(2,4),(-1,0,1,2)):
   total+=1;ok=12<=delay<=108
   assert m.run(CODE,delay,0)==int(ok)
   if not ok:assert m.u32(ROUTE)==0;continue
   assert [m.u32(M.TIMER+0x540+4*k) for k in range(6)]==[32,96,156,16*delay+36,16*delay+16,16*delay+96]
   m.put32(spi+0x108,end);m.put32(spi+0x744,length);m.put32(spi+0x73c,tx+advance)
   times=iter([16*(delay-1)-(k!=late) for k in range(3)])
   good=end and length==2 and advance==4 and late==-1
   assert m.run(CODE,delay,1)==m.u32(ROUTE)==2*good
   if good:
    assert m.u32(spi+0x740)==m.u32(spi+0x708)==9 and m.u32(spi+0x73c)==tx+8
    assert m.u32(spi+0x704)==rx and m.u32(M.TIMER+0x548)==16*delay+256
    accepted+=1
    m.put32(spi+0x108,1);m.put32(spi+0x73c,tx+4)
    assert m.run(CODE,delay,1)==0 and not m.u32(ROUTE)
    m.run(CODE,delay,0);m.put32(spi+0x108,1);m.put32(spi+0x73c,tx+4)
    assert m.run(CODE,delay+1,1)==0 and not m.u32(ROUTE)
 return dict(thumb_bytes=len(blob),synthetic_cases=total,accepted=accepted,stale_rejections=2*accepted,hardware=False,linked_to_W165=False,delay_limits=[12,108],route='synthetic RAM flag only')
if __name__=='__main__':
 r=execute();print(r);(LAB/'shadow.json').write_text(json.dumps(r,indent=2))
