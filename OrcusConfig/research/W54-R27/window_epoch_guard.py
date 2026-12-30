"""W38 native motion-window eligibility epochs and budget renewal.
All GPIO level/feedback inputs are synthetic. No physical sensor access.
"""
from replay import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import itertools

def check(candidate):
 b,im,fn,_=candidate;entry=b.symbols['w23_window'];cases=0;centers=0;commits=0;claims=0
 invalid_rf=({82:2},{82:254},{82:127},{82:128},{77:0},{77:2},{63:9},{85:0},{62:1},{76:61},{76:67})
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(TIMER&~4095,4096);m.put32(TIMER+0x540,125);m.setreg('r5',TIMER)
  def vote(bits):
   byte(m,FLAG+88,bits);m.setreg('r4',FLAG);m.run(entry,1)
  def seed(rf,mask):
   m.uc.mem_write(FLAG,bytes(96));m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   for k,v in [(12,1),(56,rf),(86,3),(37,0),(87,0),(77,1),(63,0),(85,1),(62,0),(76,64),(80,64),(35,0)]:byte(m,FLAG+k,v)
  def apply(vals):
   for k,v in vals.items():byte(m,FLAG+k,v)
  for rf,mask,bits in itertools.product((0,1),(0,1),(4,7)):
   for invalid in invalid_rf if rf else ({35:1},{35:255}):
    u=26 if bits==4 else 24;seed(rf,mask);byte(m,FLAG+90,u);apply(invalid)
    for _ in range(7):vote(bits);assert m.byte(FLAG+89)==0 and m.byte(FLAG+91)==25
    apply({82:0,77:1,63:0,85:1,62:0,76:64,35:0})
    for i in range(8):vote(bits);assert m.byte(FLAG+91)==(u if i==7 else 25)
    assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;cases+=1
    seed(rf,mask);byte(m,FLAG+90,(4<<5)|u);apply(invalid)
    for _ in range(2):vote(6);assert m.byte(FLAG+90)>>5==4 and m.byte(FLAG+89)==0
    apply({82:0,77:1,63:0,85:1,62:0,76:64,35:0})
    vote(6);assert m.byte(FLAG+90)>>5==4
    vote(6);assert m.byte(FLAG+90)==0;centers+=1
  # Probe is a diagnostic, not a Track actuator. It can still record the
  # estimated direction without a settled external phase reference.
  seed(1,0);apply({86:2,77:0,63:16,85:0,90:26})
  for _ in range(8):vote(4)
  assert m.byte(FLAG+91)==25 and m.byte(FLAG+94)==1
  for mask,claim in itertools.product((0,1),(24,26,128,129,130,131,132,133,134)):
   seed(1,mask);apply({89:7,90:(4<<5)|26,91:claim});m.setreg('r4',FLAG);m.run(b.symbols['w29_rf_invalidate'])
   assert m.byte(FLAG+89)==0 and m.byte(FLAG+90)==(4<<5)|26 and m.byte(FLAG+91)==(claim if claim>=128 else 25)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;claims+=1
 # Wired phase can move between the observation and the pending write;
 # actual compare handler substitutes nominal U before creating the claim.
 for u,trim,mask in itertools.product((24,26),(0,1,255),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,15);ref(m,st,fn,1,1)
   byte(m,FLAG+91,u);byte(m,FLAG+90,(2<<5)|u);byte(m,FLAG+35,trim);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   trigger(m,fn['irq'],st,46);complete(m,st,48,2);trigger(m,fn['irq'],st,50)
   assert st['starts'][-1]==('c2%02x'%u if trim==0 else 'c040')
   assert m.byte(FLAG+90)>>5==2+int(trim==0) and m.byte(FLAG+91)==(128 if trim==0 else 25)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;commits+=1
 return dict(direction_epoch_cases=cases,center_budget_cases=centers,probe_retained=True,rf_invalidation_cases=claims,wired_commit_cases=commits,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))
