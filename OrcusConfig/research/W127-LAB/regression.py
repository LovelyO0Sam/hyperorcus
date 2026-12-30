"""Offline comparison against the installed W118 family. Requires normal Python asserts."""
from native import *
import firmware as fw,audit as a,lifecycle as l, json,itertools,collections
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
from ORCUS import receiver
import phase_rf_ack_lifecycle as rf
from lifecycle111 import lifecycle
from phase_spi_tx_init_candidate import interleavings
sys.path.append(str(lab.parent/'W113-LAB'))
import verify113 as worker
def test_copy(image,entry):
 out=[]
 with Arm(image,layout=S.LAYOUT) as m:
  base=0x23021000
  mem=bytes((i*137+19)%256 for i in range(256))
  accesses=[];pcs=[]
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,d:pcs.append(p))
  m.add_hook(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,t,p,n,v,d:accesses.append((t,p,n)),begin=base,end=base+255)
  for size,shift,align in itertools.product(range(32),(-40,-15,-1,0,1,7,15,40),range(4)):
   m.uc.mem_write(base,mem);src=base+80+align;dst=src+shift
   m.uc.reg_write(UC_ARM_REG_APSR,0x98000000)
   m.uc.reg_write(UC_ARM_REG_BASEPRI,0x60)
   accesses.clear();pcs.clear()
   m.run(entry,dst,src,size)
   assert len(accesses)==2*size
   out.append((bytes(m.uc.mem_read(base,256)),tuple(accesses),tuple(m.reg('r'+str(i))for i in range(13)),m.reg('sp'),m.uc.reg_read(UC_ARM_REG_APSR),m.uc.reg_read(UC_ARM_REG_BASEPRI),len(pcs)))
 return out
def run():
 assert __debug__ and fw.SCHEMA==0x127
 b,new=fw.build()
 assert new.entry==im.entry and new.mem.keys()==im.mem.keys()
 diff={k for k in im.mem if im.mem[k]!=new.mem[k]}
 assert diff<=set(range(0xe085ed0,0xe0862e2))|set(range(0xe06e9f2,0xe06e9f6))|set(range(fw.M.GROUP1,fw.M.GROUP1+4))
 assert new.get(0xe086188,4).hex()=='40f22710'
 assert new.get(0xe0885fc,26)==im.get(0xe0885fc,26)
 assert next(Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(new.get(0xe06e9f2,4),0xe06e9f2)).op_str=='#0xe086288'
 out=lab/'W127-OFFLINE.hex';b.write(out)
 assert Image(out).mem==new.mem
 result=dict(offline=True,hardware=False,sha256=sha(out),changed=len(diff),allocations=b.allocations)
 oldrows=test_copy(im,0xe0885fc);newrows=test_copy(new,0xe086288)
 assert len(oldrows)==len(newrows)==1024
 for j,(x,y) in enumerate(zip(oldrows,newrows)):
  assert x[:-1]==y[:-1],(j,x[2:],y[2:])
  assert x[-1]-y[-1]==(31 if j//32==16 else -3),(j,x[-1],y[-1])
 result['copies']=1024
 left,lc=a.matrix(im,a.P);right,rc=a.matrix(new,a.P)
 assert len(left)==len(right)==2304 and len(lc)==len(rc)==8
 assert all(x[:5]==y[:5] and x[6:]==y[6:] for x,y in zip(left,right))
 assert all(x[:-1]==y[:-1] for x,y in zip(lc,rc))
 result['motion_savings']=dict(collections.Counter(x[5]-y[5] for x,y in zip(left,right)))
 with Arm(im,layout=S.LAYOUT) as m,Arm(new,layout=S.LAYOUT) as n:
  u,v=a.harness(m),a.harness(n);saves=collections.Counter()
  for k in a.grid():
   x=a.run_case(m,u,k);y=a.run_case(n,v,k)
   assert x[:2]==y[:2],k
   assert x[2]-y[2]==31*u[0].count(0xe06e9f2)
   saves[x[2]-y[2]]+=1
  result['all_producers']=dict(saves)
 for fn,args in [(l.button_life,()),(l.aux_life,()),(l.nested,(True,)),(a.mouse_life,(a.P,)),(lifecycle,()),(interleavings,(False,)),(worker.ordinary,())]:
  x=fn(im,*args);y=fn(new,*args);assert x==y,fn.__name__
  result[fn.__name__]=len(x)
 err=worker.purge_status(new);assert err==0xffffffdd
 result['cancel']=worker.failures(new,True,err)
 assert result['cancel']==worker.failures(im,True,err)
 rx=T.IMAGES['receiver_cpurad'];assert sha(rx.path)==rx.sha256
 rx=Image(rx.path);result['rf_stock_reference']=rf.compare(rx,im,rx,new,receiver,S,Arm)
 print(json.dumps(result,indent=2));(lab/'regression.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
