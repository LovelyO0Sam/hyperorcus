import build252 as B
import sys
sys.path.extend(str(B.LAB.parent/f'W{i}-LAB') for i in (240,241))
import test240 as dynamic
import test241 as sync

from test210 import *
from test241 import init_hw, Arm, S, HW, SPIM, call, setpkt, drain, rx, UC_ARM_REG_PRIMASK
from test240 import frame

def hw_feed(b,im):
    # W250 and newer tracking builds retire the HW+121 p3 retry diagnostic counter to
    # free code-pool space for feedback; the shared W240 case
    # asserts it, so run a copy with that one assertion relaxed.
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        calls=[]
        m.stub(0xe07ef18,effect=lambda c:calls.append(bytes(c.uc.mem_read(c.reg('r0'),6))) or 0)
        assert call(m,setpkt(0x7f5a))[0]==160
        frame(m,b,164,service=False)
        assert not calls and m.byte(HW+104)==1
        frame(m,b,36,service=False)
        assert m.byte(HW+121)==0 and m.u32(HW+68)==1
        drain(m,b)
        assert calls==[bytes.fromhex('a4 bf 01 02 03 04')]
        frame(m,b,164,0)
        # W267 retains every non-lift spare sample instead of discarding it
        # on a clear motion bit, so the delayed second sample is delivered.
        assert len(calls)==(2 if 'enqueue267' in b.symbols else 1) and m.u32(HW+72)==1
    return 1

def manual_boot(b,im):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe0745e4,value=0x5a)
        m.uc.mem_write(HW,bytes([255])*208)
        assert m.run(b.symbols['hw_init'],2)==0x5a
        assert m.u32(HW)==m.u32(HW+112)==0
        assert m.u32(HW+124)==0x015a1400 and 'hw_auto_worker' not in b.symbols
    return 1

def feedback(b,im):
    cases=0
    for threshold in (8,40,248):
        for base,gain in ((80,4),(90,0),(90,1),(105,4)):
            with Arm(im,layout=S.LAYOUT) as m:
                init_hw(m)
                m.stub(0xe07ef18,value=0)
                cfg=bytearray(setpkt(0x7f58))
                cfg[14:19]=bytes([20,base,(threshold if threshold!=40 else 0)|gain,0,0])
                assert call(m,bytes(cfg))[0]==160
                assert call(m,setpkt(0x7f5a))[0]==160
                assert frame(m,b)==base
                for _ in range(threshold-1): frame(m,b,164,xy=(-2,0))
                assert frame(m,b) is None
                assert frame(m,b,164) is None
                for _ in range(threshold-1): frame(m,b,164,xy=(0,2))
                assert frame(m,b) is None
                corrected=max(80,base-gain)
                assert frame(m,b,164)==(corrected if corrected!=base else None)
                for _ in range(13): assert frame(m,b,164) is None
                assert frame(m,b,164)==(base if corrected!=base else None)
                assert m.u32(HW+68)==2
                for _ in range(2): frame(m,b)
                assert not m.byte(HW+81)
                frame(m,b,164,xy=(1,-1))
                assert not m.byte(HW+81)
                frame(m,b,172)
                assert m.byte(HW+106)==1 and not m.byte(HW+81)
                assert call(m,setpkt(0x7f59))[0]==160
                cases+=1
    return cases

def failures(b,im):
    for pair in ((0x6b,63),(0x4f,129),(0x47,1),None):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            cfg=bytearray(setpkt(0x7f58))
            cfg[14:19]=bytes([124,105,4,0xa4,3])
            if pair is None:
                for flags,high in ((1,0),(12,0),(192,0),(0,5)):
                    bad=bytearray(cfg)
                    bad[17:19]=bytes([flags,high])
                    assert call(m,bytes(bad))[0]==163
                    assert m.u32(HW+124)==0x015a1400 and not m.u32(HW+160)
                m.stub(0x0e0735e0,value=1)
                assert call(m,bytes(cfg))[0]==163
                assert m.u32(HW+124)==0x015a1400 and not m.u32(HW+160)
                assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==0
                continue
            assert call(m,bytes(cfg))[0]==160
            def wr(c):
                if (c.reg('r0'),c.reg('r1'))==pair: return 0
                return c.fake_sensor.wr(c)
            m.stub(0xe06dae0,effect=wr)
            m.stub(0xe07f348,value=1)
            assert call(m,setpkt(0x7f5a))[0]==163
            assert m.byte(HW)!=3 and m.fake_sensor.bank==0 and not m.u32(0x2300df78)
    return 4

if __name__=='__main__':
    sync.SYNC_WRITES[3:5]=[(83,1),(98,1)]
    b,im=B.build()
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        copy=Path(tmp)/'W252.hex'
        b.write(copy)
        assert copy.read_bytes()==(B.LAB/'W252.hex').read_bytes()
    results={}
    for fn in (feedback,failures,sync.legacy_test,manual_boot,
               sync.takeover,sync.register_guards239,dynamic.repeated_stop,dynamic.wrap_stats,
               dynamic.realign,dynamic.route_order,dynamic.watchdog,hw_feed,
               dynamic.real_pipeline,sync.bench,sync.diagnostics240):
        results[fn.__name__]=fn(b,im)
        print(fn.__name__,results[fn.__name__],flush=True)
    import factory_check as fc
    baseline=fc.run_image(b.source)
    assert len(baseline)==192 and fc.run_image(B.LAB/'W252.hex')==baseline
    results['factory_equal']=len(baseline)
    results['sha256']=hashlib.sha256((B.LAB/'W252.hex').read_bytes()).hexdigest()
    (B.LAB/'test252.json').write_text(json.dumps(results,indent=2))

