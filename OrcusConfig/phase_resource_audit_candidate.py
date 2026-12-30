"""E2 resource-audit candidate: isolated in-memory experiment, never HID or HEX.

Existing E1 only authorizes the one GPIO/GRTC response. This code is not a
host transport. Try backward-compatible E1+audit first; if space forbids it,
verify a separate explicit magic/schema resource-only candidate. Neither
variant is installed. RAM bitmaps are raw advisory metadata, NOT permission,
ownership, an atomic multi-peripheral snapshot, or an available channel.
"""
from contextlib import contextmanager
import hashlib
import json
import struct
import sys

import phase_obs_firmware as e1

MAGIC=0x00D8
SCHEMA=2
GRTC_FREE=0x23006BEC
DPPI_META=0x230074DC
PIN_META=0x2300DB30
REPLY_LEN=38
TIMED_REPLY_LEN=46
# Existing E1's wired/timer/sensor gates. No new MMIO address.
ACTIVE=e1.SAMPLE[e1.SAMPLE.index("active:"):]

# Last 7 words are raw DPPIC134/132/130, GRTC free, DIR, PIN_CNF, pin metadata.
# Two state checks bound use to the existing E1 lifecycle. The metadata read
# is not claimed atomic across the several driver containers.
SAMPLE=[
    "push {r4,lr}","bl active","cbz r0,invalid",
    f"ldr r5,={DPPI_META:#x}","ldm r5,{r0-r2}",
    f"ldr r5,={GRTC_FREE:#x}","ldr r3,[r5]","push {r0-r3}",
    f"ldr r6,={e1.GPIO:#x}","ldr r2,[r6,#0x10]","ldr r3,[r6,#0xa0]",
    f"ldr r5,={PIN_META:#x}","ldrh r5,[r5]",
    "bl active","cbz r0,invalid_saved",
    "pop {r0,r1,r6,r7}","strd r0,r1,[r4,#16]",
    "strd r6,r7,[r4,#24]","strd r2,r3,[r4,#32]","str r5,[r4,#40]",
    f"movs r0,#{SCHEMA}","strh r0,[r4,#14]",
    f"movs r0,#{REPLY_LEN}","pop {r4,pc}",
    "invalid_saved:","add sp,#16","invalid:","movs r0,#0","pop {r4,pc}",
    *ACTIVE,
]

# Same audit plus one bounded, already verified SYSCOUNTER read. It labels
# the end of the software snapshot, NOT the start, GPIO edge or exposure.
TIMED_SAMPLE=list(SAMPLE)
_i=TIMED_SAMPLE.index("bl active",TIMED_SAMPLE.index(f"ldr r5,={PIN_META:#x}"))
TIMED_SAMPLE[_i:_i+2]=[
    f"ldr r0,={e1.GRTC:#x}","ldrd r6,r7,[r0]",
    f"tst.w r7,#{e1.FLAGS:#x}","bne invalid_saved",
    "bl active","cbz r0,invalid_saved","strd r6,r7,[r4,#44]",
]
TIMED_SAMPLE[TIMED_SAMPLE.index(f"movs r0,#{REPLY_LEN}")]=f"movs r0,#{TIMED_REPLY_LEN}"

# All E1 fields preserved, append three DPPI raw values, GRTC raw value and
# P0.08 metadata. E1 magic has the exact original length/schema/semantics.
# New reply len50 fits the existing 64-byte packet, but flash is not assumed.
DUAL_REPLY_LEN=50
def dual_sample():
    source=list(e1.SAMPLE)
    at=source.index(f"movs r0,#{e1.SCHEMA}")
    end=source.index("invalid:")
    return source[:at]+[
        "ldrh r1,[r4,#12]",f"cmp r1,#{e1.MAGIC}","beq original",
        f"ldr r5,={DPPI_META:#x}","ldm r5,{r0-r2}",
        "add r5,r4,#36","stm r5!,{r0-r2}",
        f"ldr r6,={GRTC_FREE:#x}","ldr r0,[r6]","str r0,[r5,#0]",
        f"ldr r6,={PIN_META:#x}","ldrh r0,[r6]","str r0,[r5,#4]",
        f"movs r0,#{SCHEMA}","strh r0,[r4,#14]",
        f"movs r0,#{DUAL_REPLY_LEN}","pop {r4,pc}",
        "original:",*source[at:end],*source[end:],
    ]

def dual_gate(sample):
    return [
        "cmp r0,#8","bne fail","ldrb r1,[r4,#2]","cbnz r1,fail",
        "ldr r1,[r4,#8]","cbz r1,fail","ldrh r1,[r4,#12]",
        f"subs r1,#{e1.MAGIC}","cmp r1,#1","bhi fail",
        f"b.n #{sample:#x}","fail:","movs r0,#0","bx lr",".ltorg",
    ]

@contextmanager
def variant(dual,timed=False):
    original=(e1.SAMPLE,e1.MAGIC,e1.gate)
    if dual:
        e1.SAMPLE=dual_sample()
        e1.gate=dual_gate
    else:
        e1.SAMPLE=TIMED_SAMPLE if timed else SAMPLE
        e1.MAGIC=MAGIC
    try:
        yield
    finally:
        e1.SAMPLE,e1.MAGIC,e1.gate=original

def decode(payload,nonce,dual=False,timed=False):
    size=DUAL_REPLY_LEN if dual else TIMED_REPLY_LEN if timed else REPLY_LEN
    if len(payload)!=size or payload[:2]!=bytes([0,e1.OP]):
        raise ValueError("wrong resource reply")
    if payload[2:10]!=struct.pack("<IHH",nonce,MAGIC,SCHEMA):
        raise ValueError("wrong nonce/magic/schema")
    if dual:
        words=struct.unpack_from("<IIIII",payload,30)
        # Decode the original E1 data with its original envelope substituted.
        legacy=bytearray(payload[:30])
        struct.pack_into("<HH",legacy,6,e1.MAGIC,e1.SCHEMA)
        value=e1.parse_payload(bytes(legacy),nonce)
        dir_,cnf=value["gpio_direction"],value["pin_cnf"]
        d134,d132,d130,grtc,meta=words
    else:
        d134,d132,d130,grtc,dir_,cnf,meta=struct.unpack_from("<IIIIIII",payload,10)
    if meta>0xffff:
        raise ValueError("pin metadata width")
    value=dict(dppic134_raw=d134,dppic132_raw=d132,dppic130_raw=d130,
                grtc_free_mask_raw=grtc,gpio_dir=dir_,pin_cnf=cnf,
                p0_08_native_metadata_raw=meta,atomic_snapshot=False,
                actual_channel_available=False,mmio_permission_verified=False,
                frame_clock_verified=False)
    if timed:
        lo,hi=struct.unpack_from("<II",payload,38)
        if hi&e1.FLAGS:raise ValueError("invalid GRTC at snapshot end")
        value["grtc_after_read"]=lo|((hi&e1.HIGH_MASK)<<32)
        value["grtc_after_is_not_edge_timestamp"]=True
    return value

def verify(im,dual,timed=False):
    from ORCUS import mouse as M,sensor
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    allowed_ram={DPPI_META,DPPI_META+4,DPPI_META+8,GRTC_FREE,PIN_META}
    cases=0
    with Arm(im,layout=sensor.LAYOUT) as cpu:
        for p in (e1.GPIO,e1.GRTC&~0xFFF):cpu.uc.mem_map(p,4096)
        mmio_reads=[];mmio_writes=[];ram_writes=[];meta_reads=[];stack=[]
        mid_change={}
        pairs=[(1,0),(2,0)]
        pos=[0]
        def mmio_read(u,a,p,z,v,d):
            mmio_reads.append((p,z))
            if p==e1.GRTC:
                u.mem_write(p,struct.pack("<II",*pairs[pos[0]]));pos[0]+=1
                if pos[0]==(1 if timed else 2):
                    for address,new in mid_change.items():
                        u.mem_write(address,bytes([new]))
            elif not dual and not timed and p==e1.GPIO+0xa0:
                for address,new in mid_change.items():
                    u.mem_write(address,bytes([new]))
        cpu.add_hook(UC_HOOK_MEM_READ,mmio_read,begin=0x50000000,end=0x5fffffff)
        cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:mmio_writes.append((p,z)),
                     begin=0x50000000,end=0x5fffffff)
        cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:ram_writes.append((p,z)),
                     begin=0x23000000,end=0x2303ffff)
        cpu.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:meta_reads.append((p,z))
                     if p in allowed_ram else None,begin=0x23000000,end=0x2303ffff)
        cpu.add_hook(UC_HOOK_CODE,lambda u,p,z,d:stack.append(cpu.reg("sp")))
        max_stack=0
        def req(q,expected=0xa0,transport=0,timer=1,ready=1,mid=None,raw=None):
            nonlocal cases,max_stack
            if raw is None:
                raw=(0xd,5,0x87,0x6080,0xbc,0xc,0x1234)
            for p,v in zip((DPPI_META,DPPI_META+4,DPPI_META+8,GRTC_FREE,
                            e1.GPIO+0x10,e1.GPIO+0xa0,PIN_META),raw):
                cpu.put32(p,v)
            cpu.put32(e1.GPIO+0xc,1<<8)
            for p,v in ((e1.TRANSPORT,transport),(e1.TIMER_READY,timer),(e1.SENSOR_READY,ready)):
                cpu.uc.mem_write(p,bytes([v]))
            cpu.uc.mem_write(e1.PACKET,q)
            cpu.uc.mem_write(M.STATE+M.STATE_BYTES,b"\xa5"*15)
            mmio_reads.clear();mmio_writes.clear();ram_writes.clear()
            meta_reads.clear();stack.clear();pos[0]=0
            mid_change.clear();mid_change.update(mid or {})
            cpu.run(M.GROUP1,count=300)
            r=bytes(cpu.uc.mem_read(e1.PACKET,64))
            assert r[0]==expected,(q[:14].hex(),r[:14].hex())
            assert not mmio_writes
            assert all(e1.PACKET<=p and p+z<=e1.PACKET+64 or
                       sensor.LAYOUT.stack-64<=p and p+z<=sensor.LAYOUT.stack
                       for p,z in ram_writes)
            assert bytes(cpu.uc.mem_read(M.STATE+M.STATE_BYTES,15))==b"\xa5"*15
            assert cpu.reg("sp")==sensor.LAYOUT.stack
            max_stack=max(max_stack,sensor.LAYOUT.stack-min(stack))
            if expected==0xa0:
                if dual and int.from_bytes(q[12:14],"little")==e1.MAGIC:
                    assert r[3]==e1.REPLY_LENGTH
                    e1.parse_payload(r[6:6+r[3]],int.from_bytes(q[8:12],"little"))
                    assert not meta_reads
                else:
                    assert r[3]==(DUAL_REPLY_LEN if dual else TIMED_REPLY_LEN if timed else REPLY_LEN)
                    answer=decode(r[6:6+r[3]],int.from_bytes(q[8:12],"little"),dual,timed)
                    assert tuple(answer[k] for k in ("dppic134_raw","dppic132_raw",
                        "dppic130_raw","grtc_free_mask_raw","gpio_dir","pin_cnf",
                        "p0_08_native_metadata_raw"))==raw
                    assert set(meta_reads)=={(p,2 if p==PIN_META else 4) for p in allowed_ram}
                if timed:assert answer["grtc_after_read"]==pairs[0][0]|((pairs[0][1]&e1.HIGH_MASK)<<32)
                expected_mmio=28 if dual else 16 if timed else 8
                assert sum(z for _,z in mmio_reads)==expected_mmio
            else:
                assert r[3]==q[3] and r[1:]==q[1:]
            cases+=1
            return mmio_reads[:],meta_reads[:]
        def packet(**kw):
            return e1.packet(**{"magic":MAGIC,**kw})
        req(packet())
        req(packet(nonce=0x76452310),raw=(0,0,0,0,0,0,0))
        req(packet(nonce=0x88776655),raw=(0xffffffff,0x8,0x1,0xe080,0xbc,0xc,0xffff))
        if timed:
            pairs[0]=(0xffffffff,0xfffff);req(packet())
            pairs[0]=(2,e1.FLAGS);req(packet(),0xa2)
            pairs[0]=(2,0);req(packet())
        for q in [packet(length=2),packet(nonce=0),packet(magic=0),
                  packet(magic=0xffff),packet(command=0x16),packet(profile=1),packet(target=1)]:
            assert req(q,0xa2)==([],[])
        for kw in ({"transport":1},{"timer":0},{"ready":0},{"transport":2}):
            assert req(packet(),0xa2,**kw)==([],[])
        for p,v in ((e1.TRANSPORT,1),(e1.TIMER_READY,0),(e1.SENSOR_READY,0)):
            req(packet(),0xa2,mid={p:v})
            req(packet())
        if dual:
            req(packet(magic=e1.MAGIC))
        else:
            assert req(packet(magic=e1.MAGIC),0xa2)==([],[])
        return dict(cases=cases,zero_mmio_writes=True,atomic_snapshot=False,
                    max_direct_stack=max_stack,ram_writes_only_packet_stack=True,
                    state_change_rejected=3,frame_clock_verified=False,
                    e1_magic_preserved=dual)

def _build(dual,timed=False,return_build=False):
    from ORCUS import build,target
    from superlamzu import common
    from superlamzu.verify import patched_image
    from superlamzu.hexfile import Image
    from phase_literal_pool_candidate import shared_literals,free
    from phase_recipe_storage_candidate import compact_recipes
    assert target.RELEASE=="ZERO-beta10"
    manifest=json.loads((e1.ROOT/"release/beta10/installers.json").read_text())
    original={}
    for role,name in build.FILENAMES.items():
        p=build.OUTPUT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest["firmware"][role]["sha256"]
        original[role]=Image(p)
    base,_=build._candidate()
    for role,b in base.items():assert patched_image(b).mem==original[role].mem
    with variant(dual,timed),compact_recipes(),shared_literals(common,"all"):
        with e1.experiment(common) as planned:
            build._candidate()
    with variant(dual,timed),compact_recipes(),shared_literals(common,"all") as (refs,_):
        with e1.experiment(common,planned["entry"]) as info:
            builders,report=build._candidate()
    assert info==planned
    im=patched_image(builders["mouse"])
    for role in ("receiver_cpurad","receiver_cpuapp"):
        assert patched_image(builders[role]).mem==original[role].mem
    for _,goal,value in refs:assert im.u32(goal)==value
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    from capstone.arm import ARM_OP_IMM,ARM_OP_MEM,ARM_REG_PC
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.detail=True
    for pc,goal,value in refs:
        ins=next(md.disasm(im.get(pc,4),pc,count=1));o=ins.operands[1]
        assert o.type==ARM_OP_MEM and o.mem.base==ARM_REG_PC and ((pc+4)&~3)+o.mem.disp==goal
    gate=next(x for x in builders["mouse"].allocations if x["name"]=="observe_e1_gate")
    assert any(i.mnemonic.startswith("b") and i.operands and
               i.operands[-1].type==ARM_OP_IMM and i.operands[-1].imm==info["sample"]
               for i in md.disasm(im.get(info["entry"],gate["bytes"]),info["entry"]))
    checks=verify(im,dual,timed)
    from ORCUS import mouse,sensor
    from superlamzu.emulation import Arm
    from superlamzu.verify import request
    from phase_stock_probe import gpio_probe
    gpio=gpio_probe(im,mouse,sensor,Arm,request)
    from ORCUS.schedule_checks import capture_counts
    import compare_timing
    captures=[capture_counts(original["mouse"]),capture_counts(im)]
    radio=[compare_timing.radio(original["mouse"]),compare_timing.radio(im)]
    assert captures[0]==captures[1] and radio[1]<=radio[0]
    for rate in (1,2,4,8):
        assert compare_timing.wired(original["mouse"],rate)==compare_timing.wired(im,rate)
    summary=dict(mode="dual" if dual else "resource_timed" if timed else "resource_only",pools=free(builders["mouse"]),
                addresses={k:hex(v) for k,v in info.items() if isinstance(v,int)},
                checks=checks,legacy_gpio_preserved=gpio,recipe_verification=report["mouse_recipes"],
                wired_1_2_4_8k_identical=True,radio_instruction_counts_unchanged_or_less=True,
                normal_beta10_features_verified=True,receiver_unchanged=True,
                firmware_written=False,hardware_tested=False,
                existing_verification=report["verification"],
                capture_counts=captures,radio_instruction_counts=radio)
    if return_build:
        return builders,report,summary
    return summary

def build_verified():
    """Only resource_timed can be supplied to the separate manual packager."""
    sys.path.insert(0,str(e1.ROOT/"bin/source"))
    builders,report,summary=_build(False,True,True)
    assert summary["mode"]=="resource_timed" and summary["checks"]["cases"]==24
    assert summary["checks"]["zero_mmio_writes"] and summary["receiver_unchanged"]
    assert not summary["checks"]["e1_magic_preserved"]
    return builders,report,summary

def run():
    sys.path.insert(0,str(e1.ROOT/"bin/source"))
    mode=sys.argv[1:] or ["dual"]
    if mode not in (["dual"],["resource_only"],["resource_timed"]):raise ValueError("offline variant only")
    try:
        return _build(mode==["dual"],mode==["resource_timed"])
    except ValueError as exc:
        if "diagnostic allocation failed" not in str(exc):raise
        return dict(mode=mode[0],in_memory_link_failed=str(exc),
                    no_firmware_written=True,hardware_tested=False)

if __name__=="__main__":
    print(json.dumps(run(),indent=2))