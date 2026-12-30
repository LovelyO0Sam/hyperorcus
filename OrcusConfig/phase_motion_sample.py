"""Offline, default-OFF passive P0.08 level/time bracket prototype.

Not a firmware patch, an IRQ capture, a pin configuration or an edge detector.
No HID/device access and no HEX output. The level is sampled between two
bounded same-device GRTC reads. Opposite samples establish at least one
transition in a conservative interval, never a transition count or frame rate.
"""
from pathlib import Path
from dataclasses import dataclass
import hashlib
import json
import struct
import sys

ROOT=Path(__file__).resolve().parent
GPIO_IN=0x5F93800C
PIN=8
GRTC=0x5F99C770
FLAGS=0xC0000000
MASK_HI=0xFFFFF
MOD=1<<52
SCRATCH_CODE=0x23022000
SCRATCH_DATA=0x23022100

# r0 -> 17-byte scratch record, r1 -> explicit experimental enable.
# No MMIO access with zero enable, no output on invalid GRTC read.
# Valid record is start lo/hi, end lo/hi, GPIO level. Actual pin direction,
# permissions, timebase availability, placement and overhead not validated.
PROTOTYPE=[
    'cbz r1, off',
    'push {r4,r5,r6,lr}',
    f'ldr r6,={GRTC:#x}',
    'ldrd r2,r3,[r6]',
    f'tst.w r3,#{FLAGS:#x}', 'bne invalid',
    f'ldr r4,={GPIO_IN:#x}', 'ldr r4,[r4]', 'ubfx r4,r4,#8,#1',
    'ldrd r5,r12,[r6]',
    f'tst.w r12,#{FLAGS:#x}', 'bne invalid',
    'ubfx r3,r3,#0,#20','ubfx r12,r12,#0,#20',
    'strd r2,r3,[r0]','strd r5,r12,[r0,#8]','strb r4,[r0,#16]',
    'movs r0,#1','pop {r4,r5,r6,pc}',
    'invalid:', 'movs r0,#0','pop {r4,r5,r6,pc}',
    'off:', 'movs r0,#0','bx lr','.ltorg'
]

@dataclass(frozen=True)
class LevelBracket:
    epoch: str
    clock_id: str
    before: int
    after: int
    level: int

class PassiveObserver:
    """Pure host model. No control action or pin configuration exists here."""
    def __init__(self,*,max_bracket_ticks=8,max_gap_ticks=1000):
        if not 0<max_bracket_ticks<max_gap_ticks<MOD//2:
            raise ValueError('invalid illustrative observation bounds')
        self.max_bracket_ticks=max_bracket_ticks
        self.max_gap_ticks=max_gap_ticks
        self.enabled=False
        self.previous=None
        self.stats={'accepted':0,'invalid':0,'disabled':0,'breaks':0,'opposite':0,
                    'same_level_unknown':0}
    def activate(self,enabled):
        self.enabled=bool(enabled);self.previous=None
    def invalidate(self):
        self.previous=None;self.stats['invalid']+=1
    def observe(self,s):
        if not self.enabled:
            self.stats['disabled']+=1;return {'state':'disabled'}
        if not (isinstance(s,LevelBracket) and s.epoch and s.clock_id
                and 0<=s.before<MOD and 0<=s.after<MOD and s.level in (0,1)
                and (s.after-s.before)%MOD<=self.max_bracket_ticks):
            self.invalidate();return {'state':'invalid','frame_clock_verified':False}
        old=self.previous
        self.previous=s
        self.stats['accepted']+=1
        if old is None:
            return {'state':'baseline','level':s.level,'frame_clock_verified':False}
        # Epochs and reference clocks never alias. Wrap only interpreted if
        # the forward modular time gap falls inside the supplied limit.
        gap=(s.before-old.after)%MOD
        if (old.epoch!=s.epoch or old.clock_id!=s.clock_id or gap>self.max_gap_ticks):
            self.stats['breaks']+=1
            return {'state':'new_baseline','level':s.level,'frame_clock_verified':False}
        width=(s.after-old.before)%MOD
        if s.level!=old.level:
            self.stats['opposite']+=1
            return {'state':'at_least_one_transition','from_level':old.level,'to_level':s.level,
                    'earliest_tick':old.before,'latest_tick':s.after,
                    'interval_ticks':width,'exact_edge_tick':None,
                    'transition_count':None,'frame_clock_verified':False}
        self.stats['same_level_unknown']+=1
        return {'state':'same_sampled_level','unobserved_transitions_possible':True,
                'frame_clock_verified':False}

def decode_record(data,epoch,clock_id):
    if len(data)!=17:raise ValueError('unexpected scratch record length')
    a,ah,b,bh,level=struct.unpack('<IIIIB',data)
    if ah>MASK_HI or bh>MASK_HI or level not in (0,1):
        raise ValueError('invalid passive sample record')
    return LevelBracket(epoch,clock_id,a|(ah<<32),b|(bh<<32),level)

def probe():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import target,build,sensor
    from superlamzu.common import assemble
    from superlamzu.emulation import Arm
    from superlamzu.hexfile import Image
    from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
    assert target.RELEASE=='ZERO-beta10'
    code=assemble(PROTOTYPE,SCRATCH_CODE)
    outputs={}
    for revision in ('beta7','beta10'):
        p=ROOT/f'bin/source/build/orcus/super/ORCUS_MOUSE_ZERO-{revision}_0.0.1.9.hex'
        manifest=json.loads((ROOT/'release'/revision/'installers.json').read_text(encoding='utf8'))
        assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['firmware']['mouse']['sha256']
        image=Image(p)
        with Arm(image,layout=sensor.LAYOUT) as a:
            for base in (GPIO_IN&~0xfff,GRTC&~0xfff):a.uc.mem_map(base,4096)
            a.uc.mem_write(SCRATCH_CODE,code)
            reads=[];writes=[];instructions=[]
            pairs=[(0,0),(0,0)]
            counter_pair_reads=[0]
            def read_hook(u,access,addr,size,value,data):
                reads.append((addr,size))
                if addr==GRTC:
                    i=counter_pair_reads[0]
                    assert i<2
                    u.mem_write(GRTC,struct.pack('<II',*pairs[i]))
                    counter_pair_reads[0]+=1
            a.add_hook(UC_HOOK_MEM_READ,read_hook,begin=GRTC,end=GRTC+7)
            a.add_hook(UC_HOOK_MEM_READ,read_hook,begin=GPIO_IN,end=GPIO_IN+3)
            a.add_hook(UC_HOOK_MEM_WRITE,lambda u,x,p,z,v,d:writes.append((p,z,v)),
                       begin=0x50000000,end=0x5fffffff)
            a.add_hook(UC_HOOK_CODE,lambda u,p,z,d:instructions.append(p))
            def check(first,last,word,enabled,expected):
                pairs[:]=[first,last];counter_pair_reads[0]=0
                a.put32(GPIO_IN,word)
                a.uc.mem_write(SCRATCH_DATA,b'\xa5'*17)
                reads.clear();writes.clear();instructions.clear()
                ret=a.run(SCRATCH_CODE,SCRATCH_DATA,enabled,count=32)
                data=bytes(a.uc.mem_read(SCRATCH_DATA,17))
                assert ret==expected and not writes
                if not expected:
                    assert data==b'\xa5'*17
                else:
                    assert data==struct.pack('<IIIIB',first[0],first[1]&MASK_HI,last[0],last[1]&MASK_HI,(word>>8)&1)
                    assert sum(z for _,z in reads)==20
                if not enabled:
                    assert not reads
                return len(instructions)
            disabled=check((0,FLAGS),(0,FLAGS),0,0,0)
            valid=[check((10,0),(11,0),x,1,1) for x in (0,0x100,0xffffffff,0x55)]
            valid.append(check((0xffffffff,0xfffff),(2,0),0x100,1,1))
            bad1=check((10,0x40000000),(11,0),0x100,1,0)
            bad2=check((10,0),(11,0x80000000),0x100,1,0)
            outputs[revision]=dict(valid_cases=len(valid),invalid_cases=2,disabled_cases=1,
                                   max_valid_instruction_count=max(valid),disabled_instruction_count=disabled,
                                   invalid_instruction_counts=[bad1,bad2],
                                   hardware_writes=0,installed=False)
    return dict(prototype_bytes=len(code),default_off=True,actual_image_probe=outputs,
                mmio_reads='2 bounded GRTC word-pairs + 1 GPIO-IN read when valid',no_hex_output=True,
                edge_capture_or_sensorlock_verified=False)

if __name__=='__main__':print(json.dumps(probe(),indent=2))
