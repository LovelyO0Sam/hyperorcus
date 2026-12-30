"""W175 read-only diagnostics: adds SPU register peek (with fault flags), DPPIC
non-secure alias probe, and vendor DPPIC FEATURE scans for SPU132/134/130."""
from pair import assemble, M
HW_MAGIC=0x7f50; PACKET=0x2300D340; SCHEMA=0x0166; HW=0x23024000
FF=0xffffffff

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

def _dp_seq(base,off,suf):
    return [f'ldr r6,={base:#x}','ldr.w r0,[r6,#0x500]',f'str r0,[r4,#{off}]',
            'tst r0,#1',f'bne hw_dp_skip{suf}',
            'movs r1,#1','str.w r1,[r6,#0x504]','dsb sy','ldr.w r0,[r6,#0x500]',f'str r0,[r4,#{off+4}]',
            'movs r1,#1','str.w r1,[r6,#0x508]','dsb sy','ldr.w r0,[r6,#0x500]',f'str r0,[r4,#{off+8}]',
            f'b hw_dp_done{suf}',f'hw_dp_skip{suf}:',f'str r0,[r4,#{off+4}]',f'str r0,[r4,#{off+8}]',
            f'hw_dp_done{suf}:']

def _ns_probe(peek,base,off,suf):
    return [f'ldr r0,={base+0x500:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{off}]','str r1,[r4,#{off+4}]',
            'cmp r1,#0',f'bne hw_ns_skip{suf}',
            f'ldr r5,={base+0x504:#x}','movs r1,#1','str.w r1,[r5]','dsb sy',
            f'ldr r0,={base+0x500:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{off+8}]',
            f'ldr r5,={base+0x508:#x}','movs r1,#1','str.w r1,[r5]','dsb sy',
            f'ldr r0,={base+0x500:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{off+12}]',
            f'b hw_ns_done{suf}',f'hw_ns_skip{suf}:','movs r0,#0',f'str r0,[r4,#{off+8}]',f'str r0,[r4,#{off+12}]',
            f'hw_ns_done{suf}:']

def _scan(peek,lo,name,width=0x100):
    return ['push {lr}','movs r0,#0']+[f'str r0,[r4,#{20+4*j}]' for j in range(11)]+[
        'ldr r5,=0x0e1ff800','movs r6,#0','movs r7,#0',
        f'{name}_loop:','mov r0,r5','add r0,r0,r6,lsl #3',f'ldr r3,={peek|1:#x}','blx r3',
        f'ldr r1,={lo:#x}','subs r0,r0,r1',f'cmp r0,#{width}',f'bhs {name}_next',
        'mov r0,r5','add r0,r0,r6,lsl #3',f'ldr r3,={peek|1:#x}','blx r3',
        'cmp r7,#5',f'bhs {name}_next',
        'add r1,r4,#20','add r1,r1,r7,lsl #3','str r0,[r1]',
        'mov r0,r5','add r0,r0,r6,lsl #3','adds r0,#4',f'ldr r3,={peek|1:#x}','blx r3',
        'add r1,r4,#20','add r1,r1,r7,lsl #3','str r0,[r1,#4]',
        'adds r7,#1',
        f'{name}_next:','adds r6,#1','cmp r6,#174',f'blo {name}_loop',
        'str r7,[r4,#16]','pop {pc}','.ltorg']

def install_grant(b,handler,route_addr,active,SCHEMA):
    peek=_peek(b)
    act=b.code('hw_active',list(active)+['.ltorg'])
    init=b.code('hw_init',[
      'push {r4,lr}','mov r4,r0','bl #0xe0745bc','cmp r4,#2','bne hw_init_done',
      'ldr r4,=0x23024000','movs r1,#0','movs r2,#0x38','hw_init_z:','subs r2,#4',
      'str r1,[r4,r2]','bne hw_init_z','ldr r1,=0x57313637','str r1,[r4,#0x30]',
      'hw_init_done:','pop {r4,pc}','.ltorg'])
    b.bl(0x0e0805ea,init,'W175 boot state init')
    # page1: PERIPHCONF readback
    rd=['push {lr}']
    for j,a in enumerate((0xfff8068,0xfff806c,0xfff8070,0x2f88f980,0x2f88f984)):
        rd+=[f'ldr r0,={a:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{16+4*j}]']
    rd+=['ldr r5,[r4,#20]','movs r6,#0','ldr r7,=0x811c9dc5',
         'hw_rd_fnv:','mov r0,r5','add r0,r0,r6,lsl #2',f'bl #{peek:#x}',
         'eors r7,r0','ldr r0,=0x01000193','mul r7,r0','adds r6,#1','cmp r6,#348','blo hw_rd_fnv',
         'str r7,[r4,#36]','ldr r1,=0x570','add r5,r5,r1',
         'ldr r0,[r5]','str r0,[r4,#40]','ldr r0,[r5,#4]','str r0,[r4,#44]',
         'ldr r0,[r5,#8]','str r0,[r4,#48]','ldr r0,[r5,#12]','str r0,[r4,#52]',
         'ldr r0,[r5,#16]','str r0,[r4,#56]','ldr r0,[r5,#20]','str r0,[r4,#60]',
         'pop {pc}','.ltorg']
    page1=b.code('hw_page1',rd)
    # page2: DPPIC133 probe 0xFF
    probe=['ldr r6,=0x5f9a1000','ldr.w r0,[r6,#0x500]','str r0,[r4,#16]',
           'movs r0,#0xff','str.w r0,[r6,#0x504]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#20]',
           'movs r1,#0xff','str.w r1,[r6,#0x508]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#24]']
    probe+=['movs r0,#0']+[f'str r0,[r4,#{28+4*j}]' for j in range(1,8)]+[
      'ldr r0,=0x23024000','ldrb r0,[r0,#3]','str r0,[r4,#28]','bx lr','.ltorg']
    page2=b.code('hw_page2',probe)
    # page3: boot report fields
    bt=['push {lr}']
    for j,off in enumerate((0x00,0x04,0x08,0x14,0x24,0x28,0x2C,0x30,0x34,0x38,0x3C,0x40)):
        bt+=[f'ldr r0,={0x2f88f980+off:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{16+4*j}]']
    bt+=['pop {pc}','.ltorg']
    page3=b.code('hw_page3',bt)
    # page4: SPU133 vendor scan
    page4=b.code('hw_page4',_scan(peek,0x5f9a0000,'hw_sc',0x600))
    # page5: control probe DPPIC130/132/133/134
    cp=[]
    for i,(base,suf) in enumerate(((0x5f922000,'a'),(0x5f991000,'b'),(0x5f9a1000,'c'),(0x5f9b1000,'d'))):
        cp+=_dp_seq(base,16+12*i,suf)
    cp+=['bx lr','.ltorg']
    page5=b.code('hw_page5',cp)
    # page6: SPU register reads via peek; w0..w5 values, w6..w11 fault flags (r1)
    sregs=(0x5f9a0508,0x5f9a0510,0x5f9a0514,0x5f9a0680,0x5f990680,0x5f9b0680)
    sr=['push {lr}']
    for j,a in enumerate(sregs):
        sr+=[f'ldr r0,={a:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{16+4*j}]',f'str r1,[r4,#{40+4*j}]']
    sr+=['pop {pc}','.ltorg']
    page6=b.code('hw_page6',sr)
    # page7: non-secure alias probe DPPIC133 (0x4F9A1000) and DPPIC132 (0x4F991000)
    ns=['push {lr}']+_ns_probe(peek,0x4f9a1000,16,'a')+_ns_probe(peek,0x4f991000,32,'b')+[
        'movs r0,#0']+[f'str r0,[r4,#{48+4*j}]' for j in range(4)]+['pop {pc}','.ltorg']
    page7=b.code('hw_page7',ns)
    # pages 8/9/10: vendor DPPIC FEATURE scans SPU132 / SPU134 / SPU130
    page8=b.code('hw_page8',_scan(peek,0x5f990600,'hw_s132'))
    page9=b.code('hw_page9',_scan(peek,0x5f9b0600,'hw_s134'))
    page10=b.code('hw_page10',_scan(peek,0x5f920600,'hw_s130'))
    # page11: find first erased (FF/FF) entry and count non-erased entries 0..173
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
    page11=b.code('hw_page11',gp)
    # page12: fault-safe peek TIMER131 (0x5F9A3000) and TIMER130 (0x5F9A2000)
    tr=(0x5f9a3510,0x5f9a3508,0x5f9a3200,0x5f9a3540,0x5f9a2510,0x5f9a2508)
    tp=['push {lr}']
    for j,a in enumerate(tr[:4]):
        tp+=[f'ldr r0,={a:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{16+4*j}]',f'str r1,[r4,#{32+4*j}]']
    for j,a in enumerate(tr[4:]):
        tp+=[f'ldr r0,={a:#x}',f'bl #{peek:#x}',f'str r0,[r4,#{48+4*j}]',f'str r1,[r4,#{56+4*j}]']
    tp+=['pop {pc}','.ltorg']
    page12=b.code('hw_page12',tp)
    # tail helpers
    reply=b.code('hw167_reply',['strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
    ok_get=b.code('hw167_okget',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#58','movs r1,#160',f'b.w #{reply:#x}','.ltorg'])
    fail=b.code('hw167_fail',['movs r0,#0','movs r1,#163',f'b.w #{reply:#x}','.ltorg'])
    passf=b.code('hw167_pass',['pop.w {r0-r7,r12,lr}',f'b.w #{route_addr:#x}','.ltorg'])
    k=[0]; inv={'bne':'beq','beq':'bne','blo':'bhs','bhs':'blo'}
    def far(cond,target):
        k[0]+=1; lab=f'hw_sk{k[0]}'
        return [f'{inv[cond]} {lab}',f'b.w #{target:#x}',f'{lab}:']
    pages=[page1,page2,page3,page4,page5,page6,page7,page8,page9,page10,page11,page12]
    disp=['hw_getdisp:','cmp r7,#1','beq hw_doget1']
    for n in range(2,12):
        disp+= [f'cmp r7,#{n}',f'beq hw_doget{n}']
    disp+=['cmp r7,#12']+far('bne',fail)
    tail=[f'bl #{act:#x}','cmp r0,#1']+far('bne',fail)+[f'bl #{page12:#x}',f'b.w #{ok_get:#x}']
    for n in range(1,12):
        tail+= [f'hw_doget{n}:',f'bl #{act:#x}','cmp r0,#1']+far('bne',fail)+[f'bl #{pages[n-1]:#x}',f'b.w #{ok_get:#x}']
    ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={PACKET:#x}','ldrb r0,[r4,#7]','cmp r0,#0x7a']+far('bne',passf)+[
         'ldrb r5,[r4,#5]','cmp r5,#0x96','beq hw_gethdr','cmp r5,#0x16']+far('bne',passf)+[
         'ldr r0,[r4,#4]','ldr r1,=0x7a001601','cmp r0,r1']+far('bne',passf)+['b hw_common',
         'hw_gethdr:','ldr r0,[r4,#4]','ldr r1,=0x7a009601','cmp r0,r1']+far('bne',passf)+[
         'hw_common:','ldrh r0,[r4,#2]','cmp.w r0,#0x800']+far('bne',fail)+[
         'ldr r0,[r4,#8]','cmp r0,#0']+far('beq',fail)+[
         'ldrh r0,[r4,#12]',f'movw r1,#{HW_MAGIC}','subs r7,r0,r1',
         'cmp r5,#0x96','beq hw_getdisp']+far('bne',passf)+disp+tail+['.ltorg']
    entry=b.code('hw167_get',ops)
    b.branch(M.GROUP1,entry,'W175 SPU/NS/DPPIC-FEATURE diagnostic pages')
    return entry
