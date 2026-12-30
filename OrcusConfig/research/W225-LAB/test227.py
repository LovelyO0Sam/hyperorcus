"""Compare old/new ACK phase decisions and inject sensor recipe readback faults."""
from test226 import *
import recipe227
from test_lift226 import exercise

def ack_case(image,base,first,second,delta):
    with Arm(image,layout=S.LAYOUT) as m:
        init_hw(m)
        m.ends.update((0x230038ae,0x230039a0))
        m.uc.mem_write(e1.TRANSPORT,b'\1')
        assert call(m,setpkt(0x7f5a))[0]==160
        for dt,phase,seq in [(0,first,252),(delta,second,0)]:
            t=base+dt
            m.put32(e1.GRTC,t&0xffffffff)
            m.put32(e1.GRTC+4,t>>32)
            m.uc.mem_write(0x23020146,bytes([5,0,168,225,phase,seq]))
            m.setreg('r4',0x23020000)
            m.run(0x23003998)
            assert m.reg('pc')==0x230038ae
        return m.byte(HW+38),m.reg('r3')

def regression(im):
    _,old=recipe226.build()
    for base in [1000,2**32-100]:
        for a,z,d,expected in [(0,124,624,2),(124,0,376,2),(124,0,500,0),(0,124,500,0)]:
            assert ack_case(old,base,a,z,d)[0]!=expected
            assert ack_case(im,base,a,z,d)==(expected,168)
        for a,z,gap in itertools.product([0,61,124],[0,61,124],[379,380,500,620,621]):
            assert ack_case(im,base,a,z,gap+z-a)==(2 if 380<=gap<=620 else 0,168)
    for fps,reg in itertools.product(range(13),[(6,83),(6,98),(7,66)]):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            replay=[]
            m.stub(0xe07f348,effect=lambda c: replay.append(True) or 1)
            fs=m.fake_sensor
            read=fs.rd
            fs.rd=lambda r: read(r)^int((fs.bank,r)==reg)
            assert call(m,setpkt8([2,fps]))[0]==160
            assert call(m,setpkt(0x7f5a))[0]==163 and replay==[True] and not m.byte(HW)
    for ticks,div in [(4,1),(8,2),(1,8)]:
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            m.uc.mem_write(M.TICKS,bytes([ticks]))
            m.uc.mem_write(M.DIVIDER,bytes([div]))
            assert call(m,setpkt(0x7f5a))[0]==163 and not m.fake_sensor.writes
    print('PASS 98 corrected ACK cases, 39 timing readback faults and 3 rate guards')

if __name__=='__main__':
    from pair import Image
    b,im=recipe227.build()
    assert Image(Path('W227.hex')).mem==im.mem
    assert Image(Path('W226.hex')).mem==recipe226.build()[1].mem
    regression(im)
    assert all(dict(exercise(recipe227.build)).values())
    sensor(im,0x227)
    for fn in (stock_apply,smooth_apply,combined_apply,smooth_fail): fn(b,im)
    clocks(im,Image(Path('previous/W222.hex')),clock320.MOUSE)
    test210.main(recipe227.build,'W227.hex','test227.json')
