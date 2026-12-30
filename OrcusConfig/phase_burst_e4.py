"""E4 wired P0.08 burst, linked into the real ZERO feature GET handler."""
import struct
import phase_obs_firmware as base

MAGIC = 0xda
SCHEMA = 4
REPLY_LENGTH = 42
RELEASE = 'ZERO-MOTION-OBS-E4'
ACTIVE = [x.replace('inactive','fail') for x in base.SAMPLE[base.SAMPLE.index('active:'):base.SAMPLE.index('inactive:')] if x!='movs r0,#1'] + ['.ltorg']
ACTIVE[3:4] = ['cmp r1,#0','bne fail']
# Each byte: elapsed low-counter ticks since prior timestamp, plus level.
# Stage on stack. Reject stalled/invalid counters or long preemptions.
SAMPLE = [
    'push {r4,lr}', 'sub sp,#32', 'bl active',
    f'ldr r6,={base.GPIO:#x}', f'ldr r7,={base.GRTC:#x}',
    'ldr r0,[r6,#0xa0]', 'lsls r0,r0,#30','bne fail',
    'mov r5,sp', 'add.w r12,sp,#32', 'mov.w r1,#4096',
    'ldrd r0,r3,[r7]','lsrs r3,r3,#30','bne fail',
    'wait:', 'subs r1,#1','beq fail',
    'ldrd r2,r3,[r7]','lsrs r3,r3,#30','bne fail',
    'subs r3,r2,r0','cmp r3,#5','blo wait','cmp r3,#15','bhi fail',
    'mov r0,r2','ldr r2,[r6,#12]','lsrs r2,r2,#9',
    'adcs r3,r3','strb r3,[r5],#1','cmp r5,r12','bne wait',
    'bl active',
    'add.w r5,r4,#16','pop {r0-r3}','stmia r5!,{r0-r3}',
    'pop {r0-r3}','stmia r5!,{r0-r3}',
    'movs r0,#4','strh r0,[r4,#14]','movs r0,#42','pop {r4,pc}',
    'fail:','add sp,#32','movs r0,#0','pop {r4,pc}', *ACTIVE,
]


def packet(nonce):
    return base.packet(nonce=nonce,magic=MAGIC)


def parse_payload(data,nonce):
    if (not nonce or len(data)!=REPLY_LENGTH or
            data[:10]!=bytes([0,base.OP])+struct.pack('<IHH',nonce,MAGIC,SCHEMA)):
        raise ValueError('wrong E4 response')
    times, levels = [], []
    tick = 0
    for b in data[10:]:
        delta = b >> 1
        if not 5 <= delta <= 15:
            raise ValueError('invalid sample gap')
        tick += delta
        times.append(tick)
        levels.append(b & 1)
    return dict(ticks_before_gpio=times,levels=levels,
                observed_changes=sum(x!=y for x,y in zip(levels,levels[1:])),
                frame_clock_verified=False)


def build_verified():
    if not __debug__:
        raise RuntimeError('assertions required')
    saved = base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment
    try:
        base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment = SAMPLE,MAGIC,RELEASE,verify
        return base.build_verified()
    finally:
        base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment = saved


def verify(im,info,*,diagnostics=False,spi=False):
    import phase_burst_e4 as protocol
    if diagnostics:
        import phase_burst_e5 as protocol
    if spi:
        import phase_burst_e6 as protocol
    size = 24 if spi else 32
    end = 6+protocol.REPLY_LENGTH
    packet,parse_payload,MAGIC = protocol.packet,protocol.parse_payload,protocol.MAGIC
    interval = 3 if diagnostics else 5
    from ORCUS import sensor,mouse as M
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
    import itertools
    cases = 0
    with Arm(im,layout=sensor.LAYOUT) as a:
        for addr in (base.GPIO,base.GRTC&~4095):
            a.uc.mem_map(addr,4096)
        reads,writes,stack = [],[],[]
        def read(u,access,p,z,v,d):
            reads.append(p)
            if p == base.GRTC:
                tick,flags = next(clock)
                u.mem_write(p,struct.pack('<II',tick&0xffffffff,flags|(tick>>32)))
            elif p == base.GPIO+12:
                u.mem_write(p,struct.pack('<I',0xfffffeff|(next(signal)<<8)))
                if spi:
                    u.mem_write(M.STATE+138,bytes([(254+reads.count(base.GPIO+12)//5)&255]))
                if change:
                    u.mem_write(change,bytes([int(change==base.TRANSPORT)]))
        a.add_hook(UC_HOOK_MEM_READ,read,begin=0x40000000,end=0x5fffffff)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z)))
        a.add_hook(UC_HOOK_CODE,lambda u,p,z,d:stack.append(a.reg('sp')))
        clock = signal = change = None

        def run(q,ok=False,*,start=0,step=5,cnf=0,mode=(0,1,1),bad=-1,mid=None,pattern=0x55555555):
            nonlocal cases,clock,signal,change
            clock = ((start+i*step,base.FLAGS if i==bad else 0) for i in range(4100))
            levels = [(pattern>>i)&1 for i in range(size)]
            signal = iter(levels)
            change = mid
            for p,value in zip((base.TRANSPORT,base.TIMER_READY,base.SENSOR_READY),mode):
                a.uc.mem_write(p,bytes([value]))
            a.put32(base.GPIO+0xa0,cnf)
            a.uc.mem_write(base.PACKET,q)
            a.uc.mem_write(M.STATE+M.STATE_BYTES,b'\xa5'*15)
            reads.clear()
            writes.clear()
            a.run(M.GROUP1,count=60000)
            out = bytes(a.uc.mem_read(base.PACKET,64))
            assert out[0]==(0xa0 if ok or (diagnostics and q==packet(1)) else 0xa2),(cases,out.hex())
            assert all(base.PACKET<=p and p+z<=base.PACKET+64 or
                       sensor.LAYOUT.stack-64<=p and p+z<=sensor.LAYOUT.stack for p,z in writes),writes
            assert set(reads)<={base.GPIO+0xa0,base.GPIO+12,base.GRTC,base.GRTC+4}
            assert a.reg('sp')==sensor.LAYOUT.stack
            assert not a.uc.reg_read(UC_ARM_REG_BASEPRI) and not a.uc.reg_read(UC_ARM_REG_PRIMASK)
            assert bytes(a.uc.mem_read(M.STATE+M.STATE_BYTES,15))==b'\xa5'*15
            if ok:
                assert out[3]==end-6 and out[end:]==q[end:]
                obs = parse_payload(out[6:end],int.from_bytes(q[8:12],'little'))
                assert obs['levels']==levels and reads.count(base.GPIO+12)==size
                if spi:
                    assert obs['spi_low']==[(254+i//5)&255 for i in range(1,size+1)]
                    assert sum(obs['spi_deltas'])==4 and not obs['ambiguous']
                assert obs['ticks_before_gpio']==[i*((interval+step-1)//step)*step for i in range(1,size+1)]
            elif diagnostics and q==packet(1):
                assert out[3]==10 and out[end:]==q[end:]
                status=parse_payload(out[6:16],1)
                expected = 'initial_state' if mode!=(0,1,1) else 'pin_config' if cnf else 'final_state' if mid else 'clock_or_gap'
                assert status['reason']==expected and status['collected']==reads.count(base.GPIO+12)
            else:
                assert out[1:]==q[1:]
            cases+=1
            return list(reads)
        for step,pattern in itertools.product((1,3,5,15),(0,0xffffffff,0x55555555,0x12345678)):
            run(packet(0x456789ab),True,start=0xfffffffa,step=step,pattern=pattern)
        for q in (packet(0),base.packet(),base.packet(magic=MAGIC,target=1),
                  base.packet(magic=MAGIC,profile=1),base.packet(magic=MAGIC,length=2),
                  base.packet(magic=MAGIC,command=0x16)):
            assert not run(q)
        for mode in ((1,1,1),(2,1,1),(0,0,1),(0,1,0)):
            assert not run(packet(1),mode=mode)
        for bad in (0,1,16,size):
            run(packet(1),bad=bad)
        for mid in (base.TRANSPORT,base.TIMER_READY,base.SENSOR_READY):
            run(packet(1),mid=mid)
        for cnf in (1,2,3):
            assert run(packet(1),cnf=cnf)==[base.GPIO+0xa0]
        run(packet(1),step=128 if diagnostics else 16)
        if diagnostics:
            for gap in (16,64,127):
                run(packet(2),True,step=gap)
        assert run(packet(1),step=0).count(base.GRTC)==4096
        run(packet(2),True)
        assert cases==(42 if diagnostics else 39)
        return dict(cases=cases,zero_mmio_writes=True,ram_tail_unchanged=True,
                    direct_max_stack_bytes=sensor.LAYOUT.stack-min(stack),
                    frame_clock_verified=False,watchdog_verified=True)


if __name__=='__main__':
    print(build_verified()[2]['checks'])
