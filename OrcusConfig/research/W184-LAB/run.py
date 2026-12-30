from test134 import *
import nested, late134
def wait(im):
 t=w.TCB
 with Arm(im,layout=S.LAYOUT) as m:
  w.configure(m);m.put32(w.CUR,t)
  for p in (0xe085c28,0xe085a66):m.stub(p,value=0)
  m.stub(0xe07e098,effect=lambda c:(c.uc.reg_write(UC_ARM_REG_BASEPRI,c.reg('r1')) or 0))
  m.ends.add(w.SCHED)
  results=[];m.stub(motion.NATIVE_CALLBACK,effect=lambda c:results.append(cb(c)) or 0)
  for i in range(64):
   results.clear()
   data=bytes([i*3%256,0])+struct.pack('<HH',i,0x8000+i)
   m.run(q.THREAD)
   for attempt in range(1+i%4):
    assert m.reg('pc')==w.SCHED
    dest=m.u32(t+16);assert dest==S.LAYOUT.stack-20
    m.put32(q.Q,t);m.put32(q.Q+4,t);m.put32(t,q.Q);m.put32(t+4,q.Q);m.put32(t+136,99)
    ctx=m.uc.context_save();m.uc.reg_write(UC_ARM_REG_BASEPRI,0)
    if attempt<i%4:nested.exec_on_irq_stack(m,w.PURGE,(q.Q,))
    else:
     m.uc.mem_write(0x23022500,data)
     nested.exec_on_irq_stack(m,0xe07eee0,(0x23022500,6))
     assert bytes(m.uc.mem_read(dest,4))==data[2:]
     for j in range(i%9):nested.exec_on_irq_stack(m,0xe07eee0,(0x23022500,6))
    assert m.u32(t+136)==(0xffffffdd if attempt<i%4 else 0)
    m.uc.context_restore(ctx);m.setreg('r0',m.u32(t+136));m.uc.reg_write(UC_ARM_REG_BASEPRI,0)
    m.uc.emu_start(m.reg('lr'),m.stop,count=20000)
   for j in range(i%9):m.run(q.THREAD)
   assert results==[q.decode(data)]*(1+i%9)
  return i+1
if __name__=='__main__':
 assert __debug__
 b,im=build()
 r=dict(offline=True,ordinary=check(im),wake=wait(im),late=len(late134.chain(im)))
 r['nested']=[nested.trial(im,False,k,n)for k,n in [('reset',1),('reset',2),('reset',8),('reset',256),('overflow',0),('newcallback',1)]]
 print(r)
 (LAB/'motion.json').write_text(json.dumps(r,indent=2))
