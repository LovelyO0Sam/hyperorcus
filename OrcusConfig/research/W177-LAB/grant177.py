"""W177 grant writer at the real first empty PERIPHCONF slot (entry 158,
0x0E1FFCF0) plus readback, DPPIC133 probe, gap scan, and cleanup of the old
entries 174..176. Table base 0x0E1FF800, max 0x100, IronSide 0x1602000E."""
from pair import assemble, M
HW_MAGIC=0x7f50; PACKET=0x2300D340; SCHEMA=0x0166; HW=0x23024000
CH0=0x5f9a0680; CH1=0x5f9a0684; CH2=0x5f9a0688; VAL=0x00030100; FF=0xffffffff
SLOT=0x0e1ffcf0; OLD0=0x0e1ffd70; OLD1=0x0e1ffd80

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

def _wline(vals,base=0):
    """Preload four words, mask interrupts, write one 16-byte MRAM line
    back-to-back (controller commits whole line on the 4th word), dsb+isb."""
    ops=[f'ldr r0,={vals[0]:#x}',f'ldr r1,={vals[1]:#x}',f'ldr r2,={vals[2]:#x}',f'ldr r3,={vals[3]:#x}',
         'cpsid i']
    for j,r in enumerate(('r0','r1','r2','r3')):
        off=base+4*j
        ops.append(f'str {r},[r5]' if off==0 else f'str {r},[r5,#{off}]')
    ops+=['dsb sy','isb','cpsie i']
    return ops

def install_grant(b,handler,route_addr,active,SCHEMA):
    peek=_peek(b)
    act=b.code('hw_active',list(active)+['.ltorg'])
    init=b.code('hw_init',[
      'push {r4,lr}','mov r4,r0','bl #0xe0745bc','cmp r4,#2','bne hw_init_done',
      'ldr r4,=0x23024000','movs r1,#0','movs r2,#0x38','hw_init_z:','subs r2,#4',
      'str r1,[r4,r2]','bne hw_init_z','ldr r1,=0x57313637','str r1,[r4,#0x30]',
      'hw_init_done:','pop {r4,pc}','.ltorg'])
    b.bl(0x0e0805ea,init,'W177 boot state init')
    # page1: PERIPHCONF readback: w0 enable, w1 addr, w2 max, w3 boot magic,
    # w4 boot version, w5 FNV(0..173 words), w6..w11 = entries 158..160 pairs.
    rd=['push {lr}']
    for j,a in enumerate((0xfff8068,0xfff806c,0xfff8070,0x2f88f980,0x2f88f984)):
        rd+=[f'ldr r0,={a:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{16+4*j}]']
    rd+=['ldr r5,[r4,#20]','movs r6,#0','ldr r7,=0x811c9dc5',
         'hw_rd_fnv:','mov r0,r5','add r0,r0,r6,lsl #2',f'bl #{peek:#x}',
         'eors r7,r0','ldr r0,=0x01000193','mul r7,r0','adds r6,#1','cmp r6,#348','blo hw_rd_fnv',
         'str r7,[r4,#36]','ldr r1,=0x4f0','add r5,r5,r1',
         'ldr r0,[r5]','str r0,[r4,#40]','ldr r0,[r5,#4]','str r0,[r4,#44]',
         'ldr r0,[r5,#8]','str r0,[r4,#48]','ldr r0,[r5,#12]','str r0,[r4,#52]',
         'ldr r0,[r5,#16]','str r0,[r4,#56]','ldr r0,[r5,#20]','str r0,[r4,#60]',
         'pop {pc}','.ltorg']
    page1=b.code('hw_page1',rd)
    # page2: DPPIC133 CHENSET 0xFF / CHENCLR 0xFF probe + last grant code
    probe=['ldr r6,=0x5f9a1000','ldr.w r0,[r6,#0x500]','str r0,[r4,#16]',
           'movs r0,#0xff','str.w r0,[r6,#0x504]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#20]',
           'movs r1,#0xff','str.w r1,[r6,#0x508]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#24]']
    probe+=['movs r0,#0']+[f'str r0,[r4,#{28+4*j}]' for j in range(1,8)]+[
      'ldr r0,=0x23024000','ldrb r0,[r0,#3]','str r0,[r4,#28]','bx lr','.ltorg']
    page2=b.code('hw_page2',probe)
    # page3: gap scan entries 0..173: w0 first FF/FF index, w1 last non-FF, w2 count
    gp=['push {lr}','movs r0,#0']+[f'str r0,[r4,#{16+4*j}]' for j in range(11)]+[
        'ldr r0,=0xffffffff','str r0,[r4,#16]','str r0,[r4,#20]',
        'ldr r5,=0x0e1ff800','movs r6,#0','movs r7,#0',
        'hw_gp_loop:','mov r0,r5','add r0,r0,r6,lsl #3',f'ldr r3,={peek|1:#x}','blx r3',
        'str r0,[r4,#60]',
        'mov r0,r5','add r0,r0,r6,lsl #3','adds r0,#4',f'ldr r3,={peek|1:#x}','blx r3',
        'ldr r2,[r4,#60]','ldr r1,=0xffffffff',
        'cmp r2,r1','bne hw_gp_nonff','cmp r0,r1','bne hw_gp_nonff',
        'ldr r1,[r4,#16]','ldr r3,=0xffffffff','cmp r1,r3','bne hw_gp_skip',
        'str r6,[r4,#16]','b hw_gp_skip',
        'hw_gp_nonff:','adds r7,#1','str r6,[r4,#20]',
        'hw_gp_skip:','adds r6,#1','cmp r6,#174','blo hw_gp_loop',
        'str r7,[r4,#24]','movs r0,#0','str r0,[r4,#60]','pop {pc}','.ltorg']
    page3=b.code('hw_page3',gp)
    # gate: active, UICR pointer/max, IronSide version; if slot 158 is still FF
    # (first stage) also verify vendor 0..173 FNV 0xB6C86AD5. Returns slot base.
    gg=['push {r4-r7,lr}',f'ldr r4,=0x23024000',f'ldr r3,={act|1:#x}','blx r3','cmp r0,#1','bne hw_gw_f1',
        'ldr r0,=0x0fff8068',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0xffffffff','cmp r0,r1','bne hw_gw_f2',
        'ldr r0,=0x0fff806c',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0x0e1ff800','cmp r0,r1','bne hw_gw_f2',
        'ldr r0,=0x0fff8070',f'ldr r3,={peek|1:#x}','blx r3','cmp r0,#0x100','bne hw_gw_f2',
        'ldr r0,=0x2f88f980',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0x4d69546f','cmp r0,r1','bne hw_gw_f3',
        'ldr r0,=0x2f88f984',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0x1602000e','cmp r0,r1','bne hw_gw_f3',
        f'ldr r0,={SLOT:#x}',f'ldr r3,={peek|1:#x}','blx r3','ldr r1,=0xffffffff','cmp r0,r1','bne hw_gw_ok',
        'ldr r5,=0x0e1ff800','movs r6,#0','ldr r7,=0x811c9dc5',
        'hw_gw_fnv:','mov r0,r5','add r0,r0,r6,lsl #2',f'ldr r3,={peek|1:#x}','blx r3','eors r7,r0','ldr r0,=0x01000193','mul r7,r0','adds r6,#1','cmp r6,#348','blo hw_gw_fnv',
        'ldr r0,=0xb6c86ad5','cmp r7,r0','bne hw_gw_f4',
        'hw_gw_ok:',f'ldr r0,={SLOT:#x}','pop {r4-r7,pc}',
        'hw_gw_f1:','movs r0,#1','b hw_gw_fail','hw_gw_f2:','movs r0,#2','b hw_gw_fail',
        'hw_gw_f3:','movs r0,#3','b hw_gw_fail','hw_gw_f4:','movs r0,#4',
        'hw_gw_fail:','strb r0,[r4,#3]','movs r0,#0','pop {r4-r7,pc}','.ltorg']
    gate=b.code('hw_gw_gate',gg)
    def phase(body,revert):
        ops=['push {r4-r7,lr}',f'ldr r4,=0x23024000',f'ldr r3,={gate|1:#x}','blx r3','cmp r0,#0','beq hw_ph_fail','mov r5,r0']+body
        ops+=['strb r0,[r4,#3]','movs r0,#1','pop {r4-r7,pc}','hw_ph_fail:','movs r0,#0','pop {r4-r7,pc}']+revert+['.ltorg']
        return ops
    def ff_checks(offs):
        out=[f'ldr r0,={FF}']
        for off in offs:
            out+=[f'ldr r1,[r5]' if off==0 else f'ldr r1,[r5,#{off}]','cmp r1,r0','bne hw_ph_s5']
        return out
    # phase1 CH0 at entry 158: line 0x0E1FFCF0 = {CH0,VAL,FF,FF}
    p1=ff_checks((0,4,8,12,16,20,24,28))+_wline([CH0,VAL,FF,FF],0)+[
        f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_r1',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_r1',
        f'ldr r0,={FF}','ldr r1,[r5,#8]','cmp r1,r0','bne hw_ph_r1','ldr r1,[r5,#12]','cmp r1,r0','bne hw_ph_r1','movs r0,#0x31']
    r1=['hw_ph_s5:','movs r0,#5','strb r0,[r4,#3]','b hw_ph_fail','hw_ph_r1:']+_wline([FF,FF,FF,FF],0)+[
        'movs r0,#6','strb r0,[r4,#3]','b hw_ph_fail']
    p1fn=b.code('hw_gw_p1',phase(p1,r1))
    # phase2 CH1 at entry 159: rewrite line = {CH0,VAL,CH1,VAL}; rollback {CH0,VAL,FF,FF}
    p2=[f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_s5',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_s5']+ff_checks((8,12,16,20,24,28))+_wline([CH0,VAL,CH1,VAL],0)+[
        f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_r2',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_r2',
        f'ldr r0,={CH1:#x}','ldr r1,[r5,#8]','cmp r0,r1','bne hw_ph_r2',f'ldr r0,={VAL:#x}','ldr r1,[r5,#12]','cmp r0,r1','bne hw_ph_r2','movs r0,#0x32']
    r2=['hw_ph_s5:','movs r0,#5','strb r0,[r4,#3]','b hw_ph_fail','hw_ph_r2:']+_wline([CH0,VAL,FF,FF],0)+[
        'movs r0,#6','strb r0,[r4,#3]','b hw_ph_fail']
    p2fn=b.code('hw_gw_p2',phase(p2,r2))
    # phase3 CH2 at entry 160: line 0x0E1FFD00 = {CH2,VAL,FF,FF}; then clear old
    # lines 0x0E1FFD70 / 0x0E1FFD80 (old entries 174..176) to erased FF.
    p3=[f'ldr r0,={CH0:#x}','ldr r1,[r5]','cmp r0,r1','bne hw_ph_s5',f'ldr r0,={VAL:#x}','ldr r1,[r5,#4]','cmp r0,r1','bne hw_ph_s5',
        f'ldr r0,={CH1:#x}','ldr r1,[r5,#8]','cmp r0,r1','bne hw_ph_s5',f'ldr r0,={VAL:#x}','ldr r1,[r5,#12]','cmp r0,r1','bne hw_ph_s5']+ff_checks((16,20,24,28))+_wline([CH2,VAL,FF,FF],16)+[
        f'ldr r0,={CH2:#x}','ldr r1,[r5,#16]','cmp r0,r1','bne hw_ph_r3',f'ldr r0,={VAL:#x}','ldr r1,[r5,#20]','cmp r0,r1','bne hw_ph_r3',
        f'ldr r0,={FF}','ldr r1,[r5,#24]','cmp r1,r0','bne hw_ph_r3','ldr r1,[r5,#28]','cmp r1,r0','bne hw_ph_r3',
        f'ldr r5,={OLD0:#x}']+_wline([FF,FF,FF,FF],0)+[f'ldr r5,={OLD1:#x}']+_wline([FF,FF,FF,FF],0)+['movs r0,#0x33']
    r3=['hw_ph_s5:','movs r0,#5','strb r0,[r4,#3]','b hw_ph_fail','hw_ph_r3:']+_wline([FF,FF,FF,FF],16)+[
        'movs r0,#6','strb r0,[r4,#3]','b hw_ph_fail']
    p3fn=b.code('hw_gw_p3',phase(p3,r3))
    # tail helpers
    reply=b.code('hw167_reply',['strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
    ok_get=b.code('hw167_okget',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#58','movs r1,#160',f'b.w #{reply:#x}','.ltorg'])
    ok_ctrl=b.code('hw167_okctrl',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#10','movs r1,#160',f'b.w #{reply:#x}','.ltorg'])
    fail=b.code('hw167_fail',['movs r0,#0','movs r1,#163',f'b.w #{reply:#x}','.ltorg'])
    passf=b.code('hw167_pass',['pop.w {r0-r7,r12,lr}',f'b.w #{route_addr:#x}','.ltorg'])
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
         'hw_getdisp:','cmp r7,#1','beq hw_doget1','cmp r7,#2','beq hw_doget2','cmp r7,#3']+far('bne',fail)+[
         f'bl #{act:#x}','cmp r0,#1']+far('bne',fail)+[f'bl #{page3:#x}',f'b.w #{ok_get:#x}',
         'hw_doget1:',f'bl #{act:#x}','cmp r0,#1']+far('bne',fail)+[f'bl #{page1:#x}',f'b.w #{ok_get:#x}',
         'hw_doget2:',f'bl #{act:#x}','cmp r0,#1']+far('bne',fail)+[f'bl #{page2:#x}',f'b.w #{ok_get:#x}',
         'hw_dogw1:',f'bl #{p1fn:#x}','cmp r0,#1']+far('bne',fail)+[f'b.w #{ok_ctrl:#x}',
         'hw_dogw2:',f'bl #{p2fn:#x}','cmp r0,#1']+far('bne',fail)+[f'b.w #{ok_ctrl:#x}',
         'hw_dogw3:',f'bl #{p3fn:#x}','cmp r0,#1']+far('bne',fail)+[f'b.w #{ok_ctrl:#x}','.ltorg']
    entry=b.code('hw167_get',ops)
    b.branch(M.GROUP1,entry,'W177 slot158 read/probe/gap/grant pages')
    return entry
