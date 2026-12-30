"""Read-only ORCUS native Motion Sync audit and deadline thought experiment.

Uses verified 0.0.1.9/W4 images in emulator memory only. Mock SPI, RTOS,
scheduler and NVM save boundary, not physical hardware. Never opens HID,
writes settings on a device, generates firmware or invokes an updater.
"""
import itertools,json,math,argparse
from fractions import Fraction as F
from phase_sensor_family_probe import O,Image,Arm,S
from phase_receiver_record_init_candidate import baselines
from ORCUS import mouse as M
def exercise(im):
    rows=[]
    with Arm(im,layout=S.LAYOUT) as c:
        queue=[];writes=[];saves=[];page=0
        def send(a):
            assert a.reg('r0')==0x2300deb8
            queue.append(tuple(a.u32(a.reg('r1')+i) for i in (0,4,8)));return 0
        def recv(a):
            assert a.reg('r0')==0x2300deb8 and queue
            for i,v in enumerate(queue.pop(0)):a.put32(a.reg('r1')+4*i,v)
            return 0
        def write(a):
            nonlocal page
            r,v=a.reg('r0')&255,a.reg('r1')&255
            writes.append((page,r,v))
            if r==0x7f:page=v
            return 0
        c.stub(M.SCHEDULE_SAVE,effect=lambda a:saves.append((a.reg('r0'),a.reg('r1'))) or 0)
        c.stub(0x0e087d84,effect=send);c.stub(0x0e07d494,effect=recv)
        c.stub(0x0e087d88,0);c.stub(S.WRITE,effect=write)
        c.ends.add(0x0e07f4f8)
        def run(cmd,p,v=0):
            q=bytearray(64);q[0]=0xa0;q[2]=2;q[3:6]=bytes([2,1,cmd])
            q[6:8]=bytes([p,v]);c.uc.mem_write(M.PACKET,bytes(q))
            c.run(M.GROUP1)
            q=bytes(c.uc.mem_read(M.PACKET,64));assert q[4:6]==bytes([1,cmd])
            return q[6:6+q[3]]
        for active,p,value,ready,prior,rate in itertools.product((1,2,3),(1,2,3),(0,1),(0,1),(0,1),(2,1,32,64,128)):
            c.uc.mem_write(M.SETTINGS,bytes(M.PROFILE_STRIDE*3+16))
            c.uc.mem_write(M.SETTINGS+4,bytes([active-1]))
            for slot in range(3):c.uc.mem_write(M.SETTINGS+slot*M.PROFILE_STRIDE+0x55,bytes([rate]))
            c.uc.mem_write(0x2300d38c,b'\x04');c.put32(0x2300d390,0xe08a50e)
            c.uc.mem_write(0x2300f382,bytes([ready]));c.put32(0x2300df7c,0)
            c.uc.mem_write(0x2300f37f,bytes([prior]))
            queue.clear();writes.clear();saves.clear();page=0
            run(9,p,value);assert c.byte(M.SETTINGS+(p-1)*M.PROFILE_STRIDE+0x56)==value
            assert run(0x89,p)==bytes([p,value])
            native=(active==p and ready)
            assert queue==([(4,value,0)] if native else [])
            assert saves==[(8,0)]
            if native:c.run(0xe07f3b0)
            assert writes==([(0,0x7f,0x0d),(0x0d,0x48,0xfc+value),(0x0d,0x7f,0)] if native else [])
            assert page==0 and c.byte(0x2300f37f)==(value if native else prior)
            rows.append((active,p,value,ready,prior,tuple(writes),tuple(queue),tuple(saves),c.byte(0x2300f37f),rate))
        # Reset/reinitialization success requeues cached Motion Sync alongside
        # other ordinary settings. Native init/SPI hardware stubs only.
        c.stub(0x0e07f078,value=1)
        for prior in (0,1):
            queue.clear();writes.clear();saves.clear();page=0
            c.uc.mem_write(0x2300f37f,bytes([prior]))
            c.run(0x0e07f310)
            assert any(e==(4,prior,0) for e in queue)
        return rows
# A separate real W4 DMA start/END decoder comparison under the cached on/off
# state. Same bytes injected at the modeled hardware boundary: validates
# software timing path invariance, not real sensor output equality.
from ORCUS import motion
from unicorn import UC_HOOK_CODE
def motion_fixture(im):
    spi=0x5f9a5000;rx=0x23022000;tx=rx+0x80;conf=0x23022100;rows=[]
    with Arm(im,layout=S.LAYOUT) as c:
        c.uc.mem_map(spi,4096)
        c.put32(0x23006d04,spi);c.put32(0x2300bb78,rx);c.put32(0x2300bb7c,tx)
        c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1)
        c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1)
        c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
        c.uc.mem_write(0x2300f382,b'\x01')
        trace=[];events=[]
        c.add_hook(UC_HOOK_CODE,lambda u,a,n,d:trace.append(a))
        for a,v in ((0xe080468,1),(0xe08042a,0),(0xe08046e,0),(0xe080412,0),
                    (0xe075858,0),(0xe075398,0),(0xe07d750,0),(0xe087d88,0)):c.stub(a,value=v)
        c.stub(motion.NATIVE_CALLBACK,effect=lambda a:events.append(('direct',bytes(a.uc.mem_read(a.reg('r0'),6)))) or 0)
        c.stub(0xe087d84,effect=lambda a:events.append(('thread',bytes(a.uc.mem_read(0x2300e04e,6)))) or 0)
        for rate,mode,payload in itertools.product((1,2,4,8),((0,0),(1,0),(1,1)),
                    (b'\xab\x88\xa5\x01\x80\xff\x7f',b'\x00\x80\x00\x00\x00\x00\x00',
                     b'\xff\x08\x55\x00\x80\x00\x80')):
            trans,direct=mode;ss=[]
            for enabled in (0,1):
                c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(motion.TRANSPORT,bytes([trans]))
                c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]))
                c.uc.mem_write(0x2300f37f,bytes([enabled]))
                c.uc.mem_write(0x2300e1f1,b'\0');trace.clear();events.clear()
                c.uc.mem_write(0x2300e04e,b'\x55'*6)
                assert c.run(0xe06dc34,0x16,6)==1
                assert c.u32(spi+0x740)==c.u32(spi+0x708)==7 and c.u32(spi)==1
                start=tuple(trace)
                c.uc.mem_write(rx,payload);c.put32(spi+0x108,1);trace.clear();c.run(0xe06d7a0)
                assert c.byte(0x2300e1f1)==0 and c.u32(spi+0x108)==0
                ss.append((start,tuple(trace),tuple(events),bytes(c.uc.mem_read(0x2300e04e,6))))
            assert ss[0]==ss[1]
            rows.append((rate,mode,len(ss[0][0]),len(ss[0][1])))
    return rows
def verify():
    stock=Image(O.IMAGES['mouse'].path)
    assert stock.u32(0x0e08a525)==0x0e07edcd
    b,w4,rx,report=baselines()
    x=exercise(stock);y=exercise(w4);assert x==y
    paths=motion_fixture(w4)
    traces=0
    for entry in (S.STARTUP,*S.RECIPES.FLASH_RECIPES):
        for rd in (0,0xa5,255):
            a=S.run(stock,entry,rd_value=rd);z=S.run(w4,entry,rd_value=rd)
            assert not any(e['op']=='write' and e['page']==0x0d and e['reg']==0x48 for e in a+z)
            traces+=1
    return dict(actual_stock_W4_cases_each=len(x),active_runtime_writes=sum(bool(r[5]) for r in x),
        other_cases=sum(not r[5] for r in x),profile_rates=5,byte_exact_stock_W4=True,recovery_cached=True,
        equal_MCU_start_AND_END_cases_each=len(paths),mode_recipes_each=traces,
        active_path_start_instructions=sorted(set(r[2] for r in paths)),
        active_path_end_instructions=sorted(set(r[3] for r in paths)),physical_io=False)

def budget(hz,lead,downstream,guard=2,reads_per_report=1,frame_result_gap=None):
    """Illustrative prior-SPI-interval model inspired by the public patent.

    The returned age is that of the *represented window end* at a nominal
    deadline, not movement onset, real device latency or the age of the
    latest raw frame. The extra subreads setting is hypothetical: the real
    ORCUS firmware has one normal burst per report timer tick. No device I/O.
    """
    if hz not in (500,1000,2000,4000,8000) or reads_per_report not in (1,2):
        raise ValueError('unsupported model input')
    period=F(1000000,hz)
    lead=F(lead);downstream=F(downstream);guard=F(guard)
    if not 0<=lead<period or min(downstream,guard)<0:
        raise ValueError('invalid phase model')
    interval=period/reads_per_report
    missed=max(0,math.ceil((downstream+guard-lead)/period))
    age=interval+lead+missed*period
    return dict(report_hz=hz,report_period_us=float(period),assumed_spi_reads_per_report=reads_per_report,
                hardware_support_proven=reads_per_report==1,nominal_spi_interval_us=float(interval),
                illustrative_ms_internal_penalty_us=float(interval),last_spi_lead_us=float(lead),
                downstream_assumed_us=float(downstream),guard_assumed_us=float(guard),
                missed_slots=missed,illustrative_window_end_age_at_report_us=float(age),
                minimum_SPI_serial_occupancy_percent=float(100*reads_per_report*7/period),
                enough_processed_frames_under_assumption=None if frame_result_gap is None else F(frame_result_gap)<=interval,
                measured=False)

def model():
    # Five actually exposed polling rates, fixed conservative lead example;
    # alternative lead/downstream values and hypothetical double reads.
    rows=[budget(hz,48,24) for hz in (500,1000,2000,4000,8000)]
    rows.extend(budget(8000,lead,d) for lead,d in itertools.product((16,24,32,48,54,110),(10,16,24,40,48,54)))
    rows.extend(budget(8000,48,24,reads_per_report=n,frame_result_gap=gap)
                for n,gap in itertools.product((1,2),(50,F(1000000,13000),125)))
    assert budget(8000,16,24)['missed_slots']==1
    assert budget(8000,48,24)['illustrative_window_end_age_at_report_us']==173
    assert budget(8000,48,24,reads_per_report=2,frame_result_gap=50)['illustrative_window_end_age_at_report_us']==110.5
    assert not budget(8000,48,24,reads_per_report=2,frame_result_gap=80)['enough_processed_frames_under_assumption']
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model-only',action='store_true',help='skip image/Thumb audit; numeric model only')
    a=p.parse_args()
    print(json.dumps(dict(native_audit=None if a.model_only else verify(),budget=model()),indent=2))

