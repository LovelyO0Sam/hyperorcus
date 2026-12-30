"""M1: use the same completed motion burst status byte for both flags.
One fewer SRAM read/instruction, no sensor settings, new resources or protocol.
All experiments execute in Unicorn only; never access real USB/HID.
"""
from contextlib import contextmanager
from pathlib import Path
import hashlib,json,sys

ROOT=Path(__file__).resolve().parent
SITE,END=0xe07eee0,0xe07ef48
OLD=bytes.fromhex("13b5194b04461b783bb330b329b30021164808f049ff6278154b16491a7022786fea521303f001030b70134bd2091a702278c2f3c0025a7062885a80a2889a800e4b1b684bb1ff230d4c019300220023204601a908f026ff08b902b010bd204608f011fff2e700bf")


def new_code(im,post):
    from superlamzu.common import assemble
    assert im.get(SITE,END-SITE)==OLD
    assert [im.u32(a) for a in range(END,0xe07ef64,4)]==[
        0x2300f382,0x2300df7c,0x2300f377,0x2300f378,0x2300e04e,0x2300df70,0x2300de70]
    code=assemble([
        "push {r0,r1,r4,lr}","ldr r3,[pc,#0x64]","mov r4,r0","ldrb r3,[r3]",
        "cbz r3,done","cbz r0,done","cbz r1,done",
        "movs r1,#0","ldr r0,[pc,#0x58]","bl #0xe087d88",
        "ldrb r2,[r4,#1]","ldr r3,[pc,#0x54]","ldr r1,[pc,#0x58]","strb r2,[r3]",
        "ldrb r2,[r4]","mvn.w r3,r2,lsr #5","and r3,r3,#1","strb r3,[r1]",
        # Retain r2's single status load. r1 is caller-saved, and the
        # native ISR explicitly loads 1 into r1 immediately after callback.
        "ldr r3,[pc,#0x4c]","lsrs r1,r2,#7","strb r1,[r3]",
        "ubfx r2,r2,#3,#1","strb r2,[r3,#1]",
        "ldrh r2,[r4,#2]","strh r2,[r3,#2]","ldrh r2,[r4,#4]","strh r2,[r3,#4]",
        "ldr r3,[pc,#0x3c]","ldr r3,[r3]","cbz r3,done",
        "movs r3,#0xff","ldr r4,[pc,#0x38]","str r3,[sp,#4]",
        "loop:","movs r2,#0","movs r3,#0","mov r0,r4","add r1,sp,#4",f"bl #{post:#x}",
        "cbnz r0,retry","done:","add sp,#8","pop {r4,pc}",
        "retry:","mov r0,r4","bl #0xe087d66","b loop"],SITE)
    assert len(code)==100
    return code+bytes.fromhex("00bf00bf")


def static(im):
    # Sole unaligned callback table reference; two apparent branch references
    # in the binary scan are words of the preceding native literal table.
    raw=im.get(im.base,im.end-im.base)
    refs=[(im.base+i,int.from_bytes(raw[i:i+4],"little")) for i in range(len(raw)-3)
          if SITE<=int.from_bytes(raw[i:i+4],"little")<END]
    assert refs==[(0xe08a555,SITE|1)],refs
    assert im.u32(0xe07ee3c)==0x2300e056 and im.u32(0xe07ee44)==0x2300e054
    # Pin the native busy-guard (checked before launch; set before DMA) and
    # completion (checks END, calls callback with RX+1, only then clears busy).
    # Precise instructions below are checked from stock known instruction boundaries.
    # The full immutable parent stock image is separately SHA256 pinned.
    assert im.u32(0xe06dcd0)==0x2300e1f1
    assert im.u32(0xe06d808)==0x2300e1f1
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS,CS_GRP_CALL,CS_GRP_JUMP
    from capstone.arm import ARM_OP_IMM
    cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);cs.detail=True
    start={i.address:(i.mnemonic,i.op_str) for i in cs.disasm(im.get(0xe06dc34,0x94),0xe06dc34)}
    assert start[0xe06dc4c]==("ldrb","r3, [r7]") and start[0xe06dc54]==("bne","#0xe06dc44")
    assert start[0xe06dc84]==("strb","r5, [r7]") and start[0xe06dcbc]==("str","r5, [r3]")
    finish={i.address:(i.mnemonic,i.op_str) for i in cs.disasm(im.get(0xe06d7a0,0x64),0xe06d7a0)}
    assert finish[0xe06d7ae]==("ldr.w","r2, [r3, #0x108]")
    assert finish[0xe06d7de]==("blx","r3") and finish[0xe06d7e6]==("strb","r3, [r4]")
    assert finish[0xe06d7da]==("adds","r0, #1")
    branches=[]
    for addr in range(im.base,im.end-3,2):
        raw=im.get(addr,4)
        if raw[1]>>3 not in (0x1c,0x1e,0x1f) and raw[1]>>4 not in (0xd,0xb):continue
        i=next(cs.disasm(raw,addr,count=1),None)
        if not i or not(i.group(CS_GRP_CALL) or i.group(CS_GRP_JUMP)) or i.operands[-1].type!=ARM_OP_IMM:continue
        t=i.operands[-1].imm
        if SITE<=t<END and not SITE<=addr<END:branches.append((addr,t))
    assert branches==[(0xe07ee3c,0xe07eeec),(0xe07ee44,0xe07eef0)]
    return dict(callback_pointer=hex(refs[0][0]),direct_external_branches_to_instructions=0,
                false_branch_literals=[hex(a) for a,_ in branches],
                native_busy_guard="0x0E06DC4C/54, busy set at 0x0E06DC84 before START",
                completion="0x0E06D7AE END; 0x0E06D7DE callback; 0x0E06D7E6 clear busy",
                hardware_dma_not_measured=True)


@contextmanager
def isolated_mouse_motion():
    from ORCUS import mouse as M
    from superlamzu.common import Builder
    original=M.install;original_bl=Builder.bl;hits=[];recorded=[]
    def bl(builder,site,target,reason):
        if reason=="direct wireless motion callback with stock thread fallback":
            assert site==0xe07ef34 and target==builder.symbols["orcus_motion_post"]
            assert builder.image.get(site,4)==bytes.fromhex("08f026ff")
            recorded.append((builder,target))
            return
        return original_bl(builder,site,target,reason)
    def install(builder):
        v=original(builder)
        assert len(recorded)==1 and recorded[0][0] is builder
        post=recorded[0][1]
        payload=new_code(builder.image,post)
        # The existing beta10 helper is retained, only BL is relocated 2B.
        from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
        md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
        i=next(md.disasm(payload[0xe07ef32-SITE:],0xe07ef32,count=1))
        assert i.mnemonic=="bl" and int(i.op_str[1:],16)==post
        builder.edit(SITE,payload,"M1: reuse completed motion status and retain beta10 direct callback")
        hits.append(SITE)
        return v
    M.install=install;Builder.bl=bl
    try:yield hits
    finally:M.install=original;Builder.bl=original_bl


def test_decode(old,new,sensor,Arm):
    from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
    from unicorn.arm_const import UC_ARM_REG_APSR
    from ORCUS import mouse as M,motion
    frames=[(s,enabled,queued,retry,False,6,direct) for s in range(256)
            for enabled,queued,retry,direct in ((1,0,0,0),(1,1,0,0),(1,1,1,0),(0,0,0,0),(1,1,0,1))]
    frames += [(s,1,1,0,null,n,0) for s in (0,8,128,255) for null,n in ((True,6),(False,0),(False,1))]
    all_results=[]
    for im in (old,new):
        with Arm(im,layout=sensor.LAYOUT) as cpu:
            trace=[];reads=[];writes=[];delivered=[]
            cpu.add_hook(UC_HOOK_CODE,lambda uc,pc,n,d:trace.append(pc))
            cpu.add_hook(UC_HOOK_MEM_READ,lambda uc,a,p,n,v,d:reads.append((p,n)),
                         begin=0x23022000,end=0x23022005)
            cpu.add_hook(UC_HOOK_MEM_WRITE,lambda uc,a,p,n,v,d:writes.append((p,n,v)),
                         begin=0x2300e04e,end=0x2300f378)
            cpu.stub(0xe087d88,value=0x1234)
            cpu.stub(0xe087d66,value=0)
            def queue(cpu):
                nonlocal remaining
                if remaining:
                    remaining-=1;return 1
                return 0
            cpu.stub(0xe087d84,effect=queue)
            cpu.stub(motion.NATIVE_CALLBACK,effect=lambda c:delivered.append(bytes(c.uc.mem_read(c.reg("r0"),6))))
            cpu.put32(motion.QUEUE,0x2300b808)
            cpu.put32(motion.QUEUE+32,0)
            cpu.uc.mem_write(motion.TRANSPORT,b"\x01")
            res=[]
            for i,(s,enabled,queued,retry,null,n,direct) in enumerate(frames):
                data=bytes([s,s^0xaa,i&255,(i>>3)&255,(255-i)&255,(i>>1)&255])
                cpu.uc.mem_write(0x23022000,data)
                cpu.uc.mem_write(0x2300f382,bytes([enabled]))
                cpu.put32(0x2300df70,0 if not queued else 0xe072d65)
                cpu.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]))
                cpu.uc.mem_write(0x2300e04e,b"\x55"*6)
                cpu.uc.mem_write(0x2300f377,b"\xa5\x5a")
                for r in range(2,12):cpu.setreg(f"r{r}",0x11223300+r)
                cpu.uc.reg_write(UC_ARM_REG_APSR,0x20000000)
                cpu.calls.clear();trace.clear();reads.clear();writes.clear();delivered.clear()
                remaining=retry
                cpu.run(SITE,0 if null else 0x23022000,n)
                valid=bool(enabled and not null and n)
                expect=bytes([s>>7,(s>>3)&1])+data[2:]
                assert bytes(cpu.uc.mem_read(0x2300e04e,6))==(expect if valid else b"\x55"*6)
                assert bytes(cpu.uc.mem_read(0x2300f377,2))==(bytes([data[1],1^(s>>5&1)]) if valid else b"\xa5\x5a")
                assert delivered==([expect] if valid and direct else [])
                assert cpu.reg("sp")==sensor.LAYOUT.stack
                assert all(cpu.reg(f"r{r}")==0x11223300+r for r in range(4,12))
                res.append(dict(valid=valid,queued=queued,flags=cpu.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000,
                                r0=cpu.reg("r0"),r2=cpu.reg("r2"),r3=cpu.reg("r3"),r1=cpu.reg("r1"),
                                calls=list(cpu.calls),reads=list(reads),writes=list(writes),delivered=list(delivered),instructions=len(trace)))
            all_results.append(res)
    shortened=0;invalid=0
    for a,b in zip(*all_results):
        assert a["valid"]==b["valid"] and a["queued"]==b["queued"]
        for k in ("flags","r0","r2","r3","calls","writes","delivered"):assert a[k]==b[k],(k,a,b)
        if a["valid"]:
            assert a["reads"].count((0x23022000,1))==2 and b["reads"].count((0x23022000,1))==1
            reads=list(a["reads"]);reads.remove((0x23022000,1))
            assert reads==b["reads"]
            assert a["instructions"]-b["instructions"]==1
            if a["queued"]:assert a["r1"]==b["r1"]
            shortened+=1
        else:
            assert a==b;invalid+=1
    return dict(cases=len(frames),valid_one_instruction_saved=shortened,invalid_paths_identical=invalid,
                source_status_reads_removed_per_valid=1,output_store_order_and_values_identical=True,
                return_and_callee_saved_registers_preserved=True,temporary_r1_caller_saved=True,
                physical_latency_measured=False)


def build_verified():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import target,build,sensor
    from superlamzu.emulation import Arm
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    assert target.RELEASE=="ZERO-beta10"
    manifest=json.loads((ROOT/"release/beta10/installers.json").read_text(encoding="utf8"))
    base={}
    for role,name in build.FILENAMES.items():
        p=build.OUTPUT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest["firmware"][role]["sha256"]
        base[role]=Image(p)
    stock,_=build._candidate()
    for role,b in stock.items():assert patched_image(b).mem==base[role].mem
    ref=static(stock["mouse"].image)
    with isolated_mouse_motion() as hits:builders,report=build._candidate()
    assert hits==[SITE]
    for role in ("receiver_cpuapp","receiver_cpurad"):
        assert patched_image(builders[role]).mem==base[role].mem
    old,new=base["mouse"],patched_image(builders["mouse"])
    assert old.entry==new.entry and old.mem.keys()==new.mem.keys()
    changes=[a for a,v in old.mem.items() if new.mem[a]!=v]
    assert changes and all(SITE<=a<END for a in changes)
    verified=test_decode(old,new,sensor,Arm)
    return builders,report,dict(candidate="M1 native sensor status reuse",static=ref,checks=verified,
                changes_vs_beta10=len(changes),existing_verification=report["verification"],
                receiver_unchanged=True,firmware_written=False,hardware_measured=False)


if __name__=="__main__":print(json.dumps(build_verified()[2],indent=2))

