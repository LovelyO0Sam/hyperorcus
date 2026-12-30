"""Run actual W228 SPI scheduling and compare all A/B DMA launches."""
from test227 import *
import recipe228

def sample(b,im,flags,fps):
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        assert call(m,setpkt8([flags,fps]))[0]==160
        assert call(m,setpkt(0x7f5a))[0]==160
        assert words(m)[0]&0xffff==flags+(fps<<8)
        assert m.u32(TIMER)==1
        events=[]
        for status in (0xa4,0xac,0xa4,0xa4):
            for phase,cc in enumerate([0,1,4,3,5]):
                assert m.byte(HW+1)==phase
                ptr=m.u32(SPIM+0x73c)
                n=m.u32(SPIM+0x740)
                assert m.u32(TIMER+0x1c0+cc*4)==0x80000000
                events.append((m.u32(TIMER+0x540+4*cc),bytes(m.uc.mem_read(ptr,n))))
                if phase==3:
                    m.uc.mem_write(rx,bytes([255,status,191,1,0,2,0]))
                m.put32(SPIM+0x70c,n)
                m.put32(SPIM+0x744,n)
                m.put32(SPIM+0x108,1)
                m.run(b.symbols['hw_isr'])
                m.uc.mem_write(HW+104,b'\0')
        assert call(m,setpkt(0x7f59))[0]==160
        return events,m.fake_sensor.writes

if __name__=='__main__':
    from pair import Image
    b,im=recipe228.build()
    assert Image(Path('W228.hex')).mem==im.mem
    assert Image(Path('W227.hex')).mem==recipe227.build()[1].mem
    for flags,fps in [(0,0)]+[(2,k) for k in range(13)]+[(0xa6,0x4c)]:
        a,sa=sample(b,im,flags,fps)
        z,sz=sample(b,im,flags|1,fps)
        assert sa==sz and [i for i in range(20) if a[i]!=z[i]]==[0,5,15]
        for i in [0,5,15]:
            assert a[i]==(32,b'\xc0A') and z[i]==(32,b'\xc0@') and z[i+1]==(416,b'\xc0@')
        assert a[10][1]==a[11][1]==b'\xff\x07'
    print('PASS 15 A/B profiles, 600 DMA launches and lift pause')
    regression(im)
    assert all(dict(exercise(recipe228.build)).values())
    sensor(im,0x228)
    for fn in (stock_apply,smooth_apply,combined_apply,smooth_fail): fn(b,im)
    clocks(im,Image(Path('previous/W222.hex')),clock320.MOUSE)
    test210.main(recipe228.build,'W228.hex','test228.json')
