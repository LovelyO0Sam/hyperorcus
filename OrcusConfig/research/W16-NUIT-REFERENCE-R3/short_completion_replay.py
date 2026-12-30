"""W15 native asynchronous SPI END replay, emulator only. No firmware output."""
import sys,itertools,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W16-WIRED-OFFLINE'))
from replay_w15 import load_baseline,Arm,S,setup,motion,spi,rx,tx,M,UC_HOOK_MEM_READ
from superlamzu.common import assemble

def verify():
 im=load_baseline();scratch=0x23022000
 guard=assemble(['cmp r1,#6','blo discard','ldr.w pc,=0xe07eee1','discard:','bx lr','.ltorg'],scratch)
 counts={'original_short_stale_publish':0,'guarded_short_rejected':0,'guarded_normal_preserved':0}
 for guarded,n,direct,ms,status in itertools.product((False,True),range(1,9),(False,True),(False,True),(0xb7,0xbf)):
  if not guarded and n!=1:continue
  with Arm(im,layout=S.LAYOUT) as c:
   setup(c,init=True)
   for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
   c.uc.mem_write(scratch,guard);conf=0x23022100;c.put32(0x2300d390,conf);c.put32(conf+0x47,(scratch|1) if guarded else 0xe07eee1)
   c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
   assert c.run(0xe06d820)==1
   ev=[];c.stub(motion.NATIVE_CALLBACK,effect=lambda a:ev.append(('direct',bytes(a.uc.mem_read(a.reg('r0'),6)).hex())) or 0);c.stub(0xe087d84,effect=lambda a:ev.append(('thread',bytes(a.uc.mem_read(0x2300e04e,6)).hex())) or 0)
   c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.TICKS,b'\x01');c.uc.mem_write(motion.TRANSPORT,b'\x01');c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]));c.uc.mem_write(0x2300f37f,bytes([ms]));c.uc.mem_write(0x2300f377,bytes([status,0]));c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
   # Model only: old data beyond this transfer's requested DMA length.
   c.uc.mem_write(rx,b'\xab\x88'+bytes([status])+b'\x01\x80\xff\x7f'+b'\x00\x00');assert c.run(0xe06dc34,0x16,n)==1
   assert c.u32(spi+0x740)==c.u32(spi+0x708)==n+1
   offsets=set()
   def on_read(u,access,p,size,v,data):offsets.update(a-rx for a in range(max(rx,p),min(rx+16,p+size)))
   hook=c.uc.hook_add(UC_HOOK_MEM_READ,on_read);c.put32(spi+0x108,1);c.run(0xe06d7a0);c.uc.hook_del(hook)
   assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1
   if guarded and n<6:
    assert not offsets and not ev;counts['guarded_short_rejected']+=1
   else:
    assert offsets==set(range(1,7)) and ev==[('direct' if direct else 'thread','01010180ff7f')]
    counts['guarded_normal_preserved' if guarded else 'original_short_stale_publish']+=1
   c.run(0xe06d7a0);assert len(ev)==(not guarded or n>=6)
 return dict(counts,wrapper_bytes=len(guard),actual_hardware=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(verify(),indent=2))
