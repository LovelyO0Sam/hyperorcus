"""E5 wired-only, 32 raw P0.08 levels with bounded gaps and stage status."""
import struct
import phase_obs_firmware as base
from phase_burst_e4 import ACTIVE,verify as verify_burst

MAGIC = 0xdb
SCHEMA = 5
REPLY_LENGTH = 42
RELEASE = 'ZERO-MOTION-OBS-E5'
# The response is private to the current synchronous control request.
# On failure return a short diagnostic, never validate a partial trace.
SAMPLE = [
    'push {r4,lr}', 'mov r5,r4', 'bl active',
    f'ldr r6,={base.GPIO:#x}', f'ldr r7,={base.GRTC:#x}',
    'adds r5,#1','ldr r0,[r6,#0xa0]','lsls r0,r0,#30','bne fail',
    'adds r5,#15','add.w r12,r4,#48','mov.w r1,#4096',
    'ldrd r0,r3,[r7]','lsrs r3,r3,#30','bne fail',
    'wait:','subs r1,#1','beq fail',
    'ldrd r2,r3,[r7]','lsrs r3,r3,#30','bne fail',
    'subs r3,r2,r0','cmp r3,#3','blo wait','cmp r3,#127','bhi fail',
    'mov r0,r2','ldr r2,[r6,#12]','lsrs r2,r2,#9',
    'adcs r3,r3','strb r3,[r5],#1','cmp r5,r12','bne wait',
    'bl active','movs r0,#5','strh r0,[r4,#14]','movs r0,#42','pop {r4,pc}',
    'fail:','subs r5,r5,r4','strh r5,[r4,#14]','movs r0,#10','pop {r4,pc}', *ACTIVE,
]


def packet(nonce):
    return base.packet(nonce=nonce,magic=MAGIC)


def parse_payload(data,nonce):
    if not nonce or data[:8]!=bytes([0,base.OP])+struct.pack('<IH',nonce,MAGIC):
        raise ValueError('wrong E5 envelope')
    if len(data)==10:
        stage = int.from_bytes(data[8:10],'little')
        reason = {0:'initial_state',1:'pin_config',48:'final_state'}.get(stage)
        if 16<=stage<=47:
            reason = 'clock_or_gap'
        if not reason:
            raise ValueError('unknown stage')
        return dict(valid=False,reason=reason,collected=max(0,stage-16),frame_clock_verified=False)
    if len(data)!=42 or data[8:10]!=b'\x05\x00':
        raise ValueError('wrong E5 length/schema')
    gaps = [b>>1 for b in data[10:]]
    if min(gaps)<3:
        raise ValueError('short interval')
    levels = [b&1 for b in data[10:]]
    import itertools
    return dict(valid=True,ticks_before_gpio=list(itertools.accumulate(gaps)),
                levels=levels,long_gaps=sum(x>15 for x in gaps),
                observed_changes=sum(x!=y for x,y in zip(levels,levels[1:])),
                frame_clock_verified=False)


def verify(im,info):
    return verify_burst(im,info,diagnostics=True)


def build_verified():
    if not __debug__:
        raise RuntimeError('assertions required')
    saved = base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment
    try:
        base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment = SAMPLE,MAGIC,RELEASE,verify
        return base.build_verified()
    finally:
        base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment = saved
