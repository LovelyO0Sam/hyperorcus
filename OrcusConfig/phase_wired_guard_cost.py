"""Compare the existing beta10 wired freshness-guard candidate offline.

No firmware output or device commands. Instruction counts and fake TIMER
writes are actual emulation of the current baseline/candidate, NOT measured
mouse/USB latency. Candidate changes only already-installed opt-in controller.
"""
import hashlib
import json
import sys
from pathlib import Path
from phase_guard import isolated_patch

ROOT=Path(__file__).resolve().parent

def run():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import build,target,mouse as M,sensor,wired as W
    from superlamzu.emulation import Arm
    from superlamzu.hexfile import Image
    from superlamzu.common import Builder
    from superlamzu.verify import patched_image
    from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
    assert target.RELEASE=="ZERO-beta10"
    manifest=json.loads((ROOT/"release/beta10/installers.json").read_text())
    orig={}
    for role,n in build.FILENAMES.items():
        p=build.OUTPUT/n
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest["firmware"][role]["sha256"]
        orig[role]=Image(p)
    base,_=build._candidate()
    for role,b in base.items():assert patched_image(b).mem==orig[role].mem
    with isolated_patch(Builder) as hits:
        builders,_=build._candidate()
    assert hits==["zero_sof_trim"]
    new=patched_image(builders["mouse"])
    for role in ("receiver_cpuapp","receiver_cpurad"):
        assert patched_image(builders[role]).mem==orig[role].mem

    def case(image,ticks,ds,dp,on,transport,old=0):
        state=M.STATE+W.OFFSET;timer=M.TIMER
        period=1000//ticks;stock=115 if ticks==8 else period
        with Arm(image,layout=sensor.LAYOUT) as cpu:
            cpu.ends.add(W.POST+4);cpu.uc.mem_map(timer,4096)
            cpu.put32(timer+0x200,1)
            cpu.put32(timer+0x540,period if on else stock)
            cpu.put32(timer+0x54c,9)
            cpu.uc.mem_write(state,bytes(W.SIZE))
            for a,v in ((state,48 if on else 0),(M.TIMER_READY,1),(M.TICKS,ticks),
                        (M.DIVIDER,1),(M.native_lock.TRANSPORT,transport)):
                cpu.uc.mem_write(a,bytes([v]))
            def half(a,v):cpu.uc.mem_write(a,(v&65535).to_bytes(2,"little"))
            half(M.STATE+44,stock);half(state+16,stock if on else 0)
            half(state+2,20);half(state+4,6)
            for off,val in ((8,old+ds),(10,old+dp),(12,old),(14,old)):half(state+off,val)
            n=[];w=[];depth=[]
            cpu.add_hook(UC_HOOK_CODE,lambda u,p,z,d:(n.append(p),depth.append(cpu.reg("sp"))))
            cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:w.append((p,z,v)),
                         begin=timer,end=timer+4095)
            cpu.run(W.POST)
            return dict(instructions=len(n),stack_bytes=sensor.LAYOUT.stack-min(depth),
                        selected_timer_writes=len(w),
                        cc0_writes=sum(p==timer+0x540 for p,_,_ in w),
                        interval=cpu.u32(timer+0x540),status=cpu.byte(state+1))
    results=[]
    for ticks in (1,2,4,8):
        for label,ds,dp,on,tr,old in (
            ("default_off",1,1,False,0,0),("wireless_unchanged",1,1,True,1,0),
            ("valid_one_each",1,1,True,0,0),("wrap_valid",1,1,True,0,65535),
            ("missing_sof",0,1,True,0,0),("multiple_sof",2,1,True,0,0),
            ("multiple_spi",1,2,True,0,0),("both_multiple",2,2,True,0,0)):
            a=case(orig["mouse"],ticks,ds,dp,on,tr,old)
            b=case(new,ticks,ds,dp,on,tr,old)
            if label in ("default_off","wireless_unchanged"):
                assert a==b,(ticks,label,a,b)
            if label in ("valid_one_each","wrap_valid","missing_sof"):
                for k in ("selected_timer_writes","cc0_writes","interval","status"):
                    assert a[k]==b[k],(ticks,label,a,b)
            results.append(dict(rate_khz=ticks,case=label,original=a,candidate=b,
                                instruction_delta=b["instructions"]-a["instructions"]))
    return dict(results=results,default_off_and_wireless_unchanged=True,
                remaining_pool_bytes=sum(end-start for start,end in builders["mouse"].pools),
                largest_remaining_pool=max(end-start for start,end in builders["mouse"].pools),
                no_new_hardware_access=True,physical_latency_measured=False,
                firmware_written=False,frame_clock_verified=False)

if __name__=="__main__":
    print(json.dumps(run(),indent=2))