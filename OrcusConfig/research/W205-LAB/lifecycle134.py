"""W108-family fixture based on project phase_spi_tx_init_candidate.lifecycle."""
from phase_spi_tx_init_candidate import *
import phase_motion_queue_candidate as q
def lifecycle(im):
    rows=[]
    with Arm(im,layout=S.LAYOUT) as c:
        setup(c,init=True)
        trace=[];events=[]
        c.add_hook(UC_HOOK_CODE,lambda u,pc,n,d:trace.append(pc))
        # Physical GPIO mode/IRQ notification stubs; all native initialization
        # instructions, pointer assignment and semaphore accesses are real.
        c.stub(0xe075858,value=0);c.stub(0xe075398,value=0);c.stub(0xe07d750,value=0)
        c.stub(0xe087d88,value=0)
        conf=0x23022100
        c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1)
        c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1)
        q.init(c,(4,8))
        c.ends.add(0xe07ef86)
        c.stub(motion.NATIVE_CALLBACK,effect=lambda a:events.append(('thread',bytes(a.uc.mem_read(a.reg('r0'),6)),a.byte(0x2300e1f1))) or 0)
        c.stub(0xe07eeb4,value=0)
        c.uc.mem_write(0x2300f382,b'\x01')
        for rate,trans,direct,ms in itertools.product((1,2,4,8),(0,1),(0,1),(0,1)):
            # Real native init sets the aligned static buffer even if prior
            # pointer data is dirty. Repeat it on each lifecycle fixture.
            c.put32(0x2300bb7c,0x12345679);c.put32(0x2300bb78,0x87654321)
            c.put32(0x2300bb80,0);c.put32(0x2300bb84,0)
            c.uc.mem_write(0x2300e1f1,b'\0');c.uc.mem_write(spi,bytes(4096))
            assert c.run(0xe06d820)==1
            assert c.u32(0x2300bb7c)==tx and c.u32(0x2300bb78)==rx
            assert c.u32(0x2300bb80)==c.u32(0x2300bb84)==1
            c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(motion.TRANSPORT,bytes([trans]))
            c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]));c.uc.mem_write(0x2300f37f,bytes([ms]))
            c.uc.mem_write(0x2300f377,b'\xb7\0')
            c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
            states=[]
            for i in range(3):
                c.uc.mem_write(tx-4,b'\xdd'*48);events.clear();trace.clear()
                # Native motion callback dispatch invokes the actual launch.
                c.run(0xe07efbc)
                assert c.byte(0x2300e1f1)==1 and c.u32(spi+0x740)==7 and c.u32(spi+0x708)==7
                assert bytes(c.uc.mem_read(tx,7))==b'\x16'+bytes(6)
                # A second attempt and spurious IRQ cannot replace the active
                # record before the actual modeled END event.
                assert c.run(0xe06dc34,0x16,6)==0
                c.put32(spi+0x108,0);c.run(0xe06d7a0)
                assert c.byte(0x2300e1f1)==1 and not events
                c.uc.mem_write(rx,bytes([0xab,0x88,i,1,0x80,0xff,0x7f]))
                c.put32(spi+0x70c,7);c.put32(spi+0x744,7);c.put32(spi+0x108,1);c.run(0xe06d7a0)
                # W108 descends from stock. Direct policy introduced in a different W5-based branch is absent.
                assert not events and c.u32(q.Q+32)==1
                c.run(q.THREAD)
                assert not c.u32(q.Q+32)
                want='thread'
                assert events==[(want,bytes([1,1,1,0x80,0xff,0x7f]),0)]
                assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
                c.run(0xe06d7a0);assert len(events)==1
                states.append((tuple(events),bytes(c.uc.mem_read(tx-4,48)),bytes(c.uc.mem_read(spi,4096))))
                # Decoder's second burst byte changes the status; set a
                # documented accepted value for the next simulated sample.
                c.uc.mem_write(0x2300f377,b'\xb7\0')
            rows.append(states)
    return rows
