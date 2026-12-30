"""In-memory experiment: reuse immutable literal words within proven recipe pools.

Only existing verified recipe pools are used. No scanning for raw 0xff/0x00
caves, no use of native/debug entrypoints, no persisted patch or HEX output.
The candidate shares exact already-allocated flash words; relocation and
literal values are independently verified after the complete build.
"""
from contextlib import contextmanager
from collections import defaultdict
from pathlib import Path
import hashlib,json,re,sys

ROOT=Path(__file__).resolve().parent
LITERAL=re.compile(r'^\s*ldr(?:\.w)?\s+(r(?:[0-9]|1[0-2])|ip|lr)\s*,\s*=(0x[0-9a-f]+|[0-9]+)\s*$',re.I)
COLD={'recipe_execute','orcus_saved_validate','orcus_save','orcus_saved_load',
      'orcus_queue_init','orcus_fps_apply','orcus_smoothing_apply',
      'orcus_recipe_dispatch','orcus_snapshot_worker','orcus_snapshot_dispatch',
      'orcus_group1','usb_control','orcus_resume_saved','native_clock_bootstrap'}
# Only transition/configuration paths added. orcus_plock_select is intentionally
# excluded because the radio slot can call it. Not guaranteed "cold" on hardware.
CONTROL=COLD|{'orcus_plock_configure','orcus_plock_timer_start','orcus_plock_timer_stop',
              'orcus_plock_timer_rate','native_clock_reconcile'}

def allocated_words(b):
    """Only valid 4-byte aligned words entirely inside prior owned allocations."""
    words=defaultdict(list)
    for alloc in b.allocations:
        a=int(alloc['address'],16);end=a+alloc['bytes']
        for p in range((a+3)&~3,end-3,4):
            raw=bytes(b.changes.get(q,b.image.mem[q]) for q in range(p,p+4))
            words[int.from_bytes(raw,'little')].append(p)
    return words

def relocated_variant(source,start,words,assemble,md):
    from capstone.arm import ARM_OP_MEM,ARM_REG_PC
    lines=list(source)
    marks=[]
    for j,line in enumerate(lines):
        match=LITERAL.fullmatch(line)
        if not match:continue
        reg,value=match[1].lower(),int(match[2],0)
        options=words.get(value,())
        if not options:continue
        # Include only targets in near range; exact displacement verified later.
        best=min(options,key=lambda a:abs(a-start))
        if abs(best-start)>3700:continue
        marker=0xe00+4*len(marks)
        if marker>0xffc:return None
        placeholder=f'ldr.w {reg},[pc,#{marker}]'
        lines[j]=placeholder
        marks.append((reg,value,best,placeholder))
    if not marks:return None
    try: data=bytearray(assemble(lines,start))
    except Exception:return None
    checked=[]
    for reg,value,goal,placeholder in marks:
        tag=assemble(placeholder,start)
        if len(tag)!=4:return None
        i=data.find(tag)
        if i<0 or i%2 or data.find(tag,i+1)>=0:return None
        pc=start+i;off=goal-((pc+4)&~3)
        if not -4095<=off<=4095 or off%4:return None
        code=assemble(f'ldr.w {reg},[pc,#{off}]',pc)
        if len(code)!=4:return None
        ins=next(md.disasm(code,pc,count=1))
        if not ins.mnemonic.startswith('ldr') or len(ins.operands)!=2:return None
        arg=ins.operands[1]
        if arg.type!=ARM_OP_MEM or arg.mem.base!=ARM_REG_PC:return None
        found=((pc+4)&~3)+arg.mem.disp
        # Capstone spells r12 as ip on some versions.
        if found!=goal or ins.reg_name(ins.operands[0].reg).replace('r12','ip')!=reg.replace('r12','ip'):
            return None
        data[i:i+4]=code
        checked.append((pc,goal,value))
    return bytes(data),checked

@contextmanager
def shared_literals(common,mode):
    Builder=common.Builder
    base=Builder.code
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.detail=True
    references=[];savings=[]
    def code(b,name,source):
        selected=COLD if mode=='cold' else CONTROL if mode=='control' else None
        if not b.target.NAME.endswith(' mouse') or (selected is not None and name not in selected):
            return base(b,name,source)
        if name in b.symbols:raise ValueError('duplicate symbol')
        words=allocated_words(b)
        src=source.splitlines() if isinstance(source,str) else list(source)
        compact=common.literal_addresses(src)
        for i,(first,end) in enumerate(b.pools):
            address=(first+1)&~1
            options=[]
            # The registered assembler branch guard can legitimately reject
            # one encoding/alignment candidate. Do NOT disable the guard;
            # simply discard that variant and try another proven pool.
            for form in (src,compact):
                try:options.append((common.assemble(form,address),[]))
                except ValueError:continue
            if not options:continue
            orig=min(len(t[0]) for t in options)
            for x in (src,compact):
                v=relocated_variant(x,address,words,common.assemble,md)
                if v:options.append(v)
            data,refs=min(options,key=lambda t:len(t[0]))
            if address+len(data)>end:continue
            b.edit(address,data,name)
            b.pools[i]=(address+len(data),end);b.symbols[name]=address
            b.allocations.append(dict(name=name,address=f'0x{address:08X}',bytes=len(data)))
            if refs:
                references.extend(refs)
                savings.append((name,orig,len(data),len(refs)))
            return address
        raise ValueError(f'no proven pool fits {name}')
    Builder.code=code
    try:yield references,savings
    finally:Builder.code=base

def free(b):
    remain=[z-a for a,z in b.pools if z>a]
    return dict(total=sum(remain),largest=max(remain,default=0),pool_sizes=remain)

def placed_probe(image,addr):
    from ORCUS import sensor
    from superlamzu.emulation import Arm
    from phase_motion_sample import GPIO_IN,GRTC,SCRATCH_DATA,FLAGS
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
    import struct
    with Arm(image,layout=sensor.LAYOUT) as a:
        for base in (GPIO_IN&~0xfff,GRTC&~0xfff):a.uc.mem_map(base,4096)
        reads=[];writes=[];pairs=[(123,0),(124,0)];counter=[0]
        def read(u,x,p,z,v,d):
            reads.append((p,z))
            if p==GRTC:
                u.mem_write(p,struct.pack('<II',*pairs[counter[0]]))
                counter[0]+=1
        a.add_hook(UC_HOOK_MEM_READ,read,begin=GRTC,end=GRTC+7)
        a.add_hook(UC_HOOK_MEM_READ,read,begin=GPIO_IN,end=GPIO_IN+3)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z,v)),
                   begin=0x50000000,end=0x5fffffff)
        cases=0
        for enabled,bad,pin in ((0,False,0),(1,False,0),(1,False,1),(1,True,1)):
            reads.clear();writes.clear();counter[0]=0
            pairs[1]=(124,FLAGS if bad else 0)
            a.put32(GPIO_IN,pin<<8)
            a.uc.mem_write(SCRATCH_DATA,b'\xa5'*17)
            ret=a.run(addr,SCRATCH_DATA,enabled,count=32)
            out=bytes(a.uc.mem_read(SCRATCH_DATA,17))
            assert not writes
            if not enabled:
                assert ret==0 and not reads and out==b'\xa5'*17
            elif bad:assert ret==0 and out==b'\xa5'*17
            else:
                assert ret==1 and out==struct.pack('<IIIIB',123,0,124,0,pin)
                assert sum(z for _,z in reads)==20
            cases+=1
    return dict(cases=cases,hardware_writes=0,flash_location=hex(addr),installed=False)

def run(mode,published=False):
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build,target
    from superlamzu import common
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    from capstone.arm import ARM_OP_MEM,ARM_REG_PC
    from phase_motion_sample import PROTOTYPE
    assert target.RELEASE=='ZERO-beta10'
    manifest=json.loads((ROOT/'release/beta10/installers.json').read_text(encoding='utf8'))
    baseline={}
    for role,name in build.FILENAMES.items():
        p=build.OUTPUT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['firmware'][role]['sha256']
        baseline[role]=Image(p)
    base,base_report=build._candidate()
    for role,b in base.items():assert patched_image(b).mem==baseline[role].mem
    with shared_literals(common,mode) as (refs,savings):
        bs,rpt=build._candidate()
    mouse=bs['mouse'];im=patched_image(mouse)
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.detail=True
    for pc,goal,value in refs:
        assert im.u32(goal)==value
        ins=next(md.disasm(im.get(pc,4),pc,count=1))
        op=ins.operands[1]
        assert op.type==ARM_OP_MEM and op.mem.base==ARM_REG_PC and ((pc+4)&~3)+op.mem.disp==goal
    for role in ('receiver_cpurad','receiver_cpuapp'):
        assert patched_image(bs[role]).mem==baseline[role].mem
    before=free(base['mouse']);after=free(mouse)
    # Explicitly preserve the native GPIO diagnostic (debug is not spare space)
    # and compare the existing steady-state timing model at all four rates.
    from ORCUS import mouse as M,sensor
    from superlamzu.emulation import Arm
    from superlamzu.verify import request
    from phase_stock_probe import gpio_probe
    gpio=gpio_probe(im,M,sensor,Arm,request)
    timing=None
    if mode in ('control','all'):
        import compare_timing
        from ORCUS.schedule_checks import capture_counts
        old=baseline['mouse']
        old_radio=compare_timing.radio(old);new_radio=compare_timing.radio(im)
        print(f'radio path baseline={old_radio} candidate={new_radio}',file=sys.stderr)
        old_capture=capture_counts(old);new_capture=capture_counts(im)
        print(f'capture counts baseline={old_capture} candidate={new_capture}',file=sys.stderr)
        timing={}
        for rate in (1,2,4,8):
            a=compare_timing.wired(old,rate)
            z=compare_timing.wired(im,rate)
            print(f'timing {rate} baseline={a} candidate={z}',file=sys.stderr)
            timing[str(rate)]=dict(baseline=a,candidate=z,identical=a==z)
        timing['radio_instruction_count']=dict(baseline=old_radio,candidate=new_radio,identical=old_radio==new_radio)
        timing['usb_spi_capture_instruction_count']=dict(baseline=old_capture,candidate=new_capture,identical=old_capture==new_capture)
    # Do not install a hook. Only check whether the validated builder can
    # allocate the unreferenced prototype in a previously proven recipe pool.
    addr=None
    extra=None
    sizes=None
    if published:
        from phase_motion_publish import PUBLISH,producer,probe_at
        # Best-fit the smaller publisher into a proven smaller interval,
        # preserve the largest interval for its caller. This is post-build
        # placement only; no previous helper or allocation is overwritten.
        mouse.pools.sort(key=lambda p:(p[1]-p[0],p[0]))
        pub=mouse.code('unconnected_passive_publisher',PUBLISH)
        addr=mouse.code('unconnected_passive_producer',producer(pub))
        sizes={a['name']:a['bytes'] for a in mouse.allocations
               if a['name'] in ('unconnected_passive_producer','unconnected_passive_publisher')}
        placed=patched_image(mouse)
        extra=probe_at(placed,addr,pub)
    else:
        try:addr=mouse.code('unconnected_passive_bracket',PROTOTYPE)
        except ValueError:pass
        if addr is not None:
            assert all(a!=addr for a,_,_ in refs)
            placed=patched_image(mouse)
            extra=placed_probe(placed,addr)
    if addr is not None:
        # Added bytes were in proven pools; no existing control-path hook.
        assert all(placed.u32(goal)==value for _,goal,value in refs)
    return dict(mode=mode,baseline_remaining=before,candidate_remaining=after,
                shared_literal_uses=len(refs),selected_optimizations=savings,
                byte_savings=sum(a-b for _,a,b,_ in savings),
                original_full_verification_passed=True,receiver_images_unchanged=True,native_gpio_preserved=gpio,steady_timing_model=timing,
                allocated_unconnected_bracket=hex(addr) if addr else None,placed_probe=extra,experimental_allocations_bytes=sizes,
                remaining_after_unconnected_allocation=free(mouse),
                installed=False,no_hex_output=True,
                important='In-memory layout only. No IRQ, no device MMIO, no flash.')
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'cold'
    if mode not in ('cold','control','all'):raise SystemExit('cold/control/all')
    print(json.dumps(run(mode,published=(len(sys.argv)>2 and sys.argv[2]=='publish')),indent=2))
