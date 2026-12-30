from firmware import *
from minimal_build_replay import setup,spi,rx,tx,motion
def sequence(b,im,skip):
 with Arm(im,layout=S.LAYOUT) as c:
  setup(c,init=True)
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
  conf=0x23022100;c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1);c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
  assert c.run(0xe06d820)==1
  c.uc.mem_write(motion.TRANSPORT,b'\0');c.uc.mem_write(0x2300f382,b'\1');c.uc.mem_write(M.TICKS,b'\1');c.uc.mem_write(M.MOTION_STATE,b'\0');c.uc.mem_write(0x2300f37f,b'\0');c.uc.mem_write(0x2300f377,b'\xb7\0');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
  c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2);c.put32(D,63);c.put32(D+28,63)
  for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\1')
  for base in (e1.GPIO,e1.GRTC&~4095):
   try:c.uc.mem_map(base,4096)
   except Exception:pass
  c.stub(0xe087d84)
  def transaction(t,cmd=0x16):
   c.put32(e1.GRTC,t);c.put32(e1.GRTC+4,0);assert c.run(0xe06dc34,cmd,6)==1
   c.uc.mem_write(rx,b'\xab\x88\xb7\x01\x80\xff\x7f\x64\x00')
   c.put32(spi+0x108,1);c.run(0xe06d7a0)
   assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
  transaction(1000)
  if skip:transaction(1050,0x42)
  transaction(1115)
  assert c.u32(D+4)==2
  assert c.u32(D+44)==int(not skip)
  assert c.u32(D+36)==(115*65537 if not skip else 0)
  assert c.u32(D+40)==(115 if not skip else 65536)
  assert c.byte(D+56)==0
if __name__=='__main__':
 b,im=build();sequence(b,im,False);sequence(b,im,True);print('PASS consecutive native callback pair and intervening non-motion rejection')
