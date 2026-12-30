"""Compact coherent passive bracket publisher, fully offline.

Bounded one-read-before/one-read-after, width <= 8 GRTC ticks (illustrative
measurement-quality cutoff, not a measured hardware guarantee). Full 52-bit
start plus end-low32 and level packed in 12 bytes; 16-bit generation at 12,
one unmodified byte at 14. Writer refuses an odd generation; zero generation
on wrap is deliberately invalid. A reader must bound intervening writer
publications and verify its link/clock epoch. No real hook, memory claim, flash.
"""
import json,struct,sys
from pathlib import Path
from phase_motion_sample import GPIO_IN,GRTC,FLAGS,MASK_HI,LevelBracket,MOD
ROOT=Path(__file__).resolve().parent
MAX_WIDTH=8
SCRATCH_PRODUCER=0x23022000
SCRATCH_PUBLISHER=0x23022100

PUBLISH=[
    'ldrh r6,[r0,#12]','lsls r1,r6,#31','bmi busy',
    'adds r6,#1','strh r6,[r0,#12]','dmb sy',
    'strd r2,r3,[r0]','str r5,[r0,#8]','dmb sy',
    'adds r6,#1','strh r6,[r0,#12]','movs r0,#1','bx lr',
    'busy:','movs r0,#0','bx lr'
]
def producer(publish):
    return [
        'cbz r1,off','push {r4,r5,r6,lr}',f'ldr r6,={GRTC:#x}',
        'ldrd r2,r3,[r6]',f'tst.w r3,#{FLAGS:#x}','bne invalid',
        f'ldr r4,={GPIO_IN:#x}','ldr r4,[r4]','ubfx r4,r4,#8,#1',
        'ldrd r5,r12,[r6]',f'tst.w r12,#{FLAGS:#x}','bne invalid',
        'ubfx r3,r3,#0,#20','ubfx r12,r12,#0,#20',
        'subs r6,r5,r2','sbcs.w r12,r12,r3','lsls.w r12,r12,#12','bne invalid',
        f'cmp r6,#{MAX_WIDTH}','bhi invalid',
        'orr.w r3,r3,r4,lsl #20',f'bl #{publish:#x}',
        'pop {r4,r5,r6,pc}',
        'invalid:','movs r0,#0','pop {r4,r5,r6,pc}',
        'off:','movs r0,#0','bx lr','.ltorg'
    ]

def unpack_payload(data,epoch,clock_id):
    if len(data)!=12:raise ValueError('expected12 byte bracket payload')
    lo,packed_hi,last=struct.unpack('<III',data)
    if packed_hi>>21:raise ValueError('reserved bits set')
    hi=packed_hi&MASK_HI
    before=lo|(hi<<32)
    after=last|(((hi+int(last<lo))&MASK_HI)<<32)
    if (after-before)%MOD>MAX_WIDTH:raise ValueError('bracket width outside bound')
    return LevelBracket(epoch,clock_id,before,after,(packed_hi>>20)&1)

def coherent_read(seq_before,payload,seq_after,*,epoch,clock_id,
                  last_seq=None,maximum_intervening_publications=None,
                  current_epoch=None):
    """Pure reader. Missing synchronization evidence fails closed.
    An equal even nonzero seq does NOT prove coherence under arbitrary
    writer wrap. Bound 0..32767 successful publications during the read.
    A real caller also needs epoch lifecycle/age proof and one writer.
    """
    if (not epoch or current_epoch!=epoch or not clock_id
        or type(maximum_intervening_publications) is not int
        or not 0<=maximum_intervening_publications<32768
        or type(seq_before) is not int or type(seq_after) is not int
        or not 0<seq_before<=0xffff or seq_before&1
        or seq_before!=seq_after or seq_before==last_seq):
        return None
    try:return unpack_payload(payload,epoch,clock_id)
    except ValueError:return None

def probe_at(image,producer_addr,publish_addr,code=None):
    from ORCUS import sensor,mouse
    from superlamzu.emulation import Arm
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    start=mouse.STATE+mouse.STATE_BYTES;end=mouse.QUEUE2+298
    assert end-start==15 and start%4==0
    with Arm(image,layout=sensor.LAYOUT) as a:
        for base in (GPIO_IN&~0xfff,GRTC&~0xfff):a.uc.mem_map(base,4096)
        if code:
            a.uc.mem_write(producer_addr,code[0]);a.uc.mem_write(publish_addr,code[1])
        reads=[];writes=[];ram_writes=[];pair=[(0,0),(0,0)];i=[0];ins=[]
        def read(u,x,p,z,v,d):
            reads.append((p,z))
            if p==GRTC:
                u.mem_write(p,struct.pack('<II',*pair[i[0]]));i[0]+=1
        a.add_hook(UC_HOOK_MEM_READ,read,begin=GRTC,end=GRTC+7)
        a.add_hook(UC_HOOK_MEM_READ,read,begin=GPIO_IN,end=GPIO_IN+3)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z,v)),
                   begin=0x50000000,end=0x5fffffff)
        a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:ram_writes.append((p,z,v)),
                   begin=start,end=end-1)
        a.add_hook(UC_HOOK_CODE,lambda u,p,z,d:ins.append(p))
        cases=[
            ((1,0),(2,0),1,1,0,1),
            ((1,0),(9,0),0,1,2,1), # width exactly maximum
            ((0xffffffff,4),(1,5),1,1,4,1),
            ((0xffffffff,MASK_HI),(1,0),1,1,0xfffe,1), # generation wraps to 0, discard
            ((1,4),(2,5),1,1,6,0), # high mismatch
            ((0xffffffff,4),(2,4),1,1,6,0), # low rollover without high
            ((1,0),(10,0),1,1,6,0), # width > 8
            ((1,FLAGS),(2,0),1,1,6,0),
            ((1,0),(2,FLAGS),1,1,6,0),
            ((1,0),(2,0),1,1,9,0), # odd busy generation
            ((1,FLAGS),(2,FLAGS),1,0,6,0),
        ]
        counts=[]
        for first,last,pin,enable,seq,want in cases:
            pair[:]=[first,last];i[0]=0
            reads.clear();writes.clear();ram_writes.clear();ins.clear()
            a.put32(GPIO_IN,pin<<8)
            initial=b'\xa5'*12+struct.pack('<H',seq)+b'\x7b'
            a.uc.mem_write(start,initial)
            result=a.run(producer_addr,start,enable,count=65)
            output=bytes(a.uc.mem_read(start,15))
            assert result==want and not writes and output[14]==0x7b
            if want:
                assert sum(z for _,z in reads)==20
                expected=struct.pack('<IIIHB',first[0],(first[1]&MASK_HI)|(pin<<20),
                                     last[0],(seq+2)&0xffff,0x7b)
                assert output==expected
                assert ram_writes[0]==(start+12,2,(seq+1)&0xffff)
                assert ram_writes[-1]==(start+12,2,(seq+2)&0xffff)
                assert all(start<=p and p+z<=start+14 for p,z,_ in ram_writes)
                d=unpack_payload(output[:12],'e','c')
                assert d.before==(first[0]|((first[1]&MASK_HI)<<32))
                assert d.after==(last[0]|((last[1]&MASK_HI)<<32))
            else:
                assert output==initial and not ram_writes
                if not enable:assert not reads
            counts.append(len(ins))
    return dict(cases=len(cases),valid_cases=4,invalid_or_busy_cases=6,disabled_cases=1,
                no_mmio_writes=True,enable_byte_preserved=True,ordered_generation_writes_verified=True,
                max_instruction_count=max(counts),record_bytes=12,generation_bytes=2,
                total_used_bytes=14,queue_tail_arithmetic_bytes=15,
                max_width_ticks=MAX_WIDTH,producer_address=hex(producer_addr),
                publisher_address=hex(publish_addr),installed=False,frame_clock_verified=False)

def run():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build
    from superlamzu.hexfile import Image
    from superlamzu.common import assemble
    import hashlib
    p=build.OUTPUT/build.FILENAMES['mouse']
    m=json.loads((ROOT/'release/beta10/installers.json').read_text())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==m['firmware']['mouse']['sha256']
    a=assemble(producer(SCRATCH_PUBLISHER),SCRATCH_PRODUCER)
    b=assemble(PUBLISH,SCRATCH_PUBLISHER)
    return dict(producer_bytes=len(a),publisher_bytes=len(b),total_bytes=len(a)+len(b),
                probe=probe_at(Image(p),SCRATCH_PRODUCER,SCRATCH_PUBLISHER,(a,b)),no_hex_output=True)

if __name__=='__main__':print(json.dumps(run(),indent=2))
