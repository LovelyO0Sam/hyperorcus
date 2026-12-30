"""E6: sample P0.08 and the existing wired SPI launch counter in one request."""
import struct
import phase_obs_firmware as base
from phase_burst_e4 import ACTIVE,verify as verify_burst

MAGIC = 0xdc
SCHEMA = 6
REPLY_LENGTH = 58
RELEASE = 'ZERO-MOTION-OBS-E6'
# At entry r7 is the ZERO state pointer. Counter at wired.OFFSET+10
# increments after SPIM START only while wired sync is enabled.
SAMPLE = [
    'push {r4,lr}', 'mov r5,r4', 'bl active', 'mov r12,r7',
    f'ldr r6,={base.GPIO:#x}', f'ldr r7,={base.GRTC:#x}',
    'adds r5,#1','ldr r0,[r6,#0xa0]','lsls r0,r0,#30','bne fail',
    'adds r5,#15','mov.w r1,#4096',
    'ldrd r0,r3,[r7]','lsrs r3,r3,#30','bne fail',
    'wait:','subs r1,#1','beq fail',
    'ldrd r2,r3,[r7]','lsrs r3,r3,#30','bne fail',
    'subs r3,r2,r0','cmp r3,#3','blo wait','cmp r3,#127','bhi fail',
    'mov r0,r2','ldr r2,[r6,#12]','lsrs r2,r2,#9','adcs r3,r3',
    'ldrb.w r2,[r12,#138]','strb r2,[r5,#1]','strb r3,[r5],#2',
    'subs r2,r5,r4','cmp r2,#64','blo wait',
    'bl active','movs r0,#6','strh r0,[r4,#14]','movs r0,#58','pop {r4,pc}',
    'fail:','subs r5,r5,r4','strh r5,[r4,#14]','movs r0,#10','pop {r4,pc}', *ACTIVE,
]


def packet(nonce):
    return base.packet(nonce=nonce,magic=MAGIC)


def parse_payload(data,nonce):
    if not nonce or data[:8]!=bytes([0,base.OP])+struct.pack('<IH',nonce,MAGIC):
        raise ValueError('wrong E6 envelope')
    if len(data)==10:
        stage = int.from_bytes(data[8:10],'little')
        reason = {0:'initial_state',1:'pin_config',64:'final_state'}.get(stage)
        if stage in range(16,64,2):
            reason = 'clock_or_gap'
        if not reason:
            raise ValueError('unknown stage')
        return dict(valid=False,reason=reason,collected=max(0,stage-16)//2,frame_clock_verified=False)
    if len(data)!=58 or data[8:10]!=b'\x06\x00':
        raise ValueError('wrong E6 length/schema')
    gaps = [b>>1 for b in data[10::2]]
    if min(gaps)<3:
        raise ValueError('short interval')
    levels = [b&1 for b in data[10::2]]
    counts = list(data[11::2])
    increments = [(b-a)&255 for a,b in zip(counts,counts[1:])]
    import itertools
    return dict(valid=True,ticks_before_gpio=list(itertools.accumulate(gaps)),
                levels=levels,spi_low=counts,spi_deltas=increments,
                ambiguous=any(d>1 for d in increments),long_gaps=sum(x>15 for x in gaps),
                counter_changed=any(increments),frame_clock_verified=False)


def verify(im,info):
    return verify_burst(im,info,diagnostics=True,spi=True)
def build_verified():
    if not __debug__:
        raise RuntimeError('assertions required')
    saved = base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment
    try:
        base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment = SAMPLE,MAGIC,RELEASE,verify
        return base.build_verified()
    finally:
        base.SAMPLE,base.MAGIC,base.RELEASE,base.verify_experiment = saved

