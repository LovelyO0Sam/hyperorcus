"""Native call/return proof of prep-only stack instrumentation, no hardware."""
import ctypes,json,itertools
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from preparation_only import module as f,build,LAB
from minimal_build_replay import setup,spi,rx,tx,motion
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
b,im=build();S=f.S;Arm=f.Arm;e1=f.e1;D=f.D
def trial(image,patched,n,budget,wireless,busy,age):
 with Arm(image,layout=S.LAYOUT) as c:
  setup(c,init=True)
  assert c.run(0xe06d820)==1
  c.uc.mem_write(motion.TRANSPORT,bytes([wireless]))
  c.uc.mem_write(0x2300e1f1,bytes([busy]))
  if patched:
   c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2);c.put32(D+36,budget)
   for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\1')
  for base in (e1.GPIO,e1.GRTC&~4095):
   try:c.uc.mem_map(base,4096)
   except Exception:pass
  c.put32(e1.GRTC,1000);c.put32(e1.GRTC+4,0)
  before=bytes(c.uc.mem_read(D,72)) if patched else None
  writes=[];reads=[];stack=[]
  c.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z,v)) if 0x40000000<=p<0x60000000 else None)
  c.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if p in (e1.GRTC,e1.GRTC+4) else None)
  def mark(u,a,z,d):
   stack.append(c.reg('sp'))
   if patched and a==b.symbols['prep_stamp100']:c.put32(e1.GRTC,(1000+age)&0xffffffff)
  c.uc.hook_add(UC_HOOK_CODE,mark)
  regs={f'r{k}':0x900+k for k in range(4,12)}
  for k,v in regs.items():c.setreg(k,v)
  ret=c.run(0xe06dc34,0x16,n)
  assert c.reg('sp')==S.LAYOUT.stack and all(c.reg(k)==v for k,v in regs.items())
  if patched:
   launched=ret==1
   if not launched or not budget:
    assert bytes(c.uc.mem_read(D,72))==before
   else:
    assert c.u32(D+36)==budget-1 and c.u32(D+52)==0
    assert c.u32(D+28)==int(n==6) and c.u32(D+32)==int(n==8)
   sampled=launched and budget!=0 and budget%64==0 and not wireless
   valid=sampled and 0<=age<125
   assert int.from_bytes(c.uc.mem_read(D+26,2),'little')==int(valid),(n,budget,wireless,busy,age,ret)
   if valid:assert int.from_bytes(c.uc.mem_read(D+20,2),'little')==age==int.from_bytes(c.uc.mem_read(D+22,2),'little')==int.from_bytes(c.uc.mem_read(D+24,2),'little')
   assert len(reads)==(4 if sampled else 0),reads
  return ret,writes,S.LAYOUT.stack-min(stack)
out=[]
for n,budget,wireless,busy,age in itertools.product((6,8),(0,16383,16384),(0,1),(0,1),(0,10,124,125)):
 a=trial(b.image,False,n,budget,wireless,busy,age)
 z=trial(im,True,n,budget,wireless,busy,age)
 assert a[:2]==z[:2],(n,budget,wireless,busy,age,a,z)
 out.append(dict(length=n,budget=budget,wireless=wireless,busy=busy,age=age,ret=z[0],stock_stack=a[2],candidate_stack=z[2]))
print(json.dumps(dict(model_only=True,physical_tested=False,cases=len(out),unchanged_native_mmio_writes=True,stock_stack=max(x['stock_stack'] for x in out),candidate_stack=max(x['candidate_stack'] for x in out),cases_detail=out),indent=2))
