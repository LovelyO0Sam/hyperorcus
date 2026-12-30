"""Use real Thumb SOF/period/window handlers with synthetic peripheral inputs.
W40 distinguishes requested trim from the period actually latched in TIMER.
"""
from replay import *
from start_deadline import load
from unicorn.arm_const import UC_ARM_REG_PRIMASK
import itertools

def data(m,st,fn,bits):
 for t,e,n in [(46,48,2),(50,52,2),(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
  lv={56:bits>>2,74:(bits>>1)&1,84:bits&1,91:0,106:1}.get(t,0)
  m.put32(0x5f93800c,lv<<8);trigger(m,fn['irq'],st,t)
  if n and (t!=56 or not fn.get('conditional_track') or m.byte(FLAG+91)!=25):complete(m,st,e,n)
 assert not m.byte(FLAG+16)

def tick(m,st,fn):
 st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)

def sof(m,st,fn,i,t):st['now']=t;m.run(fn['sof'],i)

def check(new):
 old=load('w39_period_old',HERE.parent/'W39-R27'/'mouse23.py').mouse()
 oldinit=load('w39_period_replay',HERE.parent/'W39-R27'/'replay.py').init
 consecutive=0;directions=0;commits=0;probe=0
 for label,candidate in [('old',old),('new',new)]:
  b,im,fn,_=candidate
  for bits in (4,6,7):
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096);st,sensor=(oldinit if label=='old' else init)(m,im,fn,15);ref(m,st,fn,1,1)
    byte(m,FLAG+90,(4<<5)|26 if bits==6 else 26 if bits==4 else 24)
    data(m,st,fn,bits);tick(m,st,fn);sof(m,st,fn,2,2);data(m,st,fn,bits)
    assert m.byte(FLAG+89)==0 and m.byte(FLAG+35)==1 and m.u32(TIMER+0x540)==125
    tick(m,st,fn);sof(m,st,fn,3,1);assert m.u32(TIMER+0x540)==126 and m.byte(FLAG+35)==0
    data(m,st,fn,bits);assert m.byte(FLAG+89)==(0 if label=='new' else 15 if bits==6 else 1)
    tick(m,st,fn);sof(m,st,fn,4,1);data(m,st,fn,bits);assert m.u32(TIMER+0x540)==125
    if bits==6:
     assert (m.byte(FLAG+90)>>5)==(4 if label=='new' else 0)
     tick(m,st,fn);sof(m,st,fn,5,1);data(m,st,fn,bits);assert m.byte(FLAG+90)==0;consecutive+=1
    else:
     assert m.byte(FLAG+89)==(1 if label=='new' else 2);directions+=1
    stop(m,fn,sensor)
 # Exercise settled/unsettled hardware periods across actual window and
 # actual U-commit routines. These are deliberately seeded states, not a
 # claim that every combination is reachable with real IRQ ordering.
 b,im,fn,_=new
 for period,trim,u,mask in itertools.product((124,125,126),(0,1,255),(24,26),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,15);ref(m,st,fn,1,1)
   m.put32(TIMER+0x540,period);byte(m,FLAG+35,trim);byte(m,FLAG+91,u);byte(m,FLAG+90,(2<<5)|u);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   trigger(m,fn['irq'],st,46);complete(m,st,48,2);trigger(m,fn['irq'],st,50)
   ok=period==125 and trim==0;assert st['starts'][-1]==('c2%02x'%u if ok else 'c040')
   assert m.byte(FLAG+91)==(128 if ok else 25) and m.byte(FLAG+90)>>5==2+int(ok)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;commits+=1
 for period in (124,126):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,13);ref(m,st,fn,1,1)
   m.put32(TIMER+0x540,period);byte(m,FLAG+35,0);byte(m,FLAG+89,7);byte(m,FLAG+90,26);data(m,st,fn,4)
   assert m.byte(FLAG+94)==1 and m.byte(FLAG+91)==25;probe+=1
 return dict(center_traces=consecutive,direction_traces=directions,seeded_commit_cases=commits,probe_preserved=probe,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))
