"""Read-only snapshot of owner's TIMER130 and SPIM130; no DPPIC133 / TIMER131 accesses."""
MAGIC=0x7e4a
BUS=(0x610,0x52c,0x554,0x5b0,0x5b8,0x600,0x604,0x608,0x84,0x180,0x188,0x200)
def install_probe(b,M,handler,active,schema):
 ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={M.PACKET:#x}',
 'ldrh r0,[r4,#12]',f'movw r1,#{MAGIC}','subs r7,r0,r1','cmp r7,#1','bhi.w pass',
 'ldr r0,[r4,#4]','ldr r1,=0x7a009601','cmp r0,r1','bne.w pass',
 'ldrh r0,[r4,#2]','cmp.w r0,#0x800','bne.w fail','ldr r0,[r4,#8]','cmp r0,#0','beq.w fail',
 'bl active','cmp r0,#1','bne.w fail','ldr r2,=0x23006d04','ldr r2,[r2]',
 'ldr r6,=0x5f9a5000','cmp r2,r6','bne.w fail','ldr r3,=0x2300bb80','ldr r3,[r3]','cmp r3,#1','bne.w fail',
 'ldr.w r0,[r6,#0x500]','cmp r0,#7','bne.w fail','cmp r7,#0','beq normal']
 for j,offset in enumerate(BUS):
  ops.extend([f'ldr.w r0,[r6,#{offset}]',f'str r0,[r4,#{16+j*4}]'])
 ops+=['b finish','normal:',f'ldr r5,={M.TIMER:#x}']
 for j,(reg,offset) in enumerate([('r5',0x1c0+4*k) for k in range(6)]+[('r6',x) for x in (0x80,0x8c,0x90)]+[('r5',0x304)]):
  ops.extend([f'ldr.w r0,[{reg},#{offset}]',f'str r0,[r4,#{16+j*4}]'])
 ops+=['ldr r0,=0x2300e1f0','ldrh r0,[r0]','ldr r1,=0x2300f375','ldrb r1,[r1]',
 'orr.w r0,r0,r1,lsl #16','str r0,[r4,#56]','ldr r0,=0x2300de90','ldr r0,[r0]','str r0,[r4,#60]',
 'finish:','bl active','cmp r0,#1','bne fail',f'movw r0,#{schema}','strh r0,[r4,#14]','movs r0,#58','movs r1,#160','b reply',
 'fail:','movs r0,#0','movs r1,#163','reply:','strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}',
 'pass:','pop.w {r0-r7,r12,lr}',f'b.w #{handler:#x}',*active]
 entry=b.code('route_snapshot',ops)
 b.branch(M.GROUP1,entry,'W166 diagnostic GET')
