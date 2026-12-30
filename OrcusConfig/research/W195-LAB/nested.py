from test134 import *
"""Actual stock reconfiguration + native SPI END nested at dequeued worker.
Hypothetical full snapshot exists only in emulator memory; no firmware built."""
from lifecycle_audit import *
import importlib.util
import backlog_audit as own
from phase_spi_tx_init_candidate import setup,spi,tx,rx
from unicorn.arm_const import UC_ARM_REG_IPSR
ALT=0x23022100
ALT_CFG=0x23022200
# Native motion producer/worker shadow uses existing known W112 stock function.
def shadow_parent():
 p=LAB.parent/'W112-LAB'/'W112-RELEASE.hex'
 assert sha(p)=='59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e'
 return Image(p)
def exec_on_irq_stack(m,address,args=()):
 m.setreg('sp',S.LAYOUT.stack-0x8000);m.setreg('lr',m.stop|1)
 for i,val in enumerate(args):m.setreg('r'+str(i),val)
 m.uc.emu_start(address|1,m.stop,count=20000)
 assert m.reg('pc')==m.stop,hex(m.reg('pc'))
def setup_fixture(m,modern):
 # setup only native emulator RAM/SPIM, no physical device.
 setup(m)
 m.stub(0xe080412,value=0);m.stub(0xe075858,value=0);m.stub(0xe075398,value=0)
 m.stub(WDOG,value=0)
 def read(c):c.uc.mem_write(c.reg('r1'),bytes([0xb7 if c.reg('r0')==0x15 else 0]));return 1
 m.stub(S.READ,effect=read);m.stub(S.WRITE,value=1)
 own.init(m,modern);q.configure(m,1,0,8)
 m.uc.mem_write(TAIL-4,b'\x6e'*4);m.uc.mem_write(TAIL+48,b'\xa5'*4)
 m.run(RESET_CHAIN,4)
 assert m.u32(q.CALLBACK)==motion.NATIVE_CALLBACK|1
 m.uc.mem_write(ALT,bytes.fromhex('7047'));m.uc.ctl_flush_tb()
 cfg=bytearray(m.uc.mem_read(CFG,0x21));cfg[9:13]=(ALT|1).to_bytes(4,'little')
 m.uc.mem_write(ALT_CFG,bytes(cfg))
 assert m.u32(q.Q+32)==0
def irq(m,i,nested):
 # Prepare from the same native launch used by normal motion. Complete
 # the original native END handler on an independent emulated stack.
 runner=(lambda address,args=():exec_on_irq_stack(m,address,args))if nested else(lambda address,args=():m.run(address,*args))
 runner(0xe06dc34,(0x16,6))
 assert m.reg('r0')==1 and m.byte(0x2300e1f1)==1
 m.uc.mem_write(rx,bytes([0])+q.payload(i))
 m.put32(spi+0x70c,7);m.put32(spi+0x744,7);m.put32(spi+0x108,1);runner(0xe06d7a0)
 assert m.byte(0x2300e1f1)==0 and m.u32(0x2300bb84)==1 and m.u32(spi+0x108)==0
def trial(im,modern,kind,repeat):
 with Arm(im,layout=S.LAYOUT) as m:
  setup_fixture(m,modern)
  delivered=[]
  def cb(tag,c):
   delivered.append((tag,bytes(c.uc.mem_read(c.reg('r0'),6)).hex(),c.reg('r0')))
   return 0
  m.stub(motion.NATIVE_CALLBACK,effect=lambda c:cb('native',c));m.stub(ALT,effect=lambda c:cb('new-config',c))
  irq(m,1,False)
  assert m.u32(q.Q+32)==1
  m.setreg('sp',S.LAYOUT.stack);m.setreg('lr',m.stop|1)
  h=m.uc.hook_add(UC_HOOK_CODE,lambda u,pc,n,z:u.emu_stop(),begin=0xe07ef7c,end=0xe07ef7c)
  m.uc.emu_start(q.THREAD|1,m.stop,count=20000);m.uc.hook_del(h)
  assert m.reg('pc')==0xe07ef7c and m.u32(q.Q+32)==0 and not delivered
  ctx=m.uc.context_save()
  if kind=='reset':
   for n in range(repeat):exec_on_irq_stack(m,RESET_CHAIN,(4,))
  elif kind=='newcallback':
   # This demonstrates what the generic native callback reconfiguration
   # accepts in the emulator. It is NOT a known different stock config route.
   exec_on_irq_stack(m,RESET_FN,(ALT_CFG,))
   assert m.u32(q.CALLBACK)==ALT|1
  elif kind=='overflow':
   # Original producer may purge queued records from SPI END interrupt
   # even while the already dequeued worker sample remains in flight.
   for n in range(1,9):irq(m,n+1,True)
   assert m.u32(q.Q+32)==8
  else:raise AssertionError(kind)
  irq(m,9,True)
  depth=8 if kind=="overflow" else 1
  assert m.u32(q.Q+32)==depth
  m.uc.context_restore(ctx);m.ends.add(0xe07ef86)
  m.uc.emu_start(0xe07ef7d,m.stop,count=20000);assert m.reg('pc')==0xe07ef86
  for _ in range(depth):m.run(q.THREAD)
  assert m.u32(q.Q+32)==0
  expected=([q.decode(q.payload(i)).hex() for i in [1,*range(3,10)]] if kind=='overflow' else [])+[q.decode(q.payload(9)).hex()]
  assert [x[1]for x in delivered]==expected
  assert all(tag==('new-config'if kind=='newcallback'else'native')for tag,x,y in delivered)
  # Same-state region stays bounded; adjacent canaries may not be touched.
  assert bytes(m.uc.mem_read(TAIL-4,4))==b'\x6e'*4 and bytes(m.uc.mem_read(TAIL+48,4))==b'\xa5'*4
  return dict(kind=kind,resets=repeat,callbacks=[list(x[:2])for x in delivered],first_pre_reset_sample=kind=="overflow",boundary_canaries=True)
