"""W250 gate stall watchdog: sustained total sensor silence disarms the gate
so the cursor always returns without a power cycle; live polling (motion or
idle 36-status ENDs) keeps the streak at zero and never trips it."""
import struct
from test_gate250 import *
from test240 import end, drain


def stall_ticks(m,b,n):
    # TIMER130 service ticks without any sensor END: HW+4 stays put so
    # stall208 takes the stall path (one recovery event per 16 ticks), and
    # HW+33 is re-cleared each tick so the STOP-handshake pending branch
    # does not bypass the fallback.
    deferred=b.symbols['hw_deferred']
    for _ in range(n):
        m.uc.mem_write(HW+33,bytes([0]))
        m.put32(SPIM+0x108,1)
        m.run(deferred)


def fire_case(b,im,radio):
    with Arm(im,layout=S.LAYOUT) as m:
        m.stub(0xe07ef18,value=0)
        start(m,radio,124,90,1)
        assert m.byte(HW+125)&0x80 and m.u32(HW+116)==0
        deadzone=m.byte(HW+125)&0x7f
        gate_cycle(m,b,164,xy=(1,0))
        assert m.byte(HW)==3
        # ~2 s of total sensor silence at the TIMER130 rate: 1024 recovery
        # events x 16 ticks each. Event 1024 fires the fallback.
        stall_ticks(m,b,16*1024+32)
        assert not (m.byte(HW+125)&0x80), 'gate must be disarmed after sustained stall'
        assert m.byte(HW+125)&0x7f==deadzone, 'deadzone bits must be preserved'
        assert m.u32(HW+116)>=1024
        # Service the pending END left by the stall; the decode pipeline
        # keeps consuming samples (HW+0x34 advances per END) and the very
        # first END clears the streak. With bit7 clear the per-poll 07:40
        # pause writes stop, so the sensor is polled every cycle again.
        m.put32(SPIM+0x108,0)
        m.run(b.symbols['hw_isr'])
        d0=m.u32(HW+0x34)
        m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,3,-2))
        end(m,b,7); drain(m,b)
        assert m.u32(HW+0x34)==d0+1, 'decode pipeline must consume samples after fallback'
        assert m.u32(HW+116)==0, 'first END clears the streak'
        # Re-APPLY re-engages gate deliberately (stop -> SET -> arm, the
        # driver APPLY sequence; SET8 requires the idle state).
        assert call(m,setpkt(0x7f59))[0]==160
        if radio:
            assert remote(m,8,True,bytes([128|124,90,1|8,0,0]),16)[0]==160
            assert remote(m,10,True)[0]==160
        else:
            cfg=bytearray(setpkt(0x7f58))
            cfg[14:19]=bytes([128|124,90,1|8,0,0])
            assert call(m,bytes(cfg))[0]==160
            assert call(m,setpkt(0x7f5a))[0]==160
        assert m.byte(HW+125)&0x80
        stop(m)
    return 1


def live_case(b,im,radio):
    # Gate armed with live polling: bursts of TIMER ticks between polls never
    # accumulate because every poll (motion or idle) clears the streak.
    with Arm(im,layout=S.LAYOUT) as m:
        m.stub(0xe07ef18,value=0)
        start(m,radio,124,90,1)
        for _ in range(64):
            gate_cycle(m,b,164,xy=(2,0))
            stall_ticks(m,b,12)
            assert m.u32(HW+116)==0, 'live polling must keep the streak at zero'
            assert m.byte(HW+125)&0x80
        stop(m)
    return 1


def adaptive_case(b,im,radio):
    # Adaptive arming (U >= 128 encoding) is covered by the same fallback.
    with Arm(im,layout=S.LAYOUT) as m:
        m.stub(0xe07ef18,value=0)
        start(m,radio,124,128|90,1)
        assert m.byte(HW+125)&0x80
        cycle(m,b,164,xy=(1,0))
        assert m.byte(HW)==3
        stall_ticks(m,b,16*1024+32)
        assert not (m.byte(HW+125)&0x80), 'adaptive gate must also disarm'
        stop(m)
    return 1


def continuous_case(b,im):
    # Continuous mode never arms the gate: the watchdog stays inert even
    # across long silences and the cursor keeps working.
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        m.stub(0xe07ef18,value=0)
        assert call(m,setpkt(0x7f5a))[0]==160
        frame(m,b,164,xy=(1,0))
        assert not (m.byte(HW+125)&0x80)
        stall_ticks(m,b,16*1024+32)
        assert not (m.byte(HW+125)&0x80) and m.u32(HW+116)>=1024
        # Driver-style recovery: stop wipes the stuck pipeline state and the
        # re-arm reprograms DMA/TIMER, after which delivery is fully alive.
        m.put32(SPIM+0x108,0)
        assert call(m,setpkt(0x7f59))[0]==160
        assert call(m,setpkt(0x7f5a))[0]==160
        assert frame(m,b,164,xy=(1,0)) is not None
    return 1


def main():
    b,im=B.build()
    cases=0
    for radio in (0,1):
        cases+=fire_case(b,im,radio)
        cases+=live_case(b,im,radio)
        cases+=adaptive_case(b,im,radio)
    cases+=continuous_case(b,im)
    print(f'PASS {cases} gate watchdog cases (fire/live/adaptive/continuous)')
    return cases


if __name__=='__main__':main()
