"""Read-only static/Thumb RF ownership regression for combined candidates.

No real radio, device, pending producer or protocol modifications. A modeled
peer/RF loss schedule exercises existing ACK builder, queue pop/put and mouse
acceptance/sequence code. Native dormant AA bug is intentionally NOT enabled.
"""
from phase_rf_closedloop import NativeHarness, RX_STATE, R_SEQ, RX_ACK, M_SEQ, QUEUE, PACKET, CORRECTION, PENDING
from phase_stock_probe import mapped
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parent


def ordinary(image_rx,image_mouse,receiver,sensor,Arm):
    results=[]
    for rate in (16,32,64,128):
        for epoch in (0,1):
            h=NativeHarness(image_rx,image_mouse,receiver,sensor,Arm)
            try:
                d,m=h.d,h.m
                d.run(0x230029ac,rate)
                d.run(0xe0b494c,1) # native reset queue(id=1)
                d.uc.mem_write(R_SEQ,bytes([epoch,0]))
                m.uc.mem_write(M_SEQ,bytes([epoch]))
                d.uc.mem_write(PENDING,b"\0")
                m.stub(mapped(0xe08d7b0,sensor.COPIES),value=0) # modeled ordinary acceptance
                enqueue=mapped(0xe0c5a30,receiver.LAYOUT.copies)
                items=[bytes([0x20+(i%16),i,1,2,3]) for i in range(25)]
                for item in items:
                    d.uc.mem_write(PACKET,item)
                    assert d.run(enqueue,1,PACKET,len(item))==1
                assert d.byte(QUEUE)==1 and d.byte(QUEUE+1)==0
                d.uc.mem_write(PACKET,b"\x32\x01\x02\x03\x04")
                assert d.run(enqueue,1,PACKET,5)==0
                received=[]
                def exchange(deliver,peer=None):
                    expect=m.byte(M_SEQ)
                    d.setreg("r2",(expect if peer is None else peer)<<1)
                    d.setreg("r4",RX_STATE);d.setreg("r5",0);d.setreg("r8",0x23004447)
                    d.run(h.start)
                    packet=bytes(d.uc.mem_read(RX_ACK,7))
                    if deliver:
                        m.uc.mem_write(PACKET+0x147,packet[1:])
                        m.setreg("r4",PACKET);m.run(h.apply)
                        if m.byte(M_SEQ)!=expect:
                            assert packet[0]==6 and packet[2] not in (0xa8,0xaa)
                            # Native mouse stores received ordinary ACK bytes.
                            assert bytes(m.uc.mem_read(0x23007c28,4))==packet[2:6]
                            received.append(packet[2:7])
                    return packet
                for i in range(25):
                    expect=m.byte(M_SEQ)
                    old_index=d.byte(QUEUE+3)
                    # A dropped ACK followed by retry, then delayed peer
                    # confirmation (duplicate delivery must not acknowledge twice).
                    packet=exchange(False)
                    assert packet[2:7]==items[i] and m.byte(M_SEQ)==expect
                    assert exchange(True)==packet
                    assert m.byte(M_SEQ)==expect^1
                    assert exchange(True,peer=expect)==packet
                    assert m.byte(M_SEQ)==expect^1
                    if i>0:assert d.byte(QUEUE+3)==(old_index+1)%25
                assert received==items
                empty=exchange(True)
                assert d.byte(QUEUE+1)==1 and d.byte(QUEUE+3)==0 and empty[0]==2 and empty[2]==0xa8
                prev=m.byte(M_SEQ);assert exchange(True)==empty and m.byte(M_SEQ)==prev

                # A real native reconnect wrapper resets both sequence bytes
                # and all queue indexes. Radio disabling and state probe are
                # stubbed here, not a claim of complete hardware reconnection.
                d.stub(0xe0b17a8,value=1);d.stub(0x2300229c,value=0)
                d.uc.mem_write(R_SEQ,b"\x01\x01")
                d.uc.mem_write(CORRECTION,b"\x05\x01")
                assert d.run(0xe0b1e50)==1
                assert bytes(d.uc.mem_read(R_SEQ,2))==b"\0\0"
                assert bytes(d.uc.mem_read(QUEUE,5))==b"\0\x01\0\0\x19"
                # The wrapper (not the stubbed hardware stop function) does
                # not clear pending. Do not treat this as a full device epoch.
                assert d.byte(PENDING)==1
                d.uc.mem_write(PENDING,b"\0")
                m.uc.mem_write(M_SEQ,b"\0")
                d.uc.mem_write(PACKET,b"\x31\x02\x03\x04\x05")
                assert d.run(enqueue,1,PACKET,5)==1
                assert exchange(True)[2:7]==b"\x31\x02\x03\x04\x05"
                assert exchange(True)[2]==0xa8 and d.byte(QUEUE+1)==1
                results.append(dict(rate=rate,epoch=epoch,ordinary_received=26,drops=25,
                    duplicate_retries=25,wrap_confirmed=True,reset_wrapper_tested=True,
                    wrapper_clears_pending=False,full_hardware_reconnect=False))
            finally:h.close()
    return results


def compare(base_rx,base_mouse,candidate_rx,candidate_mouse,receiver,sensor,Arm):
    old=ordinary(base_rx,base_mouse,receiver,sensor,Arm)
    new=ordinary(candidate_rx,candidate_mouse,receiver,sensor,Arm)
    assert old==new
    return dict(scenarios=len(new),ordinary_acks=sum(x["ordinary_received"] for x in new),
         dropped_acks=sum(x["drops"] for x in new),duplicate_retries=sum(x["duplicate_retries"] for x in new),
         native_queue_wrap_and_reset_same=True,aa_sender_ownership_not_implemented=True,
         hardware_measured=False,details=new)


if __name__=="__main__":
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import build,receiver,sensor
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    im={r:Image(build.OUTPUT/build.FILENAMES[r]) for r in ("receiver_cpurad","mouse")}
    print(json.dumps(ordinary(im["receiver_cpurad"],im["mouse"],receiver,sensor,Arm),indent=2))

