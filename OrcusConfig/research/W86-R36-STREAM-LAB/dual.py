"""Native ACK builder -> actual W86 tag handler -> native timer IRQ, synthetic clocks."""
import verify86 as w
import receiver36 as r
from phase_rf_closedloop import RX_STATE,R_SEQ,RX_ACK,QUEUE,R_TIMER as RT
from replay import peripherals
from phase_stock_probe import mapped
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from contextlib import contextmanager
import json,struct
@contextmanager
def setup(rx):
 with r.Arm(rx,layout=r.R.LAYOUT) as d:
  d.uc.mem_map(r.GRTC&~4095,4096);peripherals(d);d.put32(0x5302c000+0x500,9)
  d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(R_SEQ,b'\0\0');d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(0x2300456b,b'\0')
  d.ends.add(mapped(0xe0c5498,r.R.LAYOUT.copies))
  yield d
def request(d,action,magic=r.MAGIC,nonce=0x12345678,target=0):
 q=bytearray(64);q[0]=0xa0;q[2]=target;q[3]=7;q[5]=0xf7;q[6:8]=struct.pack('<H',magic);q[8]=action;q[9:13]=struct.pack('<I',nonce)
 d.uc.mem_write(r.PACK,bytes(q));d.run(r.HOST);return bytes(d.uc.mem_read(r.PACK,64))
def clock(d,t):d.put32(r.GRTC,t&0xffffffff);d.put32(r.GRTC+4,t>>32)
def sof(d,t,k):
 clock(d,t);d.run(r.SERVICE,0,0,0x23021000,k&16383)
 assert d.u32(0x23021368)&65535==k&16383
def ack(d,t,delay,n=7,kind=2):
 clock(d,t);d.put32(RT+0x554,delay+8)
 d.uc.mem_write(RX_STATE+0x109,bytes([n,0,kind])+bytes(13))
 d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1)
 sp=d.reg('sp');mask=d.uc.reg_read(UC_ARM_REG_PRIMASK)
 d.run(mapped(0xe0c5460,r.R.LAYOUT.copies))
 assert d.reg('sp')==sp and d.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
 return bytes(d.uc.mem_read(RX_ACK,7))
def sweep(rx):
 cases=wraps=0
 with setup(rx) as d:
  for delay in (0,1,8,16,32,56):
   assert request(d,1)[0]==160
   for p in range(125):
    d.uc.reg_write(UC_ARM_REG_PRIMASK,p%2)
    base=2000+p*375+delay*100000;now=base+p+delay
    latest=base+125*int(p+delay>=125)
    sof(d,latest-125,16383);sof(d,latest,0)
    a=ack(d,now,delay);k=p+1
    assert d.byte(r.DIAG+1)==k and d.byte(r.DIAG)&127==p,(delay,p,a.hex(),d.byte(r.PHASE),d.byte(r.DIAG+1))
    if k%4==0:assert a[0]==5 and a[2:6]==bytes([168,r.MARKER,p,k])
    else:assert a[0]==2 and a[2]==168
    cases+=1;wraps+=int(latest!=base)
   assert request(d,2)[0]==160
 return cases,wraps
def loop(rx,b,im,start,delay,drop):
 with setup(rx) as d,w.setup(b,im) as m:
  assert request(d,1)[0]==160
  phase=start;delivered=0;last=-1;changes=[];extra=0
  for k in range(1,256):
   base=10000+125*(k+extra);now=base+phase+delay
   cur=k+extra+int(phase+delay>=125)
   if last<0:last=cur-2
   for j in range(last+1,cur+1):sof(d,10000+125*j,j)
   last=cur
   a=ack(d,now,delay)
   if k%4==0:
    assert a[0]==5 and a[2:6]==bytes([168,r.MARKER,phase,k]),(k,phase,a.hex())
    if not drop or k%28:
     delivered+=1;w.legacy_marker(m,a[5],a[4],t=now+40,tag=a[3],length=a[0])
     w.boundary(m,now+60)
     if w.stats(m)[4]:
      delta=m.u32(RT+0x54c)-125;assert delta==(-1 if phase>=5 and phase<=12 else 1)
      extra+=int(phase==124);phase=(phase+delta)%125;changes.append(k)
      w.boundary(m,now+185+delta)
      assert w.stats(m)[4]==0 and m.u32(RT+0x54c)==125
   else:assert a[0]==2
  assert not d.byte(r.DIAG)&128 and d.byte(r.DIAG+1)==255
  assert w.stats(m)[6]==w.stats(m)[7]==len(changes)<=8
  assert phase==(2 if start>=119 or start<2 else 4 if 5<=start<=12 else start),(start,phase,changes,w.stats(m))
  return dict(start=start,delay=delay,drop_every_7th=drop,final=phase,delivered=delivered,correction_slots=changes)
def faults(rx):
 n=0
 for dt,step,age,delay,ok in [(119,1,12,16,False),(131,1,12,16,False),(125,2,10,16,False),(125,0,10,16,False),(125,1,125,16,False),(125,1,10,57,False),(125,1,10,-1,False),(120,1,10,16,True),(130,1,10,16,True),(130,1,15,16,False),(125,1,0,0,True)]:
  for base in (2000,2**32-40,2**48-40):
   with setup(rx) as d:
    assert request(d,1)[0]==160
    sof(d,base,255);sof(d,base+dt,255+step)
    a=ack(d,base+dt+age,delay)
    accepted=ok and base+dt+age<2**48
    assert d.byte(r.DIAG+1)==int(accepted),(base,dt,step,age,delay)
    if accepted:assert d.byte(r.DIAG)&127==(age-delay if age>=delay else dt+age-delay)
    assert a[0]==2;n+=1
 with setup(rx) as d:
  for op,magic,nonce,target in [(3,r.MAGIC,1,0),(1,0x3452,1,0),(1,0x2952,1,0),(1,r.MAGIC,0,0),(1,r.MAGIC,1,2)]:
   assert request(d,op,magic,nonce,target)[0]==163 and not d.byte(r.DIAG)&128;n+=1
  assert request(d,1)[0]==160
  sof(d,1000,1);sof(d,1125,2)
  for length,kind in [(7,3),(11,0),(6,2),(12,2)]:
   ack(d,1150,16,length,kind);assert d.byte(r.DIAG+1)==0;n+=1
  ack(d,1150,16,11,0xe2);assert d.byte(r.DIAG+1)==1
  assert request(d,2)[0]==160
  for k in range(10):assert ack(d,1150,16)[0]==2
  assert d.byte(r.DIAG+1)==1
 return n
if __name__=='__main__':
 _,rx,_=r.build36();b,im=w.build()
 cases,wraps=sweep(rx);bad=faults(rx);print(cases,wraps,bad,flush=True)
 rows=[loop(rx,b,im,p,delay,drop) for p in (0,1,2,3,4,5,6,8,10,12,13,64,118,119,121,124) for delay in (0,16,56) for drop in (False,True)]
 out=dict(sweep=cases,previous_epoch=wraps,guards=bad,loops=rows,model_only=True,physical_tested=False)
 (w.LAB/'dual.json').write_text(json.dumps(out,indent=2))
 print('PASS',len(rows),'native pairs with synthetic plant')
