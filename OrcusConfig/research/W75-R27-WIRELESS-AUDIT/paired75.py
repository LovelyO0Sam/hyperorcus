"""Exercise actual W75 TX encoder -> exact installed R27 ACK -> W75 passive tap."""
from firmware75 import *
from verify75 import boot,words,req,send,RF
from pair import R,GRTC,SERVICE,DPPI,RADIO
from phase_rf_closedloop import NativeHarness,R_TIMER,PACKET,RX_STATE,RX_ACK,R_SEQ,M_SEQ
from replay import motion_packet,peripherals
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from itertools import product

def check_pair(b,im,rx):
    cases=0; tagged=0; stock=0
    h=NativeHarness(rx,im,R,S,Arm)
    try:
        d,m=h.d,h.m;boot(m,b);peripherals(d);d.uc.mem_map(GRTC&~4095,4096)
        d.uc.mem_write(0x23004443,b'\x80')
        d.put32(RADIO+0x500,9)
        for active,n in product((0,1),(1,2)):
            assert req(m,'rfarm' if active else 'rfstop')[0]==0xa0
            for t in (1000,1250,1500,1750,2000):
                for stamp in (t-125,t):
                    d.put32(GRTC,stamp);d.put32(GRTC+4,0);d.run(SERVICE,0,0,0x23021000,stamp//125)
                up=motion_packet(m,n)
                assert up[2]==(0xe2 if active else 2),up.hex()
                d.uc.mem_write(RX_STATE+0x109,up)
                d.put32(GRTC,t+64+(8 if n==2 else 0));d.put32(R_TIMER+0x554,24+(8 if n==2 else 0))
                d.setreg('r2',m.byte(M_SEQ)<<1);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1);d.run(h.start)
                ack=bytes(d.uc.mem_read(RX_ACK,7))
                if active:
                    assert ack[0]==6 and ack[2:7]==bytes([0xa8,0xde,48,(t//125)&255,0x5c]),ack.hex()
                    before=words(m);send(m,ack);after=words(m)
                    assert after[4]==0x13000|((t//125)&255)
                    assert after[6]==before[6] and after[3]==0
                    tagged+=1
                else:assert ack[0]==2 and ack[2]==0xa8;stock+=1
                cases+=1
        # Expired TX budget returns the untouched stock marker without changing normal motion.
        assert req(m,'rfarm')[0]==0xa0;m.put32(RF+24,1)
        assert motion_packet(m,1)[2]==0xe2 and words(m)[6]==0
        assert motion_packet(m,1)[2]==2 and words(m)[6]==0
        for addr,invalid in ((e1.TRANSPORT,0),(M.RADIO_STATE+1,0),(M.RADIO_STATE+2,0),(M.RADIO_STATE+0x186,4),(M.TICKS,4),(M.DIVIDER,2)):
            assert req(m,'rfarm')[0]==0xa0;orig=m.byte(addr);m.uc.mem_write(addr,bytes([invalid]))
            assert motion_packet(m,2)[2]==2 and words(m)[6]==8192
            m.uc.mem_write(addr,bytes([orig]));cases+=1
        return dict(native_paired_cases=cases,native_tagged_responses=tagged,native_stock_responses=stock,tx_budget_exhaustion_pass=True)
    finally:h.close()
