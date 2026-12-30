"""Execute the deployed detector with synthetic window and link states."""
from replay import *

def check(candidate):
 b,im,fn,_=candidate
 cases=0
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(M.TIMER,4096)
  for rf in (0,1):
   for bits,u in ((4,26),(7,24)):
    for budget in range(1,5):
     m.uc.mem_write(FLAG,bytes(96))
     for k,v in {12:1,56:rf,76:64,77:1,80:64,85:1,86:3,90:budget*32,91:25}.items():byte(m,FLAG+k,v)
     m.put32(M.TIMER+0x540,125)
     def window(level):
      byte(m,FLAG+88,level)
      m.setreg('r4',FLAG);m.setreg('r5',M.TIMER);m.run(b.symbols['w23_window'],1)
      assert not m.byte(FLAG+16)
      return m.byte(FLAG+91)
     for i in range(24):
      off=77 if rf else 35
      byte(m,FLAG+off,1-rf)
      assert window(bits)==25 and m.byte(FLAG+90)==budget*32+i
      byte(m,FLAG+off,rf)
      assert window(6 if i<2 else bits)==25
      assert m.byte(FLAG+90)==budget*32+i+1 and not m.byte(FLAG+89)
     for i in range(8):
      assert window(bits)==(u if i==7 and budget<4 else 25)
     assert window(6)==25 and window(6)==25 and m.byte(FLAG+90)==0
     cases+=1
 return dict(synthetic_native_sequences=cases,qualified_holdoff=24,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))
