"""W50 extended short END versus pending compare, plus RF vote reset."""
from sof_preempt_guard import *
from wired_period_guard import tick

def trial(c,runner,mode,claim,t,event,mask):
 b,im,fn,_=c
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096)
  st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1 if mode==15 else 3,1)
  for k,v in {91:claim,90:26,77:1,63:0,62:0,85:1,76:64,80:64}.items():byte(m,FLAG+k,v)
  m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  for now in (46,50,56):
   trigger(m,fn['irq'],st,now)
   if now==t:m.put32(TIMER+event,1)
   complete(m,st,now+2,2)
   if now==t:
    assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
    return m.byte(FLAG+16),m.byte(FLAG+91),m.byte(FLAG+94)

def check(new):
 path=HERE.parent/'W49-R27'
 old=load('w49_spi_old',path/'mouse23.py').mouse()
 oldinit=load('w49_spi_runner',path/'replay.py').init
 pending=0
 for mode,claim,t,event,mask in itertools.product((15,16),(26,131),(50,56),(0x140,0x144),(0,1)):
  a=trial(old,oldinit,mode,claim,t,event,mask)
  z=trial(new,init,mode,claim,t,event,mask)
  expected=(128 if claim==26 else 132)+int(t==56)
  assert a==(0,expected+1,int(t==56 and claim==26)),a
  assert z==(1,expected,0),z
  pending+=1
 for c,runner,cleared in ((old,oldinit,False),(new,init,True)):
  b,im,fn,_=c
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096)
   st,sensor=runner(m,im,fn,16);ref(m,st,fn,3,1)
   byte(m,FLAG+91,131)
   for now,n in ((46,2),(50,2),(56,2),(74,0),(84,0),(91,1),(96,8),(106,0)):
    if now==106:
     byte(m,FLAG+59,3);byte(m,FLAG+62,9)
     m.uc.mem_write(FLAG+78,bytes([24,0]))
    trigger(m,fn['irq'],st,now)
    if n:complete(m,st,now+(1 if n==1 else n),n)
   assert m.byte(FLAG+91)==25 and not m.byte(FLAG+16) and m.byte(FLAG+62)==9
   assert (m.byte(FLAG+59),bytes(m.uc.mem_read(FLAG+78,2)))==((0,bytes(2)) if cleared else (3,bytes([24,0])))
   tick(m,st,fn);stop(m,fn,sensor)
 return dict(pending_compare_rejected=pending,rf_history_reset=True,physical_test=False)
if __name__=='__main__':print(check(mouse()))
