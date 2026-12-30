import test236 as t
import probe236 as h
from probe234 import _req,_decode
from unittest.mock import patch
import json

class Device:
    def __init__(self,m):
        self.m=m
        self.nonce=123
    def xfer(self,get,magic,payload):
        self.nonce+=1
        q=_req(self.nonce,get,magic,payload)
        assert len(q)==65 and q[3:9]==bytes([0,8,1,150 if get else 22,0,122])
        raw=b'\0'+t.call(self.m,q[1:])
        assert _decode(raw,self.nonce+1,magic,get) is None
        st,data=_decode(raw,self.nonce,magic,get)
        if st==163:
            assert not raw[4]
        else:
            assert raw[4]==(58 if get else 10)
            # USB completion changes A0 to A1 on the wired mouse.
            st,data=_decode(b'\0\xa1'+raw[2:],self.nonce,magic,get)
        return st,data

def run():
    b,im=t.B.build()
    with t.Arm(im,layout=t.S.LAYOUT) as m,patch.object(h.time,'sleep'):
        t.init_hw(m)
        m.stub(0xe0745e4,value=1)
        m.run(b.symbols['hw_init'],2)
        m.stub(0xe07ef18,value=0)
        d=Device(m)
        info=h.snapshot(d)
        assert (info['phase_us'],info['base'],info['gain'])==(20,90,1)
        h.exchange(d,9,b'')
        for bad in [(125,90,1),(32,79,0),(32,106,1),(32,90,5)]:
            assert d.xfer(False,0x7f58,bytes(bad))[0]==163
        results=[]
        for config in [(0,80,0),(124,105,4),(45,91,2)]:
            h.configure(d,*config)
            assert d.xfer(False,0x7f58,bytes([22,92,1]))[0]==163
            a=h.snapshot(d)
            assert (a['phase_us'],a['base'],a['gain'])==config
            assert t.frame(m,b,164)==config[1]
            t.frame(m,b)
            z=h.snapshot(d)
            delta=h.interval(a,z)
            assert delta['hit']==delta['miss']==1 and delta['reads']==delta['decoded']==2
            assert not delta['usable']
            assert z['u']==config[1] and z['gap']==1 and z['nonzero']==1
            assert z['qualified']==z['long_gaps']==0
            assert h.exchange(d,4)[2:5]==(0,1,1)
            for page in (5,6,7):assert len(h.exchange(d,page))==12
            results.append(z)
        h.configure(d,20,90,2,16)
        for _ in range(16):t.frame(m,b,164)
        t.frame(m,b)
        assert t.frame(m,b,164)==88
        t.frame(m,b)
        t.frame(m,b)
        z=h.snapshot(d)
        assert (z['run_min'],z['gain'],z['qualified'],z['long_gaps'],z['nonzero'])==(16,2,1,1,17)
        results.append(z)
        waitlog=[]
        with patch.object(h.time,'sleep',side_effect=lambda _:t.frame(m,b,164)):
            assert h.wait_motion(d,2,waitlog) and len(waitlog)==2
        with patch.object(h.time,'sleep',side_effect=lambda _:t.frame(m,b)),patch.object(h.time,'monotonic',side_effect=[0,0,1,3]):
            assert not h.wait_motion(d,2,[])
        h.exchange(d,15,b'')
        assert h.snapshot(d)['mode']==0 and m.fake_sensor.bank==0
        from types import SimpleNamespace
        log=[]
        def step(seconds):
            if seconds>=1:
                m.put32(t.HW+20,1000)
                m.put32(t.HW+24,1000)
                m.uc.mem_write(t.HW+38,b'\1')
                m.put32(t.e1.GRTC,1032)
                m.put32(t.TIMER+0x554,180)
                t.frame(m,b,164)
        with patch.object(h.time,'monotonic',side_effect=[0,0,41]),patch.object(h.time,'sleep',side_effect=step):
            h.sweep(d,SimpleNamespace(points='32',base=90,gain=1,run_min=40,seconds=40),log)
        from analyze236 import analyze
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path=h.Path(tmp)/'phase-test.json'
            path.write_text(json.dumps(log))
            parsed=analyze(path)
            assert len(parsed)==1 and parsed[0]['sums']['nonzero']==1 and parsed[0]['run_min']==40
        assert len(log)==1 and log[0]['delta']['usable'] and h.snapshot(d)['mode']==0
    (h.LAB/'test_host236.json').write_text(json.dumps(results,indent=2))
    print('PASS',len(results))
if __name__=='__main__':run()
