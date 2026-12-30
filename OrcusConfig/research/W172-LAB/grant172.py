"""W172 grant-only hardware pages: boot state init, DPPIC133 probe, and
exact-gated three-phase PERIPHCONF DPPIC133 CH0/CH1/CH2 grant writer.
Table base 0x0E1FF800, max 0x100, IronSide 0x1602000E, FNV 0xB6C86AD5."""
from pair import assemble, M
HW_MAGIC=0x7f50; PACKET=0x2300D340; SCHEMA=0x0166; HW=0x23024000
CH0=0x5f9a0680; CH1=0x5f9a0684; CH2=0x5f9a0688; VAL=0x00030100; FF=0xffffffff

def _peek(b):
    return b.code('hw_peek',[
      'push {r4,lr}','mov r4,r0','.hword 0xf3ef,0x8013','push {r0}','cpsid f',
      'ldr r0,=0xe000ed14','ldr r1,[r0]','push {r1}','orr r1,#0x100','str r1,[r0]',
      'ldr r0,=0xe000ed28','movs r1,#0xff','lsls r1,#8','str r1,[r0]',
      'ldr r0,=0xe000ed24','ldr r1,[r0]','mov.w r2,#0x2000','bics r1,r2','str r1,[r0]',
      'ldr r0,=0xe000ed28','ldr r1,[r0]','push {r1}','movs r1,#0','ldr r0,[r4]',
      'ldr r3,=0xe000ed28','ldr r2,[r3]','ldr r3,[sp]','cmp r2,r3','bne hw_peek_err',
      'ldr r3,=0xe000ed24','ldr r2,[r3]','tst r2,#0x2000','beq hw_peek_ok',
      'mov.w r12,#0x2000','bics r2,r12','str r2,[r3]',
      'hw_peek_err:','movs r1,#1','movs r0,#0','hw_peek_ok:','pop {r2}','pop {r2}',
      'ldr r3,=0xe000ed14','str r2,[r3]','pop {r2}','.hword 0xf382,0x8813','pop {r4,pc}','.ltorg'])

def install_grant(b,handler,route_addr,active,SCHEMA):
    peek=_peek(b)
    act=b.code('hw_active',list(active)+['.ltorg'])
    # boot init: clear 0x23024000..0x37 and set magic at +0x30 (r0==2 selector)
    init=b.code('hw_init',[
      'push {r4,lr}','mov r4,r0','bl #0xe0745bc','cmp r4,#2','bne hw_init_done',
      'ldr r4,=0x23024000','movs r1,#0','movs r2,#0x38','hw_init_z:','subs r2,#4',
      'str r1,[r4,r2]','bne hw_init_z','ldr r1,=0x57313637','str r1,[r4,#0x30]',
      'hw_init_done:','pop {r4,pc}','.ltorg'])
    b.bl(0x0e0805ea,init,'W172 boot state init')
    # probe page2: CHENSET 0xFF then CHENCLR 0xFF
    probe=['ldr r6,=0x5f9a1000','ldr.w r0,[r6,#0x500]','str r0,[r4,#16]',
           'movs r0,#0xff','str.w r0,[r6,#0x504]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#20]',
           'movs r1,#0xff','str.w r1,[r6,#0x508]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#24]']
    probe+=['movs r0,#0']+[f'str r0,[r4,#{28+4*j}]' for j in range(1,8)]+[
      'ldr r0,=0x23024000','ldrb r0,[r0,#3]','str r0,[r4,#28]','bx lr','.ltorg']
    page2=b.code('hw_page2',probe)
    # gate: checks active, UICR pointer/max, IronSide version, FNV; returns r5=slot base
    gg=['push {r4-r7,lr}',f'ldr r4,=0x23024000',f'ldr r3,={act|1:#x}','blx r3','cmp r0,#1','bne hw_gw_f1',
        'ldr r0,=0x0fff8068',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0xffffffff','cmp r0,r1','bne hw_gw_f2',
        'ldr r0,=0x0fff806c',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0x0e1ff800','cmp r0,r1','bne hw_gw_f2',
        'ldr r0,=0x0fff8070',f'ldr r3,={peek|1:#x}','blx r3','cmp r0,#0x100','bne hw_gw_f2',
        'ldr r0,=0x2f88f980',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0x4d69546f','cmp r0,r1','bne hw_gw_f3',
        'ldr r0,=0x2f88f984',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0x1602000e','cmp r0,r1','bne hw_gw_f3',
        'ldr r5,=0x0e1ff800','movs r6,#0','ldr r7,=0x811c9dc5',
        'hw_gw_fnv:','mov r0,r5','add r0,r0,r6,lsl #2',f'ldr r3,={peek|1:#x}','blx r3','eors r7,r0','ldr r0,=0x01000193','mul r7,r0','adds r6,#1','cmp r6,#348','blo hw_gw_fnv',
        'ldr r0,=0xb6c86ad5','cmp r7,r0','bne hw_gw_f4','ldr r0,=0x0e1ffd70','pop {r4-r7,pc}',
        'hw_gw_f1:','movs r0,#1','b hw_gw_fail','hw_gw_f2:','movs r0,#2','b hw_gw_fail',
        'hw_gw_f3:','movs r0,#3','b hw_gw_fail','hw_gw_f4:','movs r0,#4',
        'hw_gw_fail:','strb r0,[r4,#3]','movs r0,#0','pop {r4-r7,pc}','.ltorg']
    gate=b.code('hw_gw_gate',gg)
    def phase(body,revert):
        ops=['push {r4-r7,lr}',f'ldr r4,=0x23024000',f'ldr r3,={gate|1:#x}','blx r3','cmp r0,#0','beq hw_ph_fail','mov r5,r0']+body
        ops+=['strb r0,[r4,#3]','movs r0,#1','pop {r4-r7,pc}','hw_ph_fail:','movs r0,#0','pop {r4-r7,pc}']+revert+['.ltorg']
        return ops
    # phase1 CH0 (full 16-byte MRAM line: CH0, VAL, FF, FF)
    p1=[f'ldr r0,={FF}','ldr r1,[r5]','cmp r1,r0','bne hw_ph_s5','ldr r1,[r5,#4]','cmp r1,r0','bne hw_ph_s5',
        'ldr r1,[r5,#8]','cmp r1,r0','bne hw_ph_s5','ldr r1,[r5,#12]','cmp r1,r0','bne hw_ph_s5',
        f'ldr r0,={CH0:#x}','str r0,[r5]',f'ldr r0,={VAL:#x}','str r0,[r5,#4]',f'ldr r0,={FF}','str r0,[r5,#8]','str r0,[r5,#12]','dsb sy',
        f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_r1',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_r1',
        f'ldr r0,={FF}','ldr r1,[r5,#8]','cmp r1,r0','bne hw_ph_r1','ldr r1,[r5,#12]','cmp r1,r0','bne hw_ph_r1','movs r0,#0x21']
    r1=['hw_ph_s5:','movs r0,#5','strb r0,[r4,#3]','b hw_ph_fail','hw_ph_r1:',f'ldr r0,={FF}','str r0,[r5]','str r0,[r5,#4]','str r0,[r5,#8]','str r0,[r5,#12]','dsb sy','movs r0,#6','strb r0,[r4,#3]','b hw_ph_fail']
    p1fn=b.code('hw_gw_p1',phase(p1,r1))
    # phase2 CH1 (rewrite full line: CH0, VAL, CH1, VAL; rollback whole line to FF)
    p2=[f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_s5',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_s5',
        f'ldr r0,={FF}','ldr r1,[r5,#8]','cmp r1,r0','bne hw_ph_s5','ldr r1,[r5,#12]','cmp r1,r0','bne hw_ph_s5',
        f'ldr r0,={CH0:#x}','str r0,[r5]',f'ldr r0,={VAL:#x}','str r0,[r5,#4]',
        f'ldr r0,={CH1:#x}','str r0,[r5,#8]',f'ldr r0,={VAL:#x}','str r0,[r5,#12]','dsb sy',
        f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_r2',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_r2',
        f'ldr r0,={CH1:#x}','ldr r1,[r5,#8]','cmp r0,r1','bne hw_ph_r2',f'ldr r0,={VAL:#x}','ldr r1,[r5,#12]','cmp r0,r1','bne hw_ph_r2','movs r0,#0x22']
    r2=['hw_ph_s5:','movs r0,#5','strb r0,[r4,#3]','b hw_ph_fail','hw_ph_r2:',f'ldr r0,={FF}','str r0,[r5]','str r0,[r5,#4]','str r0,[r5,#8]','str r0,[r5,#12]','dsb sy','movs r0,#6','strb r0,[r4,#3]','b hw_ph_fail']
    p2fn=b.code('hw_gw_p2',phase(p2,r2))
    # phase3 CH2 (full line 0x0E1FFD80: CH2, VAL, FF, FF; rollback whole line to FF)
    p3=[f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_s5',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_s5',
        f'ldr r0,={CH1:#x}','ldr r1,[r5,#8]','cmp r0,r1','bne hw_ph_s5',f'ldr r0,={VAL:#x}','ldr r1,[r5,#12]','cmp r0,r1','bne hw_ph_s5',
        f'ldr r0,={FF}','ldr r1,[r5,#16]','cmp r1,r0','bne hw_ph_s5','ldr r1,[r5,#20]','cmp r1,r0','bne hw_ph_s5',
        'ldr r1,[r5,#24]','cmp r1,r0','bne hw_ph_s5','ldr r1,[r5,#28]','cmp r1,r0','bne hw_ph_s5',
        f'ldr r0,={CH2:#x}','str r0,[r5,#16]',f'ldr r0,={VAL:#x}','str r0,[r5,#20]',f'ldr r0,={FF}','str r0,[r5,#24]','str r0,[r5,#28]','dsb sy',
        f'ldr r0,={CH2:#x}','ldr r1,[r5,#16]','cmp r0,r1','bne hw_ph_r3',f'ldr r0,={VAL:#x}','ldr r1,[r5,#20]','cmp r0,r1','bne hw_ph_r3',
        f'ldr r0,={FF}','ldr r1,[r5,#24]','cmp r1,r0','bne hw_ph_r3','ldr r1,[r5,#28]','cmp r1,r0','bne hw_ph_r3','movs r0,#0x23']
    r3=['hw_ph_s5:','movs r0,#5','strb r0,[r4,#3]','b hw_ph_fail','hw_ph_r3:',f'ldr r0,={FF}','str r0,[r5,#16]','str r0,[r5,#20]','str r0,[r5,#24]','str r0,[r5,#28]','dsb sy','movs r0,#6','strb r0,[r4,#3]','b hw_ph_fail']
    p3fn=b.code('hw_gw_p3',phase(p3,r3))
    # tail helpers
    reply=b.code('hw167_reply',['strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
    ok_get=b.code('hw167_okget',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#58','movs r1,#160',f'b.w #{reply:#x}','.ltorg'])
    ok_ctrl=b.code('hw167_okctrl',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#10','movs r1,#160',f'b.w #{reply:#x}','.ltorg'])
    fail=b.code('hw167_fail',['movs r0,#0','movs r1,#163',f'b.w #{reply:#x}','.ltorg'])
    passf=b.code('hw167_pass',['pop.w {r0-r7,r12,lr}',f'b.w #{route_addr:#x}','.ltorg'])
    # Keystone mis-encodes conditional absolute branches (bne.w/beq.w #addr);
    # use a local conditional skip followed by an unconditional far b.w.
    k=[0]; inv={'bne':'beq','beq':'bne','blo':'bhs','bhs':'blo'}
    def far(cond,target):
        k[0]+=1; lab=f'hw_sk{k[0]}'
        return [f'{inv[cond]} {lab}',f'b.w #{target:#x}',f'{lab}:']
    ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={PACKET:#x}','ldrb r0,[r4,#7]','cmp r0,#0x7a']+far('bne',passf)+[
         'ldrb r5,[r4,#5]','cmp r5,#0x96','beq hw_gethdr','cmp r5,#0x16']+far('bne',passf)+[
         'ldr r0,[r4,#4]','ldr r1,=0x7a001601','cmp r0,r1']+far('bne',passf)+['b hw_common',
         'hw_gethdr:','ldr r0,[r4,#4]','ldr r1,=0x7a009601','cmp r0,r1']+far('bne',passf)+[
         'hw_common:','ldrh r0,[r4,#2]','cmp.w r0,#0x800']+far('bne',fail)+[
         'ldr r0,[r4,#8]','cmp r0,#0']+far('beq',fail)+[
         'ldrh r0,[r4,#12]',f'movw r1,#{HW_MAGIC}','subs r7,r0,r1',
         'cmp r5,#0x96','beq hw_getdisp',
         'cmp r7,#11','beq hw_dogw1','cmp r7,#12','beq hw_dogw2','cmp r7,#13','beq hw_dogw3']+far('bne',passf)+[
         'hw_getdisp:','cmp r7,#2']+far('bne',fail)+[f'bl #{act:#x}','cmp r0,#1']+far('bne',fail)+[
         f'bl #{page2:#x}',f'b.w #{ok_get:#x}',
         'hw_dogw1:',f'bl #{p1fn:#x}','cmp r0,#1']+far('bne',fail)+[f'b.w #{ok_ctrl:#x}',
         'hw_dogw2:',f'bl #{p2fn:#x}','cmp r0,#1']+far('bne',fail)+[f'b.w #{ok_ctrl:#x}',
         'hw_dogw3:',f'bl #{p3fn:#x}','cmp r0,#1']+far('bne',fail)+[f'b.w #{ok_ctrl:#x}','.ltorg']
    entry=b.code('hw167_get',ops)
    b.branch(M.GROUP1,entry,'W172 grant/probe pages')
    return entry
