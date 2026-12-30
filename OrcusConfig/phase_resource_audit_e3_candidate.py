"""Independent E3 *software-only* audit, in-memory link proof; no package/HID.

Extends the E2 resource-only model with fixed GPIOTE/GPPI software allocation
words and native GPIOTE driver state. Does not allocate anything, read
GPIOTE/DPPI/CC/SPU MMIO, check real ownership, or prove a hardware frame.
E3 distinct magic/schema; replaces the E2 experimental GET only, not beta10.
"""
import hashlib
import json
import struct
import sys
from contextlib import contextmanager
from phase_obs_firmware import ROOT
import phase_obs_firmware as e1
import phase_resource_audit_candidate as e2

MAGIC=0xD9
SCHEMA=3
LENGTH=46
GPIO_MASK=0x230074D0
GPPI_MASK=0x230074D4
GPIOTE_STATE=0x2300DBBC

SAMPLE=list(e2.SAMPLE)
pos=SAMPLE.index(f"ldr r5,={e2.PIN_META:#x}")
assert SAMPLE[pos+1]=="ldrh r5,[r5]"
SAMPLE[pos+1:pos+2]=[
    # Actual driver state byte relative to known P0.08 metadata (0x8c).
    "ldrb.w r6,[r5,#0x8c]","ldrh r5,[r5]","orr.w r5,r5,r6,lsl #16"
]
pos=SAMPLE.index("bl active",pos)
SAMPLE[pos:pos+2]=[
    f"ldr r6,={GPIO_MASK:#x}","ldm r6,{r0,r1}","push {r0,r1}",
    "bl active","cbz r0,invalid_saved","pop {r0,r1}","strd r0,r1,[r4,#44]",
]
SAMPLE[SAMPLE.index("add sp,#16")]="add sp,#24"
SAMPLE[SAMPLE.index(f"movs r0,#{e2.SCHEMA}")]=f"movs r0,#{SCHEMA}"
SAMPLE[SAMPLE.index(f"movs r0,#{e2.REPLY_LEN}")]=f"movs r0,#{LENGTH}"

@contextmanager
def experiment():
    old=e1.SAMPLE,e1.MAGIC
    e1.SAMPLE=SAMPLE;e1.MAGIC=MAGIC
    try:yield
    finally:e1.SAMPLE,e1.MAGIC=old


def parse(payload,nonce):
    if len(payload)!=LENGTH or payload[:10]!=bytes((0,e1.OP))+struct.pack("<IHH",nonce,MAGIC,SCHEMA):
        raise ValueError("invalid resource audit envelope")
    a,b,c,d,direction,cnf,packed,gpio_mask,handle_mask=struct.unpack_from("<IIIIIIIII",payload,10)
    if packed>>24:
        raise ValueError("invalid native pin/state width")
    return dict(dppic134_raw=a,dppic132_raw=b,dppic130_raw=c,grtc_free_mask_raw=d,
                gpio_dir=direction,pin_cnf=cnf,pin_metadata_raw=packed&0xffff,
                gpiote_driver_state_raw=(packed>>16)&0xff,
                gpiote_available_mask_raw=gpio_mask,gppi_handle_mask_raw=handle_mask,
                atomic_snapshot=False,actual_permission_verified=False,
                frame_clock_verified=False,hardware_capture_enabled=False)


def verify(im):
    from ORCUS import mouse as M,sensor
    from superlamzu.emulation import Arm
    from superlamzu.verify import request
    from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ,UC_HOOK_CODE
    ramfields=(e2.DPPI_META,e2.DPPI_META+4,e2.DPPI_META+8,e2.GRTC_FREE,
               e2.PIN_META,GPIOTE_STATE,GPIO_MASK,GPPI_MASK)
    with Arm(im,layout=sensor.LAYOUT) as cpu:
        cpu.uc.mem_map(e1.GPIO,4096)
        w=[];r=[];ram_w=[];meta=[];stack=[];mid={}
        def mr(u,a,p,z,v,d):
            if p in ramfields:
                meta.append((p,z))
                if p==GPPI_MASK:
                    # A model of concurrent native state transition, never
                    # a write performed by the candidate.
                    for adr,state in mid.items():u.mem_write(adr,bytes([state]))
        cpu.add_hook(UC_HOOK_MEM_READ,mr,begin=0x23000000,end=0x2303ffff)
        cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:ram_w.append((p,z)),
                     begin=0x23000000,end=0x2303ffff)
        cpu.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:r.append((p,z)),
                     begin=0x40000000,end=0x5fffffff)
        cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:w.append((p,z)),
                     begin=0x40000000,end=0x5fffffff)
        cpu.add_hook(UC_HOOK_CODE,lambda u,p,z,d:stack.append(cpu.reg("sp")))
        cases=0;max_stack=0
        def req(q,want=0xa0,state=(0,1,1),values=(9,13,251,0x6080,0xbc,0xc,0,1,0x1f,0xfffcffff),change=None):
            nonlocal cases,max_stack
            a,b,c,cc,dr,cnf,meta_word,driver,gm,hm=values
            for p,v in ((e2.DPPI_META,a),(e2.DPPI_META+4,b),(e2.DPPI_META+8,c),
                        (e2.GRTC_FREE,cc),(e1.GPIO+0x10,dr),(e1.GPIO+0xa0,cnf),
                        (GPIO_MASK,gm),(GPPI_MASK,hm)):
                cpu.put32(p,v)
            cpu.uc.mem_write(e2.PIN_META,struct.pack("<H",meta_word))
            cpu.uc.mem_write(GPIOTE_STATE,bytes([driver]))
            for p,v in zip((e1.TRANSPORT,e1.TIMER_READY,e1.SENSOR_READY),state):
                cpu.uc.mem_write(p,bytes([v]))
            cpu.uc.mem_write(e1.PACKET,q)
            cpu.uc.mem_write(M.STATE+M.STATE_BYTES,b"\xa5"*15)
            w.clear();r.clear();ram_w.clear();meta.clear();stack.clear();mid.clear();mid.update(change or {})
            cpu.run(M.GROUP1,count=300)
            reply=bytes(cpu.uc.mem_read(e1.PACKET,64))
            assert reply[0]==want,(reply[:14].hex(),want)
            assert not w
            assert all(e1.PACKET<=p and p+z<=e1.PACKET+64 or
                       sensor.LAYOUT.stack-64<=p and p+z<=sensor.LAYOUT.stack for p,z in ram_w)
            assert bytes(cpu.uc.mem_read(M.STATE+M.STATE_BYTES,15))==b"\xa5"*15
            assert cpu.reg("sp")==sensor.LAYOUT.stack
            max_stack=max(max_stack,sensor.LAYOUT.stack-min(stack))
            if want==0xa0:
                assert reply[3]==LENGTH
                dec=parse(reply[6:6+LENGTH],int.from_bytes(q[8:12],"little"))
                assert tuple(dec[k] for k in ("dppic134_raw","dppic132_raw","dppic130_raw",
                       "grtc_free_mask_raw","gpio_dir","pin_cnf","pin_metadata_raw",
                       "gpiote_driver_state_raw","gpiote_available_mask_raw","gppi_handle_mask_raw"))==values
                assert set(r)=={(e1.GPIO+0x10,4),(e1.GPIO+0xa0,4)}
                assert set(meta)==set((p,1 if p==GPIOTE_STATE else 2 if p==e2.PIN_META else 4)
                                      for p in ramfields)
            else:
                assert reply[1:]==q[1:]
            cases+=1
            return r[:],meta[:]
        def packet(**kw):return e1.packet(**{"magic":MAGIC,**kw})
        req(packet())
        req(packet(nonce=0xffffffff),values=(0,0,0,0,0,0,0xffff,0xff,0,0))
        req(packet(nonce=0x12345678),values=(0xffffffff,0xd,0xfb,0x6080,0xbc,0xc,0x1234,1,0xaa,0xff00ff00))
        for q in (packet(length=2),packet(nonce=0),packet(magic=0xd7),packet(magic=0xd8),
                  packet(command=0x16),packet(profile=1),packet(target=1),packet(magic=0)):
            assert req(q,0xa2)==([],[])
        for state in ((1,1,1),(0,0,1),(0,1,0),(2,1,1)):
            assert req(packet(),0xa2,state=state)==([],[])
        for p,v in ((e1.TRANSPORT,1),(e1.TIMER_READY,0),(e1.SENSOR_READY,0)):
            req(packet(),0xa2,change={p:v})
            req(packet())
        # Query the normal beta10 capability only in the emulator.
        status,cap=request(cpu,0x96,(0,0),target=M)
        assert status==0xa0 and cap==bytes.fromhex("534c5a3101b71c03409c0028")
        return dict(cases=cases,zero_mmio_writes=True,max_direct_stack=max_stack,
                    no_gpiote_or_dppi_mmio_read=True,no_resource_allocation=True,
                    previous_experimental_magic_rejected=True,frame_clock_verified=False)


def build_verified():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import build,target,mouse,sensor
    from superlamzu import common
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image,request
    from superlamzu.emulation import Arm
    from phase_literal_pool_candidate import shared_literals,free
    from phase_recipe_storage_candidate import compact_recipes
    from phase_stock_probe import gpio_probe
    from ORCUS.schedule_checks import capture_counts
    import compare_timing
    assert target.RELEASE=="ZERO-beta10"
    manifest=json.loads((ROOT/"release/beta10/installers.json").read_text())
    original={}
    for role,name in build.FILENAMES.items():
        p=build.OUTPUT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest["firmware"][role]["sha256"]
        original[role]=Image(p)
    base,_=build._candidate()
    for role,b in base.items():assert patched_image(b).mem==original[role].mem
    with experiment(),compact_recipes(),shared_literals(common,"all"):
        with e1.experiment(common) as planned:build._candidate()
    with experiment(),compact_recipes(),shared_literals(common,"all") as (refs,_):
        with e1.experiment(common,planned["entry"]) as info:
            builders,report=build._candidate()
    assert info==planned
    im=patched_image(builders["mouse"])
    for role in ("receiver_cpurad","receiver_cpuapp"):
        assert patched_image(builders[role]).mem==original[role].mem
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    from capstone.arm import ARM_OP_MEM,ARM_REG_PC,ARM_OP_IMM
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.detail=True
    for pc,goal,value in refs:
        assert im.u32(goal)==value
        i=next(md.disasm(im.get(pc,4),pc,count=1));o=i.operands[1]
        assert o.type==ARM_OP_MEM and o.mem.base==ARM_REG_PC and ((pc+4)&~3)+o.mem.disp==goal
    gate=next(x for x in builders["mouse"].allocations if x["name"]=="observe_e1_gate")
    assert any(i.mnemonic.startswith("b") and i.operands and
               i.operands[-1].type==ARM_OP_IMM and i.operands[-1].imm==info["sample"]
               for i in md.disasm(im.get(info["entry"],gate["bytes"]),info["entry"]))
    result=verify(im)
    gpio=gpio_probe(im,mouse,sensor,Arm,request)
    assert capture_counts(original["mouse"])==capture_counts(im)
    assert compare_timing.radio(im)<=compare_timing.radio(original["mouse"])
    for rate in (1,2,4,8):assert compare_timing.wired(original["mouse"],rate)==compare_timing.wired(im,rate)
    return dict(mode="E3 software-resource-only",addresses={k:hex(v) for k,v in info.items() if isinstance(v,int)},
                pools=free(builders["mouse"]),checks=result,legacy_gpio_preserved=gpio,
                recipe_verification=report["mouse_recipes"],receiver_unchanged=True,
                normal_timing_models_preserved=True,firmware_written=False,hardware_tested=False)

if __name__=="__main__":print(json.dumps(build_verified(),indent=2))