"""ORCUS MCU dual-core timing thought experiment. No physical IO.

Pure parameter model, optional actual W4 Thumb path with synthetic MMIO.
No peripheral reassignment, shared-memory allocation, IPC command, new device
protocol, hardware configuration, firmware generation or updater invocation.
All IPC/jitter values are hypothetical, not measurements.
"""
import argparse,itertools,json,math
from fractions import Fraction as F

RAD_MHZ=256
APP_MHZ_MAX=320
SPI_MBIT=8
BURST_BYTES=7
WIRE_US=F(BURST_BYTES*8,SPI_MBIT)
PATHS={'thread':{'start':93,'end':97},'direct':{'start':93,'end':131}}
PERIODS=(125,250,500,1000)

def core_time(cycles,freq):
    return F(cycles,freq)

def scenario(path,period,lead,ipc_each,jrad=0,japp=0,offload='all'):
    """Ideal single-cycle instruction comparison, not real time.

    The modeled lead is relative to a future report deadline, not evidence
    of where the sampling/event occurs on the physical device. Additional
    worker, radio, USB, interrupt arbitration, synchronization and memory
    waits omitted; add to the caller's hypothetical extra/jitter terms.
    """
    if path not in PATHS or period not in PERIODS or not 0<lead<period:
        raise ValueError('invalid hypothetical report period/lead')
    if offload not in ('all','end'):raise ValueError('invalid offload')
    if min(ipc_each,jrad,japp)<0:raise ValueError('negative overhead')
    s,e=PATHS[path]['start'],PATHS[path]['end'];n=s+e
    moved=n if offload=='all' else e
    stay=n-moved
    baseline=WIRE_US+core_time(n,RAD_MHZ)+F(jrad)
    split=WIRE_US+core_time(stay,RAD_MHZ)+core_time(moved,APP_MHZ_MAX)+2*F(ipc_each)+F(japp)
    def missed(t):
        return max(0,math.ceil((t-lead)/period))
    return dict(path=path,period_us=period,lead_us=lead,offload=offload,ipc_one_way_assumed_us=float(ipc_each),
                radio_jitter_assumed_us=float(jrad),app_jitter_assumed_us=float(japp),
                optimistic_single_ready_us=float(baseline),optimistic_split_ready_us=float(split),
                split_minus_single_us=float(split-baseline),single_periods_missed=missed(baseline),split_periods_missed=missed(split),
                break_even_ipc_sum_us=float(core_time(moved,RAD_MHZ)-core_time(moved,APP_MHZ_MAX)+F(jrad)-F(japp)),
                measured=False)

def native_fixture():
    # Count the actual native SPI start and END->post boundary instructions on
    # the unchanged W4 image. External service callbacks are explicit stubs.
    from phase_receiver_record_init_candidate import baselines
    from ORCUS import sensor as S,mouse as M,motion
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_CODE
    _,im,_,_=baselines()
    spi=0x5f9a5000;rx=0x23022000;tx=rx+0x80;conf=0x23022100
    cases=[]
    with Arm(im,layout=S.LAYOUT) as c:
        c.uc.mem_map(spi,4096)
        c.put32(0x23006d04,spi);c.put32(0x2300bb78,rx);c.put32(0x2300bb7c,tx)
        c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1)
        c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1)
        c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
        c.uc.mem_write(0x2300f382,b'\x01')
        trace=[];events=[]
        c.add_hook(UC_HOOK_CODE,lambda u,a,n,d:trace.append(a))
        for a,v in ((0xe080468,1),(0xe08042a,0),(0xe08046e,0),(0xe080412,0),(0xe075858,0),
                    (0xe075398,0),(0xe07d750,0),(0xe087d88,0)):c.stub(a,value=v)
        c.stub(motion.NATIVE_CALLBACK,effect=lambda a:events.append(('direct',bytes(a.uc.mem_read(a.reg('r0'),6)))) or 0)
        c.stub(0xe087d84,effect=lambda a:events.append(('thread',bytes(a.uc.mem_read(0x2300e04e,6)))) or 0)
        for rate,mode in itertools.product((1,2,4,8),((0,0),(1,0),(1,1))):
            trans,direct=mode;label='direct' if trans and direct else 'thread'
            c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(motion.TRANSPORT,bytes([trans]))
            c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]))
            c.uc.mem_write(0x2300e1f1,b'\0');trace.clear();events.clear()
            assert c.run(0xe06dc34,0x16,6)==1
            assert c.u32(spi+0x740)==c.u32(spi+0x708)==7 and c.u32(spi)==1
            s=len(trace)
            c.uc.mem_write(rx,b'\xab\x88\xa5\x01\x80\xff\x7f')
            c.put32(spi+0x108,1);trace.clear();c.run(0xe06d7a0)
            assert c.byte(0x2300e1f1)==0 and c.u32(spi+0x108)==0
            assert events==[(label,bytes([1,1,1,0x80,0xff,0x7f]))]
            assert dict(start=s,end=len(trace))==PATHS[label]
            cases.append(dict(rate_khz=rate,transport=trans,path=label,start_instructions=s,end_instructions=len(trace)))
    return cases

def self_checks():
    assert WIRE_US==7
    base=scenario('direct',125,16,F(0))
    assert abs(base['break_even_ipc_sum_us']-0.175)<1e-12
    e=scenario('direct',125,16,F(1,2),offload='end')
    assert abs(e['break_even_ipc_sum_us']-131/1280)<1e-12 and e['split_minus_single_us']>0
    assert scenario('direct',125,16,5)['split_periods_missed']==1
    assert scenario('direct',125,32,5)['split_periods_missed']==0
    assert scenario('direct',125,16,2,8,0)['split_minus_single_us']<0
    assert scenario('direct',125,16,2,8,0)['single_periods_missed']==0
    assert scenario('thread',125,16,0,0,1000)['split_periods_missed']==8
    for bad in ((0,0,1),(125,125,0),(125,16,-1)):
        try:scenario('thread',*bad)
        except ValueError:pass
        else:raise AssertionError('bad argument accepted')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--thumb',action='store_true')
    a=p.parse_args();self_checks()
    rows=[scenario(path,125,lead,ipc,offload=offload)
           for path,lead,ipc,offload in itertools.product(PATHS,(16,32,54),(F(0),F(1,10),F(1,2),F(1),F(2),F(5)),('all','end'))]
    print(json.dumps(dict(synthetic_model=True,physical_io=False,wire_us_minimum=float(WIRE_US),self_checks='passed',
        native_thumb_cases=native_fixture() if a.thumb else 'not run',scenarios=rows),indent=2))
if __name__=='__main__':main()

