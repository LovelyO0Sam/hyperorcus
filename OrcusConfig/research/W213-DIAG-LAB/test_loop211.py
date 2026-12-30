"""Execute W211 mouse with R42 1 kHz tagged ACKs (native Thumb, injected clocks)."""
from test210 import *
from firmware import M
from pathlib import Path
import json

b,im=build()
pair=json.loads((Path(__file__).resolve().parent/'rx'/'pair42.json').read_text())
assert hashlib.sha256((Path(__file__).resolve().parent/'rx'/'R42.hex').read_bytes()).hexdigest()==pair['sha256']
pkt=0x23020000

def clock(m,t):m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,t>>32)
def ack(m,t,a):
    clock(m,t);m.uc.mem_write(pkt+0x146,a)
    m.setreg('r4',pkt);sp=m.reg('sp')
    m.run(0x23003998)
    assert m.reg('sp')==sp and m.reg('pc')==(0x230038ae if a[2]==168 else 0x230039a0)
    assert m.reg('r4')==pkt and m.reg('r3')==a[2]
def end(m,t,stamp=80):
    if m.byte(HW+1)==0:
        assert m.u32(SPIM+0x188)==m.u32(TIMER+0xd4)==0x80000001
        if stamp is not None:m.put32(TIMER+0x554,stamp)
    else:
        assert not m.u32(TIMER+0xd4) and m.u32(TIMER+0x554)==1536
    clock(m,t);n=7 if m.byte(HW+1)==3 else 2
    m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
    m.run(b.symbols['hw_isr'])
def frame(m,t):
    for dt in (0,20,40,60,94):end(m,t+dt)
    assert m.byte(HW+1)==0
    return m.u32(TIMER+0x548)

with Arm(im,layout=S.LAYOUT) as m:
    init_hw(m)
    m.ends.update((0x230038ae,0x230039a0))
    for addr,val in [(M.TICKS,8),(M.DIVIDER,1),(e1.TRANSPORT,1),(M.RADIO_STATE+1,1),(M.RADIO_STATE+2,1)]:
        m.uc.mem_write(addr,bytes([val]))
    assert call(m,setpkt(0x7f5a))[0]==160
    assert call(m,getpkt(7))[14:16]==b'\x1c\x02'
    note=m.u32(TIMER+0x548);prev=note;changes=[]
    for i,(t,h) in enumerate(pair['acks']):
        ack(m,t,bytes.fromhex(h))
        v=frame(m,t+40)
        if v!=prev:changes.append((i,m.byte(HW+39),v));prev=v
        assert v in (1991,1997,2003),(i,h,v)
        for j in range(1,8):assert frame(m,t+40+125*j)==1997
    assert m.u32(HW+40)>0 and m.u32(HW+42)==0,(m.u32(HW+40),m.u32(HW+42))
    assert struct.unpack_from('<I',call(m,getpkt(7)),40)[0]==m.u32(HW+40)
    # Invalid cadence / phase / tag must not publish a reference.
    for raw in ['0200a8','0500a8de0404','0500a8e17d04','0500a8e00400',
                '0500a8e10404','0500a8e104c8','0500a8e104c4','0200a9']:
        ack(m,t+500,bytes.fromhex(raw));assert m.byte(HW+38)==0,raw
    assert call(m,setpkt(0x7f59))[0]==160

assert changes==[(1,44,1991)],changes
print('PASS W211/R42',len(pair['acks']),'tagged ACKs, corrections',changes,'mouse',
      hashlib.sha256(b.output_image()).hexdigest(),'receiver',pair['sha256'])
