"""Exercise the same Sense counters, RF invalidation and duplicate starts on W50/W51."""
from sof_preempt_guard import *
def check(new):
 path=HERE.parent/'W50-R27'
 old=load('w50_alias_old',path/'mouse23.py').mouse()
 oldinit=load('w50_alias_runner',path/'replay.py').init
 corrupt=cases=aliases=0
 for c,runner in [(old,oldinit),(new,init)]:
  b,im,fn,_=c
  for mode,high,mask in itertools.product((11,12),(0,1,24,25,26,127,128,129,130,131,132,133,134,135,255),(0,1)):
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096)
    st,sensor=runner(m,im,fn,mode);ref(m,st,fn,1 if mode==11 else 3,1)
    m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
    byte(m,FLAG+91,high)
    if mode==12:
     m.setreg('r4',FLAG);m.run(b.symbols['w29_rf_invalidate'])
    for t,n in ((46,2),(50,2),(91,1),(96,8),(106,0)):
     m.put32(0x5f93800c,int(t==106)<<8)
     trigger(m,fn['irq'],st,t)
     if n:complete(m,st,t+n,n)
     if m.byte(FLAG+16):break
    want=bytes([0,0,1,high,0,0,0,0])
    bad=m.byte(FLAG+16)!=0 or bytes(m.uc.mem_read(FLAG+88,8))!=want
    if c is old:corrupt+=bad
    else:
     assert not bad and len(st['samples'])==1,(mode,high,bytes(m.uc.mem_read(FLAG+88,8)))
     assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
     cases+=1
  for mode,other in ((1,15),(11,13),(13,11),(15,1),(2,12),(12,14),(14,2),(16,64),(64,16)):
   with Arm(im,layout=S.LAYOUT) as m:
    st,sensor=runner(m,im,fn,mode)
    before=bytes(m.uc.mem_read(FLAG,96))
    assert command(m,fn,other)[0]==(0xa0 if c is old else 0xa2),(mode,other)
    assert before==bytes(m.uc.mem_read(FLAG,96))
    if c is new:aliases+=1
    stop(m,fn,sensor)
 assert corrupt>0
 return dict(w50_bad_histograms=corrupt,w51_valid_histograms=cases,conflicting_starts_blocked=aliases)
if __name__=='__main__':print(check(mouse()))
