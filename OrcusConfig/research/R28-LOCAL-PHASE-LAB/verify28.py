"""Native R28 checks. No physical device access."""
from r28_v2 import *
from phase_rf_closedloop import RX_STATE,RX_ACK,R_SEQ,QUEUE,PACKET,M_SEQ,NativeHarness
from phase_rf_ack_lifecycle import ordinary
from replay import peripherals
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from itertools import product

def packet(action=0,nonce=0x12345678):
   return bytes([0xa0,0,0,7,0,0xf7,0x52,0x28,action])+struct.pack('<I',nonce)+bytes(51)
def request(d,q):
   d.uc.mem_write(PACK,q);d.run(HOST);return bytes(d.uc.mem_read(PACK,64))
def check():
 old,new,layout=build_r28();cases=0
 with Arm(new,layout=R.LAYOUT) as d:
  d.uc.mem_map(GRTC&~4095,4096);peripherals(d)
  for mask in (0,1):
   d.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   d.uc.mem_write(DIAG,b'\0\0')
   q=request(d,packet());assert q[0]==0xa0 and q[3]==9 and q[13:15]==b'\0\0'
   q=request(d,packet(1));assert q[3]==9 and q[13:15]==b'\xff\0'
   q=request(d,packet(2));assert q[3]==9 and q[13:15]==b'\x7f\0'
   assert d.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   for field in (2,3,6,7,8):
    q0=bytearray(packet());q0[field]^=128
    before=d.uc.mem_read(DIAG,2);q=request(d,bytes(q0));assert q[0]==0xa3 and d.uc.mem_read(DIAG,2)==before
    cases+=1
   q=request(d,packet(1,0));assert q[0]==0xa3;cases+=1
   # Raw SOF handler must store the exact native DSTS frame and coherent time.
   for low,hi,frame in product((0,1,0xffffffff),(0,1,0xffff,0x10000,0x40000000,0x80000000),(0,1,16383)):
    dest=0x23021000;d.put32(GRTC,low);d.put32(GRTC+4,hi)
    d.run(SERVICE,0,0,dest,frame)
    assert d.uc.mem_read(dest+0x368,2)==struct.pack('<H',frame)
    assert d.u32(STAMP)==(low if hi<=0xffff else 0)
    assert struct.unpack('<H',d.uc.mem_read(EPOCH_HI16,2))[0]==(hi if hi<=0xffff else 0)
    assert d.uc.reg_read(UC_ARM_REG_PRIMASK)==mask;cases+=1
 # local original group0 reads compare byte-for-byte
 for op,n in ((0x81,16),(0x80,1),(0x95,8),(0x9d,32),(0xf6,7),(0xf8,7)):
  outs=[]
  for im in (old,new):
   with Arm(im,layout=R.LAYOUT) as d:
    def copy(c):
     dest,src,size=(c.reg("r0"),c.reg("r1"),c.reg("r2"));c.uc.mem_write(dest,bytes(c.uc.mem_read(src,size)));return dest
    d.stub(0xe0c27fa,effect=copy)
    q=bytearray(packet());q[3]=n;q[5]=op
    try:outs.append(request(d,bytes(q)))
    except Exception as e:raise RuntimeError(f"stock command {op:#x} execution {d.reg('pc'):#x}: {e}") from e
  assert outs[0]==outs[1],(op,outs);cases+=1
 # native R27 ordinary data/queue ACK regression with W75 stock normal path
 mouse=load()['mouse']
 assert ordinary(old,mouse,R,S,Arm)==ordinary(new,mouse,R,S,Arm)
 # Actual receiver native ACK builder after normal CRC/new-sequence path.
 h=NativeHarness(new,mouse,R,S,Arm)
 d=h.d
 try:
  d.uc.mem_map(GRTC&~4095,4096);peripherals(d);d.put32(RADIO+0x500,9)
  d.uc.mem_write(0x23004443,b'\x80')
  def sample(t,phase,typ=2,n=7,flags=0,bracket=0):
   d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,(t>>32)&0xfffff)
   d.run(SERVICE,0,0,0x23021000,(t//125)&16383)
   dt=phase+16+(8 if n==11 else 0)
   d.put32(GRTC,(t+dt)&0xffffffff);d.put32(GRTC+4,flags|(((t+dt)>>32)&0xfffff))
   d.put32(R_TIMER+0x554,24+(8 if n==11 else 0))
   d.uc.mem_write(RX_STATE+0x109,bytes([n,0,typ])+bytes(13))
   d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1)
   d.run(h.start)
   ack=bytes(d.uc.mem_read(RX_ACK,7))
   assert ack[0]==2 and ack[2]==0xa8,ack.hex()
   return struct.unpack('<H',d.uc.mem_read(DIAG,2))[0]
  # No extra TIMER capture and no stats before ARM.
  d.uc.mem_write(DIAG,b'\0\0')
  writes=[]
  k=d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:writes.append(p),begin=R_TIMER,end=R_TIMER+4095)
  assert sample(1000,48)==0 and R_TIMER+0x54 not in writes
  assert request(d,packet(1))[13:15]==b'\xff\0'
  for i in range(1,256):
   phase=i%100;typ=2 if i%2 else 0xe2;n=7 if i%3 else 11
   got=sample(2000+i*125,phase,typ,n)
   assert got==((i<<8)|phase|(128 if i<255 else 0)),(i,phase,got)
  assert sample(40000,28)==(255<<8)|(255%100)
  q=request(d,packet());assert q[13]==255%100 and q[14]==255
  d.uc.hook_del(k)
  assert request(d,packet(1))[13:15]==b'\xff\0'
  for i,(t,phase,typ,n,flags) in enumerate(((50000,48,0xa8,7,0),(50125,48,2,6,0),(50250,48,2,7,0x40000000),(50375,125,2,7,0),(1<<48,20,2,7,0))):
   assert sample(t,phase,typ,n,flags)==0xff,(i,t)
  # low-32 wrap remains coherent through high16, no alias across >=48-bit bounds.
  assert sample(0xfffffff0,48)==(1<<8)|128|48
  assert request(d,packet(2))[13:15]==bytes([48,1])
 finally:h.close()
 out=dict(request_guard_and_sof_cases=cases,actual_native_ack_samples=255,ordinary_acknowledged=208,stock_group0_reads=6,mmio_accesses_actual=0,physical_tested=False,layout=layout)
 return out
if __name__=='__main__':
 q=check();(HERE/'evidence.json').write_text(json.dumps(q,indent=2),encoding='utf-8');print(q)



