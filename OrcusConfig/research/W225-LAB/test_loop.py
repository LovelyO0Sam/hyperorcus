"""Run released Thumb code, including R41 ACK bytes. Times are injected."""
from test210 import *
w228 = '--w228' in sys.argv
w227 = w228 or '--w227' in sys.argv
extended = w227 or '--w226' in sys.argv
if w228:
 from recipe228 import build
elif w227:
 from recipe227 import build
elif extended:
 from recipe226 import build
from firmware import M
from contextlib import contextmanager
from unicorn import UC_HOOK_CODE

b,im=build()
pair=json.loads(Path('rx/pair.json').read_text())
assert hashlib.sha256(Path('rx/R43.hex').read_bytes()).hexdigest()==pair['sha256']
pkt=0x23020000
@contextmanager
def device(radio):
 with Arm(im,layout=S.LAYOUT) as m:
  init_hw(m)
  m.ends.update((0x230038ae,0x230039a0))
  for addr,val in [(M.TICKS,8),(M.DIVIDER,1),(e1.TRANSPORT,radio),(M.RADIO_STATE,1),(M.RADIO_STATE+1,1),(M.RADIO_STATE+2,1)]:
   m.uc.mem_write(addr,bytes([val]))
  assert call(m,setpkt(0x7f5a))[0]==160
  assert call(m,getpkt(7))[14:16]==struct.pack('<H',0x228 if w228 else 0x227 if w227 else 0x226 if extended else 0x225)
  yield m
def clock(m,t):
 m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,t>>32)
def ack(m,t,a):
 clock(m,t)
 m.uc.mem_write(pkt+0x146,a)
 m.setreg('r4',pkt)
 sp=m.reg('sp')
 m.run(0x23003998)
 assert m.reg('sp')==sp and m.reg('pc')==(0x230038ae if a[2]==168 else 0x230039a0)
 assert m.reg('r4')==pkt and (a[2]==168 or m.reg('r3')==a[2])
def sof(m,t):
 clock(m,t);m.run(im.u32(0xe0897e4)&~1)
def end(m,t,stamp=80): 
 if m.byte(HW+1)==0:
  assert m.u32(SPIM+0x188)==m.u32(TIMER+0xd4)==0x80000001
  if stamp is not None:m.put32(TIMER+0x554,stamp)
 else:
  assert not m.u32(TIMER+0xd4) and m.u32(TIMER+0x554)==1616
 clock(m,t);n=7 if m.byte(HW+1)==3 else 2
 m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
 m.run(b.symbols['hw_isr'])
def frame(m,t):
 for dt in (0,24,44,69,94):end(m,t+dt)
 assert m.byte(HW+1)==0
 return m.u32(TIMER+0x548)
def period(p):return 1997 if 30<=p<=34 else 1991 if 34<p<=94 else 2003
with device(0) as m:
 sof(m,875)
 for k in range(125):
  t=1000+k*375;sof(m,t-125);sof(m,t)
  assert frame(m,t+k)==period(k),k
 assert frame(m,t+250)==1997
 sof(m,t+500);assert frame(m,t+505)==1997
 sof(m,t+625);m.uc.mem_write(HW+106,b'\1');assert frame(m,t+630)==1997
with device(1) as m:
 for i,(t,h) in enumerate(pair['acks']):
  ack(m,t,bytes.fromhex(h))
  assert frame(m,t+40)==(1991 if i else 1997),(i,m.u32(HW+20),m.u32(HW+24),hex(m.u32(HW+36)),m.u32(TIMER+0x548),h)
  for j in range(1,4):assert frame(m,t+40+125*j)==1997
 assert m.u32(HW+40)==62
 assert struct.unpack_from('<I',call(m,getpkt(7)),40)[0]==62
 for raw in ['0200a8','0500a8de0404','0500a8e17d04','0500a8e00400','0500a8e10403','0200a9']:
  ack(m,t+500,bytes.fromhex(raw));assert m.byte(HW+38)==0
with device(1) as m:
 for i,k in enumerate((4,4,12,20,24)):
  ack(m,1000+i*500,bytes([5,0,168,225,8,k]))
  assert frame(m,1002+i*500)==(2003 if i==4 else 1997)
 ack(m,3500,bytes([5,0,168,225,8,28]));assert frame(m,3800)==1997
with device(0) as m:
 m.put32(TIMER,0)
 for i in range(16):m.run(b.symbols['hw_deferred'])
 assert m.u32(TIMER)==1 and m.u32(HW+124)==1
 m.put32(SPIM+0x108,1)
 for i in range(16):m.run(b.symbols['hw_deferred'])
 assert m.u32(0xe000e234)==32 and m.u32(HW+124)==2
 m.put32(SPIM+0x108,0);m.put32(SPIM+0x104,1);m.run(b.symbols['hw_isr'])
 assert m.byte(HW+1)==5 and m.u32(HW+8)==1
 end(m,1000);assert frame(m,1125)==1997
 m.put32(SPIM+0x104,1);m.run(b.symbols['hw_isr']);m.put32(SPIM+0x104,1);m.run(b.symbols['hw_isr'])
 assert m.byte(HW)==2 and call(m,setpkt(0x7f59))[0]==160
with device(0) as m:
 calls=[]
 m.stub(0xe07ef18,effect=lambda c:calls.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
 m.uc.mem_write(rx,bytes.fromhex('ff a4 bf 01 02 03 04'));frame(m,1000)
 m.uc.mem_write(rx,bytes(7));frame(m,1125);drain(m,b)
 assert calls==[bytes.fromhex('a4 bf 01 02 03 04')] and m.byte(HW+121)==1
with device(1) as m:
 for i,k in enumerate((248,252,0,4,12)):
  ack(m,1000+500*i,bytes([5,0,168,225,8,k]))
  assert frame(m,1002+500*i)==(2003 if i in (1,2,3) else 1997)
with device(0) as m:
 for n,v in enumerate((None,1,256,1500,80)):
  t=1000+n*375;sof(m,t-125);sof(m,t)
  end(m,t+10,v)
  assert m.u32(TIMER+0x548)==(2003 if v==80 else 1997)
  m.uc.mem_write(rx,bytes.fromhex('ff a4 bf 01 02 03 04'))
  for j in range(1,5):end(m,t+10+j*20)
  assert m.byte(HW+123)==int(v==80)
  m.uc.mem_write(HW+104,bytes(1))
 assert call(m,setpkt(0x7f59))[0]==160 and not m.u32(SPIM+0x188) and not m.u32(TIMER+0xd4)
with device(0) as m:
 # Zero injected service delay.
 sof(m,875);sof(m,1000)
 assert frame(m,1032)==1997 and m.byte(HW+39)==32
 sof(m,1125);sof(m,1250);assert frame(m,1287)==1991 and m.byte(HW+39)==37
with device(0) as m:
 m.put32(SPIM+0x100,1);m.put32(SPIM+4,0);m.put32(TIMER+4,0)
 for i in range(16):m.run(b.symbols['hw_deferred'])
 assert m.u32(TIMER+4)==1 and m.u32(SPIM+4)==1 and m.byte(HW)==3
 m.put32(SPIM+0x108,1);m.run(b.symbols['hw_isr'])
 assert m.byte(HW+33)==1 and m.byte(HW+1)==0 and not m.u32(SPIM+0x108)
 m.put32(SPIM+0x104,1)
 for i in range(16):m.run(b.symbols['hw_deferred'])
 assert m.u32(0xe000e234)==32
 m.run(b.symbols['hw_isr']);assert m.byte(HW+1)==5 and m.u32(TIMER+0xd4)==0
 end(m,1000);assert frame(m,1125)==1997
with device(1) as m:
 calls=[]
 m.stub(0xe07085c,effect=lambda c:calls.append(1) or 0)
 assert (m.byte(HW+0x69)&7)==1 and (m.byte(HW+0x69)&0xe0)==0
 frame(m,1000);assert calls==[]
 # Transition marker 4 must be ignored and must not reset or overwrite state.
 m.uc.mem_write(e1.TRANSPORT,b'\x04')
 frame(m,1125);assert calls==[] and (m.byte(HW+0x69)&7)==1
 # Wireless -> wired lets stock complete the USB switch; latch the new state.
 m.uc.mem_write(e1.TRANSPORT,b'\x00')
 frame(m,1250);assert calls==[] and (m.byte(HW+0x69)&7)==0 and (m.byte(HW+0x69)&0xe0)==0
 # Wired -> wireless runs the stock full reset path once.
 m.uc.mem_write(e1.TRANSPORT,b'\x04')
 frame(m,1375);assert calls==[]
 m.uc.mem_write(e1.TRANSPORT,b'\x01')
 frame(m,1500);assert calls==[1]
with device(0) as m:
 calls=[]
 m.stub(0xe07085c,effect=lambda c:calls.append(1) or 0)
 assert (m.byte(HW+0x69)&7)==0
 frame(m,1000);assert calls==[]
 m.uc.mem_write(e1.TRANSPORT,b'\x04')
 frame(m,1125);assert calls==[] and (m.byte(HW+0x69)&7)==0
 m.uc.mem_write(e1.TRANSPORT,b'\x01')
 frame(m,1250);assert calls==[1]
with device(0) as m:
 calls=[];buf=rx+0x40
 m.stub(0xe072d8c,effect=lambda c:calls.append(bytes(c.uc.mem_read(c.reg('r0'),2))) or 0)
 m.put32(HW+0x74,0xe072d8c|1)
 base=m.u32(HW+0x6c)
 for token,want in ((7,b'\x01\x00'),(6,b'\x00\x00'),(5,b'\x01\x00'),(4,b'\x00\x00')):
  m.uc.mem_write(0x2300e04c,bytes([token]))
  m.uc.mem_write(buf,bytes(6))
  m.run(b.symbols['dispatch'],buf,0,0,0,0,HW+0x74)
  assert calls[-1]==want,(token,calls[-1])
 m.uc.mem_write(0x2300e04c,bytes([128]));n=len(calls)
 m.run(b.symbols['dispatch'],buf,0,0,0,0,HW+0x74)
 assert len(calls)==n and m.u32(HW+0x6c)==base+4
res=dict(capture_cases=5,irq_delay_us=4,rf_rollover=True,started_stop=True,wired_phases=125,ack_frames=len(pair['acks']),radio_shortened=62,nominal_after_missing=True,
         stopped_recovery=True,pending_preserved=True,transport_reset=True,lift_sample_masked=True,physical_tested=False,mouse=hashlib.sha256(b.output_image()).hexdigest(),receiver=pair['sha256'])
Path('loop228.json' if w228 else 'loop227.json' if w227 else 'loop226.json' if extended else 'loop.json').write_text(json.dumps(res,indent=2));print(res)




