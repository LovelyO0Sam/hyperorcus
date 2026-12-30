"""1.10 W217 test vectors. All timings below are synthetic."""
from test_loop import *
import random
from unicorn import UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_PRIMASK
def send(m,t,k,p):ack(m,t,bytes([5,0,168,225,p,k]))
# END precedes the arrival of a newer reference by 1..62 us. Time rolls over.
late=0
for dt,p in itertools.product([1,4,15,31,62],[0,4,32,100,124]):
 with device(1) as m:
  t=2**32-2
  send(m,t+dt-500,252,p);send(m,t+dt,0,p)
  assert m.byte(HW+38)==2
  delay=dt*16
  def capture(u,k,a,n,v,d):
   if a==TIMER+0x54:m.put32(TIMER+0x554,89+delay)
  m.add_hook(UC_HOOK_MEM_WRITE,capture)
  end(m,t+dt,89)
  assert m.byte(HW+38)==2 and m.u32(TIMER+0x548)==1997 and not m.u32(HW+40)
  for j in range(4):end(m,t+dt+10+j*10)
  delay=0
  end(m,t+125,89)
  assert m.byte(HW+38)==0 and m.byte(HW+39)==(125-dt+p)%125
  assert m.u32(TIMER+0x548)==period((125-dt+p)%125)
  late+=1
stops=0
for phase,k in itertools.product(range(5),(0,1,50,127,128,None)):
 with device(1) as m:
  for j in range(phase):end(m,100+j*22,89)
  before=[m.u32(SPIM+x) for x in (0x704,0x708,0x73c,0x740,0x500)]
  m.put32(SPIM+0x100,1);m.put32(SPIM+0x104,int(k==0));m.put32(SPIM+0x108,0)
  m.put32(SPIM+4,0)
  polls=[]
  def respond(u,t,a,n,v,d):
   if m.u32(SPIM+4):
    polls.append(a)
    if len(polls)==k:m.put32(SPIM+0x104,1)
  m.add_hook(UC_HOOK_MEM_READ,respond,begin=SPIM+0x104,end=SPIM+0x104)
  reply=call(m,setpkt(0x7f59))
  if k is None:
   assert reply[0]==163 and m.byte(HW)==2 and len(polls)==128
   assert m.byte(0x2300e1ec)==1 and m.u32(0x2300df78)==1
   assert [m.u32(SPIM+x) for x in (0x704,0x708,0x73c,0x740,0x500)]==before
   assert not m.u32(SPIM+0x80) and m.u32(TIMER+4)==1
   m.put32(SPIM+0x104,1);reply=call(m,setpkt(0x7f59))
  assert reply[0]==160 and m.byte(HW)==0 and not m.byte(0x2300e1ec)
  assert not m.uc.reg_read(UC_ARM_REG_PRIMASK) and not m.u32(DPPIC+0x500)
  stops+=1
with device(1) as m:
 for page,base,offsets in [(4,HW,list(range(56,88,4))+[0,100,40,124]),
    (5,SPIM,[0x500,0x52c,0x554,0x5ac,0x5b0,0x5b8,0x5c0,0x600,0x604,0x608,0x610,0x5a8]),
    (7,HW,[0,4,8,20,24,36,40,84,96,104,120,124])]:
  assert struct.unpack_from('<12I',call(m,getpkt(page)),16)==tuple(m.u32(base+x) for x in offsets)
 cc=[m.u32(TIMER+0x540+j*4) for j in (0,1,4,3,5)]
 assert m.u32(DPPIC+0x500)==3
# Compare schedules using identical injected delays. Worst short period.
# SPI duration = 57 ticks for two bytes (observed END=89 minus CC0=32).
# Seven-byte burst adds 5 x 16 ticks assuming 8 MHz SPI. The synthetic
# delay budget includes the next publisher becoming visible.
def sweep(schedule):
 slots=schedule+[1991+schedule[0]]
 margins=[z-a-cost for a,z,cost in zip(slots,slots[1:],(57,57,57,137,57))]
 rng=random.Random(215)
 miss=[0]*5
 for _ in range(8000):
  for j,cap in enumerate((319,212,212,212,212)):
   miss[j]+=rng.randint(31,cap)>=margins[j]
 return dict(cc=schedule,available_ticks=margins,misses=miss)

old=Image(Path('../W214-LAB/W214.hex'))
with Arm(old,layout=S.LAYOUT) as m:
 init_hw(m)
 assert call(m,setpkt(0x7f5a))[0]==160
 prev_cc=[m.u32(TIMER+0x540+j*4) for j in (0,1,4,3,5)]
a,c=map(sweep,(prev_cc,cc))
assert a['misses'][0]>0 and not any(c['misses']) and cc==[32,416,688,960,1312]
prior=sweep([32,416,736,1056,1536])
w216=sweep([32,416,768,1120,1616])
# W217 deliberately moves the 7-byte motion read 10 us earlier (CC3
# 1120->960) and the Bank07 restore 19 us earlier (CC5 1616->1312).
# Per-step margins contract from W216 but remain strictly above the
# modeled delay ceiling (212 ticks) used by this sweep; the W217 interrupt
# priority hierarchy removes the stock preemption paths that could exceed it.
assert not any(c['misses']) and min(c['available_ticks'])>212
assert c['available_ticks']==[327,215,215,215,654]
res=dict(late_reference_cases=late,stop_cases=stops,model_only=True,physical_tested=False,W214=a,W215=prior,W216=w216,W217=c)
print(res)
Path('deadline.json').write_text(json.dumps(res,indent=2))

with Arm(im,layout=S.LAYOUT) as m:
 init_hw(m)
 import mouse166
 for addr in (e1.TIMER_READY,e1.SENSOR_READY,e1.TRANSPORT):
  original=m.byte(addr)
  reply=call(m,mouse166.packet())
  assert reply[0]==160 and reply[14:16]==bytes([0x66,1]),reply.hex()
  m.uc.mem_write(addr,bytes([original^1]))
  assert call(m,mouse166.packet())[0]==163
  m.uc.mem_write(addr,bytes([original]))
for off in range(3):
 with device(1) as m:
  send(m,1000,4,0)
  m.uc.mem_write(M.RADIO_STATE+off,bytes(1))
  send(m,1500,8,0)
  assert m.byte(HW+38)==0 and m.u32(HW+20)==1000
print('PASS 1.10 identity gates and all three RF state guards')
