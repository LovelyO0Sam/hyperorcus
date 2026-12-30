"""Read-only GRTC evidence and bounded-read Thumb prototype, entirely offline.

This is NOT an installed ISR or a hardware timing measurement. No HEX output.
A single physical device's GRTC can be investigated as a timebase, but mouse
and receiver GRTCs are independent and require an external clock mapping.
"""
from pathlib import Path
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parent
GRTC_WORDS = 0x5F99C770
RETRY_FLAGS = 0xC0000000
HI_VALUE_MASK = 0x000FFFFF
NATIVE = {'mouse': 0x0E07B010, 'receiver_cpurad': 0x0E0B9E54}
SCRATCH_CODE = 0x23022000
SCRATCH_OUTPUT = 0x23022100

# Mirrors the stock routine's data/flag semantics but returns immediately
# when invalid; caller discards that measurement. No retries or MMIO writes.
BOUNDED = [
    f'ldr r1,={GRTC_WORDS:#x}', 'ldrd r2,r3,[r1]',
    f'tst.w r3,#{RETRY_FLAGS:#x}', 'bne invalid',
    'ubfx r3,r3,#0,#20', 'strd r2,r3,[r0]', 'movs r0,#1', 'bx lr',
    'invalid:', 'movs r0,#0', 'bx lr', '.ltorg',
]


def direct_calls(image, goal, cs):
    from capstone import CS_GRP_CALL
    from capstone.arm import ARM_OP_IMM
    hits = []
    for pc in range(image.base, image.end-3, 2):
        op = next(cs.disasm(image.get(pc,4),pc,count=1),None)
        if (op and op.group(CS_GRP_CALL) and op.operands
                and op.operands[-1].type == ARM_OP_IMM
                and op.operands[-1].imm == goal):
            hits.append(hex(pc))
    return hits


def check_role(image, role, layout, Arm, assemble, cs):
    from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_HOOK_CODE
    entry = NATIVE[role]
    if image.u32(entry+40) != GRTC_WORDS:
        raise ValueError(f'{role}: native counter literal changed; re-audit')
    calls = direct_calls(image,entry,cs)
    if not calls:
        raise ValueError(f'{role}: native counter callers no longer confirmed')
    data = assemble(BOUNDED,SCRATCH_CODE)
    valid = [(0,0), (0xFFFFFFFF,0xABCDE),
             (0,0x100000|0xFFFFF), (0xDEADBEEF,0x20012345)]
    invalid = [(0,0x40000000),(123,0x80000000),(0xFFFFFFFF,0xC00ABCDE)]
    with Arm(image,layout=layout) as cpu:
        cpu.uc.mem_map(GRTC_WORDS & ~0xFFF,4096)
        cpu.uc.mem_write(SCRATCH_CODE,data)
        mmio_reads = []
        mmio_writes = []
        instructions = []
        cpu.add_hook(UC_HOOK_MEM_READ,lambda u,a,p,z,v,x:mmio_reads.append((p,z)),
                     begin=GRTC_WORDS,end=GRTC_WORDS+7)
        cpu.add_hook(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:mmio_writes.append((p,z)),
                     begin=GRTC_WORDS & ~0xFFF,end=(GRTC_WORDS & ~0xFFF)+4095)
        cpu.add_hook(UC_HOOK_CODE,lambda u,p,z,x:instructions.append(p))
        def set_pair(lo,hi):
            cpu.uc.mem_write(GRTC_WORDS,struct.pack('<II',lo,hi))
            cpu.uc.mem_write(SCRATCH_OUTPUT,b'\xa5'*8)
            mmio_reads.clear()
            mmio_writes.clear()
            instructions.clear()
        def output():
            return bytes(cpu.uc.mem_read(SCRATCH_OUTPUT,8))

        for lo,hi in valid:
            expected=struct.pack('<II',lo,hi&HI_VALUE_MASK)
            set_pair(lo,hi)
            cpu.run(entry,SCRATCH_OUTPUT,count=80)
            assert output()==expected and not mmio_writes
            set_pair(lo,hi)
            assert cpu.run(SCRATCH_CODE,SCRATCH_OUTPUT,count=20)==1
            assert output()==expected and not mmio_writes
            assert sum(size for _,size in mmio_reads)==8

        # A perpetually invalid flag is simulated, not induced on hardware.
        for lo,hi in invalid:
            set_pair(lo,hi)
            stopped = False
            try:
                cpu.run(entry,SCRATCH_OUTPUT,count=80)
            except AssertionError as e:
                if 'instruction limit' not in str(e):
                    raise
                stopped = True
            assert stopped and output()==b'\xa5'*8 and not mmio_writes
            set_pair(lo,hi)
            assert cpu.run(SCRATCH_CODE,SCRATCH_OUTPUT,count=20)==0
            assert output()==b'\xa5'*8 and not mmio_writes
            assert sum(size for _,size in mmio_reads)==8
    return dict(native_entry=hex(entry),native_calls=calls,valid_cases=len(valid),
                invalid_cases=len(invalid),bounded_prototype_bytes=len(data),
                literal=hex(GRTC_WORDS),high_value_bits=20,
                retry_flag_mask=hex(RETRY_FLAGS))


def run():
    sys.path.insert(0,str(ROOT/'bin'/'source'))
    from ORCUS import build, receiver, sensor, target
    from superlamzu.common import assemble
    from superlamzu.emulation import Arm
    from superlamzu.hexfile import Image
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    if target.RELEASE != 'ZERO-beta10':
        raise ValueError('Recheck addresses for the new source profile')
    manifest=json.loads((ROOT/'release'/'beta10'/'installers.json').read_text(encoding='utf8'))
    cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    cs.detail=True
    out={}
    for role,layout in (('mouse',sensor.LAYOUT),('receiver_cpurad',receiver.LAYOUT)):
        path=build.OUTPUT/build.FILENAMES[role]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=manifest['firmware'][role]['sha256']:
            raise ValueError(f'{role} does not match beta10 release')
        out[role]=check_role(Image(path),role,layout,Arm,assemble,cs)
    return dict(status='offline prototype only: no hardware timing, no ISR integration',
                per_device=out, no_timer_start=True, no_hex_output=True)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
