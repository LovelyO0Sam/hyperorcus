import build240 as B
from test210 import *
import test210 as legacy
from unicorn.arm_const import UC_ARM_REG_PRIMASK
_legacy_init_hw = legacy.init_hw

def init_hw(m,granted=7):
    _legacy_init_hw(m,granted)
    m.put32(HW+124,0x015a1400)
    # W240 arm reads its persistence record through the stock MRAM driver.
    m.stub(0x0E0735C4,value=0)
    m.stub(0x0E0735E0,value=0)

# Inherited W225/W210 cases call test210.init_hw internally; give them the same
# W240 NVM stubs so the emulated stock MRAM wait loop is never entered.
legacy.init_hw = init_hw

def boot_init(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        m.stub(0x0E0735C4, value=0)
        m.stub(0x0E0735E0, value=0)
        m.stub(0xe0745e4,value=0x5a)
        m.uc.mem_write(HW,bytes([0xff])*0x80)
        r=m.run(b.symbols['hw_init'],2)
        assert r==0x5a and m.u32(HW)==0 and m.u32(HW+0x2c)==0 and m.u32(HW+0x30)==0x57313637
        assert m.u32(HW+0x70)==0xff01 and m.u32(HW+0x74)==0
        # selector != 2 must not wipe state
        m.put32(HW,1);m.run(b.symbols['hw_init'],3);assert m.u32(HW)==1 and m.u32(HW+0x30)==0x57313637
    return 2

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
                    if len(m.fake_sensor.writes)==1:m.uc.mem_write(BUSY,b'\1')
                    return r
                m.fake_sensor.wr=wr10
            if case=='guard':m.put32(SPIM+0x52c,3)
            samples(1)
            if case=='busy':
                assert m.u32(HW+0x70)==0xfefa and not m.fake_sensor.writes
                m.uc.mem_write(BUSY,b'\0');samples(250)
            if case=='busy10':
                assert m.u32(HW+0x70)==0xfefa and len(m.fake_sensor.writes)==1 and m.byte(HW)==0
                m.uc.mem_write(BUSY,b'\0');samples(250)
                assert len(m.fake_sensor.writes)==2
            if case in ('guard','exhaust'):
                samples(250 if case=='exhaust' else 100)
                assert not m.u32(HW+0x70) and not m.fake_sensor.writes and m.byte(HW)==0
                continue
            assert m.byte(HW)==3 and len(m.fake_sensor.writes)==(2 if case=='busy10' else 1) and not m.u32(HW+0x70)
            assert call(m,getpkt(2))[0]==0xa3
            assert call(m,setpkt(0x7f59))[0]==0xa0
            samples(40);assert m.byte(HW)==0 and not m.u32(HW+0x70)
    return 8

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
    for fail,rollback in [(1,True),(0,True)]:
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
                assert writes==[(127,7)] and r[0]==0xa0 and m.u32(gate)==1
                assert m.byte(HW)==3 and m.byte(BUSY)==1 and m.fake_sensor.bank==7
            count+=1
    return count

def motion_latch(m,b):
    # Model the next END latch after slew restored CC5's idle value.
    if 'abort263' in b.symbols and not m.byte(HW+1) and m.u32(TIMER+0x554)==1616:
        m.put32(TIMER+0x554,169)

def repeated_stop(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        def watch(u,t,a,n,v,d):
            if a==TIMER+4 and m.byte(HW)==3:assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==1
        m.add_hook(UC_HOOK_MEM_WRITE,watch,begin=TIMER+4,end=TIMER+4)
        for k in range(50):
            assert call(m,setpkt(0x7f5a))[0]==0xa0
            for n in (7,2,7,7)[:k%5]:
                m.put32(SPIM+0x70c,n);m.put32(SPIM+0x744,n);m.put32(SPIM+0x108,1)
                motion_latch(m,b)
                m.run(b.symbols['hw_isr']);drain(m,b)
            assert call(m,setpkt(0x7f59))[0]==0xa0 and m.byte(HW)==0
            assert not any(m.u32(TIMER+0x1c0+4*i) for i in range(6))
            assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==0 and not m.u32(0x2300df78)
    return 50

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
            if amt is None:amt=7 if m.byte(HW+1)==0 else 2
            m.put32(SPIM+0x70c,amt);m.put32(SPIM+0x744,amt);m.put32(SPIM+0x108,1);m.run(isr);drain(m,b)
        m.ends.add(0xe07efbe)
        for f in range(4):

            m.uc.mem_write(rx,bytes([0,0xa0 if f==0 else 0x80,0xb7,(f+1)&255,0,(f*2)&255,0]));irq(7)
            if m.byte(HW+1):irq()
            assert m.byte(0x2300df78)==1
            m.run(q.THREAD,count=2000000)
            assert m.u32(0x2300de70+0x20)==0
        assert len(sent)==4 and m.u32(HW+0x6c)==4,(len(sent),sent)
        assert m.byte(0x2300df78)==1
        r=call(m,setpkt(0x7f59));assert m.byte(HW)==0 and m.byte(0x2300df78)==0
    return 4

def realign(b,im):
    cases=0
    lengths=[7,2]
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        def end(r,t):
            m.put32(SPIM+0x70c,r);m.put32(SPIM+0x744,t);m.put32(SPIM+0x108,1)
            motion_latch(m,b)
            m.run(b.symbols['hw_isr']);drain(m,b)
        def good(i):
            assert m.byte(HW+1)==i
            assert m.u32(SPIM+0x73c)==tx+[0,8][i]
            assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==lengths[i]
            if i==0:m.uc.mem_write(rx,bytes.fromhex('ff 24 bf 00 00 00 00'))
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
                assert m.u32(HW+4)==m.u32(HW+0x34)==int(i==1)
                assert m.u32(HW+0x1c)==(i<<16|t<<8|r)
                end(2,2)
                for j in range(2):good(j)
                assert m.byte(HW+1)==0 and m.u32(HW+4)==m.u32(HW+0x34)==1+int(i==1)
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

        def end(r,t,target):
            trace.clear()
            motion_latch(m,b)
            m.put32(SPIM+0x70c,r);m.put32(SPIM+0x744,t);m.put32(SPIM+0x108,1)
            m.run(b.symbols['hw_isr']);drain(m,b)
            assert trace==[(a,[]) for a in (SPIM+0x73c,SPIM+0x740,SPIM+0x708,GPIO+8,TIMER+0x1c0+target*4)],trace
            assert enabled()==[target]
        m.uc.mem_write(rx,bytes.fromhex('ff 24 bf 00 00 00 00'))
        end(7,7,1)
        end(2,2,0)
        end(7,7,0)
        end(2,7,0)
        assert m.u32(HW+0x1c)==0x702 and m.byte(HW+1)==5
        end(2,2,0)
        assert m.byte(HW+1)==0 and m.u32(HW+8)==1
        assert call(m,setpkt(0x7f59))[0]==0xa0 and not enabled()
    return 5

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
        assert [m.u32(TIMER+0x540+4*j) for j in range(6)]==[32,800,1997,1120,768,1616]
        assert m.u32(TIMER+0x200)==4 and m.u32(TIMER+0x508)==3 and m.u32(TIMER+0x510)==0
        assert [m.u32(TIMER+0x1c0+4*j) for j in range(6)]==[0x80000000,0,0,0,0,0]
        assert [m.u32(SPIM+o) for o in (0x80,0x8c,0x90)]==[0x80000000,0,0]
        assert m.u32(tx)==22 and not m.u32(tx+4) and m.u32(tx+8)==194
        assert m.fake_sensor.writes==[(127,7)] and m.u32(SPIM+0x740)==7
        assert m.u32(SPIM+0x73c)==tx and m.u32(SPIM+0x704)==rx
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

def ref_diag(b, im):
    RD = 0x23024080
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        m.uc.mem_write(e1.TRANSPORT, b'\1')
        m.uc.mem_write(HW, b'\x03')
        m.put32(HW + 0x30, 0x57313637)
        # First ACK seeds the cadence without publishing.
        m.put32(e1.GRTC, 10000)
        m.run(b.symbols['ref208'], 1, 4, 10)
        assert m.byte(HW + 38) == 0 and not m.u32(RD)
        # Second ACK publishes a valid reference.
        m.put32(e1.GRTC, 10500)
        m.run(b.symbols['ref208'], 1, 8, 10)
        assert m.byte(HW + 38) == 2
        # A long same-sequence retransmission must be ignored without moving
        # the cadence anchor (W238 fix) and counted in RD+0.
        m.put32(e1.GRTC, 11500)
        m.run(b.symbols['ref208'], 1, 8, 10)
        assert m.u32(RD) == 1 and m.byte(HW + 38) == 2
        # The next new sequence still passes against the pre-retransmission anchor.
        m.put32(e1.GRTC, 11000)
        m.run(b.symbols['ref208'], 1, 12, 10)
        assert m.byte(HW + 38) == 2 and m.u32(RD) == 1
        # Reconstructed spacing 300 us instead of 500 us: cadence reject.
        m.put32(e1.GRTC, 11300)
        m.run(b.symbols['ref208'], 1, 16, 10)
        assert m.byte(HW + 38) == 0 and m.u32(RD + 4) == 1
        assert m.u32(RD + 0x1c) == 0xffffff38  # -200 us residual
        # W238 page 7 word map: w0 retx, w1 reads, w2 cadence, w6 all-empty,
        # w7 residual, w8 accepted. w3/w4 keep event/reference times, w5 seq.
        r = call(m, getpkt(7))
        w = struct.unpack('<12I', r[16:64])
        assert w[0] == 1 and w[2] == 1 and w[7] == 0xffffff38
        assert w[1] == m.u32(HW + 4) and w[3] == m.u32(HW + 0x14)
        assert w[4] == m.u32(HW + 0x18) and w[8] == m.u32(HW + 0x60)
        # Every empty read in mode 3 is counted, including after the 4-beat
        # active window.
        m.uc.mem_write(HW, b'\x00')
        assert call(m, setpkt(0x7f5a))[0] == 160
        frame(m, b)
        tiny = m.u32(RD + 0x18)
        for _ in range(6):
            frame(m, b)
        assert m.u32(RD + 0x18) == tiny + 6
        assert call(m, setpkt(0x7f59))[0] == 160
    return 6

def hw_pages240(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        assert call(m, getpkt(0))[0] == 0xa3
        for page in (1, 2, 3, 4, 5, 6, 7, 11):
            assert call(m, getpkt(page))[0] == 0xa3, page
        r = call(m, getpkt(8))
        assert r[0] == 0xa0 and struct.unpack_from('<H', r, 14)[0] == 0x235
    return 9


def diagnostics240(b, im):
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        assert call(m, getpkt(8))[0] == 0xa0
        for page in (2, 3, 4, 5, 6, 7):
            assert call(m, getpkt(page))[0] == 0xa3
    return 2


def register_guards239(b, im):
    checks = [0x2300bb7c, 0x2300bb78, 0x23006d04]
    checks += [SPIM + x for x in (0x500, 0x52c, 0x554, 0x5b0, 0x5b8, 0x610, 0x600, 0x604, 0x608)]
    checks += [TIMER + x for x in (0x304, 0x200, 0x1c0, 0x1c4, 0x1c8, 0x1cc, 0x1d0, 0x1d4, 0xc0, 0xc4, 0xd4)]
    checks += [SPIM + 0x188, DPPIC + 0x500]
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        m.put32(HW + 0xA0, 0)
        for code, addr in enumerate(checks, 0x20):
            saved = m.u32(addr)
            m.put32(addr, saved ^ 1)
            assert call(m, setpkt(0x7f5a))[0] == 0xa3 and m.byte(HW + 3) == code, (hex(addr), m.byte(HW + 3))
            assert m.u32(addr) == saved ^ 1 and not m.fake_sensor.writes and not m.byte(HW)
            m.put32(addr, saved)
        m.uc.mem_write(BUSY, b'\1')
        assert call(m, setpkt(0x7f5a))[0] == 0xa3 and m.byte(HW + 3) == 0x17
        m.uc.mem_write(BUSY, b'\0')
        assert not m.fake_sensor.writes
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        m.put32(HW + 0xA0, 0)
        def stuck(u, t, a, n, v, d):
            m.put32(DPPIC + 0x500, 1)
        m.add_hook(UC_HOOK_MEM_WRITE, stuck, begin=DPPIC + 0x508, end=DPPIC + 0x508)
        assert call(m, setpkt(0x7f5a))[0] == 0xa3 and m.byte(HW + 3) == 0x39
    return len(checks) + 2


def legacy_test(b, im):
    # flags: downshift=1 (bits2..3), smooth=1 (bit5), deadzone=2 (bits6..7)
    flags = (1 << 2) | 0x20 | (2 << 6)
    nvm = {}
    def install_nvm(m):
        def wr(c):
            off=c.reg('r0'); buf=c.reg('r1'); n=c.reg('r2')
            nvm[off]=bytes(c.uc.mem_read(buf,n))
            return 0
        def rd(c):
            off=c.reg('r0'); buf=c.reg('r1'); n=c.reg('r2')
            c.uc.mem_write(buf,(nvm.get(off,b'\0'*n))[:n])
            return 0
        m.stub(0x0E0735C4,effect=rd)
        m.stub(0x0E0735E0,effect=wr)
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        install_nvm(m)
        m.put32(HW + 0xA0, 0)
        cfg = bytearray(setpkt(0x7f58))
        cfg[14:19] = bytes([20, 90, 1, flags, 3])
        assert call(m, bytes(cfg))[0] == 160
        # The SET must persist a 16-byte record at 0x1A72E0 and page 8 w11
        # must expose flags | highDpi<<8.
        rec = nvm.get(0x1A72E0)
        assert rec is not None and len(rec) == 16
        assert (rec[2],rec[3],rec[4],rec[5]) == (flags,3,flags^0xA5,3^0x5A)
        w = struct.unpack('<12I', call(m, getpkt(8))[16:64])
        assert w[11] == (flags | (3 << 8)), (hex(w[11]), flags)
        assert call(m, setpkt(0x7f5a))[0] == 160
        assert m.fake_sensor.bank == 7
        r = m.fake_sensor.regs
        assert (r[(0, 0x4e)], r[(0, 0x4f)], r[(0, 0x51)], r[(0, 0x52)]) == (3, 31, 3, 31)
        assert (r[(12, 0x4d)], r[(24, 0x54)]) == (2, 2)
        assert r[(6, 0x6b)] == 0x3f
        assert (r[(13, 0x4f)], r[(0, 0x47)]) == (0x81, 1)
        assert call(m, setpkt(0x7f59))[0] == 160 and m.byte(HW) == 0
    # A fresh boot (new emulated RAM) with the NVM record retained must reload
    # the persisted legacy values at arm without any SET command.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        install_nvm(m)
        # Simulate a real power cycle: RAM is wiped, then the stock boot hook
        # runs hw_init, which must load the retained MRAM record immediately.
        m.stub(0xe0745e4,value=0x5a)
        m.uc.mem_write(HW,bytes(0xD0))
        m.run(b.symbols['hw_init'],2)
        assert m.byte(HW+0xA0)==flags and m.byte(HW+0xA1)==3
        assert call(m, setpkt(0x7f5a))[0] == 160
        assert m.fake_sensor.bank == 7
        r = m.fake_sensor.regs
        assert (r[(0, 0x4e)], r[(0, 0x4f)], r[(0, 0x51)], r[(0, 0x52)]) == (3, 31, 3, 31)
        assert (r[(12, 0x4d)], r[(24, 0x54)]) == (2, 2)
        assert r[(6, 0x6b)] == 0x3f
        assert (r[(13, 0x4f)], r[(0, 0x47)]) == (0x81, 1)
        w = struct.unpack('<12I', call(m, getpkt(8))[16:64])
        assert w[11] == (flags | (3 << 8))
        assert call(m, setpkt(0x7f59))[0] == 160 and m.byte(HW) == 0
    # Default zero record (no NVM write) must skip the legacy writer entirely.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        m.put32(HW + 0xA0, 0)
        assert call(m, setpkt(0x7f5a))[0] == 160
        assert m.fake_sensor.bank == 7
        for reg in ((0, 0x4e), (12, 0x4d), (6, 0x6b), (13, 0x4f)):
            assert reg not in m.fake_sensor.regs
        assert call(m, setpkt(0x7f59))[0] == 160 and m.byte(HW) == 0
    # Real stock 1.10 NVM wrappers (no stubs): NVM_WRITE clobbers r3, so
    # cfg_set8 must restore PRIMASK after the save, not leave IRQs disabled.
    with Arm(im, layout=S.LAYOUT) as m:
        init_hw(m)
        m.stubs.pop(0x0E0735C4, None); m.stubs.pop(0x0E0735E0, None)
        m.uc.mem_map(0x0E1A7000, 0x2000)  # memory-mapped NVM alias page
        cfg = bytearray(setpkt(0x7f58))
        cfg[14:19] = bytes([20, 90, 1, flags, 3])
        assert call(m, bytes(cfg))[0] == 160
        assert m.uc.reg_read(UC_ARM_REG_PRIMASK) == 0
        rec = bytes(m.uc.mem_read(0x0E1A72E0, 16))
        assert (rec[2], rec[3], rec[4], rec[5]) == (flags, 3, flags ^ 0xA5, 3 ^ 0x5A)
        assert call(m, setpkt(0x7f5a))[0] == 160 and m.byte(HW) == 3
        assert m.uc.reg_read(UC_ARM_REG_PRIMASK) == 0
        assert call(m, setpkt(0x7f59))[0] == 160
    return 4


def legacy_guards(b, im):
    # W240C: every bank switch, run_tab pair and the final bank-7 restore is
    # checked. A failed bank switch aborts the arm cleanly (status 0x12),
    # leaves no stray writes in the wrong bank and restores bank 0 so the
    # stock mode-0 motion path stays coherent. A failed data-value write
    # (06:6B/0D:4F/00:47) is benign: that one value is skipped and the arm
    # continues with coherent banks. flags: downshift fix + smooth +
    # deadzone 0x3F, highDpi 3 (0x81) -> the full five-phase write sequence.
    flags = (1 << 2) | 0x20 | (2 << 6)
    nvm = {}
    def install_nvm(m):
        def wr(c):
            off=c.reg('r0'); buf=c.reg('r1'); n=c.reg('r2')
            nvm[off]=bytes(c.uc.mem_read(buf,n)); return 0
        def rd(c):
            off=c.reg('r0'); buf=c.reg('r1'); n=c.reg('r2')
            c.uc.mem_write(buf,(nvm.get(off,b'\0'*n))[:n]); return 0
        m.stub(0x0E0735C4,effect=rd)
        m.stub(0x0E0735E0,effect=wr)
    def prep(fail_pair, sticky=False):
        nvm.clear()
        m=Arm(im, layout=S.LAYOUT).__enter__()
        init_hw(m)
        install_nvm(m)
        m.put32(HW + 0xA0, 0)
        cfg = bytearray(setpkt(0x7f58))
        cfg[14:19] = bytes([20, 90, 1, flags, 3])
        assert call(m, bytes(cfg))[0] == 160
        seen = []
        def wr(c):
            p = (c.reg('r0'), c.reg('r1'))
            seen.append(p)
            if p == fail_pair or (sticky and p == (127, 7) and len(seen) > 1):
                return 0
            return c.fake_sensor.wr(c)
        m.stub(0xe06dae0, effect=wr)
        return m, seen
    count = 0
    # Abort cases: failed bank switches / run_tab pairs / final restore.
    abort_cases = [
        ((127, 13), [(13, 0x4f), (0, 0x47)], [(0, 0x4e), (12, 0x4d), (6, 0x6b)]),
        ((0x54, 2), [(24, 0x54), (6, 0x6b), (13, 0x4f), (0, 0x47)], [(0, 0x4e), (12, 0x4d)]),
        ((0x4e, 3), [(0, 0x4e), (0, 0x4f), (0, 0x51), (0, 0x52), (6, 0x6b), (13, 0x4f), (0, 0x47)], []),
        ((127, 0), [(0, 0x4e), (0, 0x4f), (0, 0x51), (0, 0x52), (6, 0x6b), (13, 0x4f), (0, 0x47)], []),
    ]
    for fail_pair, forbidden, must in abort_cases:
        m, seen = prep(fail_pair)
        r = call(m, setpkt(0x7f5a))
        assert r[0] == 0xa3, (fail_pair, hex(r[0]))
        assert m.byte(HW + 3) == 0x12 and m.byte(HW) == 0, (fail_pair, m.byte(HW + 3))
        assert not m.u32(0x2300df78) and not m.u32(DPPIC + 0x500), fail_pair
        # (127,0) is also the abort-path restore pair, so failing it leaves the
        # bank at the arm prologue's bank 7: a documented boundary, no
        # further writes. Every other abort restores bank 0.
        expect_bank = 7 if fail_pair == (127, 0) else 0
        assert m.fake_sensor.bank == expect_bank, (fail_pair, m.fake_sensor.bank)
        for f in forbidden:
            assert f not in m.fake_sensor.regs, (fail_pair, f)
        for w in must:
            assert w in m.fake_sensor.regs, (fail_pair, w)
        rec = nvm.get(0x1A72E0)
        assert rec is not None and rec[2] == flags and rec[3] == 3, fail_pair
        m.__exit__(None, None, None)
        count += 1
    # Partial-apply cases: data-value write failures only skip that value.
    partial_cases = [
        ((0x6b, 0x3f), [(6, 0x6b)], [(13, 0x4f), (0, 0x47), (0, 0x4e), (12, 0x4d), (24, 0x54)]),
        ((0x47, 1), [(0, 0x47)], [(13, 0x4f), (0, 0x4e), (12, 0x4d), (6, 0x6b)]),
    ]
    for fail_pair, forbidden, must in partial_cases:
        m, seen = prep(fail_pair)
        r = call(m, setpkt(0x7f5a))
        assert r[0] == 0xa0 and m.byte(HW) == 3, (fail_pair, hex(r[0]), m.byte(HW))
        assert m.fake_sensor.bank == 7 and m.u32(0x2300df78), fail_pair
        for f in forbidden:
            assert f not in m.fake_sensor.regs, (fail_pair, f)
        for w in must:
            assert w in m.fake_sensor.regs, (fail_pair, w)
        assert call(m, setpkt(0x7f59))[0] == 0xa0 and m.byte(HW) == 0
        count += 1
    # The final bank-7 restore failing must abort with bank 0 and no stock
    # replay: the sensor ends in the stock resting state.
    m, seen = prep(None, sticky=True)
    replays = []
    m.stub(0xe07f348, effect=lambda c: replays.append(1) or 1)
    r = call(m, setpkt(0x7f5a))
    assert r[0] == 0xa3 and m.byte(HW + 3) == 0x12 and m.byte(HW) == 0, (hex(r[0]), m.byte(HW + 3))
    assert not replays and m.fake_sensor.bank == 0 and not m.u32(0x2300df78)
    assert (m.fake_sensor.regs.get((13, 0x4f)), m.fake_sensor.regs.get((0, 0x47))) == (0x81, 1)
    m.__exit__(None, None, None)
    count += 1
    return count

def main(builder=B.build, artifact='W240.hex', output=B.LAB/'test240.json'):
    b,im=builder()
    res={}
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        checkfile=Path(tmp)/artifact
        b.write(checkfile)
        assert checkfile.read_bytes()==(B.LAB/artifact).read_bytes()
    for entry in S.RECIPES.FLASH_RECIPES:
        assert recipe_events(im,entry,target=S.RECIPES,runner=S.run)==recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
    res['recipe_equal']=len(S.RECIPES.FLASH_RECIPES)
    res['auto_start']=auto_test(b,im)
    res['controller']=controller(b,im)
    res['motion_gate']=motion_gate(b,im)
    res['watchdog']=watchdog(b,im)
    res['register_guards']=register_guards239(b,im)
    res['repeated_stop']=repeated_stop(b,im)
    res['takeover']=takeover(b,im)
    res['wrap_stats']=wrap_stats(b,im)
    res['route_order']=route_order(b,im)
    res['realign']=realign(b,im)
    res['diagnostics']=diagnostics240(b,im)
    import factory_check as fc
    baseline=fc.run_image(b.source)
    assert len(baseline)==192 and fc.run_image(Path(__file__).with_name(artifact))==baseline
    res['factory_equal']=len(baseline)
    res['ordinary']=check(im)
    res['hard_recovery']=hard_recovery(b,im)
    res['bench_guard']=bench_guard(b,im)
    res['hw_pages']=hw_pages240(b,im)
    res['reinit_cmd']=reinit_cmd(b,im)
    res['bench']=bench(b,im)
    res['boot_init']=boot_init(b,im)
    res['random_state_fallback']=random_state_fallback(b,im)
    res['hw_feed']=hw_feed(b,im)
    res['real_pipeline']=real_pipeline(b,im)
    res['sync_fail']=sync_fail(b,im)
    res['legacy']=legacy_test(b,im)
    res['legacy_guards']=legacy_guards(b,im)
    res['vector421']=hex(im.u32(0x0e067000+4*(16+421)))
    res['spi_start']=im.get(0xe06dc58,4).hex()
    res['sha256']=hashlib.sha256((B.LAB/artifact).read_bytes()).hexdigest()
    Path(output).write_text(json.dumps(res,indent=2))
    print(json.dumps(res,indent=2))





def end(m,b,n,service=True):
    m.put32(SPIM+0x70c,n)
    m.put32(SPIM+0x744,n)
    m.put32(SPIM+0x108,1)
    m.run(b.symbols['hw_isr'])
    assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==0
    if service:drain(m,b)

def frame(m,b,status=0x24,gate=191,service=True,xy=(513,1027)):
    motion_latch(m,b)
    assert m.byte(HW+1)==0 and m.u32(SPIM+0x73c)==tx
    assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==7
    m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,gate,*xy))
    end(m,b,7,service)
    if m.byte(HW+1)==0:return None
    assert m.byte(HW+1)==1 and m.u32(SPIM+0x73c)==tx+8
    assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==2 and m.byte(tx+8)==194
    u=m.byte(tx+9)
    assert 80<=u<=105
    m.uc.mem_write(rx,bytes(2))
    end(m,b,2,service)
    return u

def motion_gate(b,im):
    cases=0
    for threshold in (8,40,64,248):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            delivered=[]
            m.stub(0xe07ef18,effect=lambda c:delivered.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
            cfg=bytearray(setpkt(0x7f58))
            cfg[14:17]=bytes([20,90,1 if threshold==40 else threshold|1])
            assert call(m,bytes(cfg))[0]==160
            assert call(m,setpkt(0x7f5a))[0]==160
            for xy in [(0,0),(1,-1),(-1,0),(0,1)]:
                frame(m,b,164,xy=xy)
                assert delivered[-1]==struct.pack('<BBhh',164,191,*xy)
                assert not m.byte(HW+81) and m.byte(HW+83)==255
                assert frame(m,b,xy=(0,0)) is None
                assert not m.u32(HW+76) and m.byte(HW+80)==90
            assert m.u32(HW+116)==3 and m.u32(HW+68)==4
            for i in range(threshold-1):frame(m,b,164,xy=(-2,0))
            assert frame(m,b) is None
            frame(m,b,164,xy=(0,-32768))
            assert m.u32(HW+84)==0 and not m.u32(HW+76)
            for i in range(threshold-1):frame(m,b,164,xy=(0,2))
            assert m.byte(HW+81)==threshold
            assert frame(m,b) is None and m.byte(HW+83)==1
            assert frame(m,b,164,xy=(32767,0))==89
            assert m.u32(HW+84)==1 and m.byte(HW+82)==13
            assert frame(m,b) is None
            assert frame(m,b)==90 and m.u32(HW+40)==1
            assert not m.u32(HW+76) and not m.byte(HW+82)
            for i in range(10):frame(m,b)
            assert m.u32(HW+40)==1 and m.u32(HW+68)==10
            for i in range(threshold):frame(m,b,164)
            frame(m,b)
            frame(m,b,172)
            frame(m,b,164)
            assert m.u32(HW+84)==1 and m.byte(HW+81)==1
            assert len(delivered)==m.u32(HW+52)==m.u32(HW+4)
            assert call(m,setpkt(0x7f59))[0]==160
            assert call(m,setpkt(0x7f5a))[0]==160
            assert not any(m.u32(HW+i) for i in (40,68,72,76,80,84,116))
            cases+=1
    return cases

def controller(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        assert call(m,setpkt(0x7f5a))[0]==160
        assert frame(m,b)==90
        for i in range(10):assert frame(m,b) is None
        assert not m.u32(HW+68) and not m.u32(HW+72)
        m.uc.mem_write(0x2300d398,b'\1')
        seq=[frame(m,b,164) for i in range(270)]
        assert [v for v in seq if v]==[91,90],seq
        assert m.u32(HW+64)==m.u32(HW+72)==270
        m.uc.mem_write(0x2300d398,b'\0')
        assert frame(m,b) is None
        for i in range(3):frame(m,b)
        assert frame(m,b) is None and m.u32(HW+68)==4 and not m.u32(HW+76)
        frame(m,b,164)
        frame(m,b,172)
        assert m.byte(HW+106)==1 and not m.byte(HW+81)
        assert m.u32(HW+64)==270 and m.u32(HW+72)==271
        assert (m.u32(HW+0x40),m.u32(HW+0x44),m.u32(HW+0x48))==(270,4,271)
        # 8 attempts maximum, no stock replay on failed bank restore
        writes=[];replays=[]
        m.stub(0xe06dae0,effect=lambda c:writes.append((c.reg('r0'),c.reg('r1'))) or 0)
        m.stub(0xe07f348,effect=lambda c:replays.append(1) or 1)
        assert call(m,setpkt(0x7f59))[0]==163
        assert writes==[(127,0)]*8 and not replays
    return len(seq)

def hw_feed(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        calls=[]
        m.stub(0xe07ef18,effect=lambda c:calls.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
        assert call(m,setpkt(0x7f5a))[0]==160
        frame(m,b,164,service=False)
        assert not calls and m.byte(HW+104)==1
        frame(m,b,36,service=False)
        assert m.byte(HW+121)==1 and m.u32(HW+68)==1
        drain(m,b)
        assert calls==[bytes.fromhex('a4 bf 01 02 03 04')]
        frame(m,b,164,0)
        assert len(calls)==1 and m.u32(HW+72)==1
        for status,paused in [(44,1),(172,1),(36,1),(164,0)]:
            frame(m,b,status)
            assert m.byte(HW+106)==paused
        assert len(calls)==5 and m.u32(HW+52)==5
        assert call(m,setpkt(0x7f59))[0]==160
    return 7

def wrap_stats(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        assert call(m,setpkt(0x7f5a))[0]==160
        for n,w in [(7,0),(2,1),(7,1)]:
            m.put32(TIMER+0x148,1)
            motion_latch(m,b)
            end(m,b,n)
            assert m.u32(HW+100)==w and not m.u32(TIMER+0x148)
        for target,phase,period in [(32,29,2003),(32,34,1997),(32,35,1991),(0,124,1997),(124,3,1991)]:
            m.uc.mem_write(HW+125,bytes([target]))
            m.put32(e1.GRTC,1000+phase)
            m.put32(HW+20,1000);m.put32(HW+24,1000)
            m.uc.mem_write(HW+38,b'\1')
            m.put32(TIMER+0x554,180)
            frame(m,b)
            assert m.u32(TIMER+0x548)==period,(phase,m.u32(TIMER+0x548))
        assert m.u32(HW+96)==5
    return 8

def watchdog(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        assert call(m,setpkt(0x7f5a))[0]==160
        m.put32(SPIM+0x100,1)
        m.put32(SPIM+4,0)
        m.put32(TIMER+4,0)
        for _ in range(16):m.run(b.symbols['hw_deferred'])
        assert m.u32(TIMER+4)==m.u32(SPIM+4)==1 and m.byte(HW)==3
        m.put32(SPIM+0x108,1)
        m.run(b.symbols['hw_isr'])
        assert m.byte(HW+33)==1 and not m.u32(SPIM+0x108)
        m.put32(SPIM+0x104,1)
        for _ in range(16):m.run(b.symbols['hw_deferred'])
        assert m.u32(0xe000e234)==32 and m.u32(HW+124)==0x015a1402
        m.run(b.symbols['hw_isr'])
        assert m.byte(HW+1)==5 and not m.u32(TIMER+0xd4)
        end(m,b,2)
        assert frame(m,b)==90 and m.u32(HW+4)==1
    return 1

if __name__=='__main__':main()


