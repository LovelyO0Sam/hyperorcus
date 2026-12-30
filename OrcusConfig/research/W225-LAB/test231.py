"""Execute W231 Thumb against virtual DMA. No attached hardware needed."""
from test228 import *
import recipe230, recipe231
from pair import Image

CC3=TIMER+0x54c

def start(m,flags=0):
    init_hw(m)
    assert call(m,setpkt(0x7f5b))[0]==163
    assert call(m,setpkt8([flags,0]))[0]==160
    assert call(m,setpkt(0x7f5a))[0]==160
    pkt=bytearray(setpkt(0x7f5b))
    pkt[2]=2
    assert call(m,bytes(pkt))[0]==163
    assert call(m,setpkt(0x7f5b))[0]==160
    assert call(m,setpkt(0x7f5b))[0]==163

def frame(m,b,x=0,y=0,status=0xa4,quality=191,full=False):
    m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,quality,x,y))
    if full:
        for phase,n in enumerate((2,2,2,7,2)):
            assert m.byte(HW+1)==phase
            m.put32(SPIM+0x70c,n)
            m.put32(SPIM+0x744,n)
            m.put32(SPIM+0x108,1)
            m.run(b.symbols['hw_isr'])
            m.uc.mem_write(HW+104,b'\0')
    else:
        m.setreg('r4',HW)
        m.setreg('r5',rx)
        m.run(b.symbols['probe_step'])
    assert m.u32(CC3) in [16*t for t in (66,68,70,72,74)]
    return m.u32(CC3)//16

def telemetry(m):
    p=call(m,getpkt(4))
    assert p[0]==160 and p[14:16]==bytes.fromhex('2b02')
    assert p[24:44]==m.uc.mem_read(HW+64,20)
    return list(p[24:36])

def probe(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        start(m)
        assert frame(m,b,full=True)==66
        for i in range(128):
            assert frame(m,b,-11,5,full=True)==(68 if i==127 else 66 if i%2 else 70)
        assert telemetry(m)[:4]==[2,70,0,63]
        for i in range(128):
            frame(m,b,0 if i%2==0 else -8,0 if i%2==0 else 12,full=True)
        assert telemetry(m)[:11]==[3,70,128,62,64,0,1,70,0,0,0]
        assert m.u32(HW+76)==0 and m.u32(HW+80)==1280
        for i in range(127):
            assert frame(m,b,10)==(68 if i==126 else 72)
        assert telemetry(m)[8:11]==[0,1,0]
        for i in range(128): frame(m,b,10)
        assert telemetry(m)[:4]==[2,72,0,61]
        assert frame(m,b,status=0xac,full=True)==70 and telemetry(m)[0]==5
        assert call(m,setpkt(0x7f59))[0]==160
        assert m.u32(HW+64)==0
    for offset in (8,100,121,124,None):
        with Arm(im,layout=S.LAYOUT) as m:
            start(m)
            frame(m,b)
            if offset: m.uc.mem_write(HW+offset,b'\1')
            assert frame(m,b,quality=191 if offset else 0)==70 and telemetry(m)[0]==5
    for signal in ('idle','steady','edge','reverse','parity'):
        with Arm(im,layout=S.LAYOUT) as m:
            start(m,1 if signal=='steady' else 0)
            t=frame(m,b)
            for j in range(16384):
                active={'idle':False,'steady':True,'edge':t>=73,'reverse':t<73,'parity':j%2}[signal]
                t=frame(m,b,-16 if active else 0)
                if m.byte(HW+64)==4: break
            r=telemetry(m)
            assert r[0]==4 and r[3]==0 and t==70
            if signal=='parity':
                assert r[6]>0 and sum(r[8:11])==0,r
                continue
            assert r[8:11]==([0,0,61] if signal=='edge' else [0,0,0]),r
            assert r[6:8]==([61,72] if signal=='edge' else [0,0]),r
            print(signal,j+1,r)
    print('PASS CC3 scan, hold, loss, recovery, A/C, timeout and page 4')

def moving_edge(b,im):
    # Consumption model: sample all completions since the previous read.
    # Jump from 67 to 73 us, then outside the probe range.
    with Arm(im,layout=S.LAYOUT) as m:
        start(m)
        phase=frame(m,b)
        prior_ready=True
        for edge in (67,73,80):
            old=telemetry(m)[8:11]
            for _ in range(3500):
                ready=phase>=edge
                frames=1+int(ready)-int(prior_ready)
                prior_ready=ready
                phase=frame(m,b,0,-12*frames)
            new=telemetry(m)[8:11]
            diff=[x-y for x,y in zip(new,old)]
            print('completion',edge,'hold increments',diff)
            if edge==67: assert diff[0]>=10 and sum(diff[1:])==0
            if edge==73: assert diff[2]>=10 and diff[0]<=1
            if edge==80: assert sum(diff)<=1 and m.byte(HW+64)==2
        # Stop while probing must quiesce CC3 and remove all state.
        assert call(m,setpkt(0x7f59))[0]==160
        assert m.u32(CC3)==0 and m.u32(HW+64)==0
        assert call(m,setpkt(0x7f5a))[0]==160 and m.u32(CC3)==1120
    print('PASS acquisition, edge jump, out-of-range loss, stop and re-arm')

def manual_boot(b,im,schema=0x22b):
    with Arm(im,layout=S.LAYOUT) as m:
        m.stub(0xe0745e4,value=0x5a)
        m.uc.mem_write(HW,bytes([255])*128)
        assert m.run(b.symbols['hw_init'],2)==0x5a
        assert m.u32(HW+48)==0x57313637 and m.u32(HW+112)==0 and m.u32(HW+64)==0
        m.put32(HW,1)
        m.run(b.symbols['hw_init'],3)
        assert m.u32(HW)==1
    with test210.fixture(im) as (m,out,failed,writes):
        m.put32(HW,0)
        m.put32(HW+48,0x57313637)
        m.uc.mem_write(HW+64,bytes(20))
        test210.complete(m,5)
        m.run(b.symbols['hw_isr'])
        assert call(m,getpkt(4))[24:44]==bytes(20)
        m.run(test210.q.THREAD)
        assert out==[test210.decoded(test210.q.payload(5))] and not failed
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for addr in (0x2300bb78,0x2300bb7c):
            saved=m.u32(addr)
            m.put32(addr,saved+4)
            assert call(m,setpkt(0x7f5a))[0]==163
            m.put32(addr,saved)
        assert call(m,setpkt(0x7f5a))[0]==160
        assert list(struct.unpack('<12I',call(m,getpkt(5))[16:]))==[7,2,6,0,2,0,0,3,5,6,0xffffffff,0]
        m.uc.mem_write(test210.e1.TRANSPORT,bytes([1]))
        assert call(m,setpkt(0x7f5b))[0]==160
        assert frame(m,b)==70
        page=call(m,getpkt(4))
        assert page[0]==160 and page[14:16]==schema.to_bytes(2,"little") and page[24]==5
        assert page[24:44]==m.uc.mem_read(HW+64,20)
    print('PASS manual boot, stock dispatch, page 4 isolation, page 5, transport guard')

if __name__=='__main__':
    b,im=recipe231.build()
    old,base=recipe230.build()
    assert Image(Path('W231.hex')).mem==im.mem
    assert Image(Path('W230.hex')).mem==base.mem
    for flags,fps in [(0,0)]+[(2,k) for k in range(13)]:
        for group in (0,1):
            assert sample(b,im,flags|group,fps)==sample(old,base,flags|group,fps)
    probe(b,im)
    moving_edge(b,im)
    regression(im)
    assert all(dict(exercise(recipe231.build)).values())
    sensor(im,0x22B)
    for fn in (stock_apply,smooth_apply,combined_apply,smooth_fail): fn(b,im)
    clocks(im,Image(Path('previous/W222.hex')),clock320.MOUSE)
    manual_boot(b,im)
    import factory_check as fc
    import test_wireless_cfg as wireless
    assert wireless.run(im,16,0x26,0x28)[:3]==(160,0x26,0x28)
    for entry in S.RECIPES.FLASH_RECIPES:
        assert test210.recipe_events(im,entry,target=S.RECIPES,runner=S.run)==test210.recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
    baseline=fc.run_image(b.source)
    assert len(baseline)==192 and fc.run_image(Path('W231.hex'))==baseline
    assert test210.check(im)==768
    results={'factory':192,'ordinary':768,'phase_profiles':28,'recipes':7}
    for name in ('hard_recovery repeated_stop takeover real_pipeline deferred_test register_guards '
                 'wrap_stats route_order realign bench_guard hw_pages reinit_cmd bench random_state_fallback hw_feed sync_fail').split():
        results[name]=getattr(test210,name)(b,im)
    import json,hashlib
    results['hex_sha256']=hashlib.sha256(Path('W231.hex').read_bytes()).hexdigest()
    Path('test231.json').write_text(json.dumps(results,indent=2))
    print(results)
