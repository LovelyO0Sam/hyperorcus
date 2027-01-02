"""ORCUS ZERO beta10-derived Motion-OBS E1, strictly one-shot read-only GET.

This source does not change the staged/default builder or any device. The
experimental handler is inserted in an isolated in-memory build only. The new
GET must have profile 0, operation 51, length 8, target 0, an explicit magic
and nonzero nonce. Only an active wired, sensor-ready report thread can read
one P0.08/GRTC bracket and GPIO DIR/PIN_CNF. No new periodic activity, state,
register writes, RF action or unknown sensor register writes.
"""
from contextlib import contextmanager
from pathlib import Path
import hashlib,json,struct,sys

ROOT=Path(__file__).resolve().parent
OP=51
MAGIC=0x00D7
SCHEMA=1
REQUEST_LENGTH=8
REPLY_LENGTH=30
GRTC=0x5F99C770
GPIO=0x5F938000
FLAGS=0xC0000000
HIGH_MASK=0xFFFFF
MAX_WIDTH=8
TRANSPORT=0x2300E70C
TIMER_READY=0x2300E1F3
SENSOR_READY=0x2300F382
PACKET=0x2300D340
RELEASE='ZERO-MOTION-OBS-E1'
# Caller convention: existing group1 handler has saved r4-r7 and LR.
# r4 is the packet pointer; r0 length. No new stack allocations.
def gate(sample):
    # Full two-byte magic + nonce, request length, target zero. The main
    # observer does the identical active-state check both before and after.
    return [
        'cmp r0,#8','bne fail','ldrb r1,[r4,#2]','cbnz r1,fail',
        'ldr r1,[r4,#8]','cbz r1,fail',
        'ldrh r1,[r4,#12]',f'cmp r1,#{MAGIC}','bne fail',
        f'b.n #{sample:#x}','fail:','movs r0,#0','bx lr','.ltorg'
    ]
SAMPLE=[
    'push {r4,lr}','bl active','cbz r0,invalid',
    f'ldr r7,={GRTC:#x}','ldrd r2,r3,[r7]',f'tst.w r3,#{FLAGS:#x}','bne invalid',
    f'ldr r6,={GPIO:#x}','ldr r5,[r6,#0xc]','ubfx r5,r5,#8,#1',
    'ldrd r0,r1,[r7]',f'tst.w r1,#{FLAGS:#x}','bne invalid',
    'ubfx r3,r3,#0,#20','ubfx r1,r1,#0,#20',
    'subs r7,r0,r2','sbcs.w r12,r1,r3','lsls.w r12,r12,#12','bne invalid',
    f'cmp r7,#{MAX_WIDTH}','bhi invalid',
    # Save end-low in r7. No packet output until the second active check.
    'mov r7,r0','bl active','cbz r0,invalid',
    'orr.w r3,r3,r5,lsl #20',
    'strd r2,r3,[r4,#16]','str r7,[r4,#24]',
    # Documented GPIO read-only accesses. Not used to control anything.
    'ldr r5,[r6,#0x10]','str r5,[r4,#28]',
    'ldr r5,[r6,#0xa0]','str r5,[r4,#32]',
    f'movs r0,#{SCHEMA}','strh r0,[r4,#14]',
    f'movs r0,#{REPLY_LENGTH}','pop {r4,pc}',
    'invalid:','movs r0,#0','pop {r4,pc}',
    'active:',f'ldr r1,={TRANSPORT:#x}','ldrb r1,[r1]','cbnz r1,inactive',
    f'ldr r1,={TIMER_READY:#x}','ldrb r1,[r1]','cmp r1,#1','bne inactive',
    f'ldr r1,={SENSOR_READY:#x}','ldrb r1,[r1]','cmp r1,#1','bne inactive',
    'movs r0,#1','bx lr','inactive:','movs r0,#0','bx lr','.ltorg'
]

def insert(source,entry):
    data=list(source)
    old=['get:','cmp r0,#2','bne.w reject']
    matches=[i for i in range(len(data)) if data[i:i+len(old)]==old]
    assert len(matches)==1
    i=matches[0]
    new=['get:',f'cmp r6,#{OP}','bne ordinary_get',f'bl #{entry:#x}' if entry is not None else 'mov.w r0,#0',
         'cmp r0,#0','beq.w reject','b.w success','ordinary_get:','cmp r0,#2','bne.w reject']
    return data[:i]+new+data[i+len(old):]

@contextmanager
def experiment(common,fixed_entry=None):
    from ORCUS import mouse
    Builder=common.Builder
    original=Builder.code
    install=mouse.install
    info={}
    def code(b,name,source):
        if name!='orcus_group1':return original(b,name,source)
        if 'handler' in info:raise ValueError('duplicate experiment handler')
        # Planning pass uses exactly four bytes (MOV.W zero) instead of BL.
        # This fails closed for the new command, rather than jumping to a fake
        # address. Only the final pass has a verified actual target.
        handler=original(b,name,insert(source,fixed_entry))
        info['handler']=handler
        return handler
    def defer(b):
        install(b)
        from phase_literal_pool_candidate import free
        info['before_helpers']=free(b)
        order={end:i for i,(_,end) in enumerate(b.pools)}
        b.pools.sort(key=lambda p:(p[1]-p[0],p[0]))
        try:
            sample=original(b,'observe_e1_sample',SAMPLE)
            entry=original(b,'observe_e1_gate',gate(sample))
        except Exception as e:
            raise ValueError(f"diagnostic allocation failed; available pools {info['before_helpers']}") from e
        finally:b.pools.sort(key=lambda p:order[p[1]])
        info.update(sample=sample,entry=entry)
        if fixed_entry is not None and fixed_entry!=entry:
            raise ValueError('planning target did not reproduce after linking')
    Builder.code=code;mouse.install=defer
    try:yield info
    finally:Builder.code=original;mouse.install=install

def packet(nonce=1,magic=MAGIC,group=1,command=0x96,profile=0,op=OP,
           target=0,length=REQUEST_LENGTH):
    q=bytearray(64);q[0]=0xa0;q[2:8]=bytes((target,length,group,command,profile,op))
    q[8:14]=struct.pack('<IH',nonce,magic)
    return bytes(q)

def parse_payload(data,nonce):
    if len(data)!=REPLY_LENGTH or data[:2]!=bytes((0,OP)):
        raise ValueError('unexpected experiment reply envelope')
    if data[2:8]!=struct.pack('<IH',nonce,MAGIC) or data[8:10]!=struct.pack('<H',SCHEMA):
        raise ValueError('stale nonce or wrong schema/magic')
    lo,packed,after_low,direction,cnf=struct.unpack_from('<IIIII',data,10)
    if packed>>21:raise ValueError('reserved timestamp bits set')
    hi=packed&HIGH_MASK;before=lo|(hi<<32)
    after=after_low|(((hi+int(after_low<lo))&HIGH_MASK)<<32)
    width=(after-before)% (1<<52)
    if width>MAX_WIDTH:raise ValueError('oversize bracket')
    return dict(nonce=nonce,before=before,after=after,width_ticks=width,
                level=(packed>>20)&1,gpio_direction=direction,pin_cnf=cnf,
                pin_output=bool(direction&(1<<8)),cnf_output=bool(cnf&1),
                input_connected=not bool(cnf&2),clockpin=bool(cnf&(1<<31)),
                possible_input=(not (direction&(1<<8)) and not (cnf&3)),
                frame_clock_verified=False)

def verify_experiment(im,info):
    from ORCUS import sensor,mouse as M
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    reads=[];writes=[];ram_writes=[];depth=[];pairs=[(1,0),(2,0)];pair_i=[0];mid_change={}
    cases=0
    with Arm(im,layout=sensor.LAYOUT) as a:
        for base in (GPIO,GRTC&~0xfff):a.uc.mem_map(base,4096)
        def reader(u,x,p,z,v,d):
            reads.append((p,z))
            if p==GRTC:
                u.mem_write(GRTC,struct.pack('<II',*pairs[pair_i[0]]))
                pair_i[0]+=1
                if pair_i[0]==2:
                    # Simulated asynchronous native state transition during
                    # observation; not a write by the candidate.
                    for address,new in mid_change.items():
                        u.mem_write(address,bytes((new,)))
        a.add_hook(UC_HOOK_MEM_READ,reader,begin=GPIO,end=GPIO+0xfff)
        a.add_hook(UC_HOOK_MEM_READ,reader,begin=GRTC,end=GRTC+7)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z,v)),
                   begin=0x50000000,end=0x5fffffff)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:ram_writes.append((p,z)),
                   begin=0x23000000,end=0x2303ffff)
        a.add_hook(UC_HOOK_CODE,lambda u,p,z,d:depth.append(a.reg('sp')))
        max_stack=[]
        def req(q,first=(1,0),last=(2,0),level=1,direction=0,cnf=0,
                transport=0,timer=1,sensor_ready=1,status=0xa0,mid=None):
            nonlocal cases
            a.uc.mem_write(TRANSPORT,bytes([transport]))
            a.uc.mem_write(TIMER_READY,bytes([timer]))
            a.uc.mem_write(SENSOR_READY,bytes([sensor_ready]))
            a.put32(GPIO+0xc,level<<8)
            a.put32(GPIO+0x10,direction)
            a.put32(GPIO+0xa0,cnf)
            pairs[:]=[first,last];pair_i[0]=0
            mid_change.clear();mid_change.update(mid or {})
            reads.clear();writes.clear();ram_writes.clear();depth.clear()
            a.uc.mem_write(PACKET,q)
            # Scratch RAM beyond the native feature packet is protected by
            # sentinels; no extension uses the queue tail.
            a.uc.mem_write(M.STATE+M.STATE_BYTES,b'\xa5'*15)
            a.run(M.GROUP1,count=300)
            r=bytes(a.uc.mem_read(PACKET,64))
            assert r[0]==status,(q[:14].hex(),r[:14].hex())
            assert not writes
            assert all(PACKET<=p and p+z<=PACKET+64 or
                       sensor.LAYOUT.stack-64<=p and p+z<=sensor.LAYOUT.stack
                       for p,z in ram_writes),(q[:14].hex(),ram_writes)
            max_stack.append(sensor.LAYOUT.stack-min(depth))
            assert bytes(a.uc.mem_read(M.STATE+M.STATE_BYTES,15))==b'\xa5'*15
            assert a.reg('sp')==sensor.LAYOUT.stack
            cases+=1
            if status==0xa0:
                assert r[3]==REPLY_LENGTH
                v=parse_payload(r[6:6+REPLY_LENGTH],int.from_bytes(q[8:12],'little'))
                assert v['level']==level and v['gpio_direction']==direction and v['pin_cnf']==cnf
                assert v['before']==first[0]|((first[1]&HIGH_MASK)<<32)
                assert v['after']==last[0]|((last[1]&HIGH_MASK)<<32)
                assert sum(z for _,z in reads)==28 # 16 time + 3 GPIO words
            else:
                assert r[3]==q[3] and r[1:]==q[1:]
            return reads[:]
        for level,direction,cnf in [(0,0,0),(1,0,0),(1,1<<8,1),(0,0,2)]:
            req(packet(),level=level,direction=direction,cnf=cnf)
        req(packet(nonce=0x12345678),first=(0xffffffff,0xfffff),last=(1,0))
        req(packet(),first=(1,0),last=(9,0))
        # No peripheral access at all before rejecting malformed/inactive GETs.
        for q in (packet(length=2),packet(nonce=0),packet(magic=0),
                  packet(command=0x16),packet(profile=1),packet(target=1)):
            assert not req(q,status=0xa2)
        for kwargs in (dict(transport=1),dict(timer=0),dict(sensor_ready=0),dict(transport=2)):
            assert not req(packet(),status=0xa2,**kwargs)
        for x,y in (((1,FLAGS),(2,0)),((1,0),(2,FLAGS)),((1,0),(10,0)),
                    ((0xffffffff,2),(1,2)),((1,0),(2,1))):
            req(packet(),first=x,last=y,status=0xa2)
        for adr,new in ((TRANSPORT,1),(TIMER_READY,0),(SENSOR_READY,0)):
            req(packet(),mid={adr:new},status=0xa2)
            req(packet())
        req(packet(nonce=0x11223344));req(packet(nonce=0x55667788))
        from superlamzu.verify import request
        a.uc.mem_write(TRANSPORT,b'\0')
        a.uc.mem_write(TIMER_READY,b'\1')
        a.uc.mem_write(SENSOR_READY,b'\1')
        reads.clear();writes.clear()
        status,cap=request(a,0x96,(0,0),target=M)
        assert status==0xa0 and cap==bytes.fromhex('534c5a3101b71c03409c0028')
        assert not reads and not writes
    assert max(max_stack)==32
    return dict(cases=cases,zero_mmio_writes=True,stateless=True,
                gpio_clock_reads_only_explicit=True,ram_tail_unchanged=True,
                ram_cpu_writes_confined_to_packet_and_stack=True,
                thread_stack_restored=True,direct_max_stack_bytes=max(max_stack),
                mid_read_state_changes_rejected=3,recovery_requests_passed=3,
                nonce_checked=True,frame_clock_verified=False)

def build_verified():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build,target
    from superlamzu import common
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    from phase_literal_pool_candidate import shared_literals,free
    assert target.RELEASE=='ZERO-beta10'
    manifest=json.loads((ROOT/'release/beta10/installers.json').read_text())
    original={}
    for role,name in build.FILENAMES.items():
        p=build.OUTPUT/name
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['firmware'][role]['sha256']
        original[role]=Image(p)
    base,_=build._candidate()
    for role,b in base.items():assert patched_image(b).mem==original[role].mem
    # The generated group handler still uses the original native fallback.
    from phase_recipe_storage_candidate import compact_recipes
    with compact_recipes(),shared_literals(common,'all') as (_refs,_savings):
        with experiment(common) as planned:
            _planned_build,_planned_report=build._candidate()
    with compact_recipes(),shared_literals(common,'all') as (refs,savings):
        with experiment(common,planned['entry']) as info:
            builders,report=build._candidate()
    assert info==planned, (info,planned)
    im=patched_image(builders['mouse'])
    for role in ('receiver_cpurad','receiver_cpuapp'):
        assert patched_image(builders[role]).mem==original[role].mem
    for pc,goal,value in refs:
        assert im.u32(goal)==value
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    from capstone.arm import ARM_OP_IMM,ARM_OP_MEM,ARM_REG_PC
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.detail=True
    for pc,goal,value in refs:
        ins=next(md.disasm(im.get(pc,4),pc,count=1))
        o=ins.operands[1]
        assert o.type==ARM_OP_MEM and o.mem.base==ARM_REG_PC and ((pc+4)&~3)+o.mem.disp==goal
    alloc=next(x for x in builders['mouse'].allocations if x['name']=='observe_e1_gate')
    assert any(i.mnemonic.startswith('b') and i.operands and
               i.operands[-1].type==ARM_OP_IMM and i.operands[-1].imm==info['sample']
               for i in md.disasm(im.get(info['entry'],alloc['bytes']),info['entry']))
    tests=verify_experiment(im,info)
    from ORCUS import mouse as M,sensor
    from superlamzu.emulation import Arm
    from superlamzu.verify import request
    from phase_stock_probe import gpio_probe
    gpio=gpio_probe(im,M,sensor,Arm,request)
    from ORCUS.schedule_checks import capture_counts
    import compare_timing
    capture=[capture_counts(original['mouse']),capture_counts(im)]
    radio=[compare_timing.radio(original['mouse']),compare_timing.radio(im)]
    assert capture[0]==capture[1] and radio[1]<=radio[0],(capture,radio)
    wired={}
    for rate in (1,2,4,8):
        x=compare_timing.wired(original['mouse'],rate);y=compare_timing.wired(im,rate)
        assert x==y,(rate,x,y)
        wired[str(rate)]=y
    summary=dict(release=RELEASE,addresses={k:hex(v) for k,v in info.items() if isinstance(v,int)},
                pools=free(builders['mouse']),checks=tests,native_gpio_preserved=gpio,steady_model=dict(capture_counts=capture,radio_counts=radio,wired_identical=wired),existing_verification=report['verification'],recipe_compaction=report['mouse_recipes'],
                receiver_unchanged=True,installed=False,flash_written=False)
    return builders,report,summary

def run():
    return build_verified()[2]

if __name__=='__main__':print(json.dumps(run(),indent=2))
