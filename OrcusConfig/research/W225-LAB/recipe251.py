"""W251: one short pause after a good motion read, always release last.
CC4=216, CC3=304..369 ticks. Leave 4 clean reads after lost tracking.
HW+116 counts remaining free-running reads. Never change SET8 mode bits.
"""
AFTER_READ = [
    'ldrb r0,[r4,#125]', 'cmp r0,#128', 'blo continuous',
    'ldrb r0,[r4,#80]', 'ldrb r2,[r4,#126]', 'cmp r2,#128', 'blo classic',
    'rsb r0,r0,#107', 'b schedule',
    'classic:', 'subs r0,#80', 'lsls r0,#1',
    'schedule:', 'addw r0,r0,#304', 'ldr r1,=0x5f9a354c',
    'str r0,[r1]', 'movs r2,#216', 'str r2,[r1,#4]',
    # Use this DMA burst, even if the deferred slot was occupied.
    'ldr r1,=0x2fc0e814', 'ldrb r0,[r1,#2]', 'orr r0,#8',
    'cmp r0,#191', 'bne idle', 'ldrb r0,[r1,#1]',
    'and r0,#136', 'cmp r0,#128', 'bne idle',
    'movs r3,#2', 'ldr r0,[r4,#116]', 'cbz r0,continuous',
    'subs r0,#1', 'b free_run',
    'idle:', 'movs r0,#4',
    'free_run:', 'str r0,[r4,#116]', 'movs r3,#3',
    'continuous:']
