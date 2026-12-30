"""R1 offline-only guard for idle receiver SOF IRQ captures.

Uses beta10's own callback state, no new TIMER start, resource or protocol.
The USB ISR no longer reads/writes CC1/CC2 when STATE is zero. Nonzero
(including acquisition and unexpected values) preserves the existing path.
"""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parent
HELPER=0x0E0C57C8
END=0x0E0C57E8
OLD=bytes.fromhex("43f2000cc5f69a7cdcf844250123ccf84430ccf84825052322697047")
TAIL=bytes.fromhex("8f470023")


def code(image):
    from superlamzu.common import assemble
    assert image.u32(0x0e0c57c4)==0x5f9a3000
    assert image.u32(0x0e0c57b4)==0x23004790
    candidate=assemble(["ldr.w ip,[pc,#-8]","ldr.w r3,[pc,#-28]",
                        "ldrb r3,[r3]","cbz r3,tail",
                        "ldr r2,[ip,#0x544]","movs r3,#1",
                        "str r3,[ip,#0x44]","str r2,[ip,#0x548]",
                        "tail:","movs r3,#5","ldr r2,[r4,#0x10]","bx lr"],HELPER)
    assert len(candidate)==END-HELPER
    return candidate


@contextmanager
def isolated_receiver_guard(base_image):
    from ORCUS import receiver
    from superlamzu.common import Builder
    old_edit=Builder.edit;old_verify=receiver._verify_irq
    hits=[]
    assert base_image.get(HELPER,len(OLD))==OLD
    assert base_image.get(END-4,4)==TAIL
    replacement=code(base_image)
    def edit(self,address,data,reason):
        if reason=="SOF capture in native USB IRQ":
            assert address==HELPER and bytes(data)==OLD
            hits.append(address);data=replacement
        return old_edit(self,address,data,reason)
    def verify_warm(arm):
        # The existing verifier exercises the active capture ordering; mark
        # acquisition active for that same contract. Idle path is independently
        # tested by the new direct and lifecycle tests below.
        before=arm.byte(receiver.STATE)
        arm.uc.mem_write(receiver.STATE,b"\x01")
        try:return old_verify(arm)
        finally:arm.uc.mem_write(receiver.STATE,bytes([before]))
    Builder.edit=edit;receiver._verify_irq=verify_warm
    try:yield hits
    finally:Builder.edit=old_edit;receiver._verify_irq=old_verify


def check_static_space(im,receiver):
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS,CS_GRP_JUMP,CS_GRP_CALL
    from capstone.arm import ARM_OP_MEM,ARM_OP_IMM,ARM_REG_PC
    cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);cs.detail=True
    # Last four bytes are former callback's own literal after beta10 replaced
    # that callback. Verify no direct branch/literal/table reference remains.
    tail=END-4
    ram=next(dst+tail-src for src,dst,n in receiver.LAYOUT.copies if src<=tail<src+n)
    for addr in range(im.base,im.end-3,2):
        raw=im.get(addr,4);word=int.from_bytes(raw,"little")
        assert not(tail<=word<END or ram<=word<ram+4),(hex(addr),"tail pointer")
        if raw[1]>>3 not in (0x09,0x1c,0x1e,0x1f) and raw[1]>>4 not in (0xd,0xb):continue
        ins=next(cs.disasm(raw,addr,count=1),None)
        if not ins:continue
        t=None
        if (ins.group(CS_GRP_JUMP) or ins.group(CS_GRP_CALL)) and ins.operands[-1].type==ARM_OP_IMM:
            t=ins.operands[-1].imm
        elif (ins.mnemonic.startswith("ldr") and len(ins.operands)>1 and
              ins.operands[1].type==ARM_OP_MEM and ins.operands[1].mem.base==ARM_REG_PC):
            t=((addr+4)&~3)+ins.operands[1].mem.disp
        assert t is None or not(tail<=t<END or ram<=t<ram+4),(hex(addr),hex(t))
    return dict(reused_original_callback_bytes=4,reused_tail_flash=hex(tail),reused_tail_ram=hex(ram),
                direct_reference_scan="none",dynamic_indirect_reference_not_proven_absent=True)


def direct_cases(old,new,receiver,Arm):
    from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
    from unicorn.arm_const import UC_ARM_REG_APSR
    result=[];timer=receiver.TIMER
    for image in (old,new):
        with Arm(image,layout=receiver.LAYOUT) as cpu:
            cpu.ends.add(receiver.IRQ_PATCH+4)
            cpu.uc.mem_map(timer,4096)
            reads=[];writes=[];trace=[];capture=0
            def write(uc,access,a,n,v,d):
                writes.append((a-timer,n,v))
                if a==timer+0x44 and v==1:cpu.put32(timer+0x544,capture)
            def read(uc,access,a,n,v,d):reads.append((a-timer,n))
            cpu.add_hook(UC_HOOK_MEM_WRITE,write,begin=timer,end=timer+4095)
            cpu.add_hook(UC_HOOK_MEM_READ,read,begin=timer,end=timer+4095)
            cpu.add_hook(UC_HOOK_CODE,lambda uc,pc,n,data:trace.append(pc))
            cases=[]
            for state in range(256):
                for capture,prior,enable,flags in ((0,0,0,0x20000000),(125,127,1,0xd0000000),
                     (0xffffffff,997,1,0x10000000)):
                    cpu.uc.mem_write(receiver.STATE,bytes([state]))
                    cpu.uc.mem_write(receiver.ENABLE,bytes([enable]))
                    cpu.uc.mem_write(timer,bytes(4096));cpu.put32(timer+0x544,prior)
                    cpu.put32(timer+0x548,0x98765432)
                    cpu.put32(0x23020010,0x12345678)
                    vals={f"r{i}":0x200+i for i in (0,1,*range(4,12))}
                    vals["r4"]=0x23020000
                    for reg,v in vals.items():cpu.setreg(reg,v)
                    cpu.uc.reg_write(UC_ARM_REG_APSR,flags)
                    reads.clear();writes.clear();trace.clear()
                    cpu.run(receiver.IRQ_PATCH)
                    regs=[cpu.reg(reg) for reg in vals]
                    assert regs==list(vals.values()) and cpu.reg("sp")==receiver.LAYOUT.stack
                    assert (cpu.reg("r2"),cpu.reg("r3"),cpu.reg("r12"))==(0x12345678,5,timer)
                    cases.append(dict(state=state,capture=capture,prior=prior,enabled=enable,
                         flags=cpu.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000,
                         registers=[cpu.reg(f"r{i}") for i in range(13)],
                         instructions=len(trace),reads=list(reads),writes=list(writes),
                         cc1=cpu.u32(timer+0x544),cc2=cpu.u32(timer+0x548)))
            result.append(cases)
    cold=warm=0;deltas={}
    for a,b in zip(*result):
        assert a["flags"]==b["flags"] and a["registers"]==b["registers"]
        if a["state"]:
            assert a["reads"]==b["reads"] and a["writes"]==b["writes"]
            assert a["cc1"]==b["cc1"] and a["cc2"]==b["cc2"]
            warm+=1;deltas["active"]=(a["instructions"],b["instructions"])
        else:
            assert a["writes"]==[(0x44,4,1),(0x548,4,a["prior"])] and a["reads"]==[(0x544,4)]
            assert b["writes"]==b["reads"]==[] and b["cc1"]==b["prior"] and b["cc2"]==0x98765432
            cold+=1;deltas["idle"]=(a["instructions"],b["instructions"])
    assert cold==3 and warm==765
    return dict(cases=768,cold_cases=cold,nonzero_cases=warm,instructions=deltas,
                all_registers_and_flags_preserved=True,idle_timer_reads=0,idle_timer_writes=0,
                warm_timer_operations_identical=True)


def lifecycle(old,new,receiver,Arm):
    """Test existing native init/start/stop + actual ISR/callback entry points.
    Fake capture MMIO supplies configured values; not a hardware timer test.
    """
    from unicorn import UC_HOOK_MEM_WRITE
    timer=receiver.TIMER
    snapshots=[]
    for image in (old,new):
        with Arm(image,layout=receiver.LAYOUT) as cpu:
            cpu.uc.mem_map(timer,4096);cpu.uc.mem_map(0xe000e000,4096)
            cpu.stub(0xe0b20a4,value=0)
            cpu.ends.add(receiver.IRQ_PATCH+4)
            counter=0;period=125
            def capture(uc,access,a,n,v,d):
                if v==1:
                    if a==timer+0x44:cpu.put32(timer+0x544,counter)
                    if a==timer+0x40:cpu.put32(timer+0x540,period)
            cpu.add_hook(UC_HOOK_MEM_WRITE,capture,begin=timer,end=timer+4095)
            cpu.put32(0x23020010,0x12345678)
            def frame():
                nonlocal counter
                counter=(counter+7)%65536
                cpu.setreg("r4",0x23020000)
                cpu.run(receiver.IRQ_PATCH)
                cpu.run(receiver.VENEER)
            all_runs=[]
            for rate in (16,32,64,128):
                cpu.run(0x230029ac,rate)
                period=125 if rate==128 else 1000
                cpu.uc.mem_write(receiver.STATE-4,bytes(20))
                cpu.uc.mem_write(timer,bytes(4096))
                cpu.run(0xe0b1b50)
                for _ in range(80):frame()
                assert cpu.byte(receiver.STATE)==0
                assert cpu.u32(timer)==0
                cpu.run(0xe0b1b90)
                assert cpu.byte(receiver.STATE)==1 and cpu.u32(timer)==1
                for _ in range(65):frame()
                assert cpu.byte(receiver.STATE)==2
                frame();assert cpu.byte(receiver.STATE)==3
                stable=[]
                for _ in range(16):
                    frame()
                    stable.append((bytes(cpu.uc.mem_read(receiver.STATE-4,20)),
                                   cpu.u32(timer+0x544),cpu.u32(timer+0x548),
                                   cpu.u32(timer+0x54c)))
                # Native stop leaves the state byte; preserve the warm path
                # exactly even when ENABLE becomes zero, then restart via init.
                cpu.run(0xe0b1be4)
                assert cpu.byte(receiver.ENABLE)==0
                for _ in range(8):frame()
                disabled=bytes(cpu.uc.mem_read(receiver.STATE-4,20))
                assert cpu.byte(receiver.STATE)==3
                all_runs.append((rate,stable,disabled))
            snapshots.append(all_runs)
    assert snapshots[0]==snapshots[1]
    return dict(rate_codes=[16,32,64,128],cold_frames_per_rate=80,warm_acquire_callbacks=66,
                steady_frames_per_rate=16,stop_frames_per_rate=8,phase_pair_after_acquire_identical=True,
                no_forced_timer_start=True,hardware_measured=False)


def build_verified():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import build,receiver,target
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from superlamzu.emulation import Arm
    assert target.RELEASE=="ZERO-beta10"
    manifest=json.loads((ROOT/"release/beta10/installers.json").read_text(encoding="utf8"))
    base={}
    for role,name in build.FILENAMES.items():
        p=build.OUTPUT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest["firmware"][role]["sha256"]
        base[role]=Image(p)
    stock,_=build._candidate()
    for role,b in stock.items():
        assert patched_image(b).mem==base[role].mem and b.image.entry==base[role].entry
    static=check_static_space(base["receiver_cpurad"],receiver)
    with isolated_receiver_guard(base["receiver_cpurad"]) as hits:
        builders,report=build._candidate()
    assert hits==[HELPER]
    im={role:patched_image(b) for role,b in builders.items()}
    for role in ("mouse","receiver_cpuapp"):
        assert im[role].mem==base[role].mem and im[role].entry==base[role].entry
    rx=im["receiver_cpurad"];prior=base["receiver_cpurad"]
    assert rx.mem.keys()==prior.mem.keys() and rx.entry==prior.entry
    changes=[a for a,v in prior.mem.items() if rx.mem[a]!=v]
    assert changes and all(HELPER<=a<END for a in changes)
    direct=direct_cases(prior,rx,receiver,Arm)
    life=lifecycle(prior,rx,receiver,Arm)
    summary=dict(candidate="R1 receiver idle SOF capture guard",new_resources=False,hardware_measured=False,
         firmware_written=False,mouse_unchanged=True,receiver_cpuapp_unchanged=True,
         changes_vs_beta10=len(changes),changed_address_range=[hex(min(changes)),hex(max(changes))],
         static_space=static,direct=direct,lifecycle=life,existing_verification=report["verification"])
    return builders,report,summary


if __name__=="__main__":print(json.dumps(build_verified()[2],indent=2))

