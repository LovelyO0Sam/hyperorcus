from test134 import *
import nested
def run(image):
 # Synthetic suspension during the window between callback replacement and purge.
 with Arm(image,layout=S.LAYOUT) as m:
  nested.setup_fixture(m,False)
  events=[];m.stub(motion.NATIVE_CALLBACK,effect=lambda c:events.append(cb(c)) or 0)
  m.ends.add(w.END)
  for i in range(32):
   nested.irq(m,i,False)
   m.ends.add(0xe07f846);m.run(nested.RESET_CHAIN,4)
   assert m.reg('pc')==0xe07f846 and m.byte(q.SAMPLE)==128
   ctx=m.uc.context_save()
   m.setreg('sp',S.LAYOUT.stack-0x9000)
   m.uc.emu_start(q.THREAD|1,m.stop,count=20000)
   assert m.reg('pc')==w.END and not events and m.byte(q.SAMPLE)==128
   m.ends.remove(0xe07f846);m.uc.context_restore(ctx)
   m.uc.emu_start(0xe07f847,m.stop,count=20000)
   assert m.reg('pc')==m.stop and m.byte(q.SAMPLE)==0
   nested.irq(m,i+1,False);m.run(q.THREAD)
   assert events==[q.decode(q.payload(i+1))];events.clear()
 return i+1
if __name__=='__main__':
 assert __debug__
 print(json.dumps(dict(offline=True,blocked_then_recovered=run(build()[1]))))
