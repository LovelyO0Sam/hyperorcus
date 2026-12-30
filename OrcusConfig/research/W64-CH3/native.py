"""Original stock ISR and matching W64 GET, Unicorn RAM only."""
from inspect_stock import *
from itertools import product
import csv
G=0x5f99c000
D=0x23006be8
def irq(image):
 out=[]
 for i,ch in enumerate([7,13,14,15]):
  for hw,event in product((0,1),repeat=2):
   with Arm(image,layout=S.LAYOUT) as m:
    m.uc.mem_map(G,4096)
    seen=[];io=[]
    m.add_hook(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:io.append((a,p-G)) if G<=p<G+4096 else None)
    m.put32(D,0);m.stub(0xe0757e4)
    assert m.run(0xe07b078)==0xbad0000
    assert m.byte(D+0x48+ch)==i
    cb=0xe0757e4
    m.stub(cb,effect=lambda c:seen.append([c.reg('r0'),c.reg('r2'),c.reg('r3')]))
    m.run(0xe07b040,ch,cb|1,0)
    m.put32(S.LAYOUT.stack,0);io.clear()
    m.run(0xe07b120,ch,0,100,1)
    off=0x520+16*ch
    assert [a for _,a in io]==[off,off+4],io
    m.put32(G+off,222);m.put32(G+off+4,2)
    m.put32(G+0x35c,1<<ch);m.put32(G+0x100+4*ch,event);m.put32(D+0x78,hw<<ch)
    io.clear();m.run(0xe07b1d4)
    assert seen==([[ch,222,2] if hw else [ch,100,1]] if event else []),seen
    assert [a for _,a in io]==[0x35c]+([off+4,off] if hw else [])+[0x100+4*ch]*(1+event)
    assert m.u32(D+0x78)==0
    out.append(dict(ch=ch,hw=hw,event=event,callback=seen,mmio_offsets=io))
 return out
def get():
 rows=[bytes.fromhex(r['report_hex'])[1:] for f in sorted(LAB.parent.glob('W64-WIRED/2026*.csv')) for r in csv.DictReader(f.open())]
 assert len(rows)==38
 with Arm(im,layout=S.LAYOUT) as m:
  for p in (G,e1.GPIO,0x5f934000,0x5f922000,0x5f991000):m.uc.mem_map(p,4096)
  for p in (e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(p,b'\1')
  reads=[];writes=[]
  def hook(u,a,p,z,v,d):
   reads.append(p)
   if p==e1.GPIO+12:m.put32(e1.GRTC,w[2])
  m.add_hook(UC_HOOK_MEM_READ,hook)
  m.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append(p))
  total=0
  for row in rows:
   w=struct.unpack_from('<12I',row,16)
   for mode in range(4):
    for p in (G,e1.GPIO,0x5f934000,0x5f922000,0x5f991000):
     m.uc.mem_write(p,bytes([mode*85])*4096)
    for a,v in zip(META,w[5:]):m.put32(a,v)
    m.uc.mem_write(META[3]+140,bytes([w[8]>>16]))
    for a,v in [(e1.GRTC,w[0]),(e1.GRTC+4,w[1]&0xfffff),(e1.GPIO+12,256),(e1.GPIO+16,w[3]),(e1.GPIO+160,w[4])]:m.put32(a,v)
    m.uc.mem_write(M.PACKET,packet(int.from_bytes(row[8:12],'little')))
    reads.clear();writes.clear();m.run(M.GROUP1)
    assert bytes(m.uc.mem_read(M.PACKET,64))==b'\xa0'+row[1:]
    io=[p for p in reads if p>=0x40000000]
    assert io==[e1.GRTC,e1.GRTC+4,e1.GPIO+12,e1.GRTC,e1.GRTC+4,e1.GPIO+16,e1.GPIO+160]
    assert max(writes)<0x40000000
    total+=1
  return dict(cases=total,mmio=list(map(hex,io)))
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 a=irq(b.image);assert a==irq(im)
 data=dict(simulation_only=True,stock_irq=a,w64=get())
 print(len(a),data['w64']);Path('native.json').write_text(json.dumps(data,indent=2))
