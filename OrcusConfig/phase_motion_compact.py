"""Compact passive P0.08/GRTC bracket record; offline only.

13 bytes (52-bit before, low32 after, level) instead of 17. Native 2x bounded
GRTC reads and GPIO IN are unchanged; verify after-high matches at most a
single low32 rollover modulo 52 bits before producing a record. This record
fits the *existing constrained* queue-tail arithmetic, but actual RAM
ownership/enable flag/seqlock/hook are not proven or installed. No device I/O.
"""
from pathlib import Path
import json,struct,sys
from phase_motion_sample import PROTOTYPE,LevelBracket,GPIO_IN,GRTC,FLAGS,MASK_HI,MOD,SCRATCH_CODE

ROOT=Path(__file__).resolve().parent
BEFORE=['ubfx r3,r3,#0,#20','ubfx r12,r12,#0,#20',
        'strd r2,r3,[r0]','strd r5,r12,[r0,#8]','strb r4,[r0,#16]']
AFTER=['ubfx r3,r3,#0,#20','ubfx r12,r12,#0,#20',
       # Carry from the low subtraction is the high-word borrow.
       'subs r6,r5,r2','sbcs.w r12,r12,r3','lsls.w r12,r12,#12',
       'bne invalid',
       'strd r2,r3,[r0]','str r5,[r0,#8]','strb r4,[r0,#12]']
i=[j for j in range(len(PROTOTYPE)) if PROTOTYPE[j:j+len(BEFORE)]==BEFORE]
assert len(i)==1
COMPACT=PROTOTYPE[:i[0]]+AFTER+PROTOTYPE[i[0]+len(BEFORE):]

def decode_compact(data,epoch,clock_id):
    if len(data)!=13:raise ValueError('expected compact passive record')
    lo,hi,last,level=struct.unpack('<IIIB',data)
    if hi>MASK_HI or level not in (0,1):raise ValueError('invalid compact passive record')
    return LevelBracket(epoch,clock_id,lo|(hi<<32),last|((((hi+int(last<lo))&MASK_HI))<<32),level)

def probe_at(image,addr,code=None):
    from ORCUS import sensor,mouse
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    start=mouse.STATE+mouse.STATE_BYTES
    end=mouse.QUEUE2+298
    assert end-start==15 and start%4==0
    with Arm(image,layout=sensor.LAYOUT) as a:
        for base in (GPIO_IN&~0xfff,GRTC&~0xfff):a.uc.mem_map(base,4096)
        if code is not None:a.uc.mem_write(addr,code)
        reads=[];writes=[];pair=[(0,0),(0,0)];i=[0];ins=[]
        def read(u,x,p,z,v,d):
            reads.append((p,z))
            if p==GRTC:
                u.mem_write(p,struct.pack('<II',*pair[i[0]]));i[0]+=1
        a.add_hook(UC_HOOK_MEM_READ,read,begin=GRTC,end=GRTC+7)
        a.add_hook(UC_HOOK_MEM_READ,read,begin=GPIO_IN,end=GPIO_IN+3)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z,v)),
                   begin=0x50000000,end=0x5fffffff)
        a.add_hook(UC_HOOK_CODE,lambda u,p,z,d:ins.append(p))
        cases=[
            ((1,0),(2,0),1,1,1),
            ((1,0),(2,0),0,1,1),
            ((0xffffffff,4),(1,5),1,1,1),
            ((0xffffffff,MASK_HI),(1,0),1,1,1),
            ((1,4),(2,5),1,1,0), # >= one full low32 wrap not corroborated
            ((0xffffffff,4),(2,4),1,1,0), # low32 wrapped, high did not
            ((1,FLAGS),(2,0),1,1,0),
            ((1,0),(2,FLAGS),1,1,0),
            ((1,FLAGS),(2,FLAGS),1,0,0),
        ]
        counts=[]
        for first,last,pin,enable,want in cases:
            pair[:]=[first,last];i[0]=0
            reads.clear();writes.clear();ins.clear()
            a.put32(GPIO_IN,pin<<8)
            a.uc.mem_write(start,b'\xa5'*15)
            result=a.run(addr,start,enable,count=40)
            output=bytes(a.uc.mem_read(start,15))
            assert result==want and not writes and output[13:]==b'\xa5'*2
            if want:
                assert len(output)==15 and sum(z for _,z in reads)==20
                assert output[:13]==struct.pack('<IIIB',first[0],first[1]&MASK_HI,last[0],pin)
                d=decode_compact(output[:13],'sim','one')
                assert d.before==(first[0]|((first[1]&MASK_HI)<<32))
                assert d.after==(last[0]|((last[1]&MASK_HI)<<32))
            else:
                assert output==b'\xa5'*15
                if not enable:assert not reads
            counts.append(len(ins))
    return dict(cases=len(cases),valid_cases=4,invalid_cases=4,disabled_cases=1,
                no_mmio_writes=True,records_do_not_overwrite_two_adjacent_bytes=True,
                max_instruction_count=max(counts),record_bytes=13,
                queue_tail_arithmetic_bytes=15,queue_tail_start=hex(start),
                queue_tail_end_exclusive=hex(end),flash_location=hex(addr),
                installed=False,frame_clock_verified=False)

def run():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build
    from superlamzu.hexfile import Image
    from superlamzu.common import assemble
    import hashlib
    p=build.OUTPUT/build.FILENAMES['mouse']
    m=json.loads((ROOT/'release/beta10/installers.json').read_text())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==m['firmware']['mouse']['sha256']
    code=assemble(COMPACT,SCRATCH_CODE)
    return dict(prototype_bytes=len(code),probe=probe_at(Image(p),SCRATCH_CODE,code),
                no_hex_output=True)
if __name__=='__main__':print(json.dumps(run(),indent=2))
