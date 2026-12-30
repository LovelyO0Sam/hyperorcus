"""Exercise the Crystal CPURAD binary, including native MRAM write, CRC and hop selection."""
from radio45 import *
from contextlib import contextmanager
from unicorn import UC_HOOK_MEM_WRITE

im=Image(HERE/'R45.hex')
ZERO=bytes(5)
FIX=bytes([40]*5)
FIVE=bytes([25,54,75,7,39])

@contextmanager
def device(saved=bytes([255])*32,mask=0):
    with d.setup(im) as m:
        m.uc.mem_map(0xe116000,4096)
        m.uc.mem_write(SLOT,saved)
        m.uc.mem_write(cl.RX_RAM_BLOB,im.get(cl.RX["blob"],cl.RX["blob_len"]))
        m.setreg('primask',mask)
        m.stub(0xe0b3c34,value=0x1234)
        m.ends.add(BOOT+4)
        m.run(BOOT)
        assert m.reg('r0')==0x1234 and m.reg('sp')==r.R.LAYOUT.stack
        m.writes=[]
        def trace(u,kind,a,n,v,ctx):
            assert SLOT<=a and a+n<=SLOT+32
            m.writes.append((a,n,v))
        m.add_hook(UC_HOOK_MEM_WRITE,trace,begin=0xe116000,end=0xe116fff)
        yield m

def cmd(m,slots=None,nonce=1234,err=0):
    q=bytearray(64)
    q[0]=160
    q[3]=11
    q[5]=0xf7
    struct.pack_into('<HI',q,6,GET if slots is None else SET,nonce)
    if slots is not None:q[12:17]=slots
    mask=m.reg('primask')
    m.uc.mem_write(r.PACK,bytes(q))
    m.run(r.HOST)
    a=bytes(m.uc.mem_read(r.PACK,64))
    assert m.reg('sp')==r.R.LAYOUT.stack and mask==m.reg('primask')
    assert a[0]==160 and a[3]==22 and a[5:12]==q[5:12] and a[26:28]==b'\x2d\x45',a.hex()
    assert a[24]==err,(slots,a.hex())
    return a[12:17],a[20:24]+a[17:18],a[18:20],a[25]

def generate(m):
    mask=m.reg('primask')
    m.run(RAM)
    assert m.reg('sp')==r.R.LAYOUT.stack and mask==m.reg('primask')
    return bytes(m.uc.mem_read(ACTIVE,5))

def nv(m):return bytes(m.uc.mem_read(SLOT,32))


def advertisement(m):
    # Native RAM call and construction of the 0xAD message, through DMA staging.
    address=lambda a: RAM+a-GEN
    m.setreg('r4',0x23004260)
    m.setreg('r5',0x230042e9)
    m.setreg('r6',MODE-14)
    m.ends.add(address(0xe0c5132))
    m.run(address(0xe0c5100))
    assert m.byte(0x2300426a)==0xad
    assert bytes(m.uc.mem_read(0x2300426c,5))==bytes(m.uc.mem_read(ACTIVE,5))
    return bytes(m.uc.mem_read(0x23004260+0x89+3,5))

def tests():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        assert build(Path(tmp)/'check.hex').mem==im.mem
    for mask in (0,1):
        with device(mask=mask) as m:
            assert cmd(m)[0]==ZERO
            initial=generate(m)
            assert not m.writes and initial!=FIX
            assert cmd(m,FIX)[:2]==(FIX,initial)
            assert len(m.writes)==16
            assert cmd(m,FIX)[:2]==(FIX,initial) and len(m.writes)==16
            assert generate(m)==FIX and cmd(m)[3]==1
            assert cmd(m,FIVE)[:2]==(FIVE,FIX)
            assert advertisement(m)==FIVE
            before=nv(m)
            assert cmd(m,FIX)[0]==FIX
            after=nv(m)
            assert cmd(m,ZERO)[1]==FIVE
            assert generate(m)!=FIVE and cmd(m)[3]==0
            cleared=nv(m)
            assert d.request(m,0)[0]==160
            assert d.request(m,1)[0]==160 and d.request(m,2)[0]==160
        with device(cleared) as m:
            assert cmd(m)[0]==ZERO
        with device(after) as m:
            assert cmd(m)[0]==FIX and advertisement(m)==FIX
            m.uc.mem_write(ANCHORS,bytes([41,56]))
            assert generate(m)!=FIX and cmd(m)[3]==2
            assert cmd(m,FIX,err=2)[0]==FIX
            m.uc.mem_write(MODE,b'\x01')
            assert generate(m)==FIX and cmd(m)[2]==bytes([50,80])
            assert cmd(m,bytes([78]*5),err=2)[0]==FIX
            assert not m.writes
    # Every single-byte corruption of the newer record must select the older one.
    for index in range(16,32):
        corrupt=bytearray(after)
        corrupt[index]^=1
        with device(bytes(corrupt)) as m:
            assert cmd(m)[0]==FIVE and generate(m)==FIVE
    # A matching complement alone must not bypass CRC validation.
    corrupt=bytearray(after)
    corrupt[16]^=1
    corrupt[24]^=1
    with device(bytes(corrupt)) as m:
        assert cmd(m)[0]==FIVE
    for cut in range(17):
        damaged=after[:16+cut]+before[16+cut:]
        with device(damaged) as m:
            expected=FIX if damaged==after else FIVE
            assert cmd(m)[0]==expected and generate(m)==expected
    with device(before) as m:
        for c in range(256):
            previous=cmd(m)[0]
            err=0 if c==0 or (5<=c<=80 and abs(c-30)>2) else 2 if 3<=c<=80 else 1
            assert cmd(m,bytes([c]*5),err=err)[0]==(bytes([c]*5) if not err else previous)
        writes=len(m.writes)
        for bad in ([40,40,40,40,41],[40,39,40,38,37],[0,0,0,0,3],[23,40,6,15,0]):
            cmd(m,bytes(bad),err=1)
        assert len(m.writes)==writes
        for k in range(260):
            slots=FIX if k%2 else FIVE
            assert cmd(m,slots)[0]==slots
            if m.byte(CACHE+5) in (254,255,1,2):
                with device(nv(m)) as n: assert cmd(n)[0]==slots
    with device(bytes(range(32))) as m:
        assert cmd(m,FIX,err=3)[0]==ZERO and not m.writes
    for error in (0,1):
        with device(before) as m:
            m.stub(WRITE,value=error)
            assert cmd(m,FIX,err=3)[0]==FIVE and nv(m)==before
    with device() as m:
        for offset,value in ((2,2),(3,10),(6,0),(7,0),(8,0)):
            q=bytearray(64)
            q[0]=160
            q[3]=11
            q[5]=0xf7
            struct.pack_into('<HI',q,6,SET,1)
            q[12:17]=FIX
            q[offset]=value
            m.uc.mem_write(r.PACK,bytes(q))
            m.run(r.HOST)
            assert m.byte(r.PACK)==163 and not m.writes
    # Both mode pairs and every native seed retain R43 results in automatic mode.
    stock=Image(HERE/'R43.hex')
    for mode in (0,1):
        with device() as m, d.setup(stock) as base:
            base.uc.mem_write(cl.RX_RAM_BLOB,stock.get(cl.RX['blob'],cl.RX['blob_len']))
            for cpu in (base,m): cpu.uc.mem_write(MODE,bytes([mode]))
            for seed in (0,1,12345,0xdeadbeef):
                for cpu in (base,m): cpu.put32(cl.RX_RAM_SEED,seed)
                assert generate(base)==generate(m)
                for a in (cl.RX_RAM_SEED,0x23003d80):
                    assert base.u32(a)==m.u32(a)
    for data in (FIVE,FIX):
        tuned,idx=cl.run_hop(im,list(data),steps=10)
        assert tuned==[data[i] for i in idx]
    # R43 sends one feedback packet every four SOFs; exercise the R43 cadence.
    for delay in (0,1,8,16,32,56):
        with device(before) as m:
            assert generate(m)==FIVE
            for phase in range(125):
                t=100000+phase*2000
                d.sof(m,t-125,255)
                d.sof(m,t,256)
                assert d.request(m,1)[0]==160
                for k in range(1,5):
                    base=t+125*k
                    d.sof(m,base,256+k)
                    ack=d.ack(m,base+(phase+delay)%125,delay)
                    assert m.byte(r.DIAG)&127==phase,(delay,phase,k,ack.hex(),m.byte(r.DIAG))
                    assert ack[0]==(5 if k==4 else 2)
                assert ack[2:6]==bytes([168,225,phase,4])
                assert d.request(m,2)[0]==160
            assert cmd(m)[0:2]==(FIVE,FIVE) and not m.writes
    print('PASS R45 native HID, MRAM, 17 torn writes, 256 offsets, wrap, fallback, AD, hop, 750 ACK phases')

if __name__=='__main__':
    tests()


