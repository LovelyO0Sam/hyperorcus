"""W243 opt-in timer gate, bit 7 of the phase byte. Bank 7 throughout.
CC0 read -> CC4 pause -> CC3 release -> CC0 read. Never use CC5
(the SPI END latch) or CC2 (period clear) to launch transfers.
"""
import recipe235

TX=recipe235.TX+[
    'movw r0,#0x41c0','str r0,[r1,#12]',
    'subs r0,#256','str r0,[r1,#16]']
DMA=['cmp r3,#5','beq bank7','bhi read7','cbz r3,read7',
     'adds r0,#4','add r0,r0,r3,lsl #2','b program',
     'read7:','movs r2,#7','b program','bank7:','adds r0,#28']

# Preserve W242's feedback and continuous U write when bit 7 is clear.
# Gate mode keeps the checked sync table U=25. The user value instead
# positions release at (U-48) us, 32..57 us from the timer boundary.
# Pause at 18 us: 119 ticks from modeled 7B END to CC4.
AFTER_READ=[
    'ldrb r0,[r4,#125]','lsls r0,#25','bcc continuous',
    'ldrb r0,[r4,#80]','subs r0,#48','lsls r0,#4',
    'ldr r1,=0x5f9a354c','str r0,[r1]','movw r0,#288','str r0,[r1,#4]','movs r3,#2','continuous:']

# 1 (continuous U) and 3 (release) return to read; recovery 5 -> 6.
NEXT=['cmp r3,#3','bne next_phase','ldr r0,[r4,#76]','adds r0,#1',
      'str r0,[r4,#76]','next_phase:','cmp r3,#5','beq inc_phase',
      'cmp r3,#2','beq inc_phase','movs r3,#0','b next_done',
      'inc_phase:','adds r3,#1','next_done:']
