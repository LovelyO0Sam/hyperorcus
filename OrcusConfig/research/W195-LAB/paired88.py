import firmware87
"""Actual R38 ACK -> W88 native RF boundary, bounded by next SOF low8 wrap."""
from pathlib import Path
import itertools,json
LAB=Path(__file__).resolve().parent
import receiver37 as r, firmware87 as w
import dual as d
import verify87 as v
from phase_rf_closedloop import R_TIMER as RT
from unicorn.arm_const import UC_ARM_REG_PRIMASK
def active(x):return bool(x.byte(r.DIAG)&128)
def arm(dev,t,index):
 d.sof(dev,t-125,index-1);d.sof(dev,t,index)
 assert d.request(dev,1)[0]==160 and active(dev)
def sweep(rx):
 cases=0;wrap=0
 with d.setup(rx) as dev:
  for delay,p in itertools.product((0,1,8,16,32,56),range(125)):
   base=100000+cases*1000;arm(dev,base,1)
   for j in range(1,5):
    latest=base+125*j;d.sof(dev,latest,j+1)
    now=latest+(p+delay)%125
    dev.uc.reg_write(UC_ARM_REG_PRIMASK,p%2)
    a=d.ack(dev,now,delay)
    assert dev.byte(r.DIAG+1)==j and dev.byte(r.DIAG)&127==p,(delay,p,j,a.hex())
    if j==4:assert a[0]==5 and a[2:6]==bytes([168,r.MARKER,p,4])
    else:assert a[0]==2
   assert d.request(dev,2)[0]==160 and not active(dev)
   cases+=1;wrap+=int(p+delay>=125)
 return cases,wrap
def loop(rx,b,im,start,delay,drop):
 with d.setup(rx) as dev,v.setup(b,im) as m:
  phase=start;delivered=0;last=-1;changes=[];extra=0
  for k in range(1,256):
   base=10000+125*(k+extra);now=base+phase+delay
   cur=k+extra+int(phase+delay>=125)
   if last<0:
    arm(dev,10000+125*(cur-1),cur-1);last=cur-1
   for j in range(last+1,cur+1):d.sof(dev,10000+125*j,j)
   last=cur
   a=d.ack(dev,now,delay)
   if not active(dev) and dev.byte(r.DIAG)&127==127:
    assert a[0]==2;break
   if k%4==0:
    assert a[0]==5 and a[2:6]==bytes([168,r.MARKER,phase,k]),(start,delay,k,a.hex(),dev.byte(r.DIAG+1))
    if not drop or k%28:
     delivered+=1;v.legacy_marker(m,a[5],a[4],t=now+40,tag=a[3],length=a[0])
     v.boundary(m,now+60)
     if v.stats(m)[4]:
      delta=m.u32(RT+0x54c)-125
      assert delta==(-1 if phase>=5 and phase<=12 else 1)
      extra+=int(phase==124);phase=(phase+delta)%125;changes.append(k)
      v.boundary(m,now+185+delta)
      assert v.stats(m)[4]==0 and m.u32(RT+0x54c)==125
   else:assert a[0]==2
  assert not active(dev)
  assert v.stats(m)[6]==v.stats(m)[7]==len(changes)<=8
  assert phase==(2 if start>=119 or start<2 else 4 if 5<=start<=12 else start),(start,phase,changes)
  return dict(start=start,delay=delay,drop=drop,final=phase,delivered=delivered,corrections=changes)
def guards(rx):
 cases=0
 with d.setup(rx) as dev:
  for op,magic,nonce,target in [(3,r.MAGIC,1,0),(1,0x3752,1,0),(1,0x2952,1,0),(1,r.MAGIC,0,0),(1,r.MAGIC,1,2)]:
   assert d.request(dev,op,magic,nonce,target)[0]==163 and not active(dev);cases+=1
  arm(dev,1125,2);d.sof(dev,1250,3)
  for length,kind in [(7,3),(11,0),(6,2),(12,2)]:
   d.ack(dev,1270,16,length,kind);assert dev.byte(r.DIAG+1)==0;cases+=1
  d.ack(dev,1270,16,11,0xe2);assert dev.byte(r.DIAG+1)==1
  assert d.request(dev,2)[0]==160 and not active(dev);cases+=1
 return cases
if __name__=="__main__":
 b,im=w.build();old,rx,layout=r.build37();n,wrap=sweep(rx)
 rows=[loop(rx,b,im,start,delta,drop) for start,delta,drop in itertools.product((0,1,2,3,4,5,9,12,72,119,121,124),(0,8,16,56),(False,True))]
 out=dict(model_only=True,sweep=n,phase_wrap=wrap,loops=rows,guards=guards(rx),physical_tested=False)
 assert n==750 and len(rows)==96
 print("PASS",n,"phase trials,",len(rows),"actual bidirectional loops")
 (LAB/"paired88.json").write_text(json.dumps(out,indent=2))