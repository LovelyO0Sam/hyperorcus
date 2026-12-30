"""Replay legacy R29 on both sides of the SOF boundary; no live RF I/O."""
import verify83 as w
from paired76 import arm29,build29,R,Arm,GRTC,SERVICE,peripherals,R_SEQ,QUEUE,RX_STATE,RX_ACK,RT,DIAG
from phase_stock_probe import mapped
import json

def reconstruct(prev,sof,now,cc,consecutive):
 # Common monotonic clock. No modulo recovery across a missing or unverified epoch.
 if not consecutive or not 120<=sof-prev<=130 or not 0<=now-sof<125 or not 8<=cc<=64:return None
 event=now-(cc-8)
 if event<prev:return None
 if event<sof:return (prev,event-prev) if event-prev<125 else None
 return sof,event-sof

def sweep():
 _,rx,_=build29();rows=[]
 with Arm(rx,layout=R.LAYOUT) as d:
  d.uc.mem_map(GRTC&~4095,4096);peripherals(d);d.put32(0x5302c000+0x500,9)
  d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(R_SEQ,b'\0\0');d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(0x2300456b,b'\0')
  d.ends.add(mapped(0xe0c5498,R.LAYOUT.copies));start=mapped(0xe0c5460,R.LAYOUT.copies)
  for delay in (0,1,8,16,32,56):
   arm29(d);miss=[];count=0
   for phase in range(125):
    base=2000+375*phase+delay*100000;now=base+phase+delay
    latest=base+125*int(phase+delay>=125)
    for stamp in (latest-125,latest):
     d.put32(GRTC,stamp);d.put32(GRTC+4,0);d.run(SERVICE,0,0,0x23021000,(stamp//125)&16383)
    d.put32(GRTC,now);d.put32(RT+0x554,delay+8)
    d.uc.mem_write(RX_STATE+0x109,bytes([7,0,2])+bytes(13))
    d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1);d.run(start)
    new=d.byte(DIAG+1)
    if new==count:miss.append(phase)
    else:assert new==count+1 and d.byte(DIAG)&127==phase
    count=new
    assert reconstruct(latest-125,latest,now,delay+8,True)==(base,phase)
   assert miss==list(range(125-delay,125)),miss
   rows.append(dict(delay_us=delay,legacy_misses=miss,model_recovered=len(miss)))
 for bad in [(0,250,260,24,True),(0,125,125,24,False),(0,125,250,8,True),(0,125,126,65,True),(0,125,124,10,True)]:
  assert reconstruct(*bad) is None
 return rows

def distance(a,b):return (a-b+62)%125-62

def simulate(start,target,drift,drop):
 # W83 actual tag path + synthetic dual-stamp receiver and synthetic actuator.
 b,im=mouse;phase=start;last=None;votes=0;steps=0;delivered=0
 with w.setup(b,im) as m:
  for k in range(4,253,4):
   phase=(phase+4*drift)%125
   if drop and k%28==0:continue
   base=5000+125*k;now=base+round(phase)%125+16
   sof=base+125*int(now>=base+125)
   epoch,p=reconstruct(sof-125,sof,now,24,True);assert epoch==base
   before=w.pages(m)[1][4];w.tag(m,k,p,now);delivered+=1
   valid=w.pages(m)[1][4]==before+1
   error=distance(target,p)
   sign=0 if abs(error)<=2 else (1 if error>0 else -1)
   votes=votes+1 if valid and sign and sign==last else 0
   last=sign
   if votes>=3 and steps<8:
    phase=(phase+sign)%125;steps+=1;votes=0
  assert abs(distance(target,round(phase)))<=3,(start,target,drift,drop,phase)
  return dict(start=start,target=target,drift=drift,drop_every_seventh=drop,delivered=delivered,steps=steps,final=round(phase,3))
if __name__=='__main__':
 rows=sweep();mouse=w.build()
 loops=[simulate((target+delta)%125,target,drift,drop) for target in (0,3,64,123) for delta in (-7,7) for drift in (-.005,.005) for drop in (False,True)]
 out=dict(legacy_thumb=rows,synthetic_loops=loops,model_only=True,rf_actuator_enabled=False)
 (w.LAB/'wireless.json').write_text(json.dumps(out,indent=2))
 print('PASS 750 R29 Thumb samples',sum(r['model_recovered'] for r in rows),'boundary losses;',len(loops),'synthetic loops')
