from pathlib import Path
import sys,collections,itertools,json
lab=Path(__file__).resolve().parent
for key in ('W130','W118','W113'):sys.path.append(str(lab.parent/(key+'-LAB')))
from probe import im,Image,Arm,S,T,sha,d
import firmware as fw,events
import audit as a,lifecycle as life,verify113 as worker
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
from ORCUS import receiver
import phase_rf_ack_lifecycle as rf
PEEK=0x23002dc0
def static(new):
 diff={k for k in im.mem if im.mem[k]!=new.mem[k]}
 assert len(diff)==24 and diff<={0xe08618a,0xe08b6de}|set(range(0xe08b704,0xe08b71c))
 assert im.entry==new.entry and im.mem.keys()==new.mem.keys()
 assert new.get(0xe086188,4).hex()=='40f23110'
 # Literal loads at 2d20/2d30 address these SRAM words after the
 # unconditional loop back at 2d66. Not Thumb CBNZ instructions.
 for addr,size,expected in [(0x23002d20,2,'114b'),(0x23002d30,2,'0e4d'),(0x23002d66,10,'e5e7b8bb002390bb0023')]:
  assert im.get(S.flash_source(addr),size).hex()==expected
 callers=[]
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  for addr in (PEEK,S.flash_source(PEEK)):
   for p in range(addr+2,addr+68):
    assert data.find(p.to_bytes(4,'little'))<0,hex(p)
  for j in range(0,len(data)-3,2):
   if base+j in (0x23002d68,0x23002d6c,0xe08b680,0xe08b684):continue
   h=int.from_bytes(data[j:j+2],'little')
   if h&0xf800 not in (0xe000,0xf000)and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   i=next(d.disasm(data[j:j+4],base+j,1),None)
   if not i or not i.mnemonic.startswith(('b','cb')) or '#' not in i.op_str:continue
   try:t=int(i.op_str.split('#')[-1],0)&~1
   except ValueError:continue
   if t==PEEK:callers.append(hex(i.address))
   for addr in (PEEK,S.flash_source(PEEK)):
    assert not(addr<t<addr+68 and not addr<=i.address<addr+68),(hex(i.address),hex(t))
 return callers
def replay(image):
 with Arm(image,layout=S.LAYOUT)as m:
  root=0x2300bbbc;buf=0x23021000
  ops=[];pcs=[]
  def access(u,t,p,n,v,d):ops.append((t,p,n,v if t==17 else 0))
  for p,end in [(root,root+6*640-1),(buf-4,buf+64)]:
   m.add_hook(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,access,begin=p,end=end)
  def step(u,p,n,d):
   pcs.append(p)
   if swap and p==PEEK+38:m.uc.mem_write(q+3,bytes([(slot+1)%25]))
  m.add_hook(UC_HOOK_CODE,step)
  for idx,slot,length,swap in itertools.product((1,5),range(25),range(-2,24),(False,True)):
   q=root+idx*640;dest=buf+(slot%4)
   m.uc.mem_write(q,bytes([0,int(length==-1),0,slot,25,25])+bytes(634))
   for num in (slot,(slot+1)%25):
    size=max(length,0) if num==slot else (16 if length!=16 else 7)
    m.uc.mem_write(q+12+25*num,bytes([size,0])+bytes((num*23+k)&255 for k in range(23)))
   m.uc.mem_write(buf-4,b'\xac'*69)
   for i in range(2,13):m.setreg('r'+str(i),0x76543000+i)
   pri=(slot%3)*0x40;mask=slot%2
   m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);m.uc.reg_write(UC_ARM_REG_APSR,0x98000000)
   ops.clear();pcs.clear()
   ret=m.run(PEEK,idx,0 if length==-2 else dest)
   assert ret==int(length>=0) and m.reg('sp')==S.LAYOUT.stack
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   assert all(m.reg('r'+str(i))==0x76543000+i for i in range(4,13))
   if length>=0:
    pos=q+12+25*((slot+int(swap))%25);sz=m.byte(pos)
    assert m.byte(dest)==length and m.byte(dest+1)==172 and bytes(m.uc.mem_read(dest+2,sz))==bytes(m.uc.mem_read(pos+2,sz))
   yield (tuple(ops),bytes(m.uc.mem_read(buf-4,69)),tuple(m.reg('r'+str(i))for i in range(13)),m.uc.reg_read(UC_ARM_REG_APSR)),len(pcs),length,swap
def run():
 assert __debug__
 b,new=fw.build();p=lab/'W131-OFFLINE.hex';assert Image(p).mem==new.mem
 result=dict(sha=sha(p),offline=True,callers=static(new))
 counts=collections.Counter()
 for old,cand in zip(replay(im),replay(new),strict=True):
  assert old[0]==cand[0],(old[1:],cand[1:],old[0][-2:],cand[0][-2:])
  counts[old[1]-cand[1]]+=1
 assert sum(counts.values())==2600
 assert counts=={0:100,1:100,-1:1200,33:1200}
 result['savings']=dict(counts)
 print(result)
 for fn,args in [(life.button_life,()),(life.aux_life,()),(life.nested,(True,)),(a.mouse_life,(a.P,)),(worker.ordinary,()),(events.wired,()),(events.radio,())]:
  x=fn(im,*args);y=fn(new,*args);assert x==y,fn.__name__
  result[fn.__name__]=len(x)
 err=worker.purge_status(new);assert err==0xffffffdd
 result['cancel']=worker.failures(new,True,err)
 assert result['cancel']==worker.failures(im,True,err)
 assert a.matrix(im,a.P)==a.matrix(new,a.P)
 result['producer']=2304
 rx=T.IMAGES['receiver_cpurad'];assert sha(rx.path)==rx.sha256
 rx=Image(rx.path);result['rf']=rf.compare(rx,im,rx,new,receiver,S,Arm)
 (lab/'regression.json').write_text(json.dumps(result,indent=2))
 print(result.keys())
if __name__=='__main__':run()

