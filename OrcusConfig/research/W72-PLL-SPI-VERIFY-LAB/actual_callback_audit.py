"""Exercise stock sensor callback, not a stubbed callback, in the actual native IRQ.
No device backend. Compare normal stock SPI/motion results and stack use to W66.
"""
from firmware import *
from minimal_build_replay import setup,spi,rx,tx,motion
from unicorn import UC_HOOK_CODE
from itertools import product
IRQ_SPI=0xe06d7a0
def run(b,image,patched,wireless,n,status,seed,sampled):
 with Arm(image,layout=S.LAYOUT) as c:
  setup(c,init=True)
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
  conf=0x23022100
  c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1)
  c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
  assert c.run(0xe06d820)==1
  c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.TICKS,b'\x01');c.uc.mem_write(M.MOTION_STATE,b'\x00');c.uc.mem_write(0x2300f37f,b'\x00');c.uc.mem_write(0x2300f377,b'\xb7\x00');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
  if patched:
   c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2);c.put32(D+20,16384 if sampled else 0);c.put32(D+24,125 if sampled else 0);c.put32(D+72,63 if sampled else 0);c.put32(D+56,2);c.put32(D+60,12245);c.put32(D+64,0)
   for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\1')
  for base in (e1.GPIO,e1.GRTC&~4095):
   try:c.uc.mem_map(base,4096)
   except Exception:pass
  c.put32(e1.GPIO+12,(seed&1)<<8);c.put32(e1.GRTC,12345);c.put32(e1.GRTC+4,0)
  samples=[];c.stub(0xe087d84,effect=lambda a:samples.append(bytes(a.uc.mem_read(0x2300e04e,6)).hex()) or 0)
  payload=bytes([0xab,status,0xb7,seed,0x80,seed^255,0x7f,0x64,0x00])
  assert c.run(0xe06dc34,0x16,n)==1
  c.uc.mem_write(rx,payload);c.put32(spi+0x108,1)
  stk=[];c.add_hook(UC_HOOK_CODE,lambda u,a,z,d:stk.append(c.reg('sp')))
  c.run(IRQ_SPI)
  assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
  state=bytes(c.uc.mem_read(0x2300e04e,6)).hex()
  if patched:assert c.u32(D+44)==(65536+100 if sampled and not wireless else 0)
  before=len(samples);c.run(IRQ_SPI);assert len(samples)==before
  return dict(samples=samples,sample_state=state,depth=S.LAYOUT.stack-min(stk))
if __name__=='__main__':
 b,im=build();results=[]
 for w,n,s,seed,profile in product((0,1),(6,8),(0,1,0x80,0xff),(0,1,127,255),(0,1)):
  a=run(b,b.image,False,w,n,s,seed,False);z=run(b,im,True,w,n,s,seed,profile)
  assert a['samples']==z['samples'] and a['sample_state']==z['sample_state'],(w,n,s,seed,profile,a,z)
  results.append(dict(w=w,n=n,status=s,seed=seed,profile=profile,stock=a['depth'],w66=z['depth']))
 out=dict(model_only=True,physical_tested=False,cases=len(results),max_stock_stack=max(x['stock'] for x in results),max_sample_stack=max(x['w66'] for x in results if x['profile']),max_normal_stack=max(x['w66'] for x in results if not x['profile']),results=results)
 (LAB/'actual_callback_audit.json').write_text(json.dumps(out,indent=2))
 print({k:v for k,v in out.items() if k!='results'})
