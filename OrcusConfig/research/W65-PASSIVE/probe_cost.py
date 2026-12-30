"""Native Thumb path counts, no hardware time, no HID, no MMIO on real device."""
from firmware import *
from unicorn import UC_HOOK_CODE
from itertools import product
G=e1.GRTC&~4095
R=0x23006be8
def measure(b,im):
 rows=[]
 for ch,hw,event,pin,ready,valid in product((7,13,14,15),(0,1),(0,1),(0,1),(0,1),(0,1)):
  pair=[]
  for candidate,image in ((False,b.image),(True,im)):
   with Arm(image,layout=S.LAYOUT) as m:
    m.uc.mem_map(G,4096);m.uc.mem_map(e1.GPIO,4096)
    if candidate:
     m.stub(0xe0745bc,1);m.run(b.symbols['init65'],2)
    for p in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(p,bytes([ready]))
    m.put32(e1.GPIO+12,pin*256)
    m.put32(e1.GRTC,100);m.put32(e1.GRTC+4,0 if valid else 1<<31)
    m.put32(R,0);seen=[];m.stub(0xe0757e4,effect=lambda c:seen.append([c.reg('r0'),c.reg('r2'),c.reg('r3')]))
    m.run(0xe07b078);m.run(0xe07b040,ch,0xe0757e5,0);m.put32(S.LAYOUT.stack,0);m.run(0xe07b120,ch,0,100,1)
    off=0x520+16*ch
    m.put32(G+off,222);m.put32(G+off+4,2);m.put32(G+0x35c,1<<ch);m.put32(G+0x100+4*ch,event);m.put32(R+0x78,hw<<ch)
    code=[];reads=[];writes=[]
    m.add_hook(UC_HOOK_CODE,lambda u,a,z,d:code.append(a))
    m.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(p) if p>=0x40000000 else None)
    m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append(p) if p>=0x40000000 else None)
    m.run(IRQ)
    pair.append(dict(ins=len(code),reads=len(reads),writes=writes,callback=seen))
  a,z=pair
  assert a['callback']==z['callback'] and a['writes']==z['writes'],pair
  rows.append(dict(ch=ch,hw=hw,event=event,pin=pin,ready=ready,valid=valid,stock=a['ins'],w65=z['ins'],extra=z['ins']-a['ins'],extra_mmio_reads=z['reads']-a['reads']))
 return rows
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 rows=measure(*build())
 summary={}
 for ready,hw in product((0,1),(0,1)):
  r=[x for x in rows if x['ready']==ready and x['hw']==hw]
  summary[str((ready,hw))]=dict(cases=len(r),extra_instructions=[min(x['extra'] for x in r),max(x['extra'] for x in r)],extra_mmio_reads=sorted(set(x['extra_mmio_reads'] for x in r)))
 evidence=dict(model_only=True,physical_time_measured=False,rows=rows,summary=summary)
 with (LAB/'probe_cost.json').open('x') as f:json.dump(evidence,f,indent=2)
 print(json.dumps(summary))
