"""W167 hardware FrameSync capability snapshot / DPPIC133 ownership probe."""
from pair import assemble, M
HW_MAGIC=0x7f50
PACKET=0x2300D340
SCHEMA=0x0166

def _peek(b):
    return b.code('hw_peek',[
      'push {r4,lr}','mov r4,r0',
      '.hword 0xf3ef,0x8013','push {r0}','cpsid f',
      'ldr r0,=0xe000ed14','ldr r1,[r0]','push {r1}','orr r1,#0x100','str r1,[r0]',
      'ldr r0,=0xe000ed28','movs r1,#0xff','lsls r1,#8','str r1,[r0]',
      'ldr r0,=0xe000ed24','ldr r1,[r0]','mov.w r2,#0x2000','bics r1,r2','str r1,[r0]',
      'ldr r0,=0xe000ed28','ldr r1,[r0]','push {r1}',
      'movs r1,#0','ldr r0,[r4]',
      'ldr r3,=0xe000ed28','ldr r2,[r3]','ldr r3,[sp]','cmp r2,r3','bne hw_peek_err',
      'ldr r3,=0xe000ed24','ldr r2,[r3]','tst r2,#0x2000','beq hw_peek_ok',
      'mov.w r12,#0x2000','bics r2,r12','str r2,[r3]',
      'hw_peek_err:','movs r1,#1','movs r0,#0',
      'hw_peek_ok:','pop {r2}','pop {r2}','ldr r3,=0xe000ed14','str r2,[r3]',
      'pop {r2}','.hword 0xf382,0x8813','pop {r4,pc}','.ltorg'])

def install_hw(b,handler,route_addr,active,make_active):
    peek=_peek(b)
    act=b.code('hw_active',list(active)+['.ltorg'])
    # Nuitfanee per-frame exposure sync configuration handshake (bank-aware,
    # table-driven). Snapshot slots: +0x38 00:40, +0x39 07:40, +0x3a 07:42,
    # +0x3b 06:53, +0x3c 06:62, +0x3d 06:6D, +0x3e 06:6E, +0x3f 0D:48.
    WR=0x0e06dabc; RD=0x0e06db2c
    se=['push.w {r3-r9,lr}','ldr r8,=0x23024000',f'ldr r6,={WR|1:#x}',f'ldr r7,={RD|1:#x}',
        'ldr r9,=tab_save','hw_se_sloop:','ldrb r0,[r9],#1','cmp r0,#0xff','beq hw_se_sdone',
        'ldrb r1,[r9],#1','ldrb r2,[r9],#1','push {r1,r2}',
        'mov r3,r0','movs r0,#0x7f','mov r1,r3','blx r6','cmp r0,#0','beq hw_se_sfail',
        'pop {r0,r2}','add r1,r8,r2','blx r7','cmp r0,#0','beq hw_se_fail','b hw_se_sloop',
        'hw_se_sfail:','pop {r1,r2}','hw_se_fail:','movs r0,#0','pop.w {r3-r9,pc}',
        'hw_se_sdone:','ldr r9,=tab_cfg','hw_se_wloop:','ldrb r0,[r9],#1','cmp r0,#0xff','beq hw_se_wdone',
        'ldrb r1,[r9],#1','blx r6','cmp r0,#0','beq hw_se_fail','b hw_se_wloop',
        'hw_se_wdone:','movs r0,#1','strb r0,[r8,#0x35]','movs r0,#1','pop.w {r3-r9,pc}','.ltorg',
        'tab_save:','.byte 0,0x40,0x38, 0x0d,0x48,0x3f, 6,0x53,0x3b, 6,0x62,0x3c, 6,0x6d,0x3d, 6,0x6e,0x3e, 7,0x40,0x39, 7,0x42,0x3a, 0xff',
        'tab_cfg:','.byte 0x7f,0x0d, 0x48,0xfc, 0x7f,6, 0x53,3, 0x62,3, 0x6d,0x8f, 0x6e,0x70, 0x7f,7, 0x42,0x19, 0x7f,0, 0x7f,7, 0x40,0x40, 0xff']
    sync_enter=b.code('hw_sync_enter',se)
    sl=['push.w {r3-r9,lr}','ldr r8,=0x23024000','ldrb r0,[r8,#0x35]','cmp r0,#0','beq hw_sl_done',
        f'ldr r6,={WR|1:#x}','ldr r9,=tab_rest',
        'hw_sl_loop:','ldrb r0,[r9],#1','cmp r0,#0xff','beq hw_sl_end','ldrb r1,[r9],#1','ldrb r2,[r9],#1',
        'cbz r2,hw_sl_lit','add r3,r8,r1','ldrb r1,[r3]',
        'hw_sl_lit:','blx r6','cmp r0,#0','beq hw_sl_fail','b hw_sl_loop',
        'hw_sl_end:','movs r0,#0','strb r0,[r8,#0x35]','hw_sl_done:','movs r0,#1','pop.w {r3-r9,pc}',
        'hw_sl_fail:','movs r0,#0','pop.w {r3-r9,pc}','.ltorg',
        'tab_rest:','.byte 0x7f,0,0, 0x40,0x38,1, 0x7f,7,0, 0x40,0x39,1, 0x42,0x3a,1, 0x7f,6,0, 0x53,0x3b,1, 0x62,0x3c,1, 0x6d,0x3d,1, 0x6e,0x3e,1, 0x7f,0x0d,0, 0x48,0x3f,1, 0x7f,0,0, 0xff']
    sync_leave=b.code('hw_sync_leave',sl)
    # ---- page 0: snapshot ----
    snap=['ldr r6,=0x5f9a1000','ldr.w r0,[r6,#0x500]','str r0,[r4,#16]']
    snap+=['ldr r6,=0x5f9a3000','ldr.w r0,[r6,#0x510]','uxtb r0,r0',
           'ldr.w r1,[r6,#0x508]','uxtb r1,r1','orr.w r0,r0,r1,lsl #8',
           'ldr.w r1,[r6,#0x200]','uxth r1,r1','orr.w r0,r0,r1,lsl #16','str r0,[r4,#20]']
    for j,off in enumerate((0x540,0x548,0x550)):
        snap+=[f'ldr.w r0,[r6,#{off}]','uxth r0,r0',
               f'ldr.w r1,[r6,#{off+4}]','uxth r1,r1','orr.w r0,r0,r1,lsl #16',f'str r0,[r4,#{24+j*4}]']
    snap+=['ldr.w r0,[r6,#0x1c0]','uxtb r0,r0',
           'ldr.w r1,[r6,#0x0c0]','uxtb r1,r1','orr.w r0,r0,r1,lsl #8',
           'ldr.w r1,[r6,#0x1d0]','uxtb r1,r1','orr.w r0,r0,r1,lsl #16',
           'ldr.w r1,[r6,#0x0c4]','uxtb r1,r1','orr.w r0,r0,r1,lsl #24','str r0,[r4,#36]']
    snap+=['ldr r6,=0x5f9a5000','ldr.w r0,[r6,#0x500]','uxtb r0,r0',
           'ldr.w r1,[r6,#0x52c]','uxtb r1,r1','orr.w r0,r0,r1,lsl #8',
           'ldr.w r1,[r6,#0x554]','uxtb r1,r1','orr.w r0,r0,r1,lsl #16',
           'ldr.w r1,[r6,#0x5b8]','uxtb r1,r1','orr.w r0,r0,r1,lsl #24','str r0,[r4,#40]']
    snap+=['ldr.w r0,[r6,#0x610]','str r0,[r4,#44]']
    snap+=['ldr.w r0,[r6,#0x5b0]','uxtb r0,r0',
           'ldr.w r1,[r6,#0x600]','uxtb r1,r1','orr.w r0,r0,r1,lsl #8',
           'ldr.w r1,[r6,#0x604]','uxtb r1,r1','orr.w r0,r0,r1,lsl #16',
           'ldr.w r1,[r6,#0x608]','uxtb r1,r1','orr.w r0,r0,r1,lsl #24','str r0,[r4,#48]']
    snap+=['ldr.w r0,[r6,#0x80]','str r0,[r4,#52]','ldr.w r0,[r6,#0x180]','str r0,[r4,#56]']
    snap+=['ldr r6,=0x5f938000','ldr.w r0,[r6,#0x71c]','uxth r0,r0',
           'ldr.w r1,[r6,#0x504]','ubfx r1,r1,#7,#1','orr.w r0,r0,r1,lsl #16','str r0,[r4,#60]','bx lr','.ltorg']
    page0=b.code('hw_page0',snap)
    # ---- page 2: DPPIC133 CHEN probe ----
    probe=['ldr r6,=0x5f9a1000','ldr.w r0,[r6,#0x500]','str r0,[r4,#16]',
           'movs r0,#0xff','str.w r0,[r6,#0x504]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#20]',
           'movs r1,#0xff','str.w r1,[r6,#0x508]','dsb sy','ldr.w r0,[r6,#0x500]','str r0,[r4,#24]']
    probe+=['movs r0,#0']+[f'str r0,[r4,#{28+4*j}]' for j in range(8)]+['bx lr','.ltorg']
    page2=b.code('hw_page2',probe)
    # Boot-time state initialization: hook the stock init call at 0xE0805EA
    # (selector r0==2), zero state 0x23024000..0x2F and write the magic.
    init=b.code('hw_init',[
      'push {r4,lr}','mov r4,r0','bl #0xe0745bc','cmp r4,#2','bne hw_init_done',
      'ldr r4,=0x23024000','movs r1,#0','movs r2,#0x38',
      'hw_init_z:','subs r2,#4','str r1,[r4,r2]','bne hw_init_z',
      'ldr r1,=0x57313637','str r1,[r4,#0x30]',
      'hw_init_done:','pop {r4,pc}','.ltorg'])
    b.bl(0x0e0805ea,init,'W168 boot state init')
    isr,arm_a,arm_a2,arm_b,stop_a,stop_b,stop_c,stats=_bench(b)
    import struct
    vec=0x0e067000+4*(16+421)
    assert b.image.u32(vec)==0x0e06d7a1
    b.edit(vec,struct.pack('<I',isr|1),'W168 hardware bench IRQ421 hook')
    # Split the 252-byte dispatcher into header + run so each fits the
    # fragmented proven pools; both share the same stack frame and r4/r5/r7.
    # Small tail helpers share the stack frame pushed by hw167_get.
    reply_fn=b.code('hw167_reply',['strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
    ok_get=b.code('hw167_okget',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#58','movs r1,#160',f'b.w #{reply_fn:#x}','.ltorg'])
    ok_ctrl=b.code('hw167_okctrl',[f'movw r0,#{SCHEMA}','strh r0,[r4,#14]','movs r0,#10','movs r1,#160',f'b.w #{reply_fn:#x}','.ltorg'])
    fail_fn=b.code('hw167_fail',['movs r0,#0','movs r1,#163',f'b.w #{reply_fn:#x}','.ltorg'])
    pass_fn=b.code('hw167_pass',['pop.w {r0-r7,r12,lr}',f'b.w #{route_addr:#x}','.ltorg'])
    def jcond(cond,label,absaddr):
        # Keystone encodes conditional b.w with an absolute target incorrectly;
        # use the inverted short branch over an unconditional b.w instead.
        inv={'bne':'beq','beq':'bne','bhi':'bls','bls':'bhi','bhs':'blo','blo':'bhs'}[cond]
        return [f'{inv} {label}',f'b.w #{absaddr:#x}',f'{label}:']
    run_ops=['cmp r5,#0x96','beq hw_getdisp','cmp r7,#9','beq hw_dostop']
    run_ops+=jcond('bne','hw_r_p1',pass_fn)
    run_ops+=['hw_getdisp:','cmp r7,#3']
    run_ops+=jcond('bhi','hw_r_p2',pass_fn)
    run_ops+=[f'bl #{act:#x}','cmp r0,#1']
    run_ops+=jcond('bne','hw_r_f1',fail_fn)
    run_ops+=['cmp r7,#0','beq hw_p0','cmp r7,#2','beq hw_p2','cmp r7,#3','beq hw_p3',f'b.w #{fail_fn:#x}',
         'hw_p0:',f'bl #{page0:#x}','b hw_finish',
                  'hw_p2:',f'bl #{page2:#x}','b hw_finish',
         'hw_p3:',f'bl #{stats:#x}','b hw_finish',
         'hw_dostop:',f'bl #{stop_a:#x}',f'bl #{stop_b:#x}','cmp r0,#1']
    run_ops+=jcond('bne','hw_r_s1',ok_ctrl)
    run_ops+=[f'bl #{stop_c:#x}',f'b.w #{ok_ctrl:#x}','hw_finish:',f'b.w #{ok_get:#x}','.ltorg']
    run=b.code('hw167_run',run_ops)
    feed_ops=[f'bl #{arm_a:#x}','cmp r0,#1']
    feed_ops+=jcond('bne','hw_feed_f1',fail_fn)
    feed_ops+=[f'bl #{arm_a2:#x}','cmp r0,#1']
    feed_ops+=jcond('bne','hw_feed_f2',fail_fn)
    feed_ops+=[f'bl #{arm_b:#x}','cmp r0,#1']
    feed_ops+=jcond('bne','hw_feed_f3',fail_fn)
    feed_ops+=[f'ldr r2,=0x23024000','movs r0,#3','strb r0,[r2]',f'b.w #{ok_ctrl:#x}','.ltorg']
    feed_entry=b.code('hw167_feedarm',feed_ops)

    ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={PACKET:#x}','ldrb r0,[r4,#7]','cmp r0,#0x7a']
    ops+=jcond('bne','hw_g_p1',pass_fn)
    ops+=['ldrb r5,[r4,#5]','cmp r5,#0x96','beq hw_gethdr','cmp r5,#0x16']
    ops+=jcond('bne','hw_g_p2',pass_fn)
    ops+=['ldr r0,[r4,#4]','ldr r1,=0x7a001601','cmp r0,r1']
    ops+=jcond('bne','hw_g_p3',pass_fn)
    ops+=['b hw_common','hw_gethdr:','ldr r0,[r4,#4]','ldr r1,=0x7a009601','cmp r0,r1']
    ops+=jcond('bne','hw_g_p4',pass_fn)
    ops+=['hw_common:','ldrh r0,[r4,#2]','cmp.w r0,#0x800']
    ops+=jcond('bne','hw_g_f1',fail_fn)
    ops+=['ldr r0,[r4,#8]','cmp r0,#0']
    ops+=jcond('beq','hw_g_f2',fail_fn)
    ops+=['ldrh r0,[r4,#12]',f'movw r1,#{HW_MAGIC}','subs r7,r0,r1',
          'cmp r7,#10','bne hw_notfeed','cmp r5,#0x16','bne hw_notfeed',f'b.w #{feed_entry:#x}',
          'hw_notfeed:',f'b.w #{run:#x}','.ltorg']
    entry=b.code('hw167_get',ops)
    b.branch(M.GROUP1,entry,'W167 hardware snapshot/probe/control')
    return entry

def _bench(b):
    """Return (isr, arm_a, arm_b, stop, stats, replyfill) code addresses."""
    HW=0x23024000; SPIM=0x5f9a5000; TIMER=0x5f9a3000; DPPIC=0x5f9a1000; GPIO=0x5f938000
    # ---- IRQ421 handler ----
    isr=b.code('hw_isr',[
      'push {r0-r4,lr}',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_isr_stock',
      'ldrb r0,[r4]','cmp r0,#0','beq.w hw_isr_stock',
      'cmp r0,#2','beq hw_isr_clear',
      f'ldr r1,={SPIM:#x}','ldr.w r2,[r1,#0x108]','cbnz r2,hw_isr_end',
      'ldr.w r2,[r1,#0x104]','cbz r2,hw_isr_ret','movs r2,#0','str.w r2,[r1,#0x104]',
      'ldr r0,[r4,#8]','adds r0,#1','str r0,[r4,#8]','movs r0,#2','strb r0,[r4]',
      f'ldr r2,={TIMER:#x}','movs r0,#1','str r0,[r2,#0x004]','b hw_isr_ret',
      'hw_isr_end:','movs r2,#0','str.w r2,[r1,#0x108]','str.w r2,[r1,#0x100]',
      'ldrb r3,[r4,#1]','cmp r3,#0','bne hw_isr_p1',
      'add r0,r4,#0x44','str.w r0,[r1,#0x73c]','movs r0,#2','str.w r0,[r1,#0x740]','str.w r0,[r1,#0x708]',
      'movs r0,#1','strb r0,[r4,#1]','b hw_isr_ret',
      'hw_isr_p1:','cmp r3,#1','bne hw_isr_p2',
      'add r0,r4,#0x48','str.w r0,[r1,#0x73c]','movs r0,#9','str.w r0,[r1,#0x740]','str.w r0,[r1,#0x708]',
      'add r0,r4,#0x50','str.w r0,[r1,#0x704]','movs r0,#2','strb r0,[r4,#1]','b hw_isr_ret',
      'hw_isr_p2:',
      'ldr.w r0,[r1,#0x70c]','ldr.w r2,[r1,#0x744]','ldrb r3,[r4,#0x50]',
      'orr r0,r0,r2,lsl #8','orr r0,r0,r3,lsl #16','str r0,[r4,#0x0c]',
      'ldrb r2,[r4]','cmp r2,#3','bne hw_isr_afterfeed','uxth r2,r0','ldr r3,=0x0909','cmp r2,r3','bne hw_isr_afterfeed',
      'add r0,r4,#0x51','movs r1,#8','bl #0xe07eee1',
      'hw_isr_afterfeed:',f'ldr r1,={SPIM:#x}',
      'ldr r0,[r4,#4]','adds r0,#1','str r0,[r4,#4]','movs r0,#0','strb r0,[r4,#1]',
      'add r0,r4,#0x40','str.w r0,[r1,#0x73c]','movs r0,#2','str.w r0,[r1,#0x740]','str.w r0,[r1,#0x708]',
      'hw_isr_clear:',f'ldr r2,={TIMER:#x}','movs r0,#0',
      'str.w r0,[r2,#0x140]','str.w r0,[r2,#0x144]','str.w r0,[r2,#0x148]',
      'str.w r0,[r2,#0x14c]','str.w r0,[r2,#0x150]','str.w r0,[r2,#0x154]',
      'hw_isr_ret:','pop {r0-r4,pc}',
      'hw_isr_stock:','pop {r0-r4,lr}','b.w #0xe06d7a0','.ltorg'])
    # ---- arm_a: gates, DPPIC channel probe, channel select, hardware CS ----
    a=[
      'push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_a_f1',
      'ldrb r0,[r4]','cmp r0,#0','bne.w hw_a_f1',
      'ldr r0,=0x2300e70c','ldrb r0,[r0]','cbnz r0,hw_a_f1',
      'ldr r0,=0x2300e1f3','ldrb r0,[r0]','cmp r0,#1','bne hw_a_f1',
      'ldr r0,=0x2300f382','ldrb r0,[r0]','cmp r0,#1','bne hw_a_f1',
      'ldr r0,=0x2300e1f1','ldrb r0,[r0]','cbnz r0,hw_a_f1',
      'ldr r0,=0x23006d04','ldr r0,[r0]',f'ldr r1,={SPIM:#x}','cmp r0,r1','bne hw_a_f2',
      f'ldr r5,={SPIM:#x}',
      'ldr.w r0,[r5,#0x500]','cmp r0,#7','bne hw_a_f2',
      'ldr.w r0,[r5,#0x52c]','cmp r0,#2','bne hw_a_f2',
      'ldr.w r0,[r5,#0x554]','cmp r0,#6','bne hw_a_f2',
      'ldr.w r0,[r5,#0x5b0]','cmp r0,#2','bne hw_a_f2',
      'ldr.w r0,[r5,#0x5b8]','cmp r0,#0','bne hw_a_f2',
      'ldr.w r0,[r5,#0x610]','ldr r1,=0xffffffff','cmp r0,r1','bne hw_a_f2',
      'ldr.w r0,[r5,#0x600]','cmp r0,#3','bne hw_a_f2',
      'ldr.w r0,[r5,#0x604]','cmp r0,#5','bne hw_a_f2',
      'ldr.w r0,[r5,#0x608]','cmp r0,#6','bne hw_a_f2',
      f'ldr r6,={TIMER:#x}',
      'ldr.w r0,[r6,#0x304]','cbnz r0,hw_a_f2','ldr.w r0,[r6,#0x200]','cbnz r0,hw_a_f2',
      'ldr.w r0,[r6,#0x1c0]','cbnz r0,hw_a_f2','ldr.w r0,[r6,#0x1c4]','cbnz r0,hw_a_f2',
      'ldr.w r0,[r6,#0x1cc]','cbnz r0,hw_a_f2','ldr.w r0,[r6,#0x1d0]','cbnz r0,hw_a_f2',
      'ldr.w r0,[r6,#0x1d4]','cbnz r0,hw_a_f2','ldr.w r0,[r6,#0x0c0]','cbnz r0,hw_a_f2',
      'ldr.w r0,[r6,#0x0c4]','cbnz r0,hw_a_f2',
      f'ldr r5,={DPPIC:#x}','ldr.w r0,[r5,#0x500]','cbnz r0,hw_a_f2',
      'movs r0,#0xff','str.w r0,[r5,#0x504]','dsb sy','ldr.w r1,[r5,#0x500]',
      'str.w r0,[r5,#0x508]','dsb sy','ldr.w r2,[r5,#0x500]','cbnz r2,hw_a_f2',
      'movs r2,#0','movs r3,#0',
      'hw_a_bits:','mov r0,r1','lsrs r0,r0,r3','tst r0,#1','it ne','addne r2,#1',
      'adds r3,#1','cmp r3,#8','blo hw_a_bits','cmp r2,#3','blo hw_a_f3',
      # isolate lowest 3 set bits into +0x24/+0x28/+0x2c
      'rsbs r3,r1,#0','ands r0,r1,r3','str r0,[r4,#0x24]','eors r1,r0',
      'rsbs r3,r1,#0','ands r0,r1,r3','str r0,[r4,#0x28]','eors r1,r0',
      'rsbs r3,r1,#0','ands r0,r1,r3','str r0,[r4,#0x2c]',
      'ldr r0,[r4,#0x24]','ldr r1,[r4,#0x28]','orrs r0,r1','ldr r1,[r4,#0x2c]','orrs r0,r1','strb r0,[r4,#2]',
      f'ldr r3,={b.symbols["hw_sync_enter"]|1:#x}','blx r3','cmp r0,#1','bne hw_a_syncfail',
      'movs r0,#0x10','strb r0,[r4,#3]','movs r0,#1','pop {r3-r7,pc}',
      'hw_a_syncfail:','movs r0,#0x12','strb r0,[r4,#3]','movs r0,#0','pop {r3-r7,pc}',
      'hw_a_f1:','movs r0,#1','b hw_a_fail','hw_a_f2:','movs r0,#2','b hw_a_fail',
      'hw_a_f3:','movs r0,#3','hw_a_fail:','strb r0,[r4,#3]','movs r0,#0','pop {r3-r7,pc}','.ltorg']
    arm_a=b.code('hw_arm_a',a)
    a2=[
      'push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      # endpoints
      'ldr r0,[r4,#0x24]','movs r2,#1','movs r3,#0','hw_a_e0:','tst r0,r2','bne hw_a_g0','lsls r2,r2,#1','adds r3,#1','b hw_a_e0',
      'hw_a_g0:','orr r3,r3,#0x80000000','str r3,[r4,#0x10]',
      'ldr r0,[r4,#0x28]','movs r2,#1','movs r3,#0','hw_a_e1:','tst r0,r2','bne hw_a_g1','lsls r2,r2,#1','adds r3,#1','b hw_a_e1',
      'hw_a_g1:','orr r3,r3,#0x80000000','str r3,[r4,#0x14]',
      'ldr r0,[r4,#0x2c]','movs r2,#1','movs r3,#0','hw_a_e2:','tst r0,r2','bne hw_a_g2','lsls r2,r2,#1','adds r3,#1','b hw_a_e2',
      'hw_a_g2:','orr r3,r3,#0x80000000','str r3,[r4,#0x18]',
      # hardware CS: GPIO P0.07 high, SPIM disabled, PSEL.CSN=7, enable
      f'ldr r3,={GPIO:#x}','movs r0,#0x80','str r0,[r3,#0x004]',
      f'ldr r5,={SPIM:#x}','movs r0,#1','str.w r0,[r5,#0x004]','movs r0,#0',
      'str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]','str.w r0,[r5,#0x108]','str.w r0,[r5,#0x500]',
      'movs r0,#7','str.w r0,[r5,#0x610]','str.w r0,[r5,#0x500]','movs r0,#0',
      'str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]','str.w r0,[r5,#0x108]',
      'movs r0,#0x11','strb r0,[r4,#3]','movs r0,#1','pop {r3-r7,pc}','.ltorg']
    arm_a2=b.code('hw_arm_a2',a2)
    # ---- arm_b: TIMER131, buffers, routes, start ----
    bcode=[
      'push {r3-r7,lr}',f'ldr r4,={HW:#x}','ldr r0,=0x2300e1f1','movs r1,#1','strb r1,[r0]',
      'ldr r0,=0x40c041c0','str r0,[r4,#0x40]','movs r0,#0','str r0,[r4,#0x44]',
      'ldr r0,=0xffffff16','str r0,[r4,#0x48]','ldr r0,=0xffffffff','str r0,[r4,#0x4c]',
      f'ldr r5,={SPIM:#x}','add r0,r4,#0x40','str.w r0,[r5,#0x73c]','movs r0,#2',
      'str.w r0,[r5,#0x740]','str.w r0,[r5,#0x708]','add r0,r4,#0x50','str.w r0,[r5,#0x704]',
      'movs r0,#0','str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]','str.w r0,[r5,#0x108]',
      'movs r0,#4','str.w r0,[r5,#0x304]',
      f'ldr r6,={TIMER:#x}','movs r0,#1','str.w r0,[r6,#0x004]','str.w r0,[r6,#0x00c]',
      'movs r0,#0','str.w r0,[r6,#0x200]','ldr r0,=0xffffffff','str.w r0,[r6,#0x308]',
      'movs r0,#3','str.w r0,[r6,#0x508]','movs r0,#0','str.w r0,[r6,#0x510]',
      'ldr r0,=32','str.w r0,[r6,#0x540]','ldr r0,=96','str.w r0,[r6,#0x544]',
      'ldr r0,=2000','str.w r0,[r6,#0x548]','ldr r0,=772','str.w r0,[r6,#0x54c]',
      'ldr r0,=752','str.w r0,[r6,#0x550]','ldr r0,=832','str.w r0,[r6,#0x554]',
      'movs r0,#0']
    for off in range(0x140,0x158,4):bcode.append(f'str.w r0,[r6,#{off}]')
    bcode+=['ldr r0,[r4,#0x10]','str.w r0,[r6,#0x1c0]','str.w r0,[r6,#0x1c4]','str.w r0,[r6,#0x1d0]',
      'ldr r0,[r4,#0x14]','str.w r0,[r6,#0x1cc]','ldr r0,[r4,#0x18]','str.w r0,[r6,#0x1d4]',
      'movs r0,#0','str.w r0,[r6,#0x1c8]',
      'ldr r0,[r4,#0x10]','str.w r0,[r5,#0x080]','ldr r0,[r4,#0x14]','str.w r0,[r5,#0x08c]',
      'ldr r0,[r4,#0x18]','str.w r0,[r5,#0x090]',
      f'ldr r3,={DPPIC:#x}','ldrb r1,[r4,#2]','str.w r1,[r3,#0x508]','str.w r1,[r3,#0x504]',
      'movs r0,#0','strb r0,[r4,#1]','str r0,[r4,#4]','str r0,[r4,#8]','str r0,[r4,#0xc]',
      'movs r0,#1','strb r0,[r4]','movs r0,#4','str.w r0,[r6,#0x200]',
      'movs r0,#1','str.w r0,[r6,#0x000]','movs r0,#1','pop {r3-r7,pc}','.ltorg']
    arm_b=b.code('hw_arm_b',bcode)
    # ---- stop (timer part + SPI/GPIO/state part) ----
    st=['push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_stop_a_ret',
      'ldrb r0,[r4]','cmp r0,#0','bne.w hw_stop_a_go',
      'hw_stop_a_ret:','movs r0,#1','pop {r3-r7,pc}','hw_stop_a_go:',f'ldr r6,={TIMER:#x}',
      'movs r0,#1','str.w r0,[r6,#0x004]','movs r0,#0','str.w r0,[r6,#0x200]',
      'ldr r0,=0xffffffff','str.w r0,[r6,#0x308]','movs r0,#0','str.w r0,[r6,#0x00c]']
    for off in range(0x140,0x158,4):st.append(f'str.w r0,[r6,#{off}]')
    for off in range(0x1c0,0x1d8,4):st.append(f'str.w r0,[r6,#{off}]')
    st+=['str.w r0,[r6,#0x0c0]','str.w r0,[r6,#0x0c4]','str.w r0,[r6,#0x508]','str.w r0,[r6,#0x510]']
    for off in range(0x540,0x558,4):st.append(f'str.w r0,[r6,#{off}]')
    st+=['movs r0,#1','pop {r3-r7,pc}','.ltorg']
    stop_a=b.code('hw_stop_a',st)
    st2b=['push {r3-r7,lr}','ldr r4,=0x23024000',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_sb2_ret',
      'ldrb r0,[r4]','cmp r0,#0','bne.w hw_sb2_go','hw_sb2_ret:','movs r0,#0','pop {r3-r7,pc}','hw_sb2_go:',
      f'ldr r5,={SPIM:#x}','movs r0,#1','str.w r0,[r5,#0x004]','movs r0,#0',
      'str.w r0,[r5,#0x080]','str.w r0,[r5,#0x08c]','str.w r0,[r5,#0x090]',
      'str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]','str.w r0,[r5,#0x108]','str.w r0,[r5,#0x500]',
      'dsb sy','ldr r0,=0xffffffff','str.w r0,[r5,#0x610]',
      'ldr r3,=hw_sb2_dummy' if False else 'nop','.ltorg']
    # simpler: build stop_b2 with config restore and tail call from stop_b
    st_b2=['push {r3-r7,lr}',f'ldr r5,={SPIM:#x}',
      'movs r0,#6','str.w r0,[r5,#0x608]','str.w r0,[r5,#0x554]','movs r0,#5','str.w r0,[r5,#0x604]',
      'movs r0,#3','str.w r0,[r5,#0x600]','movs r0,#0xff','str.w r0,[r5,#0x5c0]',
      'movs r0,#2','str.w r0,[r5,#0x52c]','str.w r0,[r5,#0x5b0]','movs r0,#1','str.w r0,[r5,#0x5ac]',
      'movs r0,#0','str.w r0,[r5,#0x5b8]','str.w r0,[r5,#0x740]','str.w r0,[r5,#0x708]',
      'movs r0,#4','str.w r0,[r5,#0x304]','movs r0,#7','str.w r0,[r5,#0x500]','movs r0,#0',
      'str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]','str.w r0,[r5,#0x108]',
      'movs r0,#1','pop {r3-r7,pc}','.ltorg']
    stop_b2=b.code('hw_stop_b2',st_b2)
    st2=['push {r3-r7,lr}','.hword 0xf3ef,0x8710','cpsid i',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_stop_b_ret',
      'ldrb r0,[r4]','cmp r0,#0','bne.w hw_stop_b_go',
      'hw_stop_b_ret:','movs r0,#0','.hword 0xf387,0x8810','pop {r3-r7,pc}','hw_stop_b_go:',
      f'ldr r5,={SPIM:#x}','movs r0,#1','str.w r0,[r5,#0x004]','movs r0,#0',
      'str.w r0,[r5,#0x080]','str.w r0,[r5,#0x08c]','str.w r0,[r5,#0x090]',
      'str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]','str.w r0,[r5,#0x108]','str.w r0,[r5,#0x500]',
      'dsb sy','ldr r0,=0xffffffff','str.w r0,[r5,#0x610]',
      '.hword 0xf387,0x8810',f'ldr r3,={stop_b2|1:#x}','blx r3','pop {r3-r7,pc}','.ltorg']
    stop_b=b.code('hw_stop_b',st2)
    st3=['push {r3-r7,lr}','.hword 0xf3ef,0x8710','cpsid i',f'ldr r4,={HW:#x}',
      f'ldr r3,={GPIO:#x}','movs r0,#0x80','str r0,[r3,#0x004]',
      f'ldr r3,={DPPIC:#x}','ldrb r0,[r4,#2]','str.w r0,[r3,#0x508]',
      'ldr r3,=0xe000e2b4','movs r0,#32','str r0,[r3]',
      'ldr r3,=0x2300e1f1','movs r0,#0','strb r0,[r3]',
      'strb r0,[r4]','strb r0,[r4,#1]','.hword 0xf387,0x8810',f'ldr r3,={b.symbols["hw_sync_leave"]|1:#x}','blx r3','pop {r3-r7,pc}','.ltorg']
    stop_c=b.code('hw_stop_c',st3)
    # ---- stats filler (r4 = packet ptr) ----
    stats=[f'ldr r6,={HW:#x}','ldrb r0,[r6]','ldrb r1,[r6,#1]','orr r0,r0,r1,lsl #8',
      'ldrb r1,[r6,#2]','orr r0,r0,r1,lsl #16','ldrb r1,[r6,#3]','orr r0,r0,r1,lsl #24','str r0,[r4,#16]',
      'ldr r0,[r6,#4]','str r0,[r4,#20]','ldr r0,[r6,#8]','str r0,[r4,#24]','ldr r0,[r6,#0xc]','str r0,[r4,#28]',
      'ldr r0,[r6,#0x10]','str r0,[r4,#32]','ldr r0,[r6,#0x14]','str r0,[r4,#36]','ldr r0,[r6,#0x18]','str r0,[r4,#40]',
      'ldr r0,[r6,#0x50]','str r0,[r4,#44]','ldr r0,[r6,#0x54]','str r0,[r4,#48]',
      'ldr r0,[r6,#0x58]','str r0,[r4,#52]','ldr r0,[r6,#0x5c]','str r0,[r4,#56]',
      'movs r0,#0','str r0,[r4,#60]','bx lr','.ltorg']
    stats=b.code('hw_stats',stats)
    return isr,arm_a,arm_a2,arm_b,stop_a,stop_b,stop_c,stats
