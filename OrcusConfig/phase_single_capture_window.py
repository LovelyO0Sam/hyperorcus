"""Single-capture window components, assembled ONLY into emulator scratch RAM.

A real caller must have configured a verified, exclusive GPIOTE event and
single GRTC capture without IRQ, not inferred from E2 software masks. These
components do not allocate resources, enable or trigger any peripheral, write
hardware, output firmware, or access the user's device. Default gate is off.

A clock check and finite polling budget are NOT a hard real-time hardware
deadline if the caller is preempted or suffers a fault. The caller must
always disable and drain the route before CC read. No permission profile or
hardware drain bound has been established for actual Orcus.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path
from dataclasses import dataclass
from phase_edge_capture import TIME_MASK, distance

ROOT=Path(__file__).resolve().parent
GRTC=0x5F99C000
COUNTER=0x5F99C770
GPIOTE=0x5F934000
TRANSPORT=0x2300E70C
TIMER_READY=0x2300E1F3
SENSOR_READY=0x2300F382
FLAGS=0xC0000000
MAX_TICKS=64
MAX_STEPS=32
WORK=0x23020000
OUT=0x23020100
CCOUT=0x23020120
# Input: r0=private output struct, r1=owned GPIOTE number [0..7],
# r2 is an internal permission/ownership proof result, NEVER host-controlled.
# Output: start/end low+high, seen flag. 0=abort,1=latched event,2=soft timeout.
# This intentionally does not activate GPIO, DPPI, clock, interrupts, or CC.
WATCH=[
    "cmp r2,#1","bne reject","cmp r1,#7","bhi reject",
    "push.w {r4-r10,lr}","mov r4,r0",
    f"ldr r5,={COUNTER:#x}",f"ldr r8,={GPIOTE+0x100:#x}",
    "add.w r8,r8,r1,lsl #2",
    "bl active","cmp r0,#0","beq invalid",
    "ldrd r6,r7,[r5]",f"tst.w r7,#{FLAGS:#x}","bne invalid","ubfx r7,r7,#0,#20",
    f"mov.w r9,#{MAX_STEPS}",
    "again:","bl active","cmp r0,#0","beq invalid",
    "ldr.w r10,[r8]","ldrd r0,r1,[r5]",f"tst.w r1,#{FLAGS:#x}","bne invalid",
    "ubfx r1,r1,#0,#20","subs r2,r0,r6","sbcs.w r12,r1,r7","lsls.w r12,r12,#12",
    "bne invalid",f"cmp r2,#{MAX_TICKS}","bhi invalid",
    "cmp.w r10,#0","bne seen",f"cmp r2,#{MAX_TICKS}","beq timeout",
    "subs.w r9,r9,#1","bne again",
    "timeout:","movs r2,#2","b save",
    "seen:","movs r2,#1",
    "save:","strd r6,r7,[r4]","strd r0,r1,[r4,#8]","str r2,[r4,#16]",
    "mov r0,r2","pop.w {r4-r10,pc}",
    "invalid:","movs r0,#0","pop.w {r4-r10,pc}",
    "reject:","movs r0,#0","bx lr",
    "active:",f"ldr r0,={TRANSPORT:#x}","ldrb r0,[r0]","cbnz r0,inactive",
    f"ldr r0,={TIMER_READY:#x}","ldrb r0,[r0]","cmp r0,#1","bne inactive",
    f"ldr r0,={SENSOR_READY:#x}","ldrb r0,[r0]","cmp r0,#1","bne inactive",
    "movs r0,#1","bx lr","inactive:","movs r0,#0","bx lr",".ltorg",
]
# Input: r0=private result, r1=owned GRTC CC number (E2 candidate 7/13/14),
# r2=internal exact ownership plus verified route-disabled-and-drained proof.
# Reads full CC pair twice, bounded; no task trigger, no CC write. The
# duplicate reads are an added guard, not proof of asynchronous atomicity.
CCREAD=[
    "cmp r2,#1","bne bad","cmp r1,#7","beq eligible",
    "cmp r1,#13","beq eligible","cmp r1,#14","bne bad",
    "eligible:","push {r4,r5,r6,lr}",
    f"ldr r3,={GRTC+0x520:#x}","add.w r3,r3,r1,lsl #4",
    "ldr r1,[r3,#4]","ldr r2,[r3]","ldr r4,[r3,#4]","ldr r5,[r3]",
    "cmp r4,r1","bne invalid","cmp r5,r2","bne invalid",
    "lsrs r6,r1,#20","bne invalid",
    "strd r2,r1,[r0]","movs r0,#1","pop {r4,r5,r6,pc}",
    "invalid:","movs r0,#0","pop {r4,r5,r6,pc}",
    "bad:","movs r0,#0","bx lr",".ltorg",
]

@dataclass(frozen=True)
class Preconditions:
    user_probe_explicit: bool=False
    software_allocations_verified: bool=False
    trusted_device_permission_profile: bool=False
    single_route_exclusive: bool=False
    pin_and_cc_idle_verified: bool=False
    serialized_lifecycle_verified: bool=False
    capture_stop_drain_bound_verified: bool=False
    actual_cc_restore_semantics_verified: bool=False
    hard_maximum_active_time_verified: bool=False
    safe_stack_and_flash_space_verified: bool=False
    fault_reset_and_rollback_verified: bool=False
    def permitted(self):
        return all(x is True for x in vars(self).values())


def validate_window(start,end,drained,cc,seen, *, evidence=Preconditions()):
    """Pure conservative model, after actual proven disable+drain and own CC."""
    if not evidence.permitted():
        return {"status":"not_permitted","frame_clock_verified":False}
    if any(type(v) is not int or not 0<=v<=TIME_MASK for v in (start,end,drained,cc)):
        return {"status":"invalid_fields","frame_clock_verified":False}
    width=distance(end,start,TIME_MASK)
    tail=distance(drained,end,TIME_MASK)
    # Example 8 tick drain limit ONLY for a hypothetical verified platform.
    # Actual Orcus bound is unknown, so evidence defaults to false.
    if width>MAX_TICKS or tail>8:
        return {"status":"timing_overrun","frame_clock_verified":False}
    if not seen:
        return {"status":"no_latched_event_in_short_window","event_count_known":False,
                "frame_clock_verified":False}
    age=distance(cc,start,TIME_MASK)
    if not 0<age<=width+tail:
        # Reject stale or same-tick initial CC. An edge not in this
        # bracket cannot establish the intended one-shot observation.
        return {"status":"stale_or_outside_window","frame_clock_verified":False}
    return {"status":"one_latest_capture_in_window","latest_timestamp":cc,
            "capture_after_start_ticks":age,"event_count_known":False,
            "frame_clock_verified":False}


def run():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import build,sensor,target
    from superlamzu.common import assemble
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    assert target.RELEASE=="ZERO-beta10"
    path=build.OUTPUT/build.FILENAMES["mouse"]
    digest=json.loads((ROOT/"release/beta10/installers.json").read_text())["firmware"]["mouse"]["sha256"]
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    im=Image(path)
    watch=assemble(WATCH,WORK)
    cc_code=assemble(CCREAD,WORK+0x200)
    cases=[]
    with Arm(im,layout=sensor.LAYOUT) as c:
        for p in (GRTC,GPIOTE):c.uc.mem_map(p,4096)
        c.uc.mem_write(WORK,watch);c.uc.mem_write(WORK+0x200,cc_code)
        reads=[];writes=[];ins=[];clock_pos=[0];event_pos=[0];mode={}
        def mread(u,a,p,z,v,d):
            reads.append((p,z))
            if p==COUNTER:
                vals=mode["time"]
                value=vals[min(clock_pos[0],len(vals)-1)]
                clock_pos[0]+=1
                low=value[0];high=value[1]
                u.mem_write(COUNTER,struct.pack("<II",low,high))
                if mode.get("drop_state") and clock_pos[0]==2:
                    u.mem_write(TRANSPORT,b"\1")
            if GPIOTE+0x100<=p<GPIOTE+0x120:
                event_pos[0]+=1
                value=int(event_pos[0]>=mode.get("event_at",999))
                u.mem_write(p,struct.pack("<I",value))
            if mode.get("torn_cc") and p==GRTC+0x520+7*16+4:
                idx=mode.setdefault("hi_reads",0)+1
                mode["hi_reads"]=idx
                if idx>=2:u.mem_write(p,struct.pack("<I",2))
        c.add_hook(UC_HOOK_MEM_READ,mread,begin=0x40000000,end=0x5fffffff)
        c.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)),
                   begin=0x40000000,end=0x5fffffff)
        c.add_hook(UC_HOOK_CODE,lambda u,p,z,d:ins.append(p))
        def pre(**kw):
            mode.clear();mode.update(kw)
            clock_pos[0]=0;event_pos[0]=0
            for p,v in ((TRANSPORT,0),(TIMER_READY,1),(SENSOR_READY,1)):
                c.uc.mem_write(p,bytes([v]))
            c.uc.mem_write(OUT,b"\xa5"*20);c.uc.mem_write(CCOUT,b"\xa5"*8)
            reads.clear();writes.clear();ins.clear()
        def testcase(name,t,event_at=999,gate=1,ch=5,expect=1,drop=False,inactive=False):
            pre(time=t,event_at=event_at,drop_state=drop)
            if inactive:c.uc.mem_write(TRANSPORT,b"\1")
            result=c.run(WORK,OUT,ch,gate,count=2000)
            assert result==expect,(name,result)
            assert not writes
            assert event_pos[0]<=MAX_STEPS and clock_pos[0]<=MAX_STEPS+1
            if result==0:
                assert bytes(c.uc.mem_read(OUT,20))==b"\xa5"*20
            else:
                a,b,x,y,flag=struct.unpack("<IIIII",c.uc.mem_read(OUT,20))
                assert flag==result and distance(x|(y<<32),a|(b<<32),TIME_MASK)<=MAX_TICKS
            if not gate or ch>7 or inactive:assert not reads
            cases.append(dict(name=name,result=result,instructions=len(ins),
                              peripheral_reads=len(reads),polls=event_pos[0]))
        testcase("disabled",[(1,0)],gate=0,expect=0)
        testcase("invalid_channel",[(1,0)],ch=8,expect=0)
        testcase("inactive",[(1,0)],inactive=True,expect=0)
        testcase("event",[(100,0),(101,0),(105,0)],event_at=2)
        testcase("no_event_deadline",[(100,0),(164,0)],expect=2)
        testcase("frozen_clock_budget_exhaustion",[(100,0)],expect=2)
        testcase("preempted_or_overrun",[(1,0),(100,0)],event_at=1,expect=0)
        testcase("invalid_flags",[(1,0),(2,FLAGS)],event_at=1,expect=0)
        testcase("epoch_state_changed",[(1,0),(2,0),(3,0)],event_at=3,expect=0,drop=True)
        testcase("low_rollover",[(0xffffffff,0),(1,1)],event_at=1)
        testcase("full_52bit_rollover",[(0xffffffff,0xfffff),(1,0)],event_at=1)
        # CC read only after the *hypothetical* drained+owned gate succeeds.
        for channel in (7,13,14):
            pre(time=[(1,0)])
            p=GRTC+0x520+channel*16
            c.put32(p,0x12345678);c.put32(p+4,0xabcd)
            assert c.run(WORK+0x200,CCOUT,channel,1,count=100)==1
            assert bytes(c.uc.mem_read(CCOUT,8))==struct.pack("<II",0x12345678,0xabcd)
            assert not writes and len(reads)==4
            cases.append(dict(name=f"cc{channel}_read",result=1,instructions=len(ins),peripheral_reads=4))
        for channel,gate in ((15,1),(6,1),(7,0)):
            pre(time=[(1,0)])
            assert c.run(WORK+0x200,CCOUT,channel,gate,count=100)==0
            assert not writes and not reads and bytes(c.uc.mem_read(CCOUT,8))==b"\xa5"*8
            cases.append(dict(name=f"cc{channel}_unverified",result=0,instructions=len(ins),peripheral_reads=0))
        pre(time=[(1,0)],torn_cc=True)
        p=GRTC+0x520+7*16
        c.put32(p,0x12345678);c.put32(p+4,1)
        assert c.run(WORK+0x200,CCOUT,7,1,count=100)==0
        assert not writes and bytes(c.uc.mem_read(CCOUT,8))==b"\xa5"*8
        cases.append(dict(name="cc_torn",result=0,instructions=len(ins),peripheral_reads=len(reads)))
        pre(time=[(1,0)])
        c.put32(p+4,0x100000)
        assert c.run(WORK+0x200,CCOUT,7,1,count=100)==0
        assert not writes
        cases.append(dict(name="cc_invalid_high",result=0,instructions=len(ins),peripheral_reads=len(reads)))
    return dict(cases=len(cases),results=cases,watch_code_bytes=len(watch),
                cc_read_code_bytes=len(cc_code),combined_components_bytes=len(watch)+len(cc_code),
                e1_experiment_prehelper_space_total=204,e1_experiment_prehelper_largest=150,
                command_gate_bytes=24,resource_transaction_not_yet_counted=True,
                max_poll_iterations=MAX_STEPS,software_elapsed_limit_ticks=MAX_TICKS,
                hard_hardware_elapsed_bound_verified=False,mmio_writes_by_components=0,
                actual_permission_verified=False,capture_or_exposure_verified=False,
                hardware_access=False,firmware_output=False)

if __name__=="__main__":
    print(json.dumps(run(),indent=2))