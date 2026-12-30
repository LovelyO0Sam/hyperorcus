"""Run released Thumb code, including R40 ACK bytes. Times are injected."""
from test208 import *
from firmware import M
from contextlib import contextmanager
from unicorn import UC_HOOK_CODE

b,im=build()
pair=json.loads(Path('../R40-LAB/pair.json').read_text())
assert hashlib.sha256(Path('../R40-LAB/R40.hex').read_bytes()).hexdigest()==pair['sha256']
pkt=0x23020000
@contextmanager
def device(radio):
 with Arm(im,layout=S.LAYOUT) as m:
  init_hw(m)
  m.ends.update((0x230038ae,0x230039a0))
  for addr,val in [(M.TICKS,8),(M.DIVIDER,1),(e1.TRANSPORT,radio),(M.RADIO_STATE+1,1),(M.RADIO_STATE+2,1)]:
   m.uc.mem_write(addr,bytes([val]))
  assert call(m,setpkt(0x7f5a))[0]==160
  assert call(m,getpkt(7))[14:16]==b'\x08\x02'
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
 assert m.reg('r4')==pkt and m.reg('r3')==a[2]
def sof(m,t):
 clock(m,t);m.run(im.u32(0xe089774)&~1)
def end(m,t):
 clock(m,t);n=7 if m.byte(HW+1)==3 else 2
 m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
 m.run(b.symbols['hw_isr'])
def frame(m,t):
 for dt in (0,20,40,60,94):end(m,t+dt)
 assert m.byte(HW+1)==0
 return m.u32(TIMER+0x548)
def period(p):return 2000 if 30<=p<=34 else 1999 if 34<p<=94 else 2001
with device(0) as m:
 sof(m,875)
 for k in range(125):
  t=1000+k*375;sof(m,t-125);sof(m,t)
  assert frame(m,t+k)==period(k),k
 assert frame(m,t+250)==2000
 sof(m,t+500);assert frame(m,t+505)==2000
 sof(m,t+625);m.uc.mem_write(HW+106,b'\1');assert frame(m,t+630)==2000
with device(1) as m:
 for i,(t,h) in enumerate(pair['acks']):
  ack(m,t,bytes.fromhex(h))
  assert frame(m,t+40)==(1999 if i else 2000),(i,m.u32(HW+20),m.u32(HW+24),hex(m.u32(HW+36)),m.u32(TIMER+0x548),h)
  for j in range(1,4):assert frame(m,t+40+125*j)==2000
 assert m.u32(HW+40)==62
 assert struct.unpack_from('<I',call(m,getpkt(7)),40)[0]==62
 for raw in ['0200a8','0500a8de0404','0500a8e07d04','0500a8e00400','0500a8e00403','0200a9']:
  ack(m,t+500,bytes.fromhex(raw));assert m.byte(HW+38)==0
with device(1) as m:
 for i,k in enumerate((4,4,12,20,24)):
  ack(m,1000+i*500,bytes([5,0,168,224,8,k]))
  assert frame(m,1002+i*500)==(2001 if i==4 else 2000)
 ack(m,3500,bytes([5,0,168,224,8,28]));assert frame(m,3800)==2000
with device(0) as m:
 m.put32(TIMER,0)
 for i in range(16):m.run(b.symbols['hw_deferred'])
 assert m.u32(TIMER)==1 and m.u32(HW+124)==1
 m.put32(SPIM+0x108,1)
 for i in range(16):m.run(b.symbols['hw_deferred'])
 assert m.u32(0xe000e234)==32 and m.u32(HW+124)==2
 m.put32(SPIM+0x108,0);m.put32(SPIM+0x104,1);m.run(b.symbols['hw_isr'])
 assert m.byte(HW+1)==5 and m.u32(HW+8)==1
 end(m,1000);assert frame(m,1125)==2000
 m.put32(SPIM+0x104,1);m.run(b.symbols['hw_isr']);m.put32(SPIM+0x104,1);m.run(b.symbols['hw_isr'])
 assert m.byte(HW)==2 and call(m,setpkt(0x7f59))[0]==160
with device(0) as m:
 calls=[]
 m.stub(0xe07eee0,effect=lambda c:calls.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
 m.uc.mem_write(rx,bytes.fromhex('ff a4 bf 01 02 03 04'));frame(m,1000)
 m.uc.mem_write(rx,bytes(7));frame(m,1125);drain(m,b)
 assert calls==[bytes.fromhex('a4 bf 01 02 03 04')] and m.byte(HW+121)==1
res=dict(wired_phases=125,ack_frames=len(pair['acks']),radio_shortened=62,nominal_after_missing=True,
         stopped_recovery=True,pending_preserved=True,physical_tested=False,mouse=hashlib.sha256(b.output_image()).hexdigest(),receiver=pair['sha256'])
Path('loop.json').write_text(json.dumps(res,indent=2));print(res)


