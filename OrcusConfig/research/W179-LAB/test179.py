"""W179 offline regression: diagnostic firmware (readback, probe, boot report,
SPU133 scan, DPPIC130/132/133/134 control probe)."""
import sys,struct,json,hashlib,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test134 import *
from firmware import build
import phase_obs_firmware as e1
from stall import fixture,POLL,ISR,BUSY,AGE,repeat,complete,q
from phase_spi_tx_init_candidate import spi,tx,rx
from unicorn import UC_HOOK_MEM_WRITE
HW=0x23024000; SPIM=0x5f9a5000; TIMER=0x5f9a3000; DPPIC=0x5f9a1000; GPIO=0x5f938000; PACKET=M.PACKET
CH0=0x5f9a0680;CH1=0x5f9a0684;CH2=0x5f9a0688;VAL=0x30100;FF=0xffffffff

def getpkt(page,nonce=0x12345678):return bytes([0,0,0,8,1,0x96,0,0x7a])+struct.pack('<IH',nonce,0x7f50+page)+bytes(50)
def call(m,pkt,count=500000):
    m.uc.mem_write(PACKET,pkt);m.run(M.GROUP1,count=count);return bytes(m.uc.mem_read(PACKET,64))

def table_words():
    w=[FF]*348
    pairs=[(0x5f9a0508,0x30110),(0x5f9a0510,0x30130),(0x5f9a0514,0x30130),
           (0x5f990680,0x30100),(0x5f990688,0x30100),(0x5f99068c,0x30100),
           (0x5f9b0680,0x30100),(0x5f9b0688,0x30100),(0x5f9b068c,0x30100),
           (0x5f920680,0x30100),(0x5f920684,0x30110),(0x5f920688,0x30110)]
    for i,(r,v) in enumerate(pairs):
        w[2*i]=r;w[2*i+1]=v
    h=0x811c9dc5
    for x in w:h=((h^x)*0x01000193)&0xffffffff
    return w,h

def init_grant(m,dppic133_mask=0x00):
    for a,n in ((0x5f9a0000,4096),(0x5f9a1000,4096),(0x5f9a2000,4096),(0x5f9a3000,4096),(0x5f920000,4096),(0x5f990000,4096),(0x5f9b0000,4096),
                (0x5f922000,4096),(0x5f991000,4096),(0x5f9b1000,4096),
                (0x4f9a1000,4096),(0x4f991000,4096),
                (0x0fff8000,4096),(0x2f88f000,4096),(0x0e1ff000,4096),(0xe000e000,4096)):
        try:m.uc.mem_map(a,n)
        except Exception:pass
    for a in (e1.TRANSPORT,e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\0')
    m.uc.mem_write(e1.TIMER_READY,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\1')
    m.put32(0x0fff8068,0xffffffff);m.put32(0x0fff806c,0x0e1ff800);m.put32(0x0fff8070,0x100)
    for off,val in zip((0x00,0x04,0x08,0x14,0x24,0x28,0x2c,0x30,0x34,0x38,0x3c,0x40),
                       (0x4d69546f,0x1602000e,0x6576696c,0x11111111,0x22222222,0,0xaaaa0001,0xaaaa0002,0xaaaa0003,0xaaaa0004,0xaaaa0005,0xaaaa0006)):
        m.put32(0x2f88f980+off,val)
    w,fnv=table_words()
    for i,x in enumerate(w):m.put32(0x0e1ff800+4*i,x)
    for a in range(0x0e1ff800+348*4,0x0e200000,4):m.put32(a,0xffffffff)
    m.fnv=fnv
    for a,v in ((0x5f9a3510,0),(0x5f9a3508,3),(0x5f9a3200,4),(0x5f9a3540,4000),
                (0x5f9a2510,0),(0x5f9a2508,3)):
        m.put32(a,v)
    # SPU register values for page6 (if readable)
    for a,v in ((0x5f9a0508,0x30110),(0x5f9a0510,0x30130),(0x5f9a0514,0x30130),
                (0x5f9a0680,0x30100),(0x5f9a0684,0x30100),(0x5f9a0688,0x30100),
                (0x5f990680,0x30100),(0x5f9b0680,0x30100)):
        m.put32(a,v)
    # DPPIC CHEN simulation: 130 granted 0x3f (ch0 pre-enabled), 132/134 granted 0x0d, 133 mask arg
    # plus NS aliases: DPPIC133 mask arg, DPPIC132 granted 0x0d
    for base,mask,initv in ((0x5f922000,0x3f,0x3f),(0x5f991000,0x0d,0x00),
                            (0x5f9a1000,dppic133_mask,0x00),(0x5f9b1000,0x0d,0x04),
                            (0x4f9a1000,dppic133_mask,0x00),(0x4f991000,0x0d,0x00)):
        m.put32(base+0x500,initv)
        def mk(base,mask):
            def hook(u,t,a,n,v,d):
                if a==base+0x504:m.put32(base+0x500,m.u32(base+0x500)|(v&mask))
                if a==base+0x508:m.put32(base+0x500,m.u32(base+0x500)&~v)
            return hook
        m.add_hook(UC_HOOK_MEM_WRITE,mk(base,mask),begin=base+0x500,end=base+0x508)

def page(m,n):
    r=call(m,getpkt(n));return r,struct.unpack('<12I',r[16:64])

def diag_tests(b,im):
    cases=0
    with Arm(im,layout=S.LAYOUT) as m:
        init_grant(m)
        # page1: readback with persisted slots
        for i,v in enumerate((CH0,VAL,CH1,VAL,CH2,VAL)):m.put32(0x0e1ffd70+4*i,v)
        r,w=page(m,1)
        assert r[0]==0xa0 and w[0]==0xffffffff and w[1]==0x0e1ff800 and w[2]==0x100
        assert w[3]==0x4d69546f and w[4]==0x1602000e and w[5]==m.fnv
        assert list(w[6:12])==[CH0,VAL,CH1,VAL,CH2,VAL]
        # page2: probe with no DPPIC133 grant -> all zero
        r,w=page(m,2);assert r[0]==0xa0 and w[0]==0 and w[1]==0 and w[2]==0 and w[3]==0
        # page3: boot report fields
        r,w=page(m,3)
        assert r[0]==0xa0 and list(w)==[0x4d69546f,0x1602000e,0x6576696c,0x11111111,0x22222222,0,0xaaaa0001,0xaaaa0002,0xaaaa0003,0xaaaa0004,0xaaaa0005,0xaaaa0006]
        # boot error description example (refused entry 174)
        m.put32(0x2f88f980+0x28,4);m.put32(0x2f88f980+0x2c,0x68);m.put32(0x2f88f980+0x30,2);m.put32(0x2f88f980+0x34,174)
        r,w=page(m,3);assert w[5]==4 and w[6]==0x68 and w[7]==2 and w[8]==174
        # page4: SPU133 vendor scan (3 entries in 0x5F9A0000..0x5F9A0600)
        r,w=page(m,4)
        assert r[0]==0xa0 and w[0]==3 and list(w[1:7])==[0x5f9a0508,0x30110,0x5f9a0510,0x30130,0x5f9a0514,0x30130]
        assert list(w[7:12])==[0,0,0,0,0]
        # page5: control probe 130/132/133/134
        r,w=page(m,5)
        assert r[0]==0xa0
        assert list(w[0:3])==[0x3f,0x3f,0x3f]          # ch0 already enabled: untouched
        assert list(w[3:6])==[0x00,0x01,0x00]          # granted, ch0 set then cleared
        assert list(w[6:9])==[0x00,0x00,0x00]          # DPPIC133 not granted
        assert list(w[9:12])==[0x04,0x05,0x04]         # bit2 preserved, bit0 set/cleared
        # page6: SPU registers readable with no fault flags
        r,w=page(m,6)
        assert r[0]==0xa0 and list(w[:6])==[0x30110,0x30130,0x30130,0x30100,0x30100,0x30100]
        assert list(w[6:12])==[0,0,0,0,0,0]
        # page7: NS alias probe: DPPIC133 no grant, DPPIC132 granted bit0 sticks
        r,w=page(m,7)
        assert r[0]==0xa0 and list(w)==[0,0,0,0,0,0,1,0,0,0,0,0]
        # pages 8/9/10: vendor DPPIC FEATURE scans
        r,w=page(m,8)
        assert r[0]==0xa0 and w[0]==3 and list(w[1:7])==[0x5f990680,0x30100,0x5f990688,0x30100,0x5f99068c,0x30100]
        r,w=page(m,9)
        assert r[0]==0xa0 and w[0]==3 and list(w[1:7])==[0x5f9b0680,0x30100,0x5f9b0688,0x30100,0x5f9b068c,0x30100]
        r,w=page(m,10)
        assert r[0]==0xa0 and w[0]==3 and list(w[1:7])==[0x5f920680,0x30100,0x5f920684,0x30110,0x5f920688,0x30110]
        # page11: first erased entry / last non-erased / count (table has 12 vendor pairs)
        r,w=page(m,11)
        assert r[0]==0xa0 and w[0]==12 and w[1]==11 and w[2]==12 and list(w[3:])==[0]*9
        # page12: TIMER131/TIMER130 fault-safe peek
        r,w=page(m,12)
        assert r[0]==0xa0 and list(w[:4])==[0,3,4,4000] and list(w[4:8])==[0,0,0,0]
        assert list(w[8:10])==[0,3] and list(w[10:12])==[0,0]
        assert call(m,getpkt(0))[0]==0xa3 and call(m,getpkt(13))[0]==0xa3
        cases+=10
    with Arm(im,layout=S.LAYOUT) as m:
        init_grant(m,dppic133_mask=0x07)
        r,w=page(m,2);assert r[0]==0xa0 and list(w[:3])==[0x00,0x07,0x00]
        r,w=page(m,5);assert list(w[6:9])==[0x00,0x01,0x00]
        cases+=1
    return cases

def hard_recovery(im):
    n=0
    for mode,rate,mask in itertools.product((0,1),(1,8),(0,1)):
        with fixture(im,mode,rate,mask) as (m,out,failed,writes):
            m.uc.mem_map(GPIO,4096);repeat(m,64)
            assert m.byte(BUSY)==0 and m.byte(AGE)==0 and m.byte(HW+0x20)==1 and not failed
            m.run(POLL);complete(m,6);m.run(ISR);m.run(q.THREAD);assert out==[q.decode(q.payload(6))]
            n+=1
    return n

def boot_init(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        m.stub(0xe0745bc,value=0x5a)
        m.uc.mem_write(HW,bytes([0xff])*0x40)
        r=m.run(b.symbols['hw_init'],2)
        assert r==0x5a and m.u32(HW)==0 and m.u32(HW+0x2c)==0 and m.u32(HW+0x30)==0x57313637
        m.put32(HW,1);m.run(b.symbols['hw_init'],3);assert m.u32(HW)==1 and m.u32(HW+0x30)==0x57313637
    return 2

def main():
    b,im=build();res={}
    res['ordinary']=check(im)
    res['hard_recovery']=hard_recovery(im)
    res['diag']=diag_tests(b,im)
    res['boot_init']=boot_init(b,im)
    res['probe_symbols']={k:hex(v) for k,v in b.symbols.items() if k in ('hw_page1','hw_page2','hw_page3','hw_page4','hw_page5','hw_page6','hw_page7','hw_page8','hw_page9','hw_page10','hw_page11','hw_page12','hw_init')}
    res['sha256']=hashlib.sha256(b.output_image()).hexdigest()
    Path('test179.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
if __name__=='__main__':main()
