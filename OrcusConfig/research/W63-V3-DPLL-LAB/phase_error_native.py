"""Native Thumb arithmetic core with artificial timestamp inputs, never deployed."""
import sys
from pathlib import Path
from itertools import product
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from pair import Arm,S,T,Image,assemble
from dpll_reference import error,INVALID,check as lifecycle
ADDRESS=0x23022000
OPS=[
 'cmp r0,#125','bhs invalid','cmp r1,#35','blo invalid','cmp r1,#120','bhi invalid',
 'cmp r2,r1','bhs invalid','reduce:','cmp r0,r1','blo reduced','subs r0,r0,r1','b reduce','reduced:','subs r0,r0,r2',
 'asrs r2,r1,#1','cmp r0,r2','it gt','subgt r0,r0,r1',
 'rsbs r2,r2,#0','cmp r0,r2','it lt','addlt r0,r0,r1','bx lr',
 'invalid:','movs r0,#127','bx lr']
def check():
 im=Image(T.IMAGES['mouse'].path)
 code=assemble(OPS,ADDRESS)
 counters=0
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_write(ADDRESS,code)
  for period in (0,34,35,40,50,60,62,63,80,93,94,100,120,121):
   for age,target in product((*range(125),125,255),(0,18,max(0,period//2),max(0,period-1),period)):
    got=m.run(ADDRESS,age,period,target)
    if got>=2**31:got-=2**32
    assert got==error(age,period,target),(age,period,target,got,error(age,period,target))
    counters+=1
 return {'native_math_cases':counters,'native_code_bytes':len(code),'lifecycle':lifecycle(),'hardware_tested':False}
if __name__=='__main__':print(check())

