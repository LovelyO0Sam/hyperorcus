"""W233 moves both TIMER compares together with constant 24 us separation."""
from pathlib import Path
import recipe232

RESET = ['movs r1,#32','str.w r1,[r2,#0x540]',
         'movw r1,#416','str.w r1,[r2,#0x544]',
         'movw r1,#1120','str.w r1,[r2,#0x54c]']


def command(b,ok,fail):
    # Store 32*(read_us-68) in bits 7:6 of HW+65. Low bits count
    # remaining periods. Publish state and selector in one aligned store.
    return b.code('probe_request',[
        'ldrb r0,[r4,#2]','cbnz r0,bad','ldr r1,=0x23024000',
        'ldrb r0,[r1]','cmp r0,#3','bne bad',
        'ldrb r0,[r1,#64]','subs r0,#1','cmp r0,#2','bls bad',
        'ldrb r2,[r4,#14]','cmp r2,#3','bhi bad','lsls r2,#14',
        'adds r1,#64','movs r0,#0','str r0,[r1,#4]','str r0,[r1,#8]',
        'str r0,[r1,#12]','str r0,[r1,#16]','adds r2,#1','str r2,[r1]',f'b.w #{ok:#x}',
        'bad:',f'b.w #{fail:#x}','.ltorg'])


def install(b):
    return recipe232.install(b,paired=True)


def build():
    import firmware87
    return firmware87.build(extended=233)


if __name__=='__main__':
    b,im=build()
    b.write(Path(__file__).with_name('W233.hex'))
    print(b.pools)
