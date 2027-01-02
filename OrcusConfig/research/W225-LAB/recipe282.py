"""W282: Continuous Idle Stream probe (schema 0x025d), default off.

LegacyFlags bit4 (0x10) enables the probe; it is persisted like the
other legacy bits and defaults to 0, so an unconfigured W282 behaves
as W281 apart from the delivery-page exposure trade below.

When enabled, in continuous mode only (gate bit clear), a valid
on-surface empty sample that reaches the producer with an empty
queue (depth 0) has the motion bit set in the DMA sample byte
before the producer copies it, so the stock callback receives a
zero-delta motion-flagged sample (an empty report / keepalive
candidate) instead of a plain empty sample. Each such probe
increments the u16 counter at HW+146 (arm-epoch reset, wraps).
Motion, lifted, gate/adaptive and queue-nonempty samples are
never touched, so a real motion sample can neither be overwritten
nor merged away by a probe.

Receiver forwarding of zero-delta reports is NOT verified on
hardware: the receiver/host may drop, coalesce or rate-limit
them, and enabling the probe may change idle wake/report cadence.
That is why it ships default-off behind an explicit driver
switch. Downgrade note: bit4 persists in the legacy record;
W281 and older drivers reject it on readback, so switch the
probe off before downgrading.

Exposure: delivery page4 word6 switches from HW word10
(HW+40..43 vote/missed-stage bytes) to HW word36 (HW+144 stall
streak, HW+145 reserved, HW+146..147 probe counter). Adaptive
sampling therefore loses the missed-stage name on W282+ (the
stage byte itself is unchanged in RAM); gate buckets (word7),
recovery/pending (word8/9) and config (word10) are unchanged.
"""
import recipe281

share_tails = recipe281.share_tails
consumer = recipe281.consumer
guard = recipe281.guard
install = recipe281.install
TX = recipe281.TX
NEXT = recipe281.NEXT
AFTER_READ = []

IDLE_FLAG = 0x10


def should_probe(depth, gate, legacy_flags, sample_byte1):
    """Probe iff continuous, enabled, queue empty, sample empty."""
    return (depth == 0 and not gate
            and bool(legacy_flags & IDLE_FLAG)
            and not (sample_byte1 & 0x88))


def producer(b):
    # recipe281.producer behind the idle-stream probe check.
    # Entry contract is the producer's: r4=HW, r5=sample, r6=depth.
    # r0 is scratch (producer reloads it); lr is preserved by the
    # tail branch into the inner producer.
    inner = recipe281.producer(b)
    return b.code('idle282', [
        'cbnz r6,tail282',
        'ldrb r1,[r5,#1]', 'tst r1,#0x88', 'bne tail282',
        'ldr r0,[r4,#124]', 'lsls r0,#16', 'bmi tail282',
        'ldrb r0,[r4,#160]', 'tst r0,#16', 'beq tail282',
        'orr r1,#128', 'strb r1,[r5,#1]',
        'ldrh.w r0,[r4,#146]', 'adds r0,#1', 'strh.w r0,[r4,#146]',
        'tail282:', f'b.w #{inner:#x}', '.ltorg'])


def delivery(b):
    # recipe281.delivery with word6 = HW word36 (stall/reserved/
    # probe counter HW+144..147) instead of HW word10.
    assert b.image.u32(0xe06ecc8) == 0x2300e02a
    return b.code('delivery264', [
        'push {r7,lr}',
        'ldr r6,=0x23024000', 'adr r2,table',
        f'bl #{b.symbols["snapshot_words"]:#x}',
        'ldr r2,=0x2300e02e', 'ldrh r0,[r2]', 'strh r0,[r1]',
        'ldrh r0,[r2,#2]', 'strh r0,[r1,#2]',
        '.hword 0xf387,0x8810', 'pop {r7,pc}', '.ltorg', '.align 2',
        'table:', '.byte 11,0,1,13,27,25,2,36,37,34,35,31'])
