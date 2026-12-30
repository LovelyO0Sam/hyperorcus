from replay import *
from start_deadline import load
from unicorn.arm_const import UC_ARM_REG_BASEPRI
from itertools import product
def check():
 old=load('w59_bounds',HERE.parent/'W59-QUEUE-TAIL-LAB'/'mouse23.py').mouse()
 new=mouse();counts={}
 for label,candidate in [('W59',old),('W60',new)]:
  b,im,fn,_=candidate;ok=refused=overrun=0
  with Arm(im,layout=S.LAYOUT) as m:
   for idx,n,mask in product(range(8),(0,1,2,4,8,11,12,13,14,24),(0,0x40,0xa0)):
    m.run(0xe0745bc,2);m.uc.mem_write(M.QUEUE2+2,bytes([idx,idx]))
    m.uc.mem_write(FLAG,b'\xa5'*96);m.uc.mem_write(FLAG+96,b'\x5a'*48)
    m.uc.mem_write(0x23021000,bytes(range(32)))
    m.uc.reg_write(UC_ARM_REG_BASEPRI,mask)
    before=bytes(m.uc.mem_read(M.QUEUE2,298))
    success=m.run(0x23004c54,2,0x23021000,n)
    assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==mask
    if 1<=n<=12:
     assert success==1 and bytes(m.uc.mem_read(M.QUEUE2+10+12*idx,n))==bytes(range(n))
     assert bytes(m.uc.mem_read(FLAG,144))==b'\xa5'*96+b'\x5a'*48;ok+=1
    elif label=='W60':
     assert not success and bytes(m.uc.mem_read(M.QUEUE2,298))==before;refused+=1
    elif n:
     assert success==1
     if bytes(m.uc.mem_read(FLAG,144))!=b'\xa5'*96+b'\x5a'*48:overrun+=1
    else:assert not success;refused+=1
  counts[label]=dict(valid=ok,refused=refused,overrun=overrun)
 assert counts['W59']['overrun']>0 and counts['W60']['overrun']==0
 return counts
if __name__=='__main__':print(check())
