"""W167 offline regression: hard SPI recovery, hardware snapshot/probe pages,
and the opt-in 8 MHz TIMER131/DPPIC133/SPIM130 hardware bench sequence.
All peripherals and bus events are modelled in Unicorn; no device access."""
import sys,struct,json,itertools,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test134 import *
from firmware import build
import phase_obs_firmware as e1
from stall import fixture,POLL,ISR,BUSY,AGE,NV,repeat,complete,q
from phase_spi_tx_init_candidate import spi,tx,rx
from unicorn import UC_HOOK_MEM_WRITE

HW=0x23024000
SPIM=0x5f9a5000; TIMER=0x5f9a3000; DPPIC=0x5f9a1000; GPIO=0x5f938000
PACKET=M.PACKET

def decoded(data):
    r=q.decode(data);return bytes([r[0],0])+r[2:]

def drain(m,b):
    if m.u32(0xe000e234)&4:
        m.put32(0xe000e234,0)
        m.run(b.symbols['hw_deferred'])

def getpkt(page,nonce=0x12345678,magic=0x7f50):
    return bytes([0,0,0,8,1,0x96,0,0x7a])+struct.pack('<IH',nonce,magic+page)+bytes(50)
def setpkt(magic,nonce=0x12345678):
    return bytes([0,0,0,8,1,0x16,0,0x7a])+struct.pack('<IH',nonce,magic)+bytes(50)

def map_hw(m):
    for a,n in ((0x5f9a1000,4096),(0x5f9a2000,4096),(0x5f9a3000,4096),(0x5f9a5000,4096),(0x5f938000,4096),
                (0x0fff8000,4096),(0x2f88f000,4096),(0x0e1fe000,0x2000),(0xe000e000,4096)):
        try:m.uc.mem_map(a,n)
        except Exception:pass

class FakeSensor:
    def __init__(self):
        self.bank=0; self.regs={(0,0x40):0x83,(0x0d,0x48):0xfd,(6,0x53):1,(6,0x62):1,(6,0x6d):0x78,(6,0x6e):0x60,(7,0x40):0x40,(7,0x42):0x28}
        self.writes=[]; self.reads=[]
    def wr(self,c):
        r0=c.reg('r0');r1=c.reg('r1');self.writes.append((r0,r1))
        if r0==0x7f:self.bank=r1
        else:self.regs[(self.bank,r0)]=r1
        return 1
    def rd(self,reg):
        v=self.regs.get((self.bank,reg),0);self.reads.append((self.bank,reg,v));return v

def init_hw(m,granted=0x07):
    m.uc.mem_write(M.TICKS,bytes([8]))
    m.uc.mem_write(M.DIVIDER,bytes([1]))
    map_hw(m)
    try:m.uc.mem_map(e1.GRTC&~4095,4096)
    except Exception:pass
    m.ends.add(0xe06dd0c)
    m.put32(0x2300bb80,1);m.put32(0x2300bb84,1)
    m.uc.mem_map(0x2fc0e000,4096);m.put32(0x2300bb78,rx);m.put32(0x2300bb7c,tx)
    if not hasattr(m,'fake_sensor'):
        m.fake_sensor=FakeSensor()
        def wr_effect(c):
            assert c.reg('sp')%8==0,hex(c.reg('sp'))
            return m.fake_sensor.wr(c)
        m.stub(0xe06dae0,effect=wr_effect)
        m.stub(0xe07f348,value=1)
        def rd_effect(c):
            assert c.reg('sp')%8==0,hex(c.reg('sp'))
            reg=c.reg('r0');ptr=c.reg('r1');v=m.fake_sensor.rd(reg)
            m.uc.mem_write(ptr,bytes([v&0xff]));return 1
        m.stub(0xe06db50,effect=rd_effect)
    for a in (e1.TRANSPORT,e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\0')
    m.uc.mem_write(e1.TIMER_READY,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\1')
    m.uc.mem_write(HW,bytes(0x30)+struct.pack('<I',0x57313637))
    m.put32(0x23006d04,SPIM);m.uc.mem_write(0x2300e1ec,b'\0')
    m.put32(SPIM+0x500,7);m.put32(SPIM+0x52c,2);m.put32(SPIM+0x554,6);m.put32(SPIM+0x5b0,2);m.put32(SPIM+0x5b8,0)
    m.put32(SPIM+0x610,0xffffffff);m.put32(SPIM+0x600,3);m.put32(SPIM+0x604,5);m.put32(SPIM+0x608,6);m.put32(SPIM+0x304,4)
    def hook(u,t,a,n,v,d):
        if a==DPPIC+0x504: m.put32(DPPIC+0x500,m.u32(DPPIC+0x500)|(v&granted))
        if a==DPPIC+0x508: m.put32(DPPIC+0x500,m.u32(DPPIC+0x500)&~v)
    m.add_hook(UC_HOOK_MEM_WRITE,hook,begin=DPPIC+0x500,end=DPPIC+0x508)

def call(m,pkt,count=500000):
    m.uc.mem_write(PACKET,pkt);m.run(M.GROUP1,count=count);return bytes(m.uc.mem_read(PACKET,64))

def hard_recovery(b,im):
    cases=0
    for mode,rate,mask in itertools.product((0,1),(1,2,4,8),(0,1)):
        with fixture(im,mode,rate,mask) as (m,out,failed,writes):
            m.uc.mem_map(GPIO,4096);m.uc.mem_write(HW,bytes(0x30)+struct.pack('<I',0x57313637));repeat(m,63)
            assert m.byte(BUSY)==1 and m.byte(AGE)==63 and not failed
            assert m.byte(HW+0x20)==0
            n_before=len(writes);repeat(m,1)
            assert m.byte(BUSY)==0 and m.byte(AGE)==0 and m.byte(HW+0x20)==1 and not failed
            assert any(p==SPIM+0x500 and v==0 for p,v in writes[n_before:])
            # full SPIM reinit happened and CSN disconnected / CS GPIO high
            assert m.u32(SPIM+0x500)==7 and m.u32(SPIM+0x610)==0xffffffff and m.u32(SPIM+0x52c)==2
            assert m.u32(SPIM+0x600)==3 and m.u32(SPIM+0x604)==5 and m.u32(SPIM+0x608)==6
            assert m.u32(SPIM+0x740)==0 and m.u32(SPIM+0x708)==0 and m.u32(GPIO+8)==0x80
            # late stale END before the next start must not deliver
            m.uc.mem_write(rx,b'\0'+q.payload(5));m.put32(SPIM+0x70c,7);m.put32(SPIM+0x744,7);m.put32(SPIM+0x108,1);m.run(ISR)
            assert out==[]
            # next read starts fresh (clears suppress) and delivers exactly once
            m.run(POLL);assert m.byte(BUSY)==1 and m.byte(AGE)==0 and m.byte(HW+0x20)==0
            complete(m,6);m.run(ISR);m.run(q.THREAD)
            assert out==[decoded(q.payload(6))] and not failed
            cases+=1
    return cases

def bench_guard(b,im):
    with fixture(im) as (m,out,failed,writes):
        m.uc.mem_map(GPIO,4096);m.uc.mem_write(HW,bytes(0x30)+struct.pack('<I',0x57313637));m.uc.mem_write(HW,bytes([1]))
        repeat(m,200)
        assert not failed and not writes and m.byte(AGE)<=1 and m.byte(BUSY)==1
        m.uc.mem_write(HW,bytes([0]))
    return 1

def hw_pages(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        # snapshot page removed -> rejected
        assert call(m,getpkt(0))[0]==0xa3
        # probe page: granted 0x07
        r=call(m,getpkt(2));w=struct.unpack('<12I',r[16:64]);assert w[0]==0 and w[1]==0 and w[2]==0
        # removed grant page rejects
        assert call(m,getpkt(1))[0]==0xa3
        r=call(m,getpkt(0,nonce=0));assert r[0]==0xa3
        r=call(m,getpkt(4));assert r[0]==0xa0
    return 3

def reinit_cmd(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m,0x07)
        calls=[]
        m.stub(0xe07f348,effect=lambda c:calls.append(c.reg('r0')) or 1)
        r=call(m,setpkt(0x7f5f));assert r[0]==0xa0 and r[3]==10
        assert len(calls)==1 and m.fake_sensor.bank==0 and m.byte(0x2300f37d)==1
        # also works after feed: stops hardware then reinit
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa0 and m.byte(HW)==3
        r=call(m,setpkt(0x7f5f));assert r[0]==0xa0 and m.byte(HW)==0 and m.byte(0x2300e1ec)==0
        assert len(calls)==2 and m.u32(DPPIC+0x500)==0 and m.byte(0x2300df78)==0 and m.u32(0x5f9a2000)==1
    return 2

def bench(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m,0x07)
        before=bytes(m.uc.mem_read(SPIM,0x800))
        r=call(m,setpkt(0x7f59));assert r[0]==0xa0 and r[3]==10
        assert bytes(m.uc.mem_read(SPIM,0x800))==before and m.byte(0x2300e1ec)==0
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa0 and r[3]==10
        assert m.byte(HW)==3 and m.byte(HW+2)==3 and m.byte(0x2300e1ec)==1
        assert m.u32(HW+0x10)==0x80000000
        assert m.u32(SPIM+0x610)==0xffffffff and m.u32(SPIM+0x500)==7 and m.u32(DPPIC+0x500)==3
        assert [m.u32(TIMER+0x540+4*j) for j in range(6)]==[32,416,1997,1120,768,1616]
        assert m.u32(TIMER+0x200)==4 and m.u32(TIMER+0x508)==3 and m.u32(TIMER+0x510)==0
        assert [m.u32(TIMER+0x1c0+4*j) for j in range(6)]==[0x80000000,0,0,0,0,0]
        assert [m.u32(SPIM+o) for o in (0x80,0x8c,0x90)]==[0x80000000,0,0]
        assert m.u32(tx)==0x41c0 and m.u32(tx+4)==0x40c0 and m.u32(tx+8)==0xff
        assert m.u32(tx+0xc)==0x16 and m.u32(tx+0x10)==0 and m.u32(rx+8)==0x7ff
        assert m.u32(SPIM+0x73c)==tx and m.u32(SPIM+0x740)==2 and m.u32(SPIM+0x708)==2 and m.u32(SPIM+0x704)==rx
        assert m.byte(0x2300df78)==1
        assert m.u32(GPIO+8)==0x80
        fs=m.fake_sensor
        assert fs.bank==7 and fs.regs[(0x0d,0x48)]==0xfc and fs.regs[(6,0x53)]==3 and fs.regs[(6,0x62)]==3
        assert fs.regs[(6,0x6d)]==0x8f and fs.regs[(6,0x6e)]==0x70 and fs.regs[(7,0x42)]==0x19 and fs.regs[(7,0x40)]==0x40
        assert bytes(m.uc.mem_read(HW+0x38,8))==bytes(8)
        assert m.u32(TIMER+0x0)==1
        isr=b.symbols['hw_isr']
        def irq(amt=None):
            if amt is None:amt=7 if m.byte(HW+1)==3 else 2
            m.put32(SPIM+0x70c,amt);m.put32(SPIM+0x744,amt);m.put32(SPIM+0x108,1);m.run(isr);drain(m,b)
        irq();assert m.byte(HW+1)==1 and m.u32(SPIM+0x73c)==tx+4 and m.u32(SPIM+0x740)==2 and m.u32(SPIM+0x708)==2
        irq();assert m.byte(HW+1)==2 and m.u32(SPIM+0x73c)==tx+8 and m.u32(SPIM+0x740)==2
        irq();assert m.byte(HW+1)==3 and m.u32(SPIM+0x73c)==tx+0xc and m.u32(SPIM+0x740)==7 and m.u32(SPIM+0x708)==7 and m.u32(SPIM+0x704)==rx
        m.uc.mem_write(rx,bytes([0,0,0xb7,1,2,3,4]))
        irq();assert m.u32(HW+4)==1 and m.byte(HW+1)==4 and m.u32(HW+0x0c)==0x00000707
        assert m.u32(SPIM+0x73c)==rx+8 and m.u32(SPIM+0x740)==2 and m.u32(SPIM+0x708)==2
        irq();assert m.byte(HW+1)==0 and m.u32(SPIM+0x73c)==tx and m.u32(SPIM+0x740)==2 and m.u32(SPIM+0x708)==2
        # second frame cycle
        for _ in range(3):irq()
        m.uc.mem_write(rx,bytes([0,0,0xbf,9,8,7,6]));irq();irq()
        assert m.u32(HW+4)==2 and m.byte(HW+1)==0
        r=call(m,getpkt(3));w=struct.unpack('<12I',r[16:64])
        assert r[0]==0xa0 and w[1]==2 and (w[0]&0xff)==3 and ((w[0]>>16)&0xff)==3 and w[4]==0x80000000
        replays=[];m.stub(0xe07f348,effect=lambda c:replays.append(1) or 1)
        r=call(m,setpkt(0x7f59));assert r[0]==0xa0 and r[3]==10
        assert replays==[1],replays
        assert m.byte(HW)==0 and m.byte(0x2300e1ec)==0 and m.u32(DPPIC+0x500)==0
        assert m.u32(SPIM+0x610)==0xffffffff and m.u32(SPIM+0x500)==7 and m.u32(SPIM+0x600)==3 and m.u32(SPIM+0x604)==5 and m.u32(SPIM+0x608)==6
        assert m.u32(SPIM+0x554)==6 and m.u32(SPIM+0x52c)==2 and m.u32(SPIM+0x5b0)==2 and m.u32(SPIM+0x5b8)==0 and m.u32(SPIM+0x304)==4
        assert all(m.u32(TIMER+o)==0 for o in (0x200,0x508,0x510,0x540,0x544,0x548,0x54c,0x550,0x554,0x1c0,0x1c4,0x1c8,0x1cc,0x1d0,0x1d4,0xc0,0xc4))
        assert all(m.u32(SPIM+o)==0 for o in (0x80,0x8c,0x90,0x100,0x104,0x108))
        assert m.u32(0x5f9a2000)==1 and m.fake_sensor.bank==0
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m,0x01)
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa3 and m.byte(HW)==0 and m.byte(HW+3)==3 and m.u32(DPPIC+0x500)==0 and m.byte(0x2300e1ec)==0
        assert m.u32(SPIM+0x610)==0xffffffff and m.u32(SPIM+0x500)==7
    return 6

def boot_init(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        m.stub(0xe0745e4,value=0x5a)
        m.uc.mem_write(HW,bytes([0xff])*0x80)
        r=m.run(b.symbols['hw_init'],2)
        assert r==0x5a and m.u32(HW)==0 and m.u32(HW+0x2c)==0 and m.u32(HW+0x30)==0x57313637
        assert m.u32(HW+0x70)==0xff01 and m.u32(HW+0x74)==0
        # selector != 2 must not wipe state
        m.put32(HW,1);m.run(b.symbols['hw_init'],3);assert m.u32(HW)==1 and m.u32(HW+0x30)==0x57313637
    return 2

def random_state_fallback(b,im):
    with fixture(im) as (m,out,failed,writes):
        m.uc.mem_write(HW,bytes([1,0,7,0x10])+bytes(0x1c)+bytes([1])+bytes(0x10))
        complete(m,5);m.run(ISR);m.run(q.THREAD)
        assert out==[decoded(q.payload(5))] and not failed
    with Arm(im,layout=S.LAYOUT) as m:
        map_hw(m)
        m.uc.mem_write(HW,bytes([1,0,7,0x10])+bytes(0x2c))
        for a in (e1.TRANSPORT,e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\0')
        m.uc.mem_write(e1.TIMER_READY,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\1')
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa3 and m.byte(HW)==1
        before=bytes(m.uc.mem_read(SPIM,0x800));r=call(m,setpkt(0x7f59));assert r[0]==0xa0
        assert bytes(m.uc.mem_read(SPIM,0x800))==before
    return 2

def sync_fail(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m,0x07)
        m.stub(0xe06dae0,value=0)
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa3 and m.byte(HW)==0 and m.byte(HW+3)==0x12
        assert m.byte(0x2300e1ec)==0 and m.byte(0x2300df78)==0
    return 1

def hw_feed(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m,0x07)
        calls=[];usb=[]
        m.stub(0xe07ef18,effect=lambda c:calls.append((bytes(c.uc.mem_read(c.reg('r0'),6)),c.reg('r1'))) or 0)
        m.ends.discard(0xe06dd0c);m.stub(0xe06dd0c,effect=lambda c:usb.append('a') or 0)
        m.stub(0xe0753c0,effect=lambda c:usb.append('b') or 0)
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa0 and r[3]==10
        assert m.byte(HW)==3 and m.byte(0x2300e1ec)==1 and m.byte(0x2300df78)==1
        assert m.u32(tx)==0x41c0 and m.u32(tx+4)==0x40c0 and m.u32(tx+8)==0xff and m.u32(tx+0xc)==0x16 and m.u32(rx+8)==0x7ff
        isr=b.symbols['hw_isr']
        def irq(amt=None):
            if amt is None:amt=7 if m.byte(HW+1)==3 else 2
            m.put32(SPIM+0x70c,amt);m.put32(SPIM+0x744,amt);m.put32(SPIM+0x108,1);m.run(isr);drain(m,b)
        def frame(data,amt=7,decode=True):
            u=len(usb);c=len(calls)
            irq();assert m.byte(HW+1)==1 and m.u32(SPIM+0x73c)==tx+4 and len(usb)==u
            irq();assert m.byte(HW+1)==2 and m.u32(SPIM+0x73c)==tx+8 and len(usb)==u
            irq();assert m.byte(HW+1)==3 and m.u32(SPIM+0x73c)==tx+0xc and m.u32(SPIM+0x740)==7 and m.u32(SPIM+0x704)==rx
            m.uc.mem_write(rx,data);irq(amt)
            if amt!=7:
                assert m.byte(HW+1)==5 and m.u32(HW+8)==1
                irq();assert m.byte(HW+1)==0 and len(usb)==u
                return
            assert m.byte(HW+1)==4 and m.u32(SPIM+0x73c)==rx+8 and m.u32(SPIM+0x740)==2
            assert len(calls)==c+(1 if decode else 0)
            irq();assert m.byte(HW+1)==0 and m.u32(SPIM+0x73c)==tx and len(usb)==u+int(decode)
        frame(bytes([0,0,0xb7,1,2,3,4]))
        assert calls==[(bytes([0,0xb7,1,2,3,4]),6)],calls
        m.uc.mem_write(rx,bytes(7))
        result=call(m,getpkt(3))
        assert result[44:52]==bytes([0,0,0xb7,1,2,3,4,0]) and result[52]==1
        assert usb==['a'] and m.byte(0x2300df78)==1
        frame(bytes([0,0,0xbf,9,8,7,6]))
        assert len(calls)==2 and usb==['a','a']
        frame(bytes([0,0,0x00,1,2,3,4]),decode=False)
        assert len(calls)==2 and usb==['a','a']
        frame(bytes([0,0,0xb7,1,2,3,4]),amt=9,decode=False)
        assert len(calls)==2
        before=bytes(m.uc.mem_read(SPIM,0x800));m.run(0xe07eff4)
        assert bytes(m.uc.mem_read(SPIM,0x800))==before and m.byte(0x2300df78)==1
        r=call(m,setpkt(0x7f59));assert m.byte(HW)==0 and m.byte(0x2300df78)==0
        r=call(m,setpkt(0x7f58));assert r[0]==0xa0 and m.byte(HW)==0
        r=call(m,setpkt(0x7f59));assert m.byte(HW)==0
    return 3

def real_pipeline(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m,0x07)
        q.init(m,(4,8));q.configure(m,0,0,8)
        for fn in (0xe07d320,0xe07d360):m.run(fn)
        m.uc.mem_write(0x2300e708,b'\1');m.uc.mem_write(0x2300e6f8,b'\2');m.uc.mem_write(0x2300bb8c,b'\0')
        sent=[];m.stub(0xe08583c,effect=lambda c:sent.append(c.reg('r1')) or 0)
        r=call(m,setpkt(0x7f5a));assert r[0]==0xa0 and r[3]==10
        isr=b.symbols['hw_isr']
        def irq(amt=None):
            if amt is None:amt=7 if m.byte(HW+1)==3 else 2
            m.put32(SPIM+0x70c,amt);m.put32(SPIM+0x744,amt);m.put32(SPIM+0x108,1);m.run(isr);drain(m,b)
        m.ends.add(0xe07efbe)
        for f in range(4):
            irq();irq();irq()
            m.uc.mem_write(rx,bytes([0,0xa0 if f==0 else 0x80,0xb7,(f+1)&255,0,(f*2)&255,0]));irq(7);irq()
            assert m.byte(0x2300df78)==1
            m.run(q.THREAD,count=2000000)
            assert m.u32(0x2300de70+0x20)==0
        assert len(sent)==4 and m.u32(HW+0x6c)==4,(len(sent),sent)
        assert m.byte(0x2300df78)==1
        r=call(m,setpkt(0x7f59));assert m.byte(HW)==0 and m.byte(0x2300df78)==0
    return 4

def diagnostics(b,im):
    with fixture(im) as (m,out,failed,writes):
        m.put32(HW,0);m.put32(HW+0x30,0x57313637)
        complete(m,5);m.run(b.symbols['hw_isr'])
        r=call(m,getpkt(4))
        assert r[0]==0xa0 and struct.unpack_from('<II',r,16)==(7,7)
        assert r[24:31]==bytes([22])+bytes(6) and r[36:43]==bytes([0])+q.payload(5)
        m.run(q.THREAD);assert out==[decoded(q.payload(5))] and not failed
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for addr in (0x2300bb78,0x2300bb7c):
            saved=m.u32(addr);m.put32(addr,saved+4)
            assert call(m,setpkt(0x7f5a))[0]==0xa3 and m.byte(BUSY)==0
            m.put32(addr,saved)
        assert call(m,setpkt(0x7f5a))[0]==0xa0
        for page,expected in [(5,[7,2,6,0,2,0,0,3,5,6,0xffffffff,0])]:
            r=call(m,getpkt(page));assert r[0]==0xa0 and list(struct.unpack('<12I',r[16:]))==expected
        assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==0
    return 5

def realign(b,im):
    cases=0
    lengths=[2,2,2,7,2]
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        def end(r,t):
            m.put32(SPIM+0x70c,r);m.put32(SPIM+0x744,t);m.put32(SPIM+0x108,1)
            m.run(b.symbols['hw_isr']);drain(m,b)
        def good(i):
            assert m.byte(HW+1)==i
            assert m.u32(SPIM+0x73c)==tx+[0,4,8,12,28][i]
            assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==lengths[i]
            if i==3:m.uc.mem_write(rx,bytes.fromhex('ff 24 bf 00 00 00 00'))
            end(lengths[i],lengths[i])
        for i,n in enumerate(lengths):
            bad=2 if n==7 else 7
            for r,t in [(n,bad),(bad,n),(bad,bad),(0,0)]:
                assert call(m,setpkt(0x7f5a))[0]==0xa0
                for j in range(i):good(j)
                m.put32(TIMER,0);m.put32(TIMER+4,0);m.put32(TIMER+12,0)
                end(r,t)
                assert m.u32(TIMER)==m.u32(TIMER+4)==m.u32(TIMER+12)==1
                assert m.byte(HW+1)==5 and m.u32(HW+8)==1
                assert m.u32(SPIM+0x73c)==tx+28 and m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==2
                assert bytes(m.uc.mem_read(tx+28,2))==bytes.fromhex('ff 07')
                assert m.u32(HW+4)==m.u32(HW+0x34)==int(i==4)
                assert struct.unpack_from('<I',call(m,getpkt(3)),56)[0]==(i<<16|t<<8|r)
                end(2,2)
                for j in range(5):good(j)
                assert m.byte(HW+1)==0 and m.u32(HW+4)==m.u32(HW+0x34)==1+int(i==4)
                assert m.u32(HW+12)==0xff0707
                assert call(m,setpkt(0x7f59))[0]==0xa0 and m.byte(HW)==0
                cases+=1
        assert call(m,setpkt(0x7f5a))[0]==0xa0
        end(0,2);end(2,0)
        assert m.byte(HW)==2 and m.u32(HW+8)==2
        assert m.u32(SPIM+0x308)==0xffffffff and m.u32(SPIM+0x108)==0 and m.u32(SPIM+0x104)==0 and m.u32(SPIM+0x100)==0
        assert call(m,setpkt(0x7f59))[0]==0xa0 and m.byte(HW)==0
        assert m.u32(SPIM+0x304)==4
    return cases+1

def route_order(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        assert call(m,setpkt(0x7f5a))[0]==0xa0
        def enabled():
            return [i for i in range(6) if m.u32(TIMER+0x1c0+4*i)]
        trace=[]
        def watch(u,access,a,n,v,d):
            if a in (SPIM+0x73c,SPIM+0x740,SPIM+0x708,GPIO+8):
                trace.append((a,enabled()))
            if TIMER+0x1c0<=a<=TIMER+0x1d4 and v:
                trace.append((a,enabled()))
        m.add_hook(UC_HOOK_MEM_WRITE,watch)
        order=[0,1,4,3,5,0]
        def end(r,t,target):
            trace.clear()
            m.put32(SPIM+0x70c,r);m.put32(SPIM+0x744,t);m.put32(SPIM+0x108,1)
            m.run(b.symbols['hw_isr']);drain(m,b)
            assert trace==[(a,[]) for a in (SPIM+0x73c,SPIM+0x740,SPIM+0x708,GPIO+8,TIMER+0x1c0+target*4)],trace
            assert enabled()==[target]
        for i in range(5):
            assert enabled()==[order[i]]
            n=7 if i==3 else 2
            end(n,n,order[i+1])
        for i in range(3):end(2,2,order[i+1])
        end(2,7,0)
        assert m.u32(HW+0x1c)==0x30702 and m.byte(HW+1)==5
        end(2,2,0)
        assert m.byte(HW+1)==0 and m.u32(HW+8)==1
        assert call(m,setpkt(0x7f59))[0]==0xa0 and not enabled()
    return 10

def wrap_stats(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        assert call(m,setpkt(0x7f5a))[0]==0xa0
        def cycle(flags):
            for phase,n in enumerate((2,2,2,7,2)):
                m.put32(TIMER+0x148,flags>>phase&1)
                m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
                m.run(b.symbols['hw_isr']);drain(m,b)
                assert not m.u32(TIMER+0x148)
            return list(call(m,getpkt(3))[60:64])
        assert cycle(1)==[0,0,0,0]
        assert cycle(0b01011)==[1,0,1,0]
        assert cycle(0b10101)==[1,1,1,1]
        m.put32(HW+0x60,0xfffffffe)
        assert cycle(31)==[255,0,0,0] and cycle(31)==[0,1,1,1]
        assert call(m,setpkt(0x7f59))[0]==0xa0
        assert call(m,setpkt(0x7f5a))[0]==0xa0 and not m.u32(HW+0x60)
    return 5

def takeover(b,im):
    gate=0x2300df78
    ready=0x2300bb80
    count=0
    for addr,initial,code in [(gate,1,0x16),(ready,0,0x13),(ready+4,0,0x13),(BUSY,1,0x17)]:
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            if addr==BUSY:m.uc.mem_write(addr,bytes([initial]))
            else:m.put32(addr,initial)
            assert call(m,setpkt(0x7f5a))[0]==0xa3 and m.byte(HW+3)==code
            assert not m.fake_sensor.writes and m.u32(gate)==int(addr==gate)
            assert m.byte(HW)==0 and not m.u32(DPPIC+0x500)
            count+=1
    for fail,rollback in [(i,True) for i in range(1,13)]+[(6,False),(0,True)]:
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            writes=[];replays=[]
            def write(c):
                assert c.u32(gate)==1 and c.byte(BUSY)==0 and c.byte(HW)==0
                assert c.uc.reg_read(UC_ARM_REG_PRIMASK)==0
                writes.append((c.reg('r0'),c.reg('r1')))
                if len(writes)==fail or not rollback and len(writes)>fail:return 0
                return c.fake_sensor.wr(c)
            def replay(c):
                assert c.u32(gate)==1 and c.fake_sensor.bank==0
                replays.append(1)
                return 1
            m.stub(0xe06dae0,effect=write);m.stub(0xe07f348,effect=replay)
            r=call(m,setpkt(0x7f5a))
            if fail:
                assert r[0]==0xa3 and m.byte(HW)==0 and not m.u32(gate) and not m.byte(BUSY)
                assert m.byte(HW+3)==(0x12 if fail==1 else 0x14 if rollback else 0x15)
                assert not m.u32(DPPIC+0x500) and not m.u32(TIMER)
                if fail>1:assert writes[-1]==(0x7f,0)
                assert len(replays)==int(rollback and fail>1)
            else:
                assert len(writes)==12 and r[0]==0xa0 and m.u32(gate)==1
                assert m.byte(HW)==3 and m.byte(BUSY)==1 and m.fake_sensor.bank==7
            count+=1
    return count

def register_guards(b,im):
    checks=[0x2300bb7c,0x2300bb78,0x23006d04]
    checks += [SPIM+x for x in (0x500,0x52c,0x554,0x5b0,0x5b8,0x610,0x600,0x604,0x608)]
    checks += [TIMER+x for x in (0x304,0x200,0x1c0,0x1c4,0x1c8,0x1cc,0x1d0,0x1d4,0xc0,0xc4,0xd4)]
    checks += [SPIM+0x188,DPPIC+0x500]
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for code,addr in enumerate(checks,0x20):
            saved=m.u32(addr);v=saved^1
            m.put32(addr,v)
            assert call(m,setpkt(0x7f5a))[0]==0xa3 and m.byte(HW+3)==code,(hex(addr),m.byte(HW+3))
            assert struct.unpack_from('<I',call(m,getpkt(4)),52)[0]==v
            assert m.u32(addr)==v and not m.fake_sensor.writes and not m.byte(HW)
            m.put32(addr,saved)
        for a,code in [(BUSY,0x17)]:
            m.uc.mem_write(a,bytes([1]))
            assert call(m,setpkt(0x7f5a))[0]==0xa3 and m.byte(HW+3)==code
            m.uc.mem_write(a,bytes([0]))
        assert not m.fake_sensor.writes
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        def stuck(u,t,a,n,v,d):m.put32(DPPIC+0x500,1)
        m.add_hook(UC_HOOK_MEM_WRITE,stuck,begin=DPPIC+0x508,end=DPPIC+0x508)
        assert call(m,setpkt(0x7f5a))[0]==0xa3 and m.byte(HW+3)==0x39
    return len(checks)+2

def repeated_stop(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        def watch(u,t,a,n,v,d):
            if a==TIMER+4 and m.byte(HW)==3:assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==1
        m.add_hook(UC_HOOK_MEM_WRITE,watch,begin=TIMER+4,end=TIMER+4)
        for k in range(50):
            assert call(m,setpkt(0x7f5a))[0]==0xa0
            for n in (2,2,2,7,2)[:k%5]:
                m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
                m.run(b.symbols['hw_isr']);drain(m,b)
            assert call(m,setpkt(0x7f59))[0]==0xa0 and m.byte(HW)==0
            assert not any(m.u32(TIMER+0x1c0+4*i) for i in range(6))
            assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==0 and not m.u32(0x2300df78)
    return 50

def deferred_test(b,im):
    assert im.u32(0xe067000+4*(16+418))==b.symbols['hw_deferred']|1
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.uc.mem_write(0xe000e5a5,bytes([0x80]))
        calls=[]
        m.stub(0xe07ef18,effect=lambda c:calls.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
        assert call(m,setpkt(0x7f5a))[0]==0xa0 and m.byte(0xe000e5a5)==0x20 and m.byte(0xe000e5a2)==0 and m.byte(0xe000e428)==0 and m.byte(0xe000e42c)==0
        assert not m.u32(0x5f9a2004)
        for n in [2,2,2,7,2]:
            m.uc.mem_write(rx,bytes.fromhex('ff a4 bf 01 02 03 04') if n==7 else bytes(7))
            m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
            m.run(b.symbols['hw_isr'])
        assert not calls and m.byte(HW+0x68)==1 and m.u32(HW+4)==1
        drain(m,b);m.run(b.symbols['hw_deferred'])
        assert calls==[bytes.fromhex('a4 bf 01 02 03 04')] and m.u32(HW+0x34)==1
        for motion,paused in [(0x2c,1),(0xac,1),(0x24,1),(0xa4,0)]:
            for k,n in enumerate([2,2,2,7,2]):
                m.uc.mem_write(rx,bytes([255,motion,191,1,0,0,0]))
                m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
                m.run(b.symbols['hw_isr'])
                if k==0:assert m.u32(SPIM+0x73c)==tx+(28 if m.byte(HW+0x6a) else 4)
                if k==3:drain(m,b)
            assert m.byte(HW+0x6a)==paused and m.byte(HW+0x6b)==1
            assert m.u32(SPIM+0x73c)==tx+(28 if paused else 0)
        assert len(calls)==m.u32(HW+4)==m.u32(HW+0x34)==5
        assert call(m,setpkt(0x7f59))[0]==0xa0 and m.byte(0xe000e5a5)==0x80 and m.byte(0xe000e5a2)==0 and m.byte(0xe000e428)==0 and m.byte(0xe000e42c)==0
    return 9

def auto_test(b,im):
    for case in ('normal','cancel','busy','busy10','exhaust','guard','collision','wireless'):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            q.init(m,(4,8));q.configure(m,0,0,8)
            m.stub(0xe0745e4,value=1);m.run(b.symbols['hw_init'],2)
            assert m.u32(HW+0x70)==0xff01 and m.u32(HW+0x74)==0
            assert call(m,getpkt(2))[0]==0xa3
            out=[]
            m.stub(motion.NATIVE_CALLBACK,effect=lambda c:out.append(cb(c)) or 0)
            m.ends.add(0xe07efbe)
            def samples(n):
                for _ in range(n):
                    q.produce(m,bytes.fromhex('a4 bf 01 00 01 00'))
                    m.run(q.THREAD)
            if case=='collision':
                m.put32(HW+0x70,65536)
                for op in [9,10,15]:assert call(m,setpkt(0x7f50+op))[0]==0xa3
                continue
            if case=='wireless':m.uc.mem_write(e1.TRANSPORT,b'\1')
            m.put32(e1.GRTC,0xfff00000)
            samples(1)
            assert m.u32(HW+0x74)==0xfff00000 and m.u32(HW+0x70)==0xff01
            if case=='cancel':
                assert call(m,setpkt(0x7f59))[0]==0xa0
                samples(40);assert not m.fake_sensor.writes and not m.u32(HW+0x70)
                continue
            m.put32(e1.GRTC,(0xfff00000+2999999)&0xffffffff);samples(1)
            assert m.u32(HW+0x70)==0xff01 and not m.fake_sensor.writes
            m.put32(e1.GRTC,(0xfff00000+3000000)&0xffffffff);out.clear()
            if case in ('busy','exhaust'):
                m.uc.mem_write(BUSY,b'\1')
                if case=='exhaust':m.uc.mem_write(HW+0x71,b'\1')
            if case=='busy10':
                orig=m.fake_sensor.wr
                def wr10(c):
                    r=orig(c)
                    if len(m.fake_sensor.writes)==12:m.uc.mem_write(BUSY,b'\1')
                    return r
                m.fake_sensor.wr=wr10
            if case=='guard':m.put32(SPIM+0x52c,3)
            samples(1)
            if case=='busy':
                assert m.u32(HW+0x70)==0xfefa and not m.fake_sensor.writes
                m.uc.mem_write(BUSY,b'\0');samples(250)
            if case=='busy10':
                assert m.u32(HW+0x70)==0xfefa and len(m.fake_sensor.writes)==12 and m.byte(HW)==0
                m.uc.mem_write(BUSY,b'\0');samples(250)
                assert len(m.fake_sensor.writes)==24
            if case in ('guard','exhaust'):
                samples(250 if case=='exhaust' else 100)
                assert not m.u32(HW+0x70) and not m.fake_sensor.writes and m.byte(HW)==0
                continue
            assert m.byte(HW)==3 and len(m.fake_sensor.writes)==(24 if case=='busy10' else 12) and not m.u32(HW+0x70)
            assert call(m,getpkt(2))[0]==0xa3
            assert call(m,setpkt(0x7f59))[0]==0xa0
            samples(40);assert m.byte(HW)==0 and not m.u32(HW+0x70)
    return 8

def main(builder=build, artifact='W225.hex', output='test210.json'):
    b,im=builder()
    res={}
    for entry in S.RECIPES.FLASH_RECIPES:
        assert recipe_events(im,entry,target=S.RECIPES,runner=S.run)==recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
    res['recipe_equal']=len(S.RECIPES.FLASH_RECIPES)
    res['auto_start']=auto_test(b,im)
    res['deferred']=deferred_test(b,im)
    res['register_guards']=register_guards(b,im)
    res['repeated_stop']=repeated_stop(b,im)
    res['takeover']=takeover(b,im)
    res['wrap_stats']=wrap_stats(b,im)
    res['route_order']=route_order(b,im)
    res['realign']=realign(b,im)
    res['diagnostics']=diagnostics(b,im)
    import factory_check as fc
    baseline=fc.run_image(b.source)
    assert len(baseline)==192 and fc.run_image(Path(__file__).with_name(artifact))==baseline
    res['factory_equal']=len(baseline)
    res['ordinary']=check(im)
    res['hard_recovery']=hard_recovery(b,im)
    res['bench_guard']=bench_guard(b,im)
    res['hw_pages']=hw_pages(b,im)
    res['reinit_cmd']=reinit_cmd(b,im)
    res['bench']=bench(b,im)
    res['boot_init']=boot_init(b,im)
    res['random_state_fallback']=random_state_fallback(b,im)
    res['hw_feed']=hw_feed(b,im)
    res['real_pipeline']=real_pipeline(b,im)
    res['sync_fail']=sync_fail(b,im)
    res['vector421']=hex(im.u32(0x0e067000+4*(16+421)))
    res['spi_start']=im.get(0xe06dc58,4).hex()
    res['sha256']=hashlib.sha256(b.output_image()).hexdigest()
    Path(output).write_text(json.dumps(res,indent=2))
    print(json.dumps(res,indent=2))
if __name__=='__main__':main()



