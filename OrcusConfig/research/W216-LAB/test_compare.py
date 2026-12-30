import w167_diag as d
from unittest.mock import patch
from test210 import *

class Device:
    def __init__(self,m):
        self.m=m
        self.writes=[]
    def once(self,write,page):
        if write:self.writes.append(page)
        r=call(self.m,setpkt(0x7f50+page) if write else getpkt(page))
        return (0xa1 if not write and r[0]==0xa0 else r[0]),struct.unpack_from('<12I',r,16)

def check_compare(b,im,interrupt):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.put32(HW+0x38,7);m.put32(HW+0x3c,7)
        m.uc.mem_write(HW+0x40,bytes([22]))
        m.uc.mem_write(HW+0x4c,bytes([0,0,183,1,2,3,4]))
        for fn in (0xe07ef18,0xe075880,0xe0753c0):m.stub(fn,value=0)
        def tick(t):
            if interrupt:raise TimeoutError()
            m.uc.mem_write(rx,bytes([0,0,191,1,2,3,4]))
            for n in [2,2,2,7,2]:
                for off,val in [(0x70c,n),(0x744,n),(0x108,1)]:m.put32(SPIM+off,val)
                m.run(b.symbols['hw_isr']);drain(m,b)
        dev=Device(m)
        with patch.object(d.time,'sleep',tick), patch.object(d.time,'perf_counter',side_effect=[0,2]):
            try:
                result=d.compare(dev)
                assert not interrupt and result['feed']['stats']['decoded']==2
                assert result['interval']['estimated_frame_hz']==0.5
                assert result['interval']['pending_accounted_residual']==0
                assert result['interval']['rejected_reads'] is None
                assert result['before']['stock_rx']=='00 00 B7 01 02 03 04'
                assert result['feed']['stats']['feed_rx']=='00 00 BF 01 02 03 04'
            except TimeoutError:assert interrupt
        assert dev.writes==[10,9] and m.byte(HW)==0
class FailedDevice:
    def __init__(self,reject):
        self.reject=reject
        self.writes=[]
    def once(self,write,page):
        if not write:return 0xa1,((7,7)+(0,)*10 if page==4 else (0,)*12)
        self.writes.append(page)
        if self.reject:return 0xa3,(0,)*12
        raise OSError(f'HID failure {page}')

def check_errors():
    for rejected in (True,False):
        m=FailedDevice(rejected)
        try:d.compare(m)
        except RuntimeError as exc:
            if rejected:assert 'a3' in str(exc) and 'mode=0' in str(exc) and m.writes==[10]
            else:assert 'HID failure 10' in str(exc) and 'HID failure 9' in str(exc) and m.writes==[10,9]
        else:raise AssertionError('expected failure')

if __name__=='__main__':
    check_errors()
    class Active:
        n=0
        def once(self,write,page):
            assert not write
            if page!=3:return 0xa1,(0,)*12
            self.n+=8000
            return 0xa1,(3,self.n,0,0,0,self.n,0,0,0,self.n,0,0)
    with patch.object(d.time,'sleep'),patch.object(d.time,'perf_counter',side_effect=[0,0,0,1,1,1,2,2,2]):
        measured=d.compare(Active())
        assert measured['kept_active'] and measured['interval']['estimated_frame_hz']==8000

    class Retry:
        attempts=0
        def once(self,write,page):
            if write:
                self.attempts+=1
                return (0xa3 if self.attempts<4 else 0xa0),(0,)*12
            return 0xa1,((0x13000000 if self.attempts==2 else 0x17000000),)+(0,)*11
    assert d.arm(Retry())==['0x17','0x13','0x17']
    b,im=build()
    for flag in (True,False):check_compare(b,im,flag)
    assert d.request(1,True,15)[13:15]==bytes([0x5f,0x7f])
    print('PASS compare, interrupted compare, reinit packet')
