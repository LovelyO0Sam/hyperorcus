
"""Reproduce W25 constant-quality false stop; prove W26 idle and motion exit.
Actual Thumb SPI and timer interrupt replay; no physical sensor access.
"""
from replay import *
from split_timer_replay import spi,rx
def frame(m,st,fn,mode,i,quality,active,step=0,bits=6):
    ref(m,st,fn,1 if mode%2 else 3,i+1)
    times=[(46,48,2),(50,52,2),(91,92,1),(96,104,8),(106,0,0)]
    if mode>=13:times=times[:2]+[(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0)]+times[2:]
    for t,e,n in times:
        lv={56:bits>>2,74:(bits>>1)&1,84:bits&1,91:0,106:1}.get(t,0)
        m.put32(0x5f93800c,lv<<8)
        trigger(m,fn['irq'],st,t)
        if n==8:
            st['now']=e;m.put32(spi+0x70c,8);m.put32(spi+0x744,8)
            m.uc.mem_write(rx+4,bytes([0x84 if active else 4,0xb7,step,0,0,0,quality,0]))
            m.put32(spi+0x108,1);m.run(0xe06d7a0)
        elif n:complete(m,st,e,n)
    if not m.byte(FLAG+16):
        st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
def check(candidate):
    _,im,fn,_=candidate;idle=0;resumed=0;flagged=0
    for mode in (11,12,13,14,15,16):
     for surface in (95,100,255):
      with Arm(im,layout=S.LAYOUT) as m:
       m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,mode)
       for i in range(128):
        frame(m,st,fn,mode,i,surface,False,bits=0 if i%2 else 7)
        assert not m.byte(FLAG+16) and m.byte(FLAG+37)==1,(mode,surface,i)
        assert m.byte(FLAG+91) in (0,25)
        idle+=1
       for i in range(8):
        frame(m,st,fn,mode,128+i,surface,True,step=1,bits=6)
        assert not m.byte(FLAG+16) and not m.byte(FLAG+37)
        resumed+=1
       stop(m,fn,sensor)
    # Keep recovery for an asserted motion bit, repeated quality, zero
    # displacement, and no progress. This is not proof of optical freeze.
    for mode in (15,16):
      with Arm(im,layout=S.LAYOUT) as m:
       m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,mode)
       for i in range(16):
        frame(m,st,fn,mode,i,100,True,step=0)
        if i<15:assert not m.byte(FLAG+16)
       assert m.byte(FLAG+16)
       m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
       assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
       flagged+=1
    return dict(stationary_frames=idle,resumed_motion_frames=resumed,asserted_motion_no_progress_restore=flagged,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))

