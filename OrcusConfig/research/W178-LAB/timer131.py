"""Offline Thumb port. The six compare slots, DMA and route flag are virtual only.
Never imported by the firmware builder. No pin mapping, sensor writes or DPPI claim."""
from test134 import *
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from unicorn import UC_HOOK_MEM_READ
import itertools
CODE=0x23024000
ROUTE=0x23023000
T131=0x5f9a3000
DP=0x5f9a1000
# Offline-only, hypothetical exclusive allocation. Never call the builder with this code.
def mapping(timer,free,owned,irq):
 if timer!=T131 or not owned or not irq:return ()
 selected=[i for i in range(8) if free>>i&1][:5]
 return tuple(selected) if len(selected)==5 else ()
def execute(free=0xad):
 _,image=build()
 # ATK D controls read placement. The minimum also has to leave room after CC2.
 assert not mapping(M.TIMER,255,True,True) and not mapping(T131,255,False,True) and not mapping(T131,255,True,False)
 valid=sum(bool(mapping(T131,k,True,True)) for k in range(256))
 assert valid==93
 channels=mapping(T131,free,True,True)
 assert len(channels)==5
 mask=sum(1<<n for n in channels)
 # Every generated instruction below executes in Unicorn only.
 def routes(edges):
  result=[]
  for reg,offset,channel in edges:
   result+=[f'ldr r2,={0 if channel<0 else 0x80000000|channels[channel]:#x}',f'str.w r2,[{reg},#{offset}]']
  return result
 start=[('r4',0x1c0,0),('r4',0x1c4,0),('r5',0x80,0)]
 read=[('r4',0x1d0,0),('r4',0x1cc,1),('r5',0x8c,1),('r4',0x1d4,2),('r5',0x90,2),
       ('r5',0x180,3),('r4',0xc0,3),('r5',0x188,4),('r4',0xc4,4)]
 clear=routes([(r,x,-1) for r,x,_ in start+read])
 ops=['push {r4-r7,lr}',f'ldr r4,={T131:#x}',f'ldr r5,={spi:#x}',f'ldr r6,={ROUTE:#x}',
      'cmp r1,#0','bne.w validated',
      'ldr r2,[r6,#8]','cmp r2,#1','bne deny', # synthetic resource grant
      'ldr r2,[r6]','cmp r2,#0','bne deny',
      'cmp r0,#12','blo deny','cmp r0,#108','bhi deny',
      'ldr.w r2,[r5,#0x610]','cmp r2,#7','bne deny',
      'ldr.w r2,[r5,#0x52c]','cmp r2,#2','bne deny',
      'ldr.w r2,[r5,#0x554]','cmp r2,#6','bne deny',
      'ldr.w r2,[r5,#0x5b8]','cmp r2,#0','bne deny',
      'ldr.w r2,[r5,#0x5b0]','cmp r2,#2','bne deny',
      f'ldr r3,={DP:#x}','ldr.w r2,[r3,#0x500]',f'tst r2,#{mask}','bne deny','b endpoints',
      'deny:','movs r0,#0','pop {r4-r7,pc}','endpoints:']
 for reg,o in sorted(set((a,o) for a,o,_ in start+read)|{('r5',0x84),('r5',0x200),('r4',0x304),('r4',0x200)}):
  ops += [f'ldr.w r2,[{reg},#{o}]','cmp r2,#0','bne.w deny']
 ops += ['validated:','ldr r3,[r6]','cmp r1,#0','beq armed','cmp r3,#0','beq.w deny','armed:','movs r2,#0','str r2,[r6]','cmp r0,#12','blo.w bad','cmp r0,#108','bhi.w bad',
      'lsls r7,r0,#4','cmp r1,#0','bne switch','str r7,[r6,#4]']
 for j,v in enumerate([32,96,156,28,16,96]):
  ops+= [f'movs r2,#{v}']+(['add r2,r7'] if j>=3 else [])+[f'str.w r2,[r4,#{0x540+4*j}]']
 ops += [f'ldr r0,={tx:#x}','str.w r0,[r5,#0x73c]','movs r2,#2','str.w r2,[r5,#0x740]',
         'movs r0,#0','str.w r0,[r5,#0x708]','str.w r0,[r5,#0x108]','movs r0,#1','str.w r0,[r5,#0x74c]',
         'str r0,[r6]']+routes(start)+[f'ldr r3,={DP:#x}',f'movs r2,#{mask}','str.w r2,[r3,#0x504]','pop {r4-r7,pc}',
         'switch:','cmp r3,#1','bne.w bad','ldr r3,[r6,#4]','cmp r3,r7','bne.w bad','ldr.w r2,[r5,#0x108]','cmp r2,#1','bne bad','ldr.w r2,[r5,#0x744]','cmp r2,#2','bne bad',
         'ldr.w r2,[r5,#0x73c]',f'ldr r3,={tx+4:#x}','cmp r2,r3','bne bad',
         ]+routes([('r4',0x1c0,-1),('r4',0x1c4,-1)])+['add.w r2,r7,#256','str.w r2,[r4,#0x548]','subs r7,#16']
 capture=['movs r2,#1','str r2,[r4,#0x40]','ldr.w r2,[r4,#0x540]','cmp r2,r7','bhs bad']
 ops += capture+['movs r2,#0','str.w r2,[r5,#0x108]','str.w r2,[r5,#0x74c]',
    f'ldr r2,={tx+8:#x}','str.w r2,[r5,#0x73c]',f'ldr r2,={rx:#x}','str.w r2,[r5,#0x704]',
    'movs r2,#9','str.w r2,[r5,#0x740]','str.w r2,[r5,#0x708]']+capture+[
    ]+routes(read)+['movs r0,#2','str r0,[r6]']+capture+['pop {r4-r7,pc}','bad:']+clear+[f'ldr r3,={DP:#x}',f'movs r2,#{mask}','str.w r2,[r3,#0x508]','movs r0,#0','str r0,[r6]','pop {r4-r7,pc}','.ltorg']
 blob=assemble(ops,CODE)
 with Arm(image,layout=S.LAYOUT) as m:
  setup(m);m.uc.mem_map(T131,4096);m.uc.mem_map(DP,4096)
  m.uc.mem_write(M.TIMER,b'\xa5'*4096)
  def route(event,targets):
   value=m.u32(event)
   return [a for a in targets if value&0x80000000 and m.u32(a)==value and m.u32(DP+0x504)&(1<<(value&255))]
  tasks=[spi+0x80,spi+0x8c,spi+0x90,T131+0xc0,T131+0xc4]
  m.uc.mem_write(CODE,blob);m.uc.mem_write(tx,bytes.fromhex('c041c0400000000016'+'ff'*8))
  def timing(uc,access,a,size,value,z):m.put32(a,next(times))
  m.add_hook(UC_HOOK_MEM_READ,timing,begin=T131+0x540,end=T131+0x540)
  defaults={ROUTE+8:1,spi+0x610:7,spi+0x52c:2,spi+0x554:6,spi+0x5b8:0,spi+0x5b0:2,DP+0x500:255^mask}
  def reset():
   for a in (T131,DP,spi,ROUTE):m.uc.mem_write(a,bytes(4096))
   for a,v in defaults.items():m.put32(a,v)
  writes=[]
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,t,a,n,v,d:writes.append((a,v)) if a>=0x40000000 else None)
  denied=0
  for a,v in [(ROUTE+8,0),(spi+0x610,0xffffffff),(spi+0x52c,4),(spi+0x554,0),(spi+0x5b8,1),(spi+0x5b0,5),(DP+0x500,255),(T131+0x304,1),(spi+0x84,0x80000000)]+[(t,0x80000003) for t in tasks]:
   reset();m.put32(a,v);writes.clear()
   assert m.run(CODE,32,0)==0 and not writes
   denied+=1
  total=accepted=0
  for delay,end,length,advance,late in itertools.product((11,12,16,32,64,108,109),(0,1),(1,2),(2,4),(-1,0,1,2)):
   reset()
   total+=1;ok=12<=delay<=108
   assert m.run(CODE,delay,0)==int(ok)
   if not ok:assert not m.u32(ROUTE) and not any(m.u32(a) for a in tasks);continue
   assert [m.u32(T131+0x540+4*k) for k in range(6)]==[32,96,156,16*delay+28,16*delay+16,16*delay+96]
   assert [route(T131+0x1c0+4*j,tasks) for j in range(6)]==[[spi+0x80],[spi+0x80],[],[],[],[]]
   m.put32(spi+0x108,end);m.put32(spi+0x744,length);m.put32(spi+0x73c,tx+advance)
   times=iter([16*(delay-1)-(k!=late) for k in range(3)])
   good=end and length==2 and advance==4 and late==-1
   assert m.run(CODE,delay,1)==m.u32(ROUTE)==2*good
   if not good:assert m.u32(DP+0x508)==mask and not any(m.u32(a) for a in tasks),(delay,end,length,advance,late,m.u32(DP+0x508),[m.u32(a) for a in tasks])
   if good:
    assert [route(T131+0x1c0+4*j,tasks) for j in range(6)]==[[],[],[],[spi+0x8c],[spi+0x80],[spi+0x90]]
    assert route(spi+0x180,tasks)==[T131+0xc0] and route(spi+0x188,tasks)==[T131+0xc4]
    assert m.u32(spi+0x740)==m.u32(spi+0x708)==9 and m.u32(spi+0x73c)==tx+8
    assert m.u32(spi+0x704)==rx and m.u32(T131+0x548)==16*delay+256
    accepted+=1
    m.put32(spi+0x108,1);m.put32(spi+0x73c,tx+4)
    assert m.run(CODE,delay,1)==0 and not m.u32(ROUTE) and not any(m.u32(a) for a in tasks)
    m.run(CODE,delay,0);m.put32(spi+0x108,1);m.put32(spi+0x73c,tx+4)
    assert m.run(CODE,delay+1,1)==0 and not m.u32(ROUTE)
  assert bytes(m.uc.mem_read(M.TIMER,4096))==b'\xa5'*4096
  assert image.u32(0xe067000+4*(16+419))==0xe075985
  assert image.u32(0xe067000+4*(16+418))==0xe06dce9
 return dict(guard_denials=denied,channels=channels,channel_mask=mask,spi_mhz=8,cc3_offset=28,timer130_preserved=True,timer131_irq='default handler',free_mask_cases=256,feasible_if_exclusive=valid,actual_allocation=None,thumb_bytes=len(blob),synthetic_cases=total,accepted=accepted,stale_rejections=2*accepted,hardware=False,linked_to_W166=False,delay_limits=[12,108],route='TIMER131 + DPPIC133 + SPIM130 register model, no physical enable')
if __name__=='__main__':
 r=execute();print(r);(LAB/'route166.json').write_text(json.dumps(r,indent=2))

