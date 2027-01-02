"""Verify the W249 ISR lift mask: a lift sample deferred through hw_deferred
must reach the producer with the lift bit cleared on every link and mode."""
import sys,struct,json
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB))
from test_gate248 import *
import phase_obs_firmware as e1

def main():
    b,im=B.build()
    out={}
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        cfg=bytearray(setpkt(0x7f58));cfg[14:19]=bytes([20,90,1,0,0])
        assert call(m,bytes(cfg))[0]==160
        assert call(m,setpkt(0x7f5a))[0]==160
        fed=[]
        def grab(c):
            fed.append(bytes(c.uc.mem_read(c.reg('r0'),6)).hex())
            return 0
        m.stub(0xe07ef18,effect=grab)
        # real ISR flow: feed a lift burst through the actual hw_isr snapshot
        # (move / lift / land), then run hw_deferred once (coalesced).
        def frame248(status,xy,service=False):
            assert m.byte(HW+1)==0 and m.u32(SPIM+0x73c)==tx
            m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,191,*xy))
            dynamic.end(m,b,7,service)
            if m.byte(HW+1)==0:return
            m.uc.mem_write(rx,bytes(2))
            dynamic.end(m,b,2,service)
        frame248(164,(5,-3));frame248(172,(0,0));frame248(164,(7,7))
        drain(m,b)
        out['deferred']=[p for p in fed]
        # every delivered sample byte0 must have bit3 clear (no raw lift)
        for p in fed:
            b0=int(p[0:2],16)
            assert not (b0&8), ('raw lift reached producer',p)
        out['pause']=m.byte(HW+106)
        stop(m)
    # probe the direct producer input with the real snapshot layout
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        cfg=bytearray(setpkt(0x7f58));cfg[14:19]=bytes([20,90,1,0,0])
        assert call(m,bytes(cfg))[0]==160
        assert call(m,setpkt(0x7f5a))[0]==160
        fed=[]
        def grab2(c):
            fed.append(bytes(c.uc.mem_read(c.reg('r0'),6)).hex())
            return 0
        m.stub(0xe07ef18,effect=grab2)
        burst=bytes([255,172,191,1,0,2,0,0])   # status=172 (lift), gate=191
        r3=struct.unpack('<I',burst[0:4])[0]
        r12=struct.unpack('<I',burst[4:8])[0]
        m.put32(HW+0x58,r3);m.put32(HW+0x5c,r12)
        m.uc.mem_write(HW+0x68,b'\1')
        m.run(b.symbols['hw_deferred'])
        out['direct_lift']=fed
        assert len(fed)==1
        sample=bytes.fromhex(fed[0])
        assert not (sample[0]&8), ('lift bit survived the ISR mask',fed[0])
        assert sample[1]==191 and struct.unpack('<hh',sample[2:6])==(1,2), fed[0]
        stop(m)
    print(json.dumps(out,indent=2))
    print('PASS ISR-deferred lift mask on W249')
if __name__=='__main__': main()
