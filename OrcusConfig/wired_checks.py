"""Instruction-level checks of the real patched Thumb entry/exit paths."""
from unicorn import UC_HOOK_MEM_WRITE
from superlamzu.emulation import Arm
from superlamzu.verify import patched_image, request
from . import mouse as M, sensor, wired as W


def verify(builder):
    with Arm(patched_image(builder),layout=sensor.LAYOUT) as c:
        return exercise(c,builder.symbols['orcus_queue_init'])


def exercise(c,init):
    T=M.TIMER
    S=M.STATE+128
    D=0x23022000
    SPIM=0x5F9A5000
    c.uc.mem_map(T,4096)
    c.uc.mem_map(SPIM,4096)
    c.put32(SPIM+0x52c,2)
    ram=bytearray(16)
    def nv(arm,write):
        if write:
            ram[:]=arm.uc.mem_read(arm.reg('r1'),16)
        else:
            arm.uc.mem_write(arm.reg('r1'),bytes(ram))
        return 0
    c.stub(M.NVM_READ,effect=lambda a:nv(a,False))
    c.stub(M.NVM_WRITE,effect=lambda a:nv(a,True))
    c.run(init,2)
    def x(*args,op=50):
        return request(c,0x16 if args else 0x96,(0,op,*args),target=M)
    assert x()==(0xa0,bytes([0,50])+bytes(W.SIZE))
    for val in (1,15,111,255):
        assert x(val)[0]==0xa2
    assert x(48,0)[0]==0xa2
    assert x(48)[1][2]==48
    c.uc.mem_write(M.STATE+4,(499).to_bytes(2,'little'))
    assert x(1,op=8)[1][2]==1
    c.run(init,2)
    assert x()[1][2]==48 and x(op=3)[1][3:5]==bytes([243,1])
    c.ends.update([W.USB+4,W.SPI+6,W.POST+4])
    counter=0
    def capture(uc,access,address,size,value,_):
        assert value==1
        c.put32(T+0x540+address-(T+0x40),counter)
    c.add_hook(UC_HOOK_MEM_WRITE,capture,begin=T+0x48,end=T+0x4c)
    def byte(a,v): c.uc.mem_write(a,bytes([v]))
    def usb(frame,phase):
        nonlocal counter
        counter=phase
        c.run(W.USB,66,77,D,frame)
        assert c.reg('r0')==66 and c.reg('r1')==77 and c.reg('r2')==D
        assert c.reg('r3')==frame and c.u32(D+0x368)==frame
    def sample(delta=6,post=9):
        nonlocal counter
        c.setreg('r8',0)
        c.setreg('r5',1)
        c.put32(SPIM,0)
        counter=delta
        c.run(W.SPI,1,2,3,SPIM)
        assert c.u32(SPIM)==1 and c.reg('r3')==SPIM
        counter=post
        c.run(W.POST)
        assert c.reg('r1')==M.TICKS and c.reg('r2')==M.TICKS+1
        assert c.reg('sp')==sensor.LAYOUT.stack
        return c.u32(T+0x540)
    byte(M.TIMER_READY,1)
    byte(M.DIVIDER,1)
    c.put32(T+0x200,1)
    runs=0
    peaks={}
    for ticks in (1,2,4,8):
        period=1000//ticks
        stock=period if ticks!=8 else 115
        byte(M.TICKS,ticks)
        c.uc.mem_write(M.STATE+44,stock.to_bytes(2,'little'))
        for lead in (16,48,80,110):
            for initial in (1,period//2,period-2):
                x(lead)
                c.put32(T+0x540,stock)
                sample()
                phase=initial
                previous=stock
                for step in range(90):
                    usb((step*8//ticks)&16383,phase)
                    interval=sample()
                    assert period-8<=interval<=period+7,(ticks,lead,step,phase,interval)
                    phase=(phase+period-previous)%period
                    previous=interval
                    if abs(phase-lead-6)<=1 and interval==period:break
                assert abs(phase-lead-6)<=1 and c.byte(S+1)==6,(ticks,lead,phase,c.byte(S+1))
                assert int.from_bytes(c.uc.mem_read(S+6,2),'little') in range(lead-1,lead+2)
                x(0)
                assert sample()==stock
                runs+=1
        x(48)
        sample()
        c.put32(T+0x540,period)
        for jitter in (-1,0,1)*16:
            usb(0,54+jitter)
            assert sample()==period and c.byte(S+1)==6
        for error in (-2,2):
            c.put32(T+0x540,period)
            usb(0,54+error)
            assert sample()==period+error
        x(64)
        sample()
        usb(0,30)
        sample()
        for _ in range(5):assert sample() in (period,stock)
        assert c.u32(T+0x540)==stock and c.byte(S+1)==1
        usb(0,90)
        assert sample(post=94)==stock and c.byte(S+1)==5
        usb(0,60)
        c.run(W.POST)
        assert c.byte(S+1)==3
        byte(M.native_lock.TRANSPORT,1)
        c.put32(T+0x540,stock)
        before=bytes(c.uc.mem_read(S+8,4))
        usb(0,81)
        assert sample()==stock and bytes(c.uc.mem_read(S+8,4))==before
        byte(M.native_lock.TRANSPORT,0)
        c.put32(T+0x200,2)
        assert sample()==stock
        c.put32(T+0x200,1)
        # Independent host and timer timelines. Vary handler latency, drop
        # reference frames, wrap both counters and the USB frame number.
        import random
        rng=random.Random(0x54a0+ticks)
        x(48)
        c.uc.mem_write(S+8,bytes.fromhex('fafffafffafffaff'))
        sample()
        now=0
        host=period//2
        frame=16376
        errors=[]

        for idx in range(190):
            delay=rng.randrange(5,8)
            gap=sample(delay,10)
            assert period-8<=gap<=period+7 or gap==stock
            # Lead in the simulation against the external reference, not
            # the firmware's own reported error. Exclude acquisition.
            if idx>=100:
                errors.append(abs((host-now-delay)%period-48))
            while host<now+gap:
                if idx not in (81,138):
                    usb(frame&16383,host-now)
                host+=period+rng.choice((0,0,0,1,-1))
                frame+=8//ticks
            now+=gap
        peaks[str(ticks)]=max(errors)
        assert max(errors)<=5,(ticks,max(errors),errors)
        assert c.u32(S+8)&65535<300
        assert c.byte(S+1) in (2,6)
        assert c.u32(T+0x540) in range(period-8,period+8)
        x(0)
        assert sample()==stock
    x(64)
    assert x()[1][26:30]==bytes([2,0,0xa5,0xf9])
    # Follow the original ISR frame unpack and the timer -> native report ->
    # selected driver -> six-byte motion DMA path, including our three hooks.
    c.ends.clear()
    c.ends.update([0x0E078378,W.POST+4])
    c.put32(0x2300d390,0x0e08a50e)
    c.put32(0x2300bb7c,0x23023000)
    c.put32(0x2300bb78,0x23023100)
    c.put32(0x2300df78,0)
    c.put32(0x2300df80,0)
    byte(0x2300f377,0xb7)
    byte(0x2300f378,0)
    byte(M.SENSOR_READY,1)
    byte(0x2300e1f1,0)
    byte(0x2300e714,0)
    assert c.u32(0x23006d04)==SPIM
    for fn in [0xe087d88,0xe080468,0xe08042a,0xe08046e,0xe08864a]:
        c.stub(fn,value=1)
    c.run(W.POST)  # first wired tick arms the microframe selector
    c.put32(T+0x540,125)
    c.put32(sensor.LAYOUT.stack+4,0x23024000)
    c.put32(sensor.LAYOUT.stack+8,D)
    c.put32(0x23024808,0x1abc00)
    c.setreg('r11',8)
    counter=70
    c.run(0xe07835c)
    assert c.u32(D+0x368)==0x1abc
    counter=6
    c.put32(SPIM,0)
    c.run(0xe06dcfc,0,0,0,T)
    assert c.u32(SPIM)==1 and c.u32(SPIM+0x740)==7
    assert c.byte(0x23023000)==0x16
    assert c.byte(S+1)==6 and c.u32(T+0x540)==125
    return dict(ideal_cases=runs, simulated_peak_error_us=peaks, native_motion_dma=True)

