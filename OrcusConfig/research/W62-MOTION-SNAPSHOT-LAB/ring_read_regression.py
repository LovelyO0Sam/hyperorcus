from replay import *
from start_deadline import load
from itertools import product
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_CODE
def check():
 old=load('w60_read',HERE.parent/'W60-RING-BOUNDS-LAB'/'mouse23.py').mouse()
 new=mouse();result={};traces={}
 for label,candidate in [('W60',old),('W61',new)]:
  b,im,fn,_=candidate;valid=bad=overread=0
  with Arm(im,layout=S.LAYOUT) as m:
   traces[label]=[];counter=[0];m.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,d:counter.__setitem__(0,counter[0]+1))
   dest=0x23021000;length=dest+256
   for idx,n in product(range(8),range(26)):
    m.run(0xe0745bc,2);base=M.QUEUE2
    m.uc.mem_write(base,bytes([0,0,(idx+1)%8,idx,8,12]));m.put32(base+6,base+10)
    slot=base+10+idx*12;m.uc.mem_write(slot,bytes([n])+bytes(range(11)))
    m.uc.mem_write(dest,b'\xa5'*256);m.uc.mem_write(length,b'\x5a')
    reads=[];hook=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append((p,z)),begin=slot,end=slot+32)
    counter[0]=0;ret=m.run(0x23004d1c,2,dest,length);m.uc.hook_del(hook)
    assert m.byte(base+1)==1 and m.byte(base+3)==(idx+1)%8
    if n<=11:
     assert ret==1 and m.byte(length)==n and bytes(m.uc.mem_read(dest,256))==bytes(range(n))+b'\xa5'*(256-n)
     valid+=1;traces[label].append(counter[0])
    elif label=='W61':
     assert not ret and m.byte(length)==0x5a and bytes(m.uc.mem_read(dest,256))==b'\xa5'*256
     assert all(p+z<=slot+12 for p,z in reads),reads
     bad+=1
    else:
     assert ret==1 and m.byte(length)==n
     if any(p+z>slot+12 for p,z in reads):overread+=1
  result[label]=dict(valid=valid,rejected=bad,overread=overread)
 assert result['W60']['overread']>0 and result['W61']['overread']==0
 result['valid_instruction_delta']=sorted(set(y-x for x,y in zip(traces['W60'],traces['W61'])));return result
if __name__=='__main__':print(check())
