"""Bounded no-device W127 vs W166 native Thumb differential replay."""
from firmware import *
import importlib.util,ctypes,hashlib,itertools,contextlib
from collections import Counter
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK,UC_ARM_REG_BASEPRI
from phase_spi_tx_init_candidate import setup,spi,tx,rx
GPIO=0x5f938000
ENTRY=0x0e06dc34
CALLS=(0x0e06dc3e,0x0e06dc5c)
HELPER=0x0e080468
sys.path.append(str(LAB.parent/'W130-LAB'))
sys.path.append(str(LAB.parent/'W118-LAB'))
from probe import im as baseline
def static(before,after,symbols):
 for site,n in [(ENTRY,0xb4),(0xe06d7a0,0x80),(0xe07eee0,0x2a),(0xe07ef38,0x2c),(0xe07835c,0x34)]:
  for addr in range(site,site+n):
   if 0xe06d7d2<=addr<0xe06d7d6 or addr & ~3 in (0xe06d7dc,0xe078374): continue
   assert before.get(addr,1)==after.get(addr,1),hex(addr)
  for entry,label in [(0xe06d7d2,"motion_completion"),(0xe06d7dc,"spi_entry72"),(0xe078374,"sof_stamp69")]:
   op=next(Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(after.get(entry,4),entry))
   assert op.mnemonic=="b.w" and op.op_str==f"#{symbols[label]:#x}"
 return "unchanged launch, checked END and SOF branches"
def run():
 if not __debug__:raise RuntimeError('run without -O')
 k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
 old=baseline;nb,new=build();patch=static(old,new,nb.symbols)
 def init(m):
  setup(m,init=True);assert m.run(0xe06d820)==1
  del m.stubs[0xe08042a];m.uc.mem_map(GPIO,4096);m.stub(0xe07d7b8,0)
  buf=([],[],[])
  def write(u,a,p,n,v,x):
   buf[1].append((p,n,v))
   if p in (GPIO+8,spi):buf[2].append((p,len(buf[0])))
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,x:buf[0].append(p))
  m.add_hook(UC_HOOK_MEM_WRITE,write)
  reads=[]
  # Avoid a Unicorn 2.x global mem-read hook issue across Thumb IT blocks:
  # observe native acquire operands at the executing LDA, plus MMIO reads only.
  is_candidate=True
  def lda(u,p,n,x):
   if ((p in CALLS) if is_candidate else (p==HELPER)):
    addr=m.reg('r0');reads.append(('acquire',addr,m.u32(addr)))
  m.add_hook(UC_HOOK_CODE,lda)
  m.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,n,v,x:reads.append(('mmio',p,n)),begin=0x40000000,end=0x5fffffff)
  return buf,reads
 def trial(m,db,key):
  n,cmd,ready,busy,pri,mask,align=key;trace,wr,stamp=db[0];rd=db[1]
  m.put32(0x2300bb7c,tx+align);m.put32(0x2300bb78,rx)
  m.put32(0x2300bb80,ready[0]);m.put32(0x2300bb84,ready[1])
  m.uc.mem_write(0x2300e1f1,bytes([busy]));m.uc.mem_write(tx-4,b'\xa5'*48)
  m.uc.mem_write(spi,bytes(4096));m.uc.mem_write(M.TIMER,bytes(4096));m.uc.mem_write(GPIO,bytes(4096))
  m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
  m.uc.reg_write(UC_ARM_REG_APSR,0xb8000000)
  for k in range(13):m.setreg('r'+str(k),0x12340000+k)
  m.uc.ctl_flush_tb();trace.clear();wr.clear();stamp.clear();rd.clear()
  rc=m.run(ENTRY,cmd,n)
  assert rc==int(bool(n and all(ready) and not busy))
  assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
  assert all(m.reg('r'+str(k))==0x12340000+k for k in range(4,12)) and m.reg('sp')==S.LAYOUT.stack
  if rc:
   assert [z[0] for z in stamp]==[GPIO+8,spi],stamp
   assert (GPIO+8,4,128) in wr and (spi,4,1) in wr,(key,[r for r in wr if r[0]>=0x40000000 and r[0]<0x60000000])
   assert bytes(m.uc.mem_read(tx+align,n+1))==bytes([cmd&127])+bytes(n)
  else:assert not stamp
  obs=(tuple(rd),tuple(wr),tuple(m.reg('r'+str(k)) for k in range(13)),m.reg('sp'),m.uc.reg_read(UC_ARM_REG_APSR),bytes(m.uc.mem_read(tx-4,48)),m.byte(0x2300e1f1),m.u32(0x2300bb80),m.u32(0x2300bb84))
  return tuple(trace),tuple(stamp),obs,rc
 bins=Counter();ordinary={};rows=0;accepted=0
 with Arm(old,layout=S.LAYOUT) as a, Arm(new,layout=S.LAYOUT) as b:
  da=init(a);db=init(b)
  # Full branch grid for readiness, busy and length, crossed with five PSR/alignment/cmd stress tuples.
  stress=[(0x16,0,0,0),(0,0x20,1,1),(0xff,0x60,0,2),(0x16,0xe0,1,3),(0x80,0x60,1,0)]
  for (n,ready,busy), (cmd,pri,mask,offset) in itertools.product(itertools.product((0,1,2,5,6,7,8,19),itertools.product((0,1),repeat=2),(0,1)),stress):
   key=(n,cmd,ready,busy,pri,mask,offset)
   ta,sa,oa,ok=trial(a,da,key);tb,sb,ob,ok2=trial(b,db,key)
   assert ok==ok2 and oa==ob,(key,[(i,x,y) for i,(x,y) in enumerate(zip(oa,ob)) if x!=y])
   assert tuple(pc for pc in ta if pc not in (HELPER,HELPER+4))==tb,key
   saved=len(ta)-len(tb);assert saved==0
   if ok:
    assert sa[1][1]-sa[0][1]==sb[1][1]-sb[0][1]
    assert ta[sa[0][1]-1:]==tb[sb[0][1]-1:]
    assert sa[0][1]-sb[0][1]==sa[1][1]-sb[1][1]==0
   if key==(6,0x16,(1,1),0,0,0,0):
    ordinary=dict(w127_total=len(ta),w161_total=len(tb),w127_to_cs=sa[0][1],w161_to_cs=sb[0][1],w127_to_start=sa[1][1],w161_to_start=sb[1][1],cs_to_start_both=sa[1][1]-sa[0][1])
   bins[saved]+=1;rows+=1;accepted+=ok
 assert ordinary and rows==320 and bins[0]==320
 from phase_spi_tx_init_candidate import interleavings
 from lifecycle134 import lifecycle
 lo,ln=lifecycle(old),lifecycle(new)
 assert lo==ln and len(lo)==32 and sum(len(i) for i in lo)==96
 io,inew=interleavings(old,False),interleavings(new,False)
 assert io==inew and len(io)==36
 out=LAB/'W166.hex'
 assert out.exists()
 check=Image(out);assert check.mem==new.mem and check.entry==old.entry
 report=dict(parent_source_sha256=sha(LAB.parent/'W127-LAB'/'firmware.py'),mouse_stock_sha256=T.IMAGES['mouse'].sha256,candidate_hex_sha256=sha(out),w127_to_w161_spi_changes=patch,ordinary_6B=ordinary,cases=rows,successful_SPI_starts=accepted,accepted_motion_lifecycles=96,foreground_irq_interleavings=36,instructions_removed_histogram=bins,abi_note='LR volatile before a subsequent BL on early rejects; all callee-saved registers, r0-r12, SP, APSR, BASEPRI, PRIMASK compared; original LR on stack returned via POP PC.',real_device_io=False,flash=False,real_latency_measured=False)
 (LAB/'spi-regression.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(report,indent=2))
if __name__=='__main__':run()



