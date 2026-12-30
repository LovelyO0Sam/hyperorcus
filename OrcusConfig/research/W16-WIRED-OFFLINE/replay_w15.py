from pathlib import Path
import sys, io, zipfile, hashlib, itertools, json
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
import phase_hid_pair as w7, phase_transport_w8 as w8, phase_timing_w9 as w9
import phase_timing_w10 as w10, phase_slot_w11 as w11, phase_queue_w12 as w12
import phase_dispatch_w13 as w13, phase_handoff_w14 as w14, phase_bridge_w15 as w15
from phase_spi_tx_init_candidate import Image,Arm,setup,S,motion,spi,rx,tx,M
from unicorn import UC_HOOK_MEM_READ
def load_baseline():
    with zipfile.ZipFile(ROOT/'measurements/W6-R5-offline.zip') as z:
        h=z.read('W6-mouse-lab.hex')
    assert hashlib.sha256(h).hexdigest()=='0da0cda2bad6f3524c53c8d7b1c07732a423ba952d5d0423d6011a747b017298'
    # Let the project's own Intel HEX validator parse an in-memory unencrypted file.
    with patch.object(Path,'read_text',return_value=h.decode('ascii')):
        im=Image(Path('in-memory-W6.hex'))
    im,_=w7.patch(im,w7.hid.SPECS['mouse'])
    for f in (w8.mouse,w9.mouse,w10.mouse,w11.mouse,lambda i:w12.candidate(i,True),w13.mouse,w14.mouse,w15.mouse):
        im=f(im)
    digest=w7.hid.hash_image(im,w7.T.IMAGES['mouse'])
    assert digest=='70fc15529d453975072b071d9c0c8763e9f1cdbb091cd375b1e372c609e4cfe2'
    return im

def replay(im):
    cases=0
    read_offsets=set()
    for n,direct,ms,status,tail in itertools.product((6,8),(False,True),(False,True),(0xb7,0xbf),(b'\x00\x00',b'\x20\xcf',b'\xff\xff')):
        with Arm(im,layout=S.LAYOUT) as c:
            setup(c,init=True)
            for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
            conf=0x23022100
            c.put32(0x2300d390,conf); c.put32(conf+0x47,0xe07eee1)
            c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1)
            c.put32(motion.QUEUE,0x2300b808); c.put32(motion.QUEUE+32,0)
            assert c.run(0xe06d820)==1
            events=[]
            c.stub(motion.NATIVE_CALLBACK,effect=lambda a:events.append(('direct',bytes(a.uc.mem_read(a.reg('r0'),6)))) or 0)
            c.stub(0xe087d84,effect=lambda a:events.append(('thread',bytes(a.uc.mem_read(0x2300e04e,6)))) or 0)
            c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.TICKS,b'\x01')
            c.uc.mem_write(motion.TRANSPORT,b'\x01')
            c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0])); c.uc.mem_write(0x2300f37f,bytes([ms]))
            c.uc.mem_write(0x2300f377,bytes([status,0]))
            c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
            for turn in range(2):
                assert c.run(0xe06dc34,0x16,n)==1
                assert c.u32(spi+0x740)==c.u32(spi+0x708)==n+1
                assert bytes(c.uc.mem_read(tx,n+1))==b'\x16'+bytes(n)
                assert c.run(0xe06dc34,0x16,n)==0
                c.put32(spi+0x108,0); c.run(0xe06d7a0)
                assert c.byte(0x2300e1f1)==1 and len(events)==turn
                xy=(b'\x01\x80\xff\x7f',b'\x91\x01\x6a\xff')[turn]
                raw=b'\xab\x88'+bytes([status])+xy+tail
                c.uc.mem_write(rx,raw[:n+1])
                offsets=set()
                def on_read(u,_access,p,size,v,_data):
                    offsets.update(a-rx for a in range(max(rx,p),min(rx+16,p+size)))
                handle=c.uc.hook_add(UC_HOOK_MEM_READ,on_read)
                c.put32(spi+0x108,1);c.run(0xe06d7a0)
                c.uc.hook_del(handle)
                if n==8:
                    assert offsets==set(range(1,7)),offsets
                    read_offsets.update(offsets)
                assert events[-1]==('direct' if direct else 'thread',b'\x01\x01'+xy),events
                assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
                c.run(0xe06d7a0);assert len(events)==turn+1
            cases+=1
    return dict(fixtures=cases,completed_transfers=cases*2,read_offsets_in_nine_byte_rx=sorted(read_offsets),actual_sensor_io=False)
if __name__=='__main__':
    print(json.dumps(replay(load_baseline()),indent=2))
