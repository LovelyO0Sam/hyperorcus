"""Entirely offline: resource transaction around verified native Thumb routines.

Only Arm/Unicorn RAM and *fake* MMIO pages are touched. No HID import,
firmware output, installation or physical access. E2 verified native software
masks seed some cases; live GPIOTE/GPPI-handle masks and per-channel ownership
are unknown, deliberately hypothetical. This tests configuration/teardown
semantics, not captured sensor edges, secure access, electronics or latency.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
LIVE=ROOT/"backups/e2-live-observation-20261225T0503072000479Z/reader-output.json"
LIVE_SHA="4ab5f855b51bcf1756d88916c99210389dd17c1f062181843609808791ffb832"
GPIO=0x5F938000
GPIOTE=0x5F934000
GRTC=0x5F99C000
DP130=0x5F922000
DP132=0x5F991000
DP134=0x5F9B1000
TIMER132=0x5F9B2000
INSTANCE=0x23006CFC
PIN_META=0x2300DB30
CH_PIN=0x2300DBAC
GPIO_MASK=0x230074D0
HANDLE_MASK=0x230074D4
CC_MASK=0x23006BEC
D134_MASK=0x230074DC
D132_MASK=0x230074E0
D130_MASK=0x230074E4
HANDLES=0x2300DC64
SCRATCH=0x23020000
OK=0xBAD0000
EMPTY=0xBAD0002


def live_masks():
    assert hashlib.sha256(LIVE.read_bytes()).hexdigest()==LIVE_SHA
    ob=json.loads(LIVE.read_text(encoding="utf8"))["observation"]
    payload=bytes.fromhex(ob["raw_payload_hex"])
    assert len(payload)==46
    assert payload[:10]==bytes((0,51))+struct.pack("<IHH",ob["nonce"],0xD8,2)
    fields=struct.unpack_from("<IIIIIIIII",payload,10)
    assert fields[:7]==tuple(ob[k] for k in ("dppic134_raw","dppic132_raw","dppic130_raw",
                           "grtc_free_mask_raw","gpio_dir","pin_cnf","p0_08_native_metadata_raw"))
    assert fields[7]|((fields[8]&0xfffff)<<32)==ob["grtc_after_read"]
    assert not fields[8]&0xc0000000
    return {D130_MASK:fields[2],D132_MASK:fields[1],D134_MASK:fields[0],CC_MASK:fields[3]}


def tx(cpu, *, enabled=False, evidence=False, fail=None, trace=None):
    """Python orchestration of emulated native routines only.

    enabled/evidence are gates in this model, NOT firmware commands.
    Evidence requires actually proven exclusive driver ownership, initialized
    masks, per-channel permission & zero state, synchronized teardown,
    no in-flight event, bounded CC capture semantics and a rollback plan.
    Real E2 does NOT satisfy those additional requirements.
    """
    if not enabled or not evidence:
        return "disabled_or_unverified"
    start={p:cpu.u32(p) for p in (D130_MASK,D132_MASK,D134_MASK,CC_MASK,
                                  GPIO_MASK,HANDLE_MASK)}
    if (start[D130_MASK]&8==0 or start[D132_MASK]&8==0 or
        not start[CC_MASK] or start[CC_MASK]&~0xE080 or
        int.from_bytes(cpu.uc.mem_read(PIN_META,2),"little")!=0 or
        cpu.u32(GPIO+0x10)&(1<<8) or cpu.u32(GPIO+0xa0)!=0xc):
        return "precondition_rejected"
    gpio_ch=cc=handle=None
    ingress=route=enabled_route=False
    quarantined=False
    event=task=0
    old_chpin=None
    outcome="ok"
    tr=[] if trace is None else trace
    try:
        if cpu.run(0x0E07AED8,INSTANCE,SCRATCH)!=OK:
            return "no_gpiote"
        gpio_ch=cpu.byte(SCRATCH)
        if gpio_ch not in range(8):
            raise AssertionError("invalid native GPIOTE index")
        if cpu.run(0x0E07B06C,SCRATCH)!=OK:
            return "no_grtc"
        cc=cpu.byte(SCRATCH)
        if cc not in (7,13,14,15):
            raise AssertionError("invalid native GRTC index")
        if cpu.run(0x0E07C418,SCRATCH)!=OK:
            return "no_handle"
        handle=cpu.byte(SCRATCH)
        event=GPIOTE+0x100+4*gpio_ch
        task=GRTC+4*cc
        # In actual firmware this would require beforehand-confirmed
        # MMIO-read rights for these allocated channels. NOT established.
        config=GPIOTE+0x510+4*gpio_ch
        cc_config=GRTC+0x520+16*cc+0xC
        if any(cpu.u32(p) for p in (config,event,event+0x80,task+0x80,cc_config)):
            return "endpoint_not_clean"
        # Existing pin has no callback and no TE use, no pull configuration
        # pointer so stock nrfx does NOT rewrite GPIO direction/pull.
        old_chpin=bytes(cpu.uc.mem_read(CH_PIN+2*gpio_ch,2))
        in_cfg=SCRATCH+0x20;trig=SCRATCH+0x30;chp=SCRATCH+0x38
        cpu.uc.mem_write(in_cfg,struct.pack("<III",0,trig,0))
        cpu.uc.mem_write(trig,struct.pack("<II",2,chp)) # falling, allocated channel
        cpu.put32(chp,gpio_ch)
        assert cpu.run(0x0E07AA98,INSTANCE,8,in_cfg)==OK
        ingress=True
        assert cpu.u32(config)==0x20080 # mode disabled until the last step
        assert int.from_bytes(cpu.uc.mem_read(PIN_META,2),"little")==((gpio_ch<<13)|0x28)
        tr.append("configure_falling_no_gpio_pull")
        if fail=="route_race":
            # Test harness simulates a background allocation since snapshot.
            # Do not release the bit belonging to that other hypothetical owner.
            cpu.put32(D130_MASK,start[D130_MASK]&~8)
        # Stock routine has no trustworthy return status; verify postcondition.
        cpu.run(0x0E07C4F8,handle,event,task)
        if fail=="partial_bind":
            # Test-harness models a write to one endpoint being ignored.
            cpu.put32(task+0x80,0)
        pval=cpu.u32(event+0x80);sval=cpu.u32(task+0x80)
        # Native conn setup is a void-like routine. Only the complete
        # allocation record and masks can show that this handle owns the route.
        haddr=HANDLES+12*handle
        route=(cpu.u32(haddr)==0x0E089DA4 and cpu.u32(haddr+4)==0x0E089DBC
               and cpu.byte(haddr+8)==3 and cpu.u32(D130_MASK)==start[D130_MASK]&~8
               and cpu.u32(D132_MASK)==start[D132_MASK]&~8
               and cpu.u32(D134_MASK)==start[D134_MASK])
        if not route:
            if pval or sval:
                quarantined=True
                return "unknown_binding_reset_required"
            return "route_rejected"
        if pval!=0x80000003 or sval!=0x80000003:
            return "partial_binding_rejected"
        tr.append("bind_one_native_route")
        if fail=="after_bind":
            return "injected_after_bind"
        cpu.run(0x0E07C148,handle,1)
        enabled_route=True
        tr.append("enable_route_before_input")
        # int_enable=0, no per-edge ISR. Only existing GPIO driver code.
        cpu.run(0x0E07AF00,INSTANCE,8,0)
        assert cpu.u32(config)==0x20081
        tr.append("enable_event_without_irq")
        # Actual GRTC CC capture is NOT emulated here. Simulate an already
        # asserted event latch to exercise cleanup. No GRTC task trigger.
        cpu.put32(event,1)
        return "injected_after_enable" if fail=="after_enable" else outcome
    finally:
        if ingress:
            cpu.run(0x0E07A964,INSTANCE,8) # disable only owned event & IRQ
            tr.append("disable_event")
        if enabled_route or route:
            cpu.run(0x0E07C148,handle,0)
            tr.append("disable_route")
        if route:
            # Clear and verify the two KNOWN OWNED endpoints while the
            # route is still reserved; native free otherwise releases masks
            # before clearing. No actual drain/CHEN readback in this model.
            cpu.run(0x0E07C4AC,handle,event)
            cpu.run(0x0E07C4AC,handle,task)
            if fail=="uncleared_endpoint":
                # Harness only: hypothetical hardware rejected/ignored clear.
                cpu.put32(task+0x80,0x80000003)
            if cpu.u32(event+0x80) or cpu.u32(task+0x80):
                quarantined=True
            else:
                tr.append("clear_owned_endpoints_while_reserved")
                cpu.run(0x0E07C740,handle,event,task)
                assert cpu.u32(event+0x80)==cpu.u32(task+0x80)==0
                tr.append("free_route_and_clear_endpoints")
        if quarantined:
            # Uncertain owner/clear status: do not return contended resources
            # to allocator. Route/event were disabled if known; a real fault
            # would need recovery, not further writes or attempted stealing.
            tr.append("quarantine_no_free_no_claim_of_hardware_recovery")
            return "quarantine_reset_required"
        if ingress:
            # Driver pin_uninit() would restore GPIO defaults; use the
            # original no-pull trigger NONE pathway instead.
            cpu.put32(trig,0) # emulator argument only
            assert cpu.run(0x0E07AA98,INSTANCE,8,in_cfg)==OK
            assert cpu.u32(config)==0
            assert int.from_bytes(cpu.uc.mem_read(PIN_META,2),"little")==0
            # A real candidate must use a reviewed owned-channel clear/
            # metadata restoration and prove pending-event drain. These
            # two writes are explicitly the emulation harness model:
            cpu.put32(event,0)
            cpu.uc.mem_write(CH_PIN+2*gpio_ch,old_chpin)
            tr.append("clear_only_owned_event_and_restore_channel_metadata_model")
        if handle is not None:
            assert cpu.run(0x0E07C84C,handle)==OK
        if cc is not None:
            # Verified generic software flag release only, no actual CC
            # deinit or hidden hardware semantics proved by this step.
            assert cpu.run(0x0E07A4F4,CC_MASK,cc)==OK
        if gpio_ch is not None:
            assert cpu.run(0x0E07AEB0,INSTANCE,gpio_ch)==OK
        for p,v in start.items():
            expected=v&~8 if p==D130_MASK and fail=="route_race" and ingress else v
            assert cpu.u32(p)==expected,(hex(p),hex(cpu.u32(p)),hex(expected))
        assert cpu.u32(GPIO+0x10)==0xbc and cpu.u32(GPIO+0xa0)==0xc
        assert int.from_bytes(cpu.uc.mem_read(PIN_META,2),"little")==0
        tr.append("native_masks_restored_without_releasing_other_owner")


def run():
    sys.path.insert(0,str(ROOT/"bin/source"))
    from ORCUS import build,sensor,target
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
    assert target.RELEASE=="ZERO-beta10"
    path=build.OUTPUT/build.FILENAMES["mouse"]
    expected=json.loads((ROOT/"release/beta10/installers.json").read_text())["firmware"]["mouse"]["sha256"]
    assert hashlib.sha256(path.read_bytes()).hexdigest()==expected
    image=Image(path)
    live=live_masks()
    cases=[]
    def trial(name,gmask=0x20,ccmask=None,hmask=4,enabled=True,evidence=True,fail=None,
              expected="ok",dirty=False):
        with Arm(image,layout=sensor.LAYOUT) as cpu:
            assert cpu.u32(INSTANCE)==GPIOTE and cpu.byte(INSTANCE+4)==1
            for p in (GPIO,GPIOTE,GRTC,DP130,DP132):cpu.uc.mem_map(p,4096)
            for p,v in live.items():cpu.put32(p,v)
            if ccmask is not None:cpu.put32(CC_MASK,ccmask)
            cpu.put32(GPIO_MASK,gmask);cpu.put32(HANDLE_MASK,hmask)
            cpu.put32(GPIO+0x10,0xbc);cpu.put32(GPIO+0xa0,0xc)
            cpu.put32(PIN_META,0)
            # Deliberately nonzero previous ch_pin data: record metadata
            # can persist after channel free; model must restore it.
            cpu.uc.mem_write(CH_PIN,b"\xf0\x00"*8)
            if dirty:
                ch=gmask.bit_length()-1
                cpu.put32(GPIOTE+0x180+4*ch,0x80000002)
            writes=[];reads=[];tr=[]
            cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z,v)),
                         begin=0x40000000,end=0x5fffffff)
            cpu.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append((p,z)),
                         begin=0x40000000,end=0x5fffffff)
            status=tx(cpu,enabled=enabled,evidence=evidence,fail=fail,trace=tr)
            assert status==expected,(name,status,expected)
            if status!="quarantine_reset_required":
                assert bytes(cpu.uc.mem_read(CH_PIN,16))==b"\xf0\x00"*8
            else:
                assert cpu.u32(D130_MASK)==live[D130_MASK]&~8
                assert cpu.u32(D132_MASK)==live[D132_MASK]&~8
                assert cpu.u32(HANDLE_MASK)==0
                assert cpu.u32(GPIO_MASK)==0
                assert cpu.u32(CC_MASK)==live[CC_MASK]&~(1<<14)
                assert "quarantine_no_free_no_claim_of_hardware_recovery" in tr
            if status in ("disabled_or_unverified","precondition_rejected","no_gpiote","no_grtc",
                          "no_handle","endpoint_not_clean"):
                assert not writes,(name,writes)
            if not enabled or not evidence:
                assert not reads
            allowed={DP130+0x504,DP130+0x508,DP132+0x504,DP132+0x508,GPIOTE+0x358}
            if gmask:
                ch=gmask.bit_length()-1
                allowed|={GPIOTE+0x510+4*ch,GPIOTE+0x100+4*ch,GPIOTE+0x180+4*ch}
            selected=ccmask if ccmask is not None else live[CC_MASK]
            if selected:
                allowed.add(GRTC+0x80+4*(selected.bit_length()-1))
            assert all(p in allowed and z==4 for p,z,v in writes),(name,writes)
            # There must be no call-induced writes to GPIO PIN_CNF, timer,
            # GRTC CAPTURE task, GRTC clock configuration, RF or global latency.
            assert all(not GPIO<=p<GPIO+4096 for p,z,v in writes)
            cases.append(dict(name=name,status=status,emulated_mmio_writes=len(writes),trace=tr))
    trial("off",enabled=False,expected="disabled_or_unverified")
    trial("unverified",evidence=False,expected="disabled_or_unverified")
    trial("no_gpiote",gmask=0,expected="no_gpiote")
    trial("no_grtc",ccmask=0,expected="precondition_rejected")
    trial("no_handle",hmask=0,expected="no_handle")
    trial("occupied_endpoint",dirty=True,expected="endpoint_not_clean")
    trial("route_race",fail="route_race",expected="route_rejected")
    trial("partial_bind",fail="partial_bind",expected="partial_binding_rejected")
    trial("after_bind",fail="after_bind",expected="injected_after_bind")
    trial("uncleared_endpoint",fail="uncleared_endpoint",expected="quarantine_reset_required")
    trial("after_enable",fail="after_enable",expected="injected_after_enable")
    # E2 CC free mask provides these *software candidates*. Hypothesize
    # each one independently available, plus each hypothetical GPIOTE channel.
    for channel in range(8):
        for cc in (7,13,14):
            trial(f"gpio_{channel}_cc_{cc}",gmask=1<<channel,ccmask=1<<cc)
    # Explicitly show why using the attach helper on an unrelated domain
    # is not equivalent to reservation. FAKE MMIO ONLY.
    with Arm(image,layout=sensor.LAYOUT) as cpu:
        for p in (GPIOTE,GRTC,DP130,DP132,DP134,TIMER132):cpu.uc.mem_map(p,4096)
        for p,v in live.items():cpu.put32(p,v)
        cpu.put32(HANDLE_MASK,4)
        assert cpu.run(0x0E07C418,SCRATCH)==OK
        h=cpu.byte(SCRATCH)
        cpu.run(0x0E07C4F8,h,GPIOTE+0x100,GRTC+7*4)
        route_before=cpu.u32(D134_MASK)
        ctask=TIMER132+8 # TIMER COUNT task address per local header, fake page.
        cpu.run(0x0E07C44C,h,ctask)
        assert cpu.u32(ctask+0x80)==0x80000003
        assert cpu.u32(D134_MASK)==route_before==live[D134_MASK]
    return dict(hardware_access=False,flash_output=False,frame_clock_verified=False,
                cases=len(cases),native_route_config_and_rollback=cases,
                third_domain_attach_writes_but_does_not_reserve=True,
                e2_live_software_masks={hex(p):hex(v) for p,v in live.items()},
                live_gpiote_and_gppi_masks_verified=False,
                actual_capture_semantics_verified=False,
                important="fake MMIO tests only; no hardware capture candidate deployed")

if __name__=="__main__":
    print(json.dumps(run(),indent=2))