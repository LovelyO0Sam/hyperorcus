"""W292: delivery primask restore fix (schema 0x0267).

W276 slimmed delivery by dropping its mrs/cpsid pair
(snapshot_words masks itself) but kept the trailing
msr primask,r7, so r7 became the caller's arbitrary
value. The only caller is GET page4 with r7=4 (even,
primask 0), so it was latent, but any other r7 parity
would mask interrupts on return. W292 drops the msr
(-4B to pools); snapshot_words restores primask itself.
"""
import recipe290

producer = recipe290.producer
share_tails = recipe290.share_tails
TX = recipe290.TX
NEXT = recipe290.NEXT
DMA = recipe290.DMA
END = recipe290.END
LENGTH = recipe290.LENGTH
install = recipe290.install
guard = recipe290.guard


def delivery(b):
    assert b.image.u32(0xe06ecc8) == 0x2300e02a
    return b.code('delivery264', [
        'push {r7,lr}',
        'ldr r6,=0x23024000', 'adr r2,table',
        f'bl #{b.symbols["snapshot_words"]:#x}',
        'ldr r2,=0x2300e02e', 'ldrh r0,[r2]', 'strh r0,[r1]',
        'ldrh r0,[r2,#2]', 'strh r0,[r1,#2]',
        'pop {r7,pc}', '.ltorg', '.align 2',
        'table:', '.byte 11,0,1,13,27,25,2,36,37,34,35,31'])
