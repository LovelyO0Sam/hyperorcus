"""W226 revision regression tests. Execute the emitted Thumb IRQ and HID handlers."""
from test226 import *

def exercise(builder=recipe226.build):
    b, im = builder()
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for auto in (0xff01,0x10000):
            m.put32(HW+112,auto)
            yield 'auto guard '+hex(auto),call(m,setpkt8([64,32]))[0]==0xa3 and words(m)[0]&65535==0
        m.put32(HW+112,0)
        assert call(m,setpkt(0x7f5a))[0]==0xa0
        tx=0x2fc0e800
        def end(n=None):
            if n is None: n=7 if m.byte(HW+1)==3 else 2
            m.put32(SPIM+0x70c,n)
            m.put32(SPIM+0x744,n)
            m.put32(SPIM+0x108,1)
            m.run(b.symbols['hw_isr'])
        def frame(status):
            for _ in range(3): end()
            m.uc.mem_write(tx+20,bytes.fromhex('ff '+status+' 01 02 03 04'))
            end()
            end()
            assert m.byte(HW+1)==0
        frame('a4 bf')
        saved=bytes(m.uc.mem_read(HW+88,7))
        assert m.byte(HW+104)==1
        frame('ac bf')
        yield 'pending lift',m.byte(HW+106)==1 and m.u32(SPIM+0x73c)==tx+28
        m.uc.mem_write(HW+106,b'\x01')
        end(1)
        assert m.byte(HW+1)==5
        end()
        yield 'lift recovery',m.byte(HW+1)==0 and m.u32(SPIM+0x73c)==tx+28
        frame('a4 00')
        yield 'invalid landing ignored',m.byte(HW+106)==1
        frame('a4 bf')
        yield 'pending landing',m.byte(HW+106)==0 and m.u32(SPIM+0x73c)==tx
        yield 'queued data',m.uc.mem_read(HW+88,7)==saved and m.byte(HW+121)==3
        yield 'busy config',call(m,setpkt8([64,32]))[0]==0xa3 and words(m)[0]&65535==0
        assert call(m,setpkt(0x7f59))[0]==0xa0
        assert call(m,setpkt8([16,0]))[0]==0xa0
        yield 'disabled arm',call(m,setpkt(0x7f5a))[0]==0xa3 and m.byte(HW)==0

if __name__=='__main__':
    checks=dict(exercise())
    print(checks)
    assert all(checks.values())
