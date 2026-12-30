"""W180 offline regression: slot-158 grant writer, readback, gap scan, cleanup."""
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
FNV=0xb6c86ad5
SLOT=0x0e1ffcf0; OLD0=0x0e1ffd70; OLD1=0x0e1ffd80
T131=0x5f9a050c; TVAL=0x30110

def getpkt(page,nonce=0x12345678):return bytes([0,0,0,8,1,0x96,0,0x7a])+struct.pack('<IH',nonce,0x7f50+page)+bytes(50)
def setpkt(magic,nonce=0x12345678):return bytes([0,0,0,8,1,0x16,0,0x7a])+struct.pack('<IH',nonce,magic)+bytes(50)
def call(m,pkt,count=500000):
    m.uc.mem_write(PACKET,pkt);m.run(M.GROUP1,count=count);return bytes(m.uc.mem_read(PACKET,64))

def table_words():
    # vendor 0..157 = zeros, entries 158..172 FF, entry 173 last word crafted for FNV
    w=[0]*316+[FF]*31+[0]
    h=0x811c9dc5
    for x in w[:-1]:h=((h^x)*0x01000193)&0xffffffff
    inv=pow(0x01000193,-1,1<<32)
    w[-1]=((FNV*inv)&0xffffffff)^h
    h2=0x811c9dc5
    for x in w:h2=((h2^x)*0x01000193)&0xffffffff
    assert h2==FNV
    return w

def init_grant(m):
    for a,n in ((0x5f9a1000,4096),(0x5f9a2000,4096),(0x5f9a3000,4096),(0x0fff8000,4096),(0x2f88f000,4096),(0x0e1ff000,4096),(0xe000e000,4096)):
        try:m.uc.mem_map(a,n)
        except Exception:pass
    for a in (e1.TRANSPORT,e1.TIMER_READY,e1.SENSOR_READY):m.uc.mem_write(a,b'\0')
    m.uc.mem_write(e1.TIMER_READY,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\1')
    m.put32(0x0fff8068,0xffffffff);m.put32(0x0fff806c,0x0e1ff800);m.put32(0x0fff8070,0x100)
    m.put32(0x2f88f980,0x4d69546f);m.put32(0x2f88f984,0x1602000e)
    for a,v in ((0x5f9a3510,0),(0x5f9a3508,3),(0x5f9a3200,4),(0x5f9a3540,4000),(0x5f9a2510,0),(0x5f9a2508,3)):
        m.put32(a,v)
    for i,x in enumerate(table_words()):m.put32(0x0e1ff800+4*i,x)
    # entries 158..160 already granted by W177; entry 161 FF; old entries cleaned
    for i,v in enumerate((CH0,VAL,CH1,VAL,CH2,VAL)):m.put32(SLOT+4*i,v)
    m.put32(SLOT+24,FF);m.put32(SLOT+28,FF)
    for a in range(OLD0,0x0e200000,4):m.put32(a,0xffffffff)
    # DPPIC133 CHEN simulation
    m.chen_mask=0
    def hook(u,t,a,n,v,d):
        if a==0x5f9a1504:m.put32(0x5f9a1500,m.u32(0x5f9a1500)|(v&m.chen_mask))
        if a==0x5f9a1508:m.put32(0x5f9a1500,m.u32(0x5f9a1500)&~v)
    m.add_hook(UC_HOOK_MEM_WRITE,hook,begin=0x5f9a1500,end=0x5f9a1508)
    # every MRAM line write/rollback/cleanup must cover all four words of the line
    line_w={}
    def linehook(u,t,a,n,v,d):
        if n==4:
            base=a&~0xf; off=(a-base)//4
            st=line_w.setdefault(base,set()); st.add(off)
            if off==3:
                assert st=={0,1,2,3},(hex(base),st)
                line_w[base]=set()
    m.add_hook(UC_HOOK_MEM_WRITE,linehook,begin=0x0e1ffcf0,end=0x0e1ffd8f)

def slot158(m):return [m.u32(SLOT+4*i) for i in range(6)]
def old_slots(m):return [m.u32(OLD0+4*i) for i in range(8)]
def readpage(m):
    r=call(m,getpkt(1));return r,struct.unpack('<12I',r[16:64])
def gap(m):
    r=call(m,getpkt(3));return r,struct.unpack('<12I',r[16:64])
def grant(m,phase):
    magic={1:0x7f5b,2:0x7f5c,3:0x7f5d,4:0x7f5e}[phase]
    return call(m,setpkt(magic))

def grant_tests(b,im):
    cases=0
    with Arm(im,layout=S.LAYOUT) as m:
        init_grant(m)
        r,w=readpage(m)
        assert r[0]==0xa0 and w[0]==0xffffffff and w[1]==0x0e1ff800 and w[2]==0x100
        assert w[3]==0x4d69546f and w[4]==0x1602000e and list(w[6:12])==[CH0,VAL,CH1,VAL,CH2,VAL]
        r,w=gap(m);assert r[0]==0xa0 and w[0]==161 and w[1]==173 and w[2]==162
        # page4 tpeek
        r=call(m,getpkt(4));w=struct.unpack('<12I',r[16:64])
        assert r[0]==0xa0 and list(w[:4])==[0,3,4,4000] and list(w[4:8])==[0,0,0,0]
        assert list(w[8:10])==[0,3] and list(w[10:12])==[0,0]
        # page0 removed
        assert call(m,getpkt(0))[0]==0xa3
        # wrong order: entry 161 already occupied -> rejected code 5
        m.put32(SLOT+24,T131);m.put32(SLOT+28,TVAL)
        assert grant(m,4)[0]==0xa3 and m.byte(HW+3)==5
        m.put32(SLOT+24,FF);m.put32(SLOT+28,FF)
        # phase4 writes entry 161 TIMER131 PERM
        assert grant(m,4)[0]==0xa0 and m.byte(HW+3)==0x34
        assert m.u32(SLOT+24)==T131 and m.u32(SLOT+28)==TVAL
        assert slot158(m)==[CH0,VAL,CH1,VAL,CH2,VAL]
        r,w=gap(m);assert r[0]==0xa0 and w[0]==162 and w[1]==173 and w[2]==163
        cases+=4
    # gate failures: UICR / IronSide
    for kind,val,code in [('uicr_en',0,2),('uicr_addr',0x0e1fe000,2),('uicr_max',0x200,2),('bootmagic',0,3),('bootver',0x1602000d,3)]:
        with Arm(im,layout=S.LAYOUT) as m:
            init_grant(m);m.put32({'uicr_en':0x0fff8068,'uicr_addr':0x0fff806c,'uicr_max':0x0fff8070,'bootmagic':0x2f88f980,'bootver':0x2f88f984}[kind],val)
            assert grant(m,4)[0]==0xa3 and m.byte(HW+3)==code and m.u32(SLOT+24)==FF;cases+=1
    # FNV gate only when slot158 still FF (e.g. unexpected fresh table)
    with Arm(im,layout=S.LAYOUT) as m:
        init_grant(m)
        for i in range(6):m.put32(SLOT+4*i,FF)
        m.put32(0x0e1ff800,m.u32(0x0e1ff800)^1)
        assert grant(m,4)[0]==0xa3 and m.byte(HW+3)==4;cases+=1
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
    res['grant']=grant_tests(b,im)
    res['boot_init']=boot_init(b,im)
    res['probe_symbols']={k:hex(v) for k,v in b.symbols.items() if k in ('hw_gw_gate','hw_gw_p1','hw_gw_p2','hw_gw_p3','hw_page1','hw_page2','hw_page3','hw_init')}
    res['sha256']=hashlib.sha256(b.output_image()).hexdigest()
    Path('test180.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
if __name__=='__main__':main()
