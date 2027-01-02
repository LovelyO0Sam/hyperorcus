"""W167 hardware FrameSync capability snapshot / DPPIC133 ownership probe."""
from pair import assemble, M
import recipe269
import recipe270, recipe271, recipe272, recipe273, recipe274, recipe276, recipe277, recipe278, recipe280, recipe281, recipe282, recipe284, recipe285, recipe286, recipe287, recipe288, recipe289, recipe290, recipe292
HW_MAGIC=0x7f50
PACKET=0x2300D340
SCHEMA=0x0225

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

_W265_GROWN = {
    'deadline256': 102,
    'hw_advance': 184,
}

def install_hw(b,handler,route_addr,active,make_active,extended=False,sync_after=False):
    gen=extended if isinstance(extended,int) else 0
    if gen>=282: extended=281  # W282/W283 reuse the W281 wiring
    # W265: the RF-sum stub needs an 18-byte fragment, and by the time the
    # takeover blocks finish nothing that size survives. Build it first,
    # while the proven pools are still wide open; the site patch is
    # position independent. mouse166 skips its own late call for 265.
    if extended in (265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        import recipe253
        recipe253.protect_rf_sum(b)
    import recipe235
    import recipe236
    import recipe239
    import recipe240
    # W245 keeps W244's protocol layout, with an earlier DMA publish.
    tracking = extended if extended in (246,247,248,250,251,252,253,254,255,256,257,258,259,260,261,262,263,264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else 0
    early = bool(tracking) or extended == 245
    if early:
        extended = 244
    r1=extended in (235,236,237,238,239,240,241,242,243,244)
    schema=0x0268 if gen>=293 else 0x0267 if gen>=292 else 0x0266 if gen>=291 else 0x0265 if gen>=290 else 0x0264 if gen>=289 else 0x0263 if gen>=288 else 0x0262 if gen>=287 else 0x0261 if gen>=286 else 0x0260 if gen>=285 else 0x025f if gen>=284 else 0x025e if gen>=283 else 0x025d if gen>=282 else 0x025c if tracking==281 else 0x025b if tracking>=280 else 0x025a if tracking==279 else 0x0259 if tracking==278 else 0x0258 if tracking==277 else 0x0257 if tracking==276 else 0x0256 if tracking==274 else 0x0255 if tracking==273 else 0x0254 if tracking==272 else 0x0253 if tracking==271 else 0x0252 if tracking==270 else 0x0251 if tracking==269 else 0x0250 if tracking==268 else 0x024f if tracking==267 else 0x024e if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else 0x024d if tracking==265 else 0x024c if tracking==264 else 0x024b if tracking==263 else 0x024a if tracking==262 else 0x0249 if tracking==261 else 0x0248 if tracking==260 else 0x0247 if tracking==259 else 0x0246 if tracking==258 else 0x0245 if tracking==257 else 0x0244 if tracking==256 else 0x0243 if tracking==255 else 0x0242 if tracking==254 else 0x0241 if tracking>=253 else 0x0240 if tracking==252 else 0x023f if tracking==251 else 0x023e if tracking==250 else 0x023d if tracking==248 else 0x023c if tracking==247 else 0x023b if tracking else 0x023a if early else 0x0239 if extended==244 else 0x0238 if extended==243 else 0x0237 if extended==242 else 0x0236 if extended==241 else 0x0235 if extended==240 else 0x0234 if extended==239 else 0x0233 if extended==238 else 0x0232 if extended==237 else 0x0231 if extended in (236,237) else 0x0230 if r1 else 0x022D if extended==233 else 0x022C if extended==232 else 0x022B if extended in (231,232,233) else 0x022A if extended==230 else 0x0229 if extended==229 else 0x0228 if extended==228 else 0x0227 if extended==227 else 0x0226 if extended else SCHEMA
    legacy_save=0
    legacy_load_fn=0
    if extended in (240,241,242,243,244):
        legacy_apply,legacy_save,legacy_load_fn=recipe240.install(b, checked=extended in (242,243,244))
    elif extended==239:
        legacy_apply=recipe239.install(b)
    else:
        legacy_apply=0
    WR=0xe06dae0
    RD=0xe06db50
    # Reserve the final dispatcher early so fragmentation cannot block it.
    get_addr=b.alloc('hw167_get',bytes(38),2)
    for _a in range(get_addr,get_addr+38):
        b.changes.pop(_a,None); b.reasons.pop(_a,None)
    if r1:
        cfg_apply=0
    elif extended:
        import recipe226
        cfg_apply=recipe226.install(b,WR,RD,verify_timing=extended in (227,228,229,230,231,232,233),pulse_control=extended in (228,229,230,231,232,233))
    else:
        # W223 configuration: flags at HW+0x7d (bit0 tracking-off, bit1 forceFPS,
        # bits2-3 downshift mode), fps preset id at HW+0x7e.
        # W225 adds set-down smoothing mode in flags bits 5-6 (0 stock, 1 reduced):
        # writes 0C:4D=0x02 and 18:54=0x02 (the vendor's own reduced pair value)
        # and reads both back. Values from ORCUS stock recipe traces; physical
        # effect on PAW3955 is unverified (see README).
        # Fixed sensor frame timing presets 8k..20k: (U, slow, fast) from the PAW3955
        # timing family; 8000 = (20,5,5), 9000 = (22,4,4), 10000 = (20,4,4),
        # 11000 = (36,2,2), 12000 = (33,2,2), 13000 = (31,2,2), 14000 = (29,2,2),
        # 15000 = (27,2,2), 16000 = (25,2,2), 17000 = (24,2,2), 18000 = (22,2,2),
        # 19000 = (21,2,2), 20000 = (20,2,2).
        cfg_tab=b.alloc('cfg_fps_table', bytes([
          20,5,5, 22,4,4, 20,4,4, 36,2,2, 33,2,2, 31,2,2, 29,2,2,
          27,2,2, 25,2,2, 24,2,2, 22,2,2, 21,2,2, 20,2,2]), 1)
        # (page, register) pairs written to 0x02 by smoothing mode 1.
        cfg_smooth_tab=b.alloc('cfg_smooth_table', bytes([0x0c,0x4d,0x18,0x54]), 1)
        # W225 branch-range note: Thumb CBZ/CBNZ only reach +126 bytes forward.
        # Keep the flags==0 early-out at the top (cbnz skips the return-1 stub) and
        # route the early write checks through cfg_fail_early so no CBZ is truncated.
        cfg_apply=b.code('cfg_sensor_apply',[
          'push {r4-r8,lr}','sub sp,#8','ldr r4,=0x23024000',
          'ldrb r0,[r4,#0x7d]','cbnz r0,cfg_work','movs r0,#1','b cfg_out',
          'cfg_work:',f'ldr r5,={WR|1:#x}','movs r6,#0',
          'tst r0,#2','beq cfg_ds',
          'ldrb r1,[r4,#0x7e]','cmp r1,#13','bhs cfg_fail',
          'add r2,r1,r1,lsl #1',f'ldr r3,={cfg_tab:#x}','add r3,r3,r2',
          'ldrb r6,[r3]','ldrb r7,[r3,#1]','ldrb r8,[r3,#2]',
          'movs r0,#0x7f','movs r1,#6','blx r5','cbz r0,cfg_fail_early',
          'movs r0,#0x53','mov r1,r7','blx r5','cbz r0,cfg_fail_early',
          'movs r0,#0x62','mov r1,r8','blx r5','cbz r0,cfg_fail_early',
          'cfg_ds:','ldrb r0,[r4,#0x7d]','lsrs r0,r0,#2','ands r0,r0,#3',
          'cmp r0,#1','beq cfg_maxcpi','cmp r0,#2','beq cfg_off','b cfg_smooth',
          'cfg_maxcpi:','movs r0,#0x7f','movs r1,#0','blx r5','cbz r0,cfg_fail_early',
          'movs r0,#0x4e','movs r1,#3','blx r5','cbz r0,cfg_fail',
          'movs r0,#0x4f','movs r1,#0x1f','blx r5','cbz r0,cfg_fail',
          'movs r0,#0x51','movs r1,#3','blx r5','cbz r0,cfg_fail',
          'movs r0,#0x52','movs r1,#0x1f','blx r5','cbz r0,cfg_fail',
          'b cfg_smooth',
          'cfg_fail_early:','b cfg_fail',
          'cfg_off:','movs r0,#0x7f','movs r1,#5','blx r5','cbz r0,cfg_fail',
          'movs r0,#0x44','movs r1,#0x45','blx r5','cbz r0,cfg_fail',
          # W225 set-down smoothing fix: mode 1 writes 0x02 to 0C:4D and 18:54.
          # cfg_set8 rejects flags >= 0x40, so bits 5-6 are 0 or 1 at runtime.
          'cfg_smooth:','ldrb r0,[r4,#0x7d]','lsrs r0,r0,#5','cbz r0,cfg_restore',
          f'ldr r7,={cfg_smooth_tab:#x}','movs r8,#2',
          'cfg_sm_loop:','ldrb r1,[r7]','movs r0,#0x7f','blx r5','cbz r0,cfg_fail',
          'ldrb r0,[r7,#1]','movs r1,#2','blx r5','cbz r0,cfg_fail',
          'ldrb r0,[r7,#1]','mov r1,sp',f'ldr r3,={RD|1:#x}','blx r3','cbz r0,cfg_fail',
          'ldrb r0,[sp]','cmp r0,#2','bne cfg_fail',
          'adds r7,#2','subs r8,#1','bne cfg_sm_loop',
          'cfg_restore:','movs r0,#0x7f','movs r1,#7','blx r5','cbz r0,cfg_fail',
          'cbz r6,cfg_ok','movs r0,#0x42','mov r1,r6','blx r5','cbz r0,cfg_fail',
          'cfg_ok:','movs r0,#1','b cfg_out',
          'cfg_fail:','movs r0,#0','cfg_out:','add sp,#8','pop {r4-r8,pc}','.ltorg'])
    # W194 step 1: write the sync configuration table; stop/reinit restores
    # stock sensor configuration via the native 0xe07f349 replay.
    # Suppress stock poll BEFORE the first bank write. Keep mode and BUSY
    # zero so the synchronous stock driver receives its normal END interrupt.
    # Dynamic U was calibrated at scale 1. Avoid multiplying it again.
    scale=1 if tracking>=251 else 3
    se=['push {r3-r7,lr}','ldr r7,=0x2300df78','ldr r0,[r7]','cbnz r0,occupied',
        'movs r0,#1','str r0,[r7]','dsb sy',
        'ldr r0,=0x2300e1ec','ldrb r0,[r0]','cbnz r0,not_ready',
        'ldr r1,=0x2300bb80','ldr r0,[r1]','cbz r0,not_ready','ldr r0,[r1,#4]','cbz r0,not_ready',
        f'ldr r6,={WR|1:#x}','ldr r5,=tab_cfg','movs r4,#0',
        'hw_se_wloop:','ldrb r0,[r5],#1','cmp r0,#0xff','beq hw_se_wdone',
        'ldrb r1,[r5],#1','blx r6','cbz r0,hw_se_fail','adds r4,#1','b hw_se_wloop',
        'hw_se_wdone:',
        f'bl #{cfg_apply:#x}','cbz r0,hw_se_fail',
        'movs r0,#1','pop {r3-r7,pc}',
        'hw_se_fail:','cbz r4,first_failed','movs r0,#0x7f','movs r1,#0','blx r6',
        'cbz r0,restore_failed','bl #0xe07f348','cbz r0,restore_failed',
        'movs r0,#0x14','b release_gate',
        'restore_failed:','movs r0,#0x15','b release_gate',
        'first_failed:','movs r0,#0x12','b release_gate',
        'not_ready:','movs r0,#0x13','release_gate:','movs r1,#0','str r1,[r7]','pop {r3-r7,pc}',
        'occupied:','movs r0,#0x16','pop {r3-r7,pc}','.ltorg',
        'tab_cfg:',f'.byte 0x7f,0x0d, 0x48,0xfc, 0x7f,6, 0x53,{scale}, 0x62,{scale}, 0x6d,0x8f, 0x6e,0x70, 0x7f,7, 0x42,0x19, 0x7f,0, 0x7f,7, 0x40,0x40, 0xff']
    if r1:
        legacy_ops=[f'bl #{legacy_apply:#x}','cbz r0,first_failed'] if extended in (239,240) else []
        if extended in (241,242,243,244):
            # Keep the W233 sync table (tab_cfg, live-verified in W234C) and
            # its checked write loop; the R1 legacy tuning replaces the stock
            # FPS timing writes. Any failed write rolls back through
            # hw_se_fail: bank 0 + stock replay + status 0x14/0x15, so a half
            # -applied configuration can never reach the report path.
            head=se[:se.index("ldr r5,=tab_cfg")]
            wloop=se[se.index("ldr r5,=tab_cfg"):se.index(f'bl #{cfg_apply:#x}')]
            tail=se[se.index(f'bl #{cfg_apply:#x}'):]
            tail=[f'bl #{legacy_apply:#x}','cbz r0,hw_se_fail']+tail[2:]
            se=head+wloop+tail
        else:
            se=se[:se.index("ldr r5,=tab_cfg")]+[
                'movs r0,#127','movs r1,#7','blx r6','cbz r0,first_failed',*legacy_ops,'pop {r3-r7,pc}',
                *se[se.index('first_failed:'):se.index('tab_cfg:')]]
    elif sync_after:
        # W233 order experiment: cfg_apply rewrites 06:53/06:62/07:42 from
        # the FPS configuration. Move (not duplicate) the table write after
        # it so the frame trigger mode is not immediately overwritten.
        start=se.index('ldr r5,=tab_cfg')
        if start and se[start-1]==f'ldr r6,={WR|1:#x}':
            start-=1
        end=se.index('hw_se_wdone:')+1
        loop=se[start:end]
        se=se[:start]+se[end:]
        after=se.index(f'bl #{cfg_apply:#x}')
        ret=se.index('movs r0,#1',after)
        se=se[:ret]+loop+se[ret:]
    if tracking>=253:
        import recipe253
        axis=recipe253.axis_guard(b)
        se=recipe253.sync_enter(axis,legacy_apply,WR,gate278=tracking in (278,279,280,281),gate280=tracking>=280,fix293=gen>=293)
    sync_enter=b.code('hw_sync_enter',se)
    # Snapshot the last stock motion END.
    snap=b.code('stock_end',['bx lr'] if extended in (231,232,233,243,244) else [
      'ldr r1,=0x5f9a5000','ldr.w r0,[r1,#0x108]','cbz r0,s_done',
      'ldr r2,=0x2fc0e800','ldr.w r0,[r1,#0x73c]','cmp r0,r2','bne s_done',
      'ldr.w r0,[r1,#0x704]','add r3,r2,#20','cmp r0,r3','bne s_done',
      'ldrb r0,[r2]','cmp r0,#0x16','bne s_done',
      'ldr.w r0,[r1,#0x70c]','str r0,[r4,#0x38]',
      'ldr.w r0,[r1,#0x744]','str r0,[r4,#0x3c]',
      'ldmia r2,{r0,r1,r2}','add r12,r4,#0x40','stmia r12!,{r0,r1,r2}',
      'ldmia r3,{r0,r1,r2}','stmia r12!,{r0,r1,r2}',
      's_done:','bx lr','.ltorg'])
    # GET 4/5/6. Only read known registers. Keep replies coherent across IRQs.
    # Table offsets are word indices from the RAM or SPIM base.
    # Keep GPIO page 6 explicit, since it mixes two peripheral blocks.
    page_copy=b.code('snapshot_words',[
      '.hword 0xf3ef,0x8310','cpsid i','add r1,r4,#16','ldrb r5,[r2],#1',
      'next:','ldrb r0,[r2],#1','ldr r0,[r6,r0,lsl #2]','str r0,[r1],#4',
      'subs r5,#1','bne next','.hword 0xf383,0x8810','bx lr'])
    pages=[]
    page_specs=[] if extended in (240,241,242,243,244) else [(3,7,([0,4,8,0x14,0x18,0x24,0x28,0x54,0x60,0xa0,0x78,0x7c] if extended==239 else
              [0x80,4,0x84,0x14,0x18,0x24,0x98,0x9c,0x60,0x68,0x78,0x7c] if extended==238 else
              [0,4,8,0x14,0x18,0x24,0x28,0x54,0x60,0x68,0x78,0x7c]))]
    if extended not in (239, 240, 241, 242, 243, 244):
        page_specs=[(0,4,list(range(0x38,0x58,4))+[0,0x64,0x28,0x7c]),
            (1,5,[0x500,0x52c,0x554,0x5ac,0x5b0,0x5b8,0x5c0,0x600,0x604,0x608,0x610,0x5a8])]+page_specs
    for j,page_no,offsets in page_specs:
        base=0x5f9a5500 if j==1 else 0x23024000
        tab=[(o-(0x500 if j==1 else 0))//4 for o in offsets]
        assert all(0<=v<256 for v in tab) and len(tab)==12
        pages.append((page_no,b.code(f'diag{page_no}',[f'ldr r6,={base:#x}','adr r2,table',f'b.w #{page_copy:#x}',
            '.ltorg','.align 2','table:','.byte 12,'+','.join(map(str,tab))])))
    # GET must not enable or disable foreign channels. Snapshot only.
    if r1 and extended not in (240, 241, 242, 243, 244):
        pages.append((6,b.code('diag6',['ldr r6,=0x23024000','adr r2,table',f'b.w #{page_copy:#x}',
            '.ltorg','.align 2','table:',('.byte 12,0,1,2,29,13,24,25,26,27,30,21,10' if extended in (236,237,238,239) else '.byte 12,0,1,2,7,13,24,25,26,27,30,31,10')])))
    probe=['ldr r6,=0x5f9a1000','ldr.w r0,[r6,#0x500]','str r0,[r4,#16]',
           'str r0,[r4,#20]','str r0,[r4,#24]']
    probe+=['movs r0,#0','movs r1,#64','zero_tail:','subs r1,#4','str r0,[r4,r1]','cmp r1,#28','bhi zero_tail','bx lr','.ltorg']
    page2=b.code('hw_page2',probe) if extended not in (239,240,243,244) else 0
    # Boot-time state initialization: hook the stock init call at 0xe080656
    # (selector r0==2), zero state 0x23024000..0x7F and write the magic.
    init=b.code('hw_init',[
      'push {r4,lr}','mov r4,r0','bl #0xe0745e4','cmp r4,#2','bne hw_init_done',
      'ldr r4,=0x23024000','movs r1,#0',('movs r2,#0xD0' if extended in (240,241,242,243,244) else 'movs r2,#0xB0' if extended==239 else 'movs r2,#0xA0' if extended==238 else 'movs r2,#0x80'),
      'hw_init_z:','subs r2,#4','str r1,[r4,r2]','bne hw_init_z',
      'ldr r1,=0x57313637','str r1,[r4,#0x30]',*([] if extended in (231,232,233,244) else ['movw r1,#0xff01','str r1,[r4,#0x70]']),
      *(recipe236.INIT if extended in (236,237,238,239,240,241,242,243,244) else recipe235.INIT if r1 else []),
      *( [f'bl #{legacy_load_fn:#x}'] if extended in (240,241,242,243,244) else []),
      'hw_init_done:','pop {r4,pc}','.ltorg'])
    b.bl(0xe080656,init,'W168 boot state init')
    isr,arm_a,arm_a2,arm_b,stop_a,stop_b,stop_c,stats=_bench(b,extended,early,tracking,gen)
    rn=['push {r3-r7,lr}','mov r6,r7','.hword 0xf3ef,0x8710','cpsid i',
        f'bl #{stop_a:#x}','cbnz r0,quiet','.hword 0xf387,0x8810','pop {r3-r7,pc}',
        'quiet:',f'bl #{stop_b:#x}','cbnz r0,restore','cmp r6,#9','bne restore',
        '.hword 0xf387,0x8810','movs r0,#1','pop {r3-r7,pc}',
        'restore:',f'bl #{stop_c:#x}','ldr r4,=0x2300df78','movs r0,#1','str r0,[r4]',
        'dsb sy','.hword 0xf387,0x8810',
        f'ldr r6,={WR|1:#x}',('movs r5,#8' if r1 else 'movs r5,#1000'),
        'hw_rn_b0:','movs r0,#0x7f','movs r1,#0','blx r6','cbnz r0,hw_rn_b0ok','subs r5,#1','bne hw_rn_b0','b hw_rn_end',
        'hw_rn_b0ok:','bl #0xe07f348','cbz r0,hw_rn_end',
        'ldr r2,=0x2300f37d','movs r0,#1','strb r0,[r2]',
        'hw_rn_end:','movs r1,#0','str r1,[r4]','ldr r3,=0x5f9a2000','movs r1,#1','str r1,[r3]','pop {r3-r7,pc}','.ltorg']
    if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        # A factory replay can report success despite a failed orientation
        # write. Verify the final resting bank and axis before releasing BUSY.
        i=rn.index('ldr r2,=0x2300f37d')
        rn[i:i]=[f'bl #{axis:#x}','cbz r0,hw_rn_end']

    # A single arm implementation for HID and the motion worker. Never run
    # synchronous stock SPI in the sampling IRQ or the early boot hook.
    start_ops=[
      'push {r4,lr}','movs r0,#0',f'ldr r1,={M.TICKS:#x}','ldrb r1,[r1]','cmp r1,#8','bne exit',
      f'ldr r1,={M.DIVIDER:#x}','ldrb r1,[r1]','cmp r1,#1','bne exit',f'bl #{arm_a:#x}','cbz r0,exit',f'bl #{arm_a2:#x}','cbz r0,exit',
      f'bl #{arm_b:#x}','exit:','pop {r4,pc}','.ltorg']
    if tracking in (277,278,279,280,281):
        # DIVIDER (0x2300e70e) = TICKS (0x2300e1ef) + 0x51f: one
        # literal instead of two. r2 scratch, r0 stays the result.
        assert M.DIVIDER-M.TICKS==0x51f
        start_ops=['push {r4,lr}','movs r0,#0',f'ldr r1,={M.TICKS:#x}',
          'ldrb r2,[r1]','cmp r2,#8','bne exit',
          'ldrb.w r2,[r1,#0x51f]','cmp r2,#1','bne exit',
          f'bl #{arm_a:#x}','cbz r0,exit',f'bl #{arm_a2:#x}','cbz r0,exit',
          f'bl #{arm_b:#x}','exit:','pop {r4,pc}','.ltorg']
    # Preserve the release images' original first-fit allocation order.
    # W266 places hw_start after hw167_run to keep the dispatcher contiguous.
    arm=b.code('hw_start',start_ops) if tracking in (253,254) else 0
    sensor_reinit=b.code('hw_sensor_reinit',rn)
    if not arm and tracking not in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        arm=b.code('hw_start',start_ops)
    # +70: callbacks remaining, +71: retry budget, +72: auto owns SPI setup.
    # Manual commands cancel pending auto-start, even a stop before first motion.
    cancel=0 if extended==244 else b.code('hw_cancel',[
      'ldr r2,=0x23024000','.hword 0xf3ef,0x8310','cpsid i','ldrb r0,[r2,#0x72]',
      'cbnz r0,leave','str r0,[r2,#0x70]','leave:','.hword 0xf383,0x8810','bx lr','.ltorg'])
    worker=b.code('hw_auto_worker',[
      f'bl #{b.symbols["dispatch"]:#x}','ldr lr,=0xe07efbd',
      'ldr r2,=0x23024000','ldr r0,[r2,#0x70]','cmp r0,#0','beq done',
      'ldr r0,[r2,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne done',
      *([] if r1 else ['ldrb r0,[r2,#0x7d]','tst r0,#0x10','bne done']),
      '.hword 0xf3ef,0x8011','cbnz r0,done','.hword 0xf3ef,0x8010','cbnz r0,done',
      # Record first eligible stock callback. Allow USB enumeration and
      # startup configuration to finish before attempting to claim SPI.
      'ldr r0,=0x5f99c770','ldr r0,[r0]','ldr r1,[r2,#0x74]','cbnz r1,elapsed',
      'str r0,[r2,#0x74]','b done','elapsed:','subs r0,r0,r1','ldr r1,=3000000','cmp r0,r1','blo done',
      '.hword 0xf3ef,0x8310','cpsid i','ldrb r0,[r2,#0x70]','cbz r0,unlock',
      'subs r0,#1','strb r0,[r2,#0x70]','bne unlock',
      'movs r0,#1','strb r0,[r2,#0x72]','.hword 0xf383,0x8810',
      'push {r4,lr}','mov r4,r2',f'bl #{arm:#x}','movs r1,#0','cbnz r0,finish',
      'ldrb r0,[r4,#3]','cmp r0,#0x13','beq retry','cmp r0,#0x12','beq retry','cmp r0,#0x10','beq retry','cmp r0,#0x17','bne finish',
      'retry:','ldrb r0,[r4,#0x71]','cbz r0,finish','subs r0,#1','lsls r1,r0,#8','adds r1,#250',
      'finish:','str r1,[r4,#0x70]','pop {r4,pc}',
      'unlock:','.hword 0xf383,0x8810','done:','bx lr','.ltorg']) if extended not in (231,232,233,244) else None
    import phase_motion_queue_candidate as q
    assert q.THREAD==0xe07ef9c
    if extended in (231,232,233,244):
        b.edit(q.THREAD+28,assemble([f'bl #{b.symbols["dispatch"]:#x}'],q.THREAD+28),'W231 manual start only')
    else:
        b.edit(q.THREAD+28,assemble([f'b.w #{worker:#x}'],q.THREAD+28),'W202 arm after stock dispatch')
    # Serialize teardown against END. Restore PRIMASK before synchronous SPI.
    import struct
    vec=0x0e067000+4*(16+421)
    assert b.image.u32(vec)==0xe06d7c5
    b.edit(vec,struct.pack('<I',isr|1),'W168 hardware bench IRQ421 hook')
    tick=0x0e067000+4*(16+418)
    assert b.image.u32(tick)==0xe06dd0d
    b.edit(tick,struct.pack('<I',b.symbols['hw_deferred']|1),'W202 deferred decode via TIMER130')
    # Split the 252-byte dispatcher into header + run so each fits the
    # fragmented proven pools; both share the same stack frame and r4/r5/r7.
    # Small tail helpers share the stack frame pushed by hw167_get.
    if r1:
        cfg_get_fn,cfg_set_fn=recipe235.protocol(b,page_copy,packed=extended in (236,237,238,239,240,241,242,243,244),
            legacy=extended in (239,240,241,242,243,244),legacy_save=(legacy_save if extended in (240,241,242,243,244) else 0),page8_240=extended in (240,241,242,243,244),atomic=extended in (242,243,244),gate=extended in (243,244),adaptive=extended==244,
            words13=tracking>=250,idle=gen>=282)
    elif extended:
        import recipe226
        cfg_get_fn,cfg_set_fn=recipe226.protocol(b)
    else:
        cfg_get_fn=b.code('cfg_get8',[
          'ldr r5,=0x23024000',
          'ldrb r0,[r5,#0x7d]','ldrb r1,[r5,#0x7e]','cmp r1,#13','it hs','movhs r1,#0',
          'ldrb r2,[r5]','ldrb r3,[r5,#3]',
          'orr r0,r0,r1,lsl #8','orr r0,r0,r2,lsl #16','orr r0,r0,r3,lsl #24','str r0,[r4,#16]',
          'movw r3,#1000','mul r2,r1,r3','add r2,r2,#8000','str r2,[r4,#20]',
          'movw r0,#40000','str r0,[r4,#24]',
          'bx lr','.ltorg'])
        cfg_set_fn=b.code('cfg_set8',[
          'ldrb r0,[r4,#14]','ldrb r1,[r4,#15]',
          'lsrs r2,r0,#5','cmp r2,#1','bhi cfg8_bad',
          'lsrs r2,r0,#2','ands r2,r2,#3','cmp r2,#2','bhi cfg8_bad',
          'cmp r1,#13','bhs cfg8_bad',
          'ldr r5,=0x23024000','strb r0,[r5,#0x7d]','strb r1,[r5,#0x7e]',
          'movs r0,#1','bx lr',
          'cfg8_bad:','movs r0,#0','bx lr','.ltorg'])
    if gen>=289:
        # Merged ok-common+reply (16B, fallthrough): frees the
        # second 18B fragment for get_tail. Reply entry is +8.
        ok_common=b.code('hw167_okcommon',[f'movw r2,#{schema}','strh r2,[r4,#14]','movs r1,#160',
          'strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
        reply_fn=ok_common+8
        b.symbols['hw167_reply']=reply_fn
        # Combined okget/okctrl/fail entries (14B, one fragment).
        _ok=b.code('hw167_okget',['movs r0,#58',f'b.w #{ok_common:#x}',
          'movs r0,#10',f'b.w #{ok_common:#x}',
          'movs r0,#0','movs r1,#163',f'b.w #{reply_fn:#x}'])
        ok_get=_ok; ok_ctrl=_ok+4; fail_fn=_ok+8
        b.symbols['hw167_okctrl']=ok_ctrl
        b.symbols['hw167_fail']=fail_fn
    elif tracking in (276,277,278,279,280,281):
        reply_fn=b.code('hw167_reply',['strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
        # Shared ok tail: schema store + reply (r2 dead at reply).
        ok_common=b.code('hw167_okcommon',[f'movw r2,#{schema}','strh r2,[r4,#14]','movs r1,#160',f'b.w #{reply_fn:#x}','.ltorg'])
        ok_get=b.code('hw167_okget',['movs r0,#58',f'b.w #{ok_common:#x}'])
        ok_ctrl=b.code('hw167_okctrl',['movs r0,#10',f'b.w #{ok_common:#x}'])
    else:
        reply_fn=b.code('hw167_reply',['strb r0,[r4,#3]','strb r1,[r4]','pop.w {r0-r7,r12,pc}','.ltorg'])
        ok_get=b.code('hw167_okget',[f'movw r0,#{schema}','strh r0,[r4,#14]','movs r0,#58','movs r1,#160',f'b.w #{reply_fn:#x}','.ltorg'])
        ok_ctrl=b.code('hw167_okctrl',[f'movw r0,#{schema}','strh r0,[r4,#14]','movs r0,#10','movs r1,#160',f'b.w #{reply_fn:#x}','.ltorg'])
    if gen<289:
        fail_fn=b.code('hw167_fail',['movs r0,#0','movs r1,#163',f'b.w #{reply_fn:#x}','.ltorg'])
    pass_fn=b.code('hw167_pass',['pop.w {r0-r7,r12,lr}',f'b.w #{route_addr:#x}','.ltorg'])
    def jcond(cond,label,absaddr):
        # Keystone encodes conditional b.w with an absolute target incorrectly;
        # use the inverted short branch over an unconditional b.w instead.
        inv={'bne':'beq','beq':'bne','bhi':'bls','bls':'bhi','bhs':'blo','blo':'bhs'}[cond]
        return [f'{inv} {label}',f'b.w #{absaddr:#x}',f'{label}:']
    if tracking in (264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        import recipe264
        if tracking==278 and b.reclaim_bytes277:
            # Spend the W277 reclaim reserve on delivery (48B) so
            # first-fit does not nibble the only 70B fragment that
            # hw167_run needs next; the remainder stays pooled.
            _r=b.reclaim_reserve277
            b.pools.insert(0,(_r,_r+b.reclaim_bytes277))
            b.reclaim_bytes277=0
        pages.append((4,recipe292.delivery(b) if gen>=292 else recipe282.delivery(b) if gen>=282 else recipe281.delivery(b) if tracking==281 else recipe276.delivery(b) if tracking in (276,277,278,279,280,281) else recipe264.delivery(b)))
    run_ops=['cmp r5,#0x96','beq hw_getdisp','cmp r7,#8','beq hw_cfgset','cmp r7,#9','beq hw_dostop','cmp r7,#15','beq hw_doreinit']
    if extended in (231,232,233):
        import recipe231
        import recipe233
        start=(recipe233 if extended==233 else recipe231).command(b,ok_ctrl,fail_fn)
        run_ops+=['cmp r7,#11']+jcond('beq','not_probe',start)
    run_ops+=jcond('bne','hw_r_p1',pass_fn)
    run_ops+=['hw_getdisp:']
    for page_no,page in pages:
        run_ops+=[f'cmp r7,#{page_no}',f'bne next{page_no}',f'bl #{page:#x}','b hw_finish',f'next{page_no}:']
    run_ops+=['cmp r7,#8','bne cfg_not8',f'bl #{cfg_get_fn:#x}','b hw_finish','cfg_not8:']
    if extended in (239,240,241,242,243,244):
        run_ops+=[f'b.w #{fail_fn:#x}']
    else:
        run_ops+=['cmp r7,#2','beq hw_p2','cmp r7,#3','beq hw_p3',f'b.w #{fail_fn:#x}',
             'hw_p2:','ldr r2,=0x23024000','.hword 0xf3ef,0x8710','cpsid i',
             'ldrb r0,[r2]','ldr r1,[r2,#0x70]','orrs r0,r1','bne blocked',
             f'bl #{page2:#x}','.hword 0xf387,0x8810','b hw_finish',
             'blocked:','.hword 0xf387,0x8810','b reject',
             'hw_p3:',f'bl #{stats:#x}','b hw_finish']
    run_ops+=['hw_cfgset:',f'bl #{cfg_set_fn:#x}','cbz r0,reject','b accepted',
         'hw_dostop:','hw_doreinit:',f'bl #{cancel:#x}','cbnz r0,reject',f'bl #{sensor_reinit:#x}','cmp r0,#1']
    run_ops+=['beq accepted','reject:',f'b.w #{fail_fn:#x}','accepted:']
    run_ops+=[f'b.w #{ok_ctrl:#x}','hw_finish:',f'b.w #{ok_get:#x}','.ltorg']
    if extended==244:
        # Manual arm only. No pending startup worker to cancel.
        i=run_ops.index('hw_doreinit:')+1
        del run_ops[i:i+2]
    if tracking>=263:
        # Unknown GETs already have an identical reject tail in this block.
        run_ops[run_ops.index('bne cfg_not8')]='bne reject'
        i=run_ops.index('cfg_not8:')
        assert run_ops[i+1]==f'b.w #{fail_fn:#x}'
        del run_ops[i:i+2]
    if tracking>=280:
        # W280 grown guard/edge blocks fragment every pool below
        # the merged 70B dispatcher, so split the cfg-set/stop tail
        # into its own block (W278 dispatcher-split precedent).
        # Entry checks, register use and destinations are unchanged;
        # the tail rechecks r7 for cfg-set vs stop/reinit.
        _reserve289=None
        if gen>=289:
            # Carve run+b2 (60B) out of the 62B fragment left by
            # delivery so tail/get blocks cannot nibble it;
            # released just before hw167_run allocates.
            _i=max(range(len(b.pools)),key=lambda i:b.pools[i][1]-b.pools[i][0])
            _a,_z=b.pools[_i]
            assert _z-_a>=62,(_a,_z)
            b.pools[_i]=(_a,_a+2)
            _reserve289=(_a+2,_z)
        tail280=b.code('hw167_run_tail',[
          'cmp r7,#8','bne dostop280',f'bl #{cfg_set_fn:#x}',
          'cbz r0,reject280','b accepted280',
          # Manual arm only: no pending startup worker to cancel
          # (the merged run_ops deletes the cancel call likewise).
          'dostop280:',
          f'bl #{sensor_reinit:#x}','cmp r0,#1','beq accepted280',
          'reject280:',f'b.w #{fail_fn:#x}',
          'accepted280:',f'b.w #{ok_ctrl:#x}','.ltorg'])
        get_ops=[]
        for page_no,page in pages:
            get_ops+=[f'cmp r7,#{page_no}',f'bne next{page_no}',
              f'bl #{page:#x}',f'b.w #{ok_get:#x}',f'next{page_no}:']
        if gen>=282:
            # W282: idle block fragments pools below the 28B get
            # tail, so split page dispatch from cfg-get dispatch.
            get_cfg282=b.code('hw167_get_cfg',[
              'cmp r7,#8','bne reject282g',
              f'bl #{cfg_get_fn:#x}',f'b.w #{ok_get:#x}',
              'reject282g:',f'b.w #{fail_fn:#x}','.ltorg'])
            if gen>=289:
                # Split page dispatch into call block + head so
                # both fit surviving 6B/8B fragments.
                _page289=b.code('hw167_get_page',[f'bl #{pages[0][1]:#x}',
                  f'b.w #{ok_get:#x}','.ltorg'])
                get280=b.code('hw167_get_tail',['cmp r7,#4','bne cfg289',
                  f'b.w #{_page289:#x}','cfg289:',f'b.w #{get_cfg282:#x}','.ltorg'])
            else:
                get280=b.code('hw167_get_tail',get_ops+[f'b.w #{get_cfg282:#x}','.ltorg'])
        else:
            get_ops+=['cmp r7,#8','bne reject280g',
              f'bl #{cfg_get_fn:#x}',f'b.w #{ok_get:#x}',
              'reject280g:',f'b.w #{fail_fn:#x}','.ltorg']
            get280=b.code('hw167_get_tail',get_ops)
        i=run_ops.index('hw_getdisp:')
        run_ops=[op.replace('hw_getdisp','get280_j')
                   .replace('hw_cfgset','tail280_j')
                   .replace('hw_dostop','tail280_j')
                   .replace('hw_doreinit','tail280_j')
                 for op in run_ops[:i]]
        run_ops+=['get280_j:',f'b.w #{get280:#x}',
          'tail280_j:',f'b.w #{tail280:#x}']
        if gen<282:
            run_ops+=['reject:',f'b.w #{fail_fn:#x}']  # unreferenced on W282+
        # W281: the split get tail branches to ok_get directly, so
        # the hw_finish trampoline is unreferenced; dropping it
        # (-4B) lets hw167_run fit the surviving 30B fragment.
        if tracking<281:
            run_ops+=['hw_finish:',f'b.w #{ok_get:#x}']
        else:
            # Fallthrough after the r7 checks is the pass path, so
            # the jcond skip-over trampoline is dead (-2B).
            run_ops=[op for op in run_ops
                     if op not in ('beq hw_r_p1','hw_r_p1:')]
        run_ops+=['.ltorg']
    if gen>=289 and _reserve289 is not None:
        b.pools.append(_reserve289)
    run=b.code('hw167_run',run_ops)
    if extended and not r1:
        # cancel returns r0=0, r2=HW when manual start is allowed.
        arm=b.code('hw_manual_gate',['ldrb r1,[r2,#125]','lsls r1,#27','bmi disabled',
            f'b.w #{arm:#x}','disabled:','bx lr'])
    if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        if tracking in (276,277,278,279,280,281):
            _r=b.body_reserve276; b.pools.append((_r,_r+46))
        arm=b.code('hw_start',start_ops)
    feed_ops=[f'bl #{cancel:#x}','cbnz r0,reject',
              f'bl #{arm:#x}','cbz r0,reject',
              f'b.w #{ok_ctrl:#x}','reject:',f'b.w #{fail_fn:#x}']
    # W277 merges feedarm+page_route into b2 below (one fragment).
    feed_entry=0 if tracking in (277,278,279,280,281) else b.code('hw167_feedarm',feed_ops[2:] if extended==244 else feed_ops)

    b2_ops=['ldrh r7,[r4,#12]',f'movw r1,#{HW_MAGIC}','subs r7,r7,r1',
      'cmp r5,#0x16','bne hw_b_run',
      'cmp r7,#10','bne hw_b_run',f'b.w #{feed_entry:#x}',
      'hw_b_run:',f'b.w #{run:#x}','.ltorg']
    if extended:
        # Use a separate 16-byte tail in a small code pool.
        if tracking in (264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
            # Nearby dispatchers fit the short unconditional encoding.
            b2_ops=[op.replace('b.w #','b #') for op in b2_ops]
        tail=0 if tracking in (277,278,279,280,281) else b.code('hw_page_route',b2_ops[3:])
        b2_ops=b2_ops[:3]+[f'b #{tail:#x}' if tracking in (264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else f'b.w #{tail:#x}']
    if tracking in (276,277,278,279,280,281):
        # Merge body3 check into b2: one fragment instead of two.
        import capstone
        from superlamzu.common import literal_addresses as _la
        _md=capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB | capstone.CS_MODE_MCLASS)
        _data=assemble(run_ops,run)
        _c=assemble(_la(run_ops),run)
        if len(_c)<len(_data): _data=_c
        if tracking>=280:
            # Branch narrowing shrinks the split dispatcher's
            # trampolines, so scan the written image, not the
            # standalone assembly, for the reject trampoline.
            _data=bytes(b.changes.get(run+i,b.image.mem[run+i])
                        for i in range(64))
        _reject=0
        for _ins in _md.disasm(_data,run):
            if _ins.mnemonic=='b.w' and int(_ins.op_str.lstrip('#'),0)&~1==fail_fn&~1:
                _reject=_ins.address; break
        if gen>=282: _reject=fail_fn  # run reject trampoline dropped; branch direct
        assert _reject,'no reject trampoline in hw167_run'
        if tracking in (278,281):
            # W278/W281 grown blocks fragment every pool below the merged
            # 32B b2, so split it into feed tail / route head /
            # body3 check and allocate smallest-fragment-first.
            b.pools.sort(key=lambda s:s[1]-s[0])
            if gen>=288:
                # W288: restore page extraction in r7 (+2B over the
                # W282 magic+10 fold, absorbed by the pool tail);
                # without it run/get/tail page compares never
                # match. Same checks, destinations, registers.
                b2=body3=b.code('hw167_b2',['ldr r0,[r4,#8]','cbz r0,body3_bad',
                  'ldrh r7,[r4,#12]',f'movw r1,#{HW_MAGIC}','subs r7,r7,r1','cmp r7,#10',
                  'it eq','cmpeq r5,#0x16','beq feed284',f'b.w #{run:#x}',
                  'feed284:',f'bl #{arm:#x}','cbz r0,body3_bad',
                  f'b.w #{ok_ctrl:#x}','body3_bad:',f'b.w #{_reject:#x}'])
            elif gen>=284:
                # W284: merge feed tail into b2 (36B, one fragment;
                # same checks, destinations and registers).
                b2=body3=b.code('hw167_b2',['ldr r0,[r4,#8]','cbz r0,body3_bad',
                  'ldrh r7,[r4,#12]',f'movw r1,#{HW_MAGIC+10}','cmp r7,r1',
                  'it eq','cmpeq r5,#0x16','beq feed284',f'b.w #{run:#x}',
                  'feed284:',f'bl #{arm:#x}','cbz r0,body3_bad',
                  f'b.w #{ok_ctrl:#x}','body3_bad:',f'b.w #{_reject:#x}'])
            elif gen>=282:
                feed278=b.code('hw167_feed278',[f'bl #{arm:#x}','cbz r0,feed_bad',
                  f'b.w #{ok_ctrl:#x}','feed_bad:',f'b.w #{_reject:#x}'])
                # W282: idle block leaves no 12B fragment for a
                # separate body3, so merge the word8 check into
                # b2 (26B, fits the surviving fragment) and fold
                # the magic compare to magic+10 directly.
                b2=body3=b.code('hw167_b2',['ldr r0,[r4,#8]','cbz r0,body3_bad',
                  'ldrh r7,[r4,#12]',f'movw r1,#{HW_MAGIC+10}','cmp r7,r1',
                  'it eq','cmpeq r5,#0x16','beq feed278',f'b.w #{run:#x}',
                  'feed278:',f'b.w #{feed278:#x}','body3_bad:',f'b.w #{_reject:#x}'])
            elif gen<282:
                feed278=b.code('hw167_feed278',[f'bl #{arm:#x}','cbz r0,feed_bad',
                  f'b.w #{ok_ctrl:#x}','feed_bad:',f'b.w #{_reject:#x}'])
                b2=b.code('hw167_b2',['ldrh r7,[r4,#12]',f'movw r1,#{HW_MAGIC}',
                  'subs r7,r7,r1','cmp r5,#0x16','it eq','cmpeq r7,#10',
                  'beq feed278',f'b.w #{run:#x}','feed278:',f'b.w #{feed278:#x}'])
                body3=b.code('hw167_body3',['ldr r0,[r4,#8]','cbz r0,body3_bad',
                  f'b.w #{b2:#x}','body3_bad:',f'b.w #{_reject:#x}'])
        elif tracking in (277,278,279,280,281):
            # W277/W279: b2+page_route+feedarm in one block (W278
            # split it for fragmentation; W279 reclaim fits merged
            # again). The feed
            # reject and body3_bad both land on run's fail
            # trampoline; flags are dead at feed/run entries.
            b2=b.code('hw167_b2',['ldr r0,[r4,#8]','cbz r0,body3_bad',
              'ldrh r7,[r4,#12]',f'movw r1,#{HW_MAGIC}','subs r7,r7,r1',
              'cmp r5,#0x16','it eq','cmpeq r7,#10','beq feed277',
              f'b #{run:#x}','feed277:',f'bl #{arm:#x}','cbz r0,body3_bad',
              f'b #{ok_ctrl:#x}','body3_bad:',f'b #{_reject:#x}','.ltorg'])
        else:
            b2=b.code('hw167_b2',['ldr r0,[r4,#8]','cbz r0,body3_bad']+b2_ops+
              ['body3_bad:',f'b #{_reject:#x}','.ltorg'])
        if tracking not in (278,281): body3=b2
    else:
        b2=b.code('hw167_b2',b2_ops)
    if tracking in (276,277,278,279,280,281):
        pass  # body3 merged into b2 above
    elif tracking in (265,266,267,268,269,270,271,272,273,274):
        # W265: hw167_run already carries two identical 'b.w fail_fn'
        # reject trampolines, and one sits within short-branch range of
        # body3. Point body3's bad path at it (2 bytes instead of 4) so
        # the 46-byte dispatcher body fits this fragment.
        import capstone
        from superlamzu.common import literal_addresses as _la
        _md=capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB | capstone.CS_MODE_MCLASS)
        # Mirror Builder.code: it writes the compact form when smaller.
        _data=assemble(run_ops,run)
        _c=assemble(_la(run_ops),run)
        if len(_c)<len(_data): _data=_c
        _reject=0
        for _ins in _md.disasm(_data,run):
            if _ins.mnemonic=='b.w' and int(_ins.op_str.lstrip('#'),0)&~1==fail_fn&~1:
                _reject=_ins.address; break
        assert _reject,'no reject trampoline in hw167_run'
        body3=b.code('hw167_body3',[
          'ldr r0,[r4,#8]','cbz r0,body3_bad',f'b #{b2:#x}' if tracking in (276,277,278,279,280,281) else f'b.w #{b2:#x}',
          'body3_bad:',f'b #{_reject:#x}','.ltorg'])
    else:
        body3=b.code('hw167_body3',[
          'ldr r0,[r4,#8]','cbz r0,body3_bad',f'b.w #{b2:#x}',
          'body3_bad:',f'b.w #{fail_fn:#x}','.ltorg'])
    # Header already validated 0x16/0x96 and excluded GET. r1 is 0x7f58.
    body2=0 if extended in (237,238,239,240,241,242,243,244) else b.code('hw167_body2',[
      'subs r0,r0,r1','subs r0,#1','cmp r0,#1','bls body2_ok','cmp r0,#6','beq body2_ok',
      f'b.w #{fail_fn:#x}','body2_ok:',f'b.w #{body3:#x}'] if extended else [
      'cmp r5,#0x16','bne body2_bad',
      'movw r1,#0x7f59','subs r0,r0,r1','cmp r0,#1','bls body2_ok',
      'cmp r0,#6','beq body2_ok',
      'body2_bad:',f'b.w #{fail_fn:#x}',
      'body2_ok:',f'b.w #{body3:#x}','.ltorg'])
    body_ops=['ldrh r0,[r4,#2]','subs.w r0,r0,#0x800']
    if extended in (229,230,231,232,233):
      # W229: page-8 SET declares 16 bytes when relayed because the receiver
      # trims trailing zero bytes using q[4]. Drop the high length bit after
      # subtracting the local target so length 8 and 16 share the same path.
      body_ops+=['bic r0,r0,#0x800']
    body_ops+=['beq body_local','cmp r0,#2','bne body_bad',
      'ldrh r0,[r4,#12]','movw r1,#0x7f58','cmp r0,r1','beq body_local',
      'cmp r5,#0x96','bne body_set',
      ('subs r1,#1' if extended else 'movw r1,#0x7f57'),'cmp r0,r1','beq body_local','subs r1,#3','cmp r0,r1','bne body_bad','beq body_local',
      'body_set:',f'b.w #{body2:#x}',
      'body_local:',f'b.w #{body3:#x}',
      'body_bad:',f'b.w #{fail_fn:#x}','.ltorg']
    if extended in (237,238,239,240,241,242,243,244):
        # Exact target/length combinations. The relay drops bytes after magic
        # on short SETs. Reject them before touching the R1 configuration.
        body_ops=['ldrh r0,[r4,#2]','subs.w r0,r0,#0x800','beq body_local',
            'ldrh r1,[r4,#12]','movw r2,#0x7f50','subs r1,r1,r2',
            'cmp r5,#0x96','beq remote_get',
            'cmp r1,#8','bne simple','subw r0,r0,#0x802','cbz r0,body_local','b body_bad',
            'simple:','cmp r0,#2','bne body_bad','cmp r1,#15','beq body_local',
            'subs r1,#9','cmp r1,#1','bls body_local','b body_bad',
            'remote_get:','cmp r0,#2','bne body_bad',
            *([] if extended in (238,239,240,241,242,243,244) else ['cmp r1,#4','beq body_local']),
            'subs r1,#6','cmp r1,#2','bhi body_bad',
            'body_local:',f'b.w #{body3:#x}','body_bad:',f'b.w #{fail_fn:#x}','.ltorg']
    if extended==244:
        # Only GET 8, SET 8 (long), stop/arm/reinit (short) via relay.
        body_ops=['ldrh r0,[r4,#2]','subs.w r0,r0,#0x800','beq local',
            'ldrh r1,[r4,#12]','movw r2,#0x7f58','subs r1,r1,r2',
            'cmp r5,#0x96','beq short','cbnz r1,simple',
            'subs.w r0,r0,#0x800','b short',
            # Offset zero already went to long SET. Accept offsets 1,2,7.
            'simple:','cmp r1,#7','beq short',
            *(['cmp r1,#2'] if tracking>=251 else ['subs r1,#1','cmp r1,#1']),
            'bhi bad','short:','cmp r0,#2','bne bad',
            'local:',(f'b #{body3:#x}' if tracking>=251 else f'b.w #{body3:#x}'),
            'bad:',f'b.w #{fail_fn:#x}']
    if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        body_ops[-1]=f'b #{_reject:#x}'
    if tracking in (276,277,278,279,280,281):
        _r=b.body_reserve276; b.pools.append((_r+46,_r+94))
    body=b.code('hw167_body',body_ops)
    ops=['push.w {r0-r7,r12,lr}',f'ldr r4,={PACKET:#x}','ldr r0,[r4,#4]','bic r0,r0,#0x8000','ldr r1,=0x7a001601','cmp r0,r1']
    ops+=jcond('bne','hw_g_p1',pass_fn)
    ops+=['hw_hdr_ok:','ldrb r5,[r4,#5]',f'b.w #{body:#x}','.ltorg']
    raw=assemble(ops,get_addr)
    assert len(raw)<=38,len(raw)
    b.edit(get_addr,raw,'W167 hardware snapshot/probe/control')
    entry=get_addr
    b.branch(M.GROUP1,entry,'W167 hardware snapshot/probe/control')
    return entry

def _bench(b,extended,early=False,tracking=False,gen=0):
    """Return (isr, arm_a, arm_b, stop, stats, replyfill) code addresses."""
    HW=0x23024000; SPIM=0x5f9a5000; TIMER=0x5f9a3000; DPPIC=0x5f9a1000; GPIO=0x5f938000
    # ---- IRQ421 handler (split into small blocks to fit fragmented pools) ----
    # IRQ421 never enters the RTOS while at priority 0x20. Pend stock IRQ418
    # for the decoder. Snapshot the sample before a subsequent DMA can touch it.
    import phase210
    import recipe235
    import recipe236
    r1=extended in (235,236,237,238,239,240,241,242,243,244)
    import recipe243
    import recipe244
    import recipe251
    import recipe252
    import recipe253
    gated=extended in (243,244)
    slew=phase210.install(b,gate=gated,strict_ref=tracking>=248,ref_seed=tracking>=269,slim284=gen>=284,clear_lift=early,w236=extended in (236,237,238,239,240,241,242,243,244),r1=r1,paired=extended==233,probe=r1 or extended in (231,232,233),corrected=extended in (227,228,229,230,231,232,233,237,238,239,240,241,242,243,244),w238=extended==238,dup_fix=extended in (240,241,242,243,244))
    stall=phase210.watchdog(b,extended,tracking=tracking,slim284=gen>=284)
    # W249: clear the lift bit of ISR-deferred samples exactly like the queue
    # dispatch mask. A raw lift byte reaching the native callback enters the
    # stock lift state machine (0xE06A0A4) which stops all motion delivery
    # while buttons keep working (W218 field evidence). The pause gate still
    # sees the unmasked status in the ISR. Only the current tracking build
    # carries it; older pools cannot fit the extra six bytes.
    lift_mask=['ldrb r0,[sp,#1]','bic r0,r0,#8','strb r0,[sp,#1]'] if tracking else []
    if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        import recipe266, recipe267
        pop_sample=(recipe276 if tracking in (276,277,278,279,280,281) else recipe267 if tracking==267 else recipe266).consumer(b)
    deferred=b.code('hw_deferred',[
      f'ldr r2,={HW:#x}','ldr r0,[r2,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne stock_tick',
      'ldrb r0,[r2]','cmp r0,#3','bne stock_tick','ldrb r0,[r2,#0x68]','cbnz r0,decode_now',
      'push {r2,lr}',f'bl #{stall:#x}','pop {r2,lr}','b stock_tick','decode_now:',
      'push {r0,r1,r4,lr}','mov r4,r2','.hword 0xf3ef,0x8310','cpsid i',
      *([f'bl #{pop_sample:#x}'] if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else [
      'ldrd r0,r1,[r4,#0x58]','strd r0,r1,[sp]',*lift_mask,
      'movs r0,#0','strb r0,[r4,#0x68]']),'.hword 0xf383,0x8810',
      'ldr r0,[r4,#0x34]','adds r0,#1','str r0,[r4,#0x34]',
      'ldr r2,=0x2300f37d','movs r3,#1','strb r3,[r2]',
      'add.w r0,sp,#1','movs r1,#6','bl #0xe07ef18','pop {r0,r1,r4,lr}',
      'stock_tick:','b.w #0xe06dd0c','.ltorg'])
    # PUBLISH_COMPARE offsets for the five phases and two recovery steps.
    route=b.alloc('hw_cc_offsets',bytes([0,4,16,12,20,0,0,0]),4)
    # r3 = next phase. 5 restores Bank07, 6 restarts phase 0 after recovery.
    import recipe256
    import recipe263, recipe264, recipe265
    guard=(recipe290.guard(b,route) if gen>=290 else recipe289.guard(b,route) if gen>=289 else recipe281.guard(b,route) if tracking==281 else recipe280.guard(b,route) if tracking>=280 else recipe278.guard(b,route) if tracking in (278,279) else recipe276.guard(b,route) if tracking in (276,277,278,279,280,281) else recipe274.guard(b,route) if tracking==274 else recipe273.guard(b,route) if tracking==273 else recipe272.guard(b,route) if tracking==272 else recipe271.guard(b,route) if tracking==271 else recipe270.guard(b,route) if tracking==270 else recipe269.guard(b,route) if tracking==269 else recipe267.guard(b,route) if tracking in (267,268) else recipe266.guard(b,route)) if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else recipe263.guard(b,route,recipe264.elastic if tracking in (264,265) else None) if tracking>=263 else recipe256.guard(b,route,w261=True) if tracking>=261 else recipe256.guard(b,route) if tracking in (256,257,258,259,260) else 0
    # W260: field data from the W259 run (555 stalls vs W258's 110, delivery
    # 8.7 vs 9.6, heavy 0.25/0.5 ms clusters in the first 1.6 s where config
    # traffic peaks) shows the per-END scheduler poke is load-bearing: the
    # stock dedicated handlers run pump AND poke at their exit (SPI END
    # 0x0e06d810 bl 0xe075880, 0x0e06d814 bl 0xe0753c0, then pop), and
    # dropping the poke from the END exits starves RTOS thread switches
    # exactly when HID config traffic competes with motion. W260 restores
    # the full 10-byte stock epilogue (bl pump; bl poke; pop) on every
    # takeover exit, keeping W259's stock ordering (body first, kick last).
    # Space: the vestigial stock_end no-op call (extended==244 makes it a
    # bare bx lr) and the long-branch stock tail (moved next to its only
    # branchers so both fit short encodings) fund the extra 4 bytes.
    kick_ret=b.code('hw_isr_kick',(
        ['bl #0x0e075880','bl #0x0e0753c0','pop {r0-r6,pc}'] if tracking>=260 else
        ['bl #0x0e075880','pop {r0-r6,pc}'])+['.ltorg']) if tracking>=259 else 0
    advance=b.code('hw_advance',[
      *([f'bl #{guard:#x}'] if guard else []),
      'ldr r0,=0x2fc0e800','movs r2,#2',
      *(recipe289.DMA if gen>=289 else recipe252.DMA if tracking>=252 else recipe243.DMA if gated else recipe235.DMA if r1 else [
      # Phase 6 restarts phase 0 and must obey the same lift gate.
      'cmp r3,#1','bls pulse','cmp r3,#6','beq pulse',
      'cmp r3,#3','bhi bank7','it eq','moveq r2,#7','b offset',
      'pulse:','ldrb r5,[r4,#106]','cbnz r5,bank7','cmp r3,#6','beq program',
      'offset:','add r0,r0,r3,lsl #2','b program','bank7:','adds r0,#28'] if extended else [
      'cmp r3,#1','bhi other','ldrb r2,[r4,#0x6a]','cmp r2,#0','mov.w r2,#2','bne bank7',
      'add r0,r0,r3,lsl #2','b program','other:','cmp r3,#6','beq program','cmp r3,#4','bhs bank7',
      'b normal','bank7:',
      'adds r0,#28','b program','normal:','add r0,r0,r3,lsl #2',
      'cmp r3,#3','it eq','moveq r2,#7']),
      'program:','str.w r0,[r1,#0x73c]','str.w r2,[r1,#0x740]','str.w r2,[r1,#0x708]',
      'dsb sy',
      ('sub.w r2,r1,#0x6d000' if gen>=282 else f'ldr r2,={GPIO:#x}'),'movs r0,#0x80','str r0,[r2,#8]',
      # Commit both DMA counts and CS before allowing one compare to launch.
      f'ldr r2,={route:#x}','ldrb r2,[r2,r3]',('sub.w r0,r1,#0x1e40' if gen>=282 else f'ldr r0,={TIMER+0x1c0:#x}'),
      # CC5 compare is disarmed before subscribing to phase 0 END.
      'cmp r3,#0','beq subscribe','cmp r3,#6','bne publish',
      'subscribe:','ldr r1,=0x80000001','str r1,[r0,#-236]',
      'publish:','ldr r1,[r4,#0x10]','dsb sy','str r1,[r0,r2]',
      'cmp r3,#5','blo ordinary','it hi','movhi r3,#0','strb r3,[r4,#1]',
      ('sub.w r2,r0,#0x1c0' if gen>=282 else f'ldr r2,={TIMER:#x}'),'movs r0,#1','str r0,[r2,#0xc]','str r0,[r2]',f'b.w #{kick_ret:#x}' if kick_ret else 'pop {r0-r6,pc}',
      # Only a completed read (previous phase zero) calls slew. CC5
      # was latched by stamp210; the new DMA does not touch that stamp.
      'ordinary:',*(['ldrb r0,[r4,#1]'] if early else []),'strb r3,[r4,#1]',
      *(['cbnz r0,done',f'bl #{slew:#x}'] if early else []),*([] if r1 else ['cmp r3,#1','bne done',f'bl #{slew:#x}']),
      'done:',f'b.w #{kick_ret:#x}' if kick_ret else 'pop {r0-r6,pc}','.ltorg'])
    import recipe233
    realign_ops=[
      f'ldr r2,={TIMER:#x}','movs r1,#0','str.w r1,[r2,#0xd4]','strb r1,[r4,#122]',
      *(['str r1,[r4,#84]'] if early else ['movs r1,#0','str r1,[r4,#84]'] if gated else []),
      # Relearn the window on recovery, but keep completed writes
      # monotonic like the read counter until the next arm.
      *(recipe235.RESET[:-1] if early else recipe235.RESET if r1 else ['movw r1,#1120','str.w r1,[r2,#0x54c]'] if extended==231 else ['movw r1,#416','str.w r1,[r2,#0x544]'] if extended==232 else recipe233.RESET if extended==233 else []),'movw r1,#1616','str.w r1,[r2,#0x554]','movw r1,#1997','str.w r1,[r2,#0x548]',f'ldr r1,={SPIM:#x}',
      'movs r2,#0','strb r2,[r4,#38]','strh r2,[r4,#36]','orr r2,r12,r0,lsl #8','orr r2,r2,r3,lsl #16','str r2,[r4,#0x1c]',
      f'ldr r2,={TIMER:#x}','movs r0,#1','str r0,[r2,#4]',
      'ldr r0,[r4,#8]','adds r0,#1','str r0,[r4,#8]',
      'cmp r3,#5','bhs failed','movs r3,#5',f'b.w #{advance:#x}',
      'failed:',f'ldr r2,={SPIM:#x}','movs r0,#0','str.w r0,[r2,#0x108]','str.w r0,[r2,#0x104]','str.w r0,[r2,#0x100]',
      'ldr r0,=0xffffffff','str.w r0,[r2,#0x308]','movs r0,#2','strb r0,[r4]',f'b.w #{kick_ret:#x}' if kick_ret else 'pop {r0-r6,pc}','.ltorg']
    if gen>=284:
        # W284 pool reclaim (equivalent): SPIM = TIMER+0x2000;
        # r2 holds TIMER at the SPIM load, r1 holds SPIM at the
        # second TIMER load and on the failed path.
        realign_ops=[op.replace(f'ldr r1,={SPIM:#x}','add.w r1,r2,#0x2000')
                     for op in realign_ops]
        i=realign_ops.index(f'ldr r2,={TIMER:#x}',
                            realign_ops.index('add.w r1,r2,#0x2000'))
        realign_ops[i]='sub.w r2,r1,#0x2000'
        i=realign_ops.index('failed:')
        assert realign_ops[i+1]==f'ldr r2,={SPIM:#x}'
        realign_ops[i+1]='mov r2,r1'
    recovery=b.code('hw_realign',realign_ops)
    probe_ops=[]
    if r1:
        if extended==238:
            probe_ops=[f'bl #{slew:#x}',f'bl #{recipe236.controller(b,diag=True):#x}']
        elif extended in (242,243,244):
            import recipe242
            import recipe246
            import recipe255
            import recipe268
            adaptive=(recipe281.install(b,fix_pop=gen>=291) if tracking==281 else recipe280.install(b) if tracking>=280 else recipe278.install(b) if tracking in (278,279) else recipe276.install(b) if tracking in (276,277,278,279,280,281) else recipe274.install(b) if tracking==274 else recipe273.install(b) if tracking==273 else recipe272.install(b) if tracking==272 else recipe271.install(b) if tracking==271 else recipe270.install(b) if tracking==270 else recipe269.install(b) if tracking==269 else recipe268.install(b) if tracking==268 else recipe267.install(b) if tracking==267 else recipe264.install(b)) if tracking in (264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else recipe256.install(b,schedule=recipe263 if tracking==263 else None) if tracking>=256 else recipe255.install(b) if tracking==255 else recipe253.install(b,coast=tracking>=254) if tracking>=253 else recipe252.install(b) if tracking==252 else recipe246.install(b, fast=tracking>=247) if tracking else recipe244.install(b) if extended==244 else 0
            probe_ops=([] if early else [f'bl #{slew:#x}'])+[f'bl #{recipe242.controller(b,adaptive,edge=tracking>=252,split_weak=tracking>=253,gate278=tracking in (278,279,280,281),slim280=tracking>=280,slim282=gen>=282):#x}']
            if tracking in (264,265,266,267): probe_ops+=recipe264.AFTER_READ
            elif tracking==268: probe_ops+=recipe268.AFTER_READ
            elif tracking>=280: probe_ops+=recipe280.AFTER_READ
            elif tracking in (278,279): probe_ops+=recipe278.AFTER_READ
            elif tracking in (276,277,278,279,280,281): probe_ops+=recipe276.AFTER_READ
            elif tracking==274: probe_ops+=recipe274.AFTER_READ
            elif tracking==273: probe_ops+=recipe273.AFTER_READ
            elif tracking==272: probe_ops+=recipe272.AFTER_READ
            elif tracking==271: probe_ops+=recipe271.AFTER_READ
            elif tracking==270: probe_ops+=recipe270.AFTER_READ
            elif tracking==269: probe_ops+=recipe269.AFTER_READ
            elif tracking>=263: probe_ops+=recipe263.AFTER_READ
            elif tracking>=252: probe_ops+=recipe252.AFTER_READ
            elif tracking==251: probe_ops+=recipe251.AFTER_READ
            elif extended==244: probe_ops+=recipe244.AFTER_READ
            elif gated: probe_ops+=recipe243.AFTER_READ
        elif extended in (239,240):
            probe_ops=[f'bl #{slew:#x}',f'bl #{recipe236.controller(b):#x}']
        elif extended==241:
            # The sync configuration governs the sensor frame rate, so the
            # dynamic-U controller is retired for W241. Hit/miss counting
            # moves into hw_isr_p3 below.
            probe_ops=[f'bl #{slew:#x}']
        else:
            probe_ops=[f'bl #{slew:#x}',f'bl #{(recipe236 if extended in (236,237) else recipe235).controller(b):#x}']
    if extended in (231,232,233):
        import recipe231
        import recipe232
        probe=recipe233 if extended==233 else recipe232 if extended==232 else recipe231
        probe_ops=[f'bl #{probe.install(b):#x}']
    if extended:
        status_tail = (
          ['bne miss241'] if extended==241 else
          ['bne hw_isr_p3done'])
        p3_ops = [
      # Keep the queued burst intact, but always inspect current DMA status.
      'hw_isr_p3:','ldr r5,=0x2fc0e814','ldrb r6,[r4,#104]','cbz r6,slot_free',
      *( ['b status'] if tracking>=250 else
         ['ldrb r2,[r4,#121]','cmp r2,#255','it lo','addlo r2,#1','strb r2,[r4,#121]','b status'] ),
      'slot_free:','ldrd r3,r12,[r5]','strd r3,r12,[r4,#88]','uxtb r3,r3',
      'movw r2,#0x707','orr r0,r2,r3,lsl #16','str r0,[r4,#12]',
      *( ['movs r0,#0','str r0,[r4,#116]'] if tracking==250 else [] ),
      'status:','ldrb r2,[r4]','cmp r2,#3','bne hw_isr_p3done',
      'ldrb r2,[r5,#2]','and r2,r2,#0xf7','cmp r2,#0xb7'] + (
      # W250 gate stall watchdog, folded into p3: a delivered (0xB7) sample
      # resets the streak in HW+116/117; consecutive empty phase-0 ENDs count
      # up. Sustained empties mean the per-poll 07:40 pause/release writes
      # stopped sensor tracking (field report: gate and adaptive freeze the
      # cursor). The fallback clears the phase byte bit7 so the stock
      # continuous feedback owns the period again and the cursor always
      # returns without a power cycle; with the gate already off the byte
      # write is inert. Threshold 16384 ENDs (~2 s). In continuous mode the
      # saturated compare just re-fires the inert clear every ~2 s. r0-r3
      # are interrupt scratch; r5/r6 stay untouched for the lift logic.
      (['bne miss241'] if extended==241 else ['bne hw_isr_p3done']))
    else:
        p3_ops = [
      'hw_isr_p3:','ldrb r2,[r4,#0x68]','cbz r2,slot_free',
      'ldrb r2,[r4,#121]','cmp r2,#255','it lo','addlo r2,#1','strb r2,[r4,#121]','b hw_isr_p3done',
      'slot_free:','orr r2,r12,r0,lsl #8',
      'ldr r0,=0x2fc0e814','ldrd r3,r12,[r0]','strd r3,r12,[r4,#0x58]','uxtb r3,r3',
      'orr r0,r2,r3,lsl #16','str r0,[r4,#0x0c]',
      'ldrb r2,[r4]','cmp r2,#3','bne hw_isr_p3done',
      'ldrb r2,[r4,#0x5a]','and r2,r2,#0xf7','cmp r2,#0xb7','bne hw_isr_p3done']
    if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
        # Keep the DMA sample live until status and lift have been validated.
        p3_ops=['ldr r5,=0x2fc0e814','ldrb r6,[r4,#104]']+p3_ops[p3_ops.index('status:'):]
        enqueue=(recipe289 if gen>=289 else recipe288 if gen>=288 else recipe287 if gen>=287 else recipe286 if gen>=286 else recipe285 if gen>=285 else recipe284 if gen>=284 else recipe282 if gen>=282 else recipe281 if tracking==281 else recipe280 if tracking>=280 else recipe278 if tracking in (278,279) else recipe277 if tracking==277 else recipe276 if tracking==276 else recipe274 if tracking==274 else recipe273 if tracking==273 else recipe272 if tracking==272 else recipe271 if tracking==271 else recipe267 if tracking in (267,268,269,270) else recipe266).producer(b)
    p3=b.code('hw_isr_p3',p3_ops+[
      # On lift, suppress the control pulse until a valid on-surface motion sample.
      ('ldrb r0,[r5,#1]' if extended else 'ldrb r0,[r4,#0x59]'),'tst r0,#8','beq landed',
      'ldrb r2,[r4,#0x6a]','cbnz r2,deliver','ldrb r2,[r4,#0x6b]','adds r2,#1','strb r2,[r4,#0x6b]',
      'movs r0,#1','b pause_set','landed:','lsls r0,#25','bcc deliver','movs r0,#0',
      'pause_set:','strb r0,[r4,#0x6a]','deliver:',
      *([f'bl #{enqueue:#x}'] if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else ['cbnz r6,hw_isr_p3done'] if extended else []),
      *([] if tracking else ['ldrb r0,[r4,#122]','cbz r0,unpaired','ldrb r0,[r4,#0x6a]','cbnz r0,unpaired',
      'ldrb r0,[r4,#123]','adds r0,#1','strb r0,[r4,#123]','unpaired:']),
      *(['ldr r0,[r4,#72]','adds r0,#1','str r0,[r4,#72]'] if extended==241 else []),
      *([] if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else ['movs r0,#1','strb r0,[r4,#0x68]','ldr r2,=0xe000e234','movs r0,#4','str r0,[r2]']),
      'hw_isr_p3done:',*probe_ops,f'ldr r1,={SPIM:#x}',
      'ldr r0,[r4,#4]','adds r0,#1','str r0,[r4,#4]',
      *(['movs r6,#0'] if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else [] if r1 else ['movs r3,#4']),f'b.w #{advance:#x}',
      *( ['miss241:','ldr r0,[r4,#68]','adds r0,#1','str r0,[r4,#68]','b hw_isr_p3done'] if extended==241 else []),'.ltorg'])
    wrap_ops=[
      # Only the current publisher is live. Disarm it before programming DMA.
      'ldrb r3,[r4,#1]','cbz r3,phase0_fast','cmp r3,#5','bls phase_ok','movs r3,#5','phase_ok:',
      f'ldr r0,={route:#x}','ldrb r2,[r0,r3]',f'ldr r0,={TIMER+0x1c0:#x}',
      'mov.w r12,#0','str r12,[r0,r2]','dsb sy',
      # CC2 sticky wrap between ENDs. Phase 0 normally spans a wrap.
      'subs r0,#120','ldr r2,[r0]',*(['mov r6,r2'] if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else []),'str r12,[r0]','cbz r2,wrap_done',
      *([] if extended else ['cbz r3,wrap_done']),'cmp r3,#5','beq wrap_done',
      # If either split read straddled a wrap, invalidate the old endpoint.
      # Preserve the probe index (+121 on W255, +43 on earlier versions).
      *(['strb r12,[r4,#40]',('str r12,[r4,#64]' if tracking>=253 else 'str r12,[r4,#108]')] if tracking>=252 else []),
      'strb r12,[r4,#122]','str r12,[r4,#36]','ldr r2,[r4,#100]','adds r2,#1','str r2,[r4,#100]',*([] if r1 else ['add r0,r4,#0x5f','ldrb r2,[r0,r3]',
      'adds r2,#1','strb r2,[r0,r3]']),'wrap_done:',
      'bx lr',
      'phase0_fast:',f'ldr r0,={TIMER+0x1c0:#x}',*([
      'movs r2,#0','str r2,[r0]','dsb sy','subs r0,#120','str r2,[r0]',
      *(['movs r2,#32','str r2,[r0,#0x3f8]'] if tracking in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else []),'bx lr'
      ] if extended else ['mov.w r12,#0','str r12,[r0]','dsb sy',
      'subs r0,#120','ldr r2,[r0]','str r12,[r0]','bx lr',]),'.ltorg']
    if gen>=289:
        # Equivalent: HW zero stores through r2 (dead there)
        # instead of r12, whose wide encodings cost 2B more.
        i=wrap_ops.index('strb r12,[r4,#40]')
        wrap_ops[i:i+4]=['movs r2,#0','strb r2,[r4,#40]',
                         'str r2,[r4,#64]','strb r2,[r4,#122]',
                         'str r2,[r4,#36]']
    wrap=b.code('hw_wrap',wrap_ops)
    # W258: every stock IRQ handler ends with the RF work pump (FUN_0e075880,
    # drains the pending callback list that owns the RF TX ring drain) and the
    # scheduler poke (FUN_0e0753c0, pends PendSV when the kernel quanta
    # diverge). 465 of 471 vectors are the shared stub running exactly this
    # pair, and both dedicated handlers we replace (SPI END 0x0e06d7c4 and
    # TIMER130 0x0e06dd0c) end with it too. The takeover ISR is the only
    # vector in the whole image that skipped the pair; on the wireless link
    # the SPI END fires 4-8 times per 125 us tick, so the RF TX ring drain
    # lost its stock pump cadence, the send ring backed up and the motion
    # callback kept accumulating into 0x2300e044/e042 until a slot freed -
    # host-visible merged deltas ("wireless delta too high" field report).
    # hw_deferred already falls through into the stock TIMER130 tail
    # (verified: pop {r0,r1,r4,lr} lands on b.w 0xe06dd0c), so only SPI END
    # needs restoring. Inline the stock pump pair right after the interrupted
    # context push (shared-stub order: pump, poke, then the handler). W258
    # only; older images keep their delivered bytes.
    isr_ops=[
      'push {r0-r6,lr}',
      *( ['bl #0x0e075880','bl #0x0e0753c0'] if tracking==258 else []),
      f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1',
      *( ['beq hw_armed','hw_isr_stock:','pop {r0-r6,lr}','b.w #0x0e06d7c4','hw_armed:',
         'ldrb r0,[r4]','cmp r0,#0','bne hw_active','b hw_isr_stock','hw_active:'] if tracking>=260 else
         ['bne.w hw_isr_stock','ldrb r0,[r4]','cmp r0,#0','bne hw_active',
          f'bl #{b.symbols["stock_end"]:#x}','b.w hw_isr_stock','hw_active:'] ),
      'cmp r0,#2','bne hw_isr_not_stop2',f'b.w #{kick_ret:#x}' if kick_ret else 'pop {r0-r6,pc}','hw_isr_not_stop2:',
      f'ldr r1,={SPIM:#x}','ldrb r2,[r4,#33]','cbz r2,normal_end',
      'movs r2,#0','str.w r2,[r1,#0x108]','b check_stopped',
      'normal_end:','ldr.w r2,[r1,#0x108]','cbnz r2,hw_isr_end','check_stopped:',
      'ldr.w r2,[r1,#0x104]','cmp r2,#0','beq hw_isr_ret' if kick_ret else 'beq.w hw_isr_ret','movs r2,#0','strb r2,[r4,#33]','str.w r2,[r1,#0x104]','str.w r2,[r1,#0x100]',
      # STOPPED with no END. Disarm the publisher and use the same bounded Bank07 recovery.
      f'ldr r2,={GPIO:#x}','movs r3,#0x80','str r3,[r2,#4]',f'bl #{wrap:#x}',
      'movs r0,#0','mov r12,r0',f'b.w #{recovery:#x}',
      'hw_isr_end:','ldrb r2,[r4,#1]','cbnz r2,clear_end',f'bl #{b.symbols["stamp210"]:#x}',
      'clear_end:','movs r2,#0','str.w r2,[r1,#0x104]','str.w r2,[r1,#0x108]','str.w r2,[r1,#0x100]',
      f'ldr r2,={GPIO:#x}',*(['movs r0,#128','ldrb r3,[r4,#1]',*recipe289.END] if gen>=289 else ['movs r0,#128','ldrb r3,[r4,#1]',*recipe252.END] if tracking>=252 else ['movs r3,#0x80','str r3,[r2,#0x004]']),
      f'bl #{wrap:#x}',
      'movs r2,#2',('cmp r3,#0' if r1 else 'cmp r3,#3'),'it eq','moveq r2,#7',
      *(recipe289.LENGTH if gen>=289 else recipe252.LENGTH if tracking>=252 else []),
      'ldr.w r12,[r1,#0x70c]','ldr.w r0,[r1,#0x744]',
      'cmp r12,r2','bne bad_length','cmp r0,r2','beq lengths_ok',
      'bad_length:',*([f'ldr r2,={GPIO:#x}','movs r5,#128','str r5,[r2,#4]'] if tracking>=252 else []),f'b.w #{recovery:#x}',
      'lengths_ok:',('cmp r3,#0' if r1 else 'cmp r3,#3'),'bne write_end',f'b.w #{p3:#x}',
      'write_end:','cmp r3,#5','bhi bad_length','bne normal_write',
      ('sub.w r2,r1,#0x2000' if gen>=282 else f'ldr r2,={TIMER:#x}'),'movs r0,#1','str r0,[r2,#4]',
      'normal_write:',*((recipe289.NEXT if gen>=289 else recipe281.NEXT if tracking==281 else recipe280.NEXT if tracking>=280 else recipe278.NEXT if tracking in (278,279) else recipe267.NEXT if tracking in (267,268,269,270,271,272,273,274,276,277,278,279,280,281) else recipe264.NEXT) if tracking in (264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) else recipe256.next_ops(recipe263.MIDDLE) if tracking==263 else recipe256.NEXT if tracking>=256 else recipe255.NEXT if tracking==255 else recipe253.NEXT if tracking>=253 else recipe252.NEXT if tracking==252 else recipe243.NEXT if gated else [('cmp r3,#1' if r1 else 'cmp r3,#4'),'ite eq','moveq r3,#0','addne r3,#1']),f'b.w #{advance:#x}',
      'hw_isr_ret:',f'b.w #{kick_ret:#x}' if kick_ret else 'pop {r0-r6,pc}',
      *( ([] if tracking>=260 else
          (['hw_isr_stock:','pop {r0-r6,lr}','b.w #0x0e06d7c4'] if tracking==259 else
           ['hw_isr_stock:','pop {r0-r6,lr}','ldr r3,=0xe06d7c5','bx r3'])) ),'.ltorg']
    if gen>=284:
        # W284 pool reclaim (equivalent): GPIO = SPIM-0x6d000 and
        # r1 holds SPIM at all three GPIO literal loads in the ISR.
        isr_ops=[op.replace(f'ldr r2,={GPIO:#x}','sub.w r2,r1,#0x6d000')
                 for op in isr_ops]
    isr=b.code('hw_isr',isr_ops)
    # ---- arm_a: gates, DPPIC channel probe, channel select, hardware CS ----
    a=[
      'push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_a_f1',
      'ldrb r0,[r4]','cmp r0,#0','bne.w hw_a_f1',
      *(['ldr r2,=0x2300e1ec','ldrb.w r0,[r2,#2]'] if gen>=282 else ['ldr r0,=0x2300e1ee','ldrb r0,[r0]']),'cmp r0,#1','bne.w hw_a_f1',
      'ldr r0,=0x2300f37d','ldrb r0,[r0]','cmp r0,#1','bne.w hw_a_f1',
      'movs r7,#0x17',*(['ldrb r0,[r2]'] if gen>=282 else ['ldr r0,=0x2300e1ec','ldrb r0,[r0]']),'cmp r0,#0','bne.w mismatch',
      'movs r7,#0x20','ldr r2,=0x2300bb78','ldr r1,=0x2fc0e800','ldr r0,[r2,#4]','cmp r0,r1','bne.w mismatch',
      'adds r7,#1','adds r1,#20','ldr r0,[r2]','cmp r0,r1','bne.w mismatch',
      'adds r7,#1','ldr r0,=0x23006d04','ldr r0,[r0]',f'ldr r5,={SPIM:#x}','cmp r0,r5','bne.w mismatch',
      # Offset in words from SPIM+0x500, signed expected byte.
      'add r5,r5,#0x500','ldr r6,=spi_checks',
      'spi_check:','adds r7,#1','ldrb r2,[r6],#1','ldrsb r1,[r6],#1',
      'ldr r0,[r5,r2,lsl #2]','cmp r0,r1','bne.w mismatch','cmp r7,#0x2b','blo spi_check',
      f'ldr r5,={TIMER:#x}',
      'timer_check:','adds r7,#1','ldrb r2,[r6],#1','ldr r0,[r5,r2,lsl #2]',
      'cmp r0,#0','bne.w mismatch','cmp r7,#0x36','blo timer_check',
      'adds r7,#1',f'ldr r5,={SPIM:#x}','ldr.w r0,[r5,#0x188]','cmp r0,#0','bne.w mismatch',
      'adds r7,#1',f'ldr r5,={DPPIC:#x}','ldr.w r0,[r5,#0x500]','cmp r0,#0','bne.w mismatch',
      'movs r0,#3','str.w r0,[r5,#0x504]','dsb sy','ldr.w r1,[r5,#0x500]',
      'str.w r0,[r5,#0x508]','dsb sy','ldr.w r0,[r5,#0x500]','adds r7,#1','cmp r0,#0','bne.w mismatch',
      # ORCUS grant 158..160. CH0 drives START, CH1 latches END. Leave CH2 disabled.
      'cmp r1,#3','bne hw_a_f3','strb r1,[r4,#2]',
      'mov.w r0,#0x80000000','str r0,[r4,#0x10]',
      f'ldr r3,={b.symbols["hw_sync_enter"]|1:#x}','blx r3','cmp r0,#1','bne hw_a_fail',
      'movs r0,#0x10','strb r0,[r4,#3]','movs r0,#1','pop {r3-r7,pc}',
      'hw_a_f1:','movs r0,#1','b hw_a_fail','mismatch:','str r0,[r4,#0x64]','mov r0,r7','b hw_a_fail',
      'hw_a_f3:','movs r0,#3','hw_a_fail:','strb r0,[r4,#3]','movs r0,#0','pop {r3-r7,pc}','.ltorg',
      'spi_checks:','.byte 0,7,11,2,21,6,44,2,46,0,68,255,64,3,65,5,66,6',
      '.byte 193,128,112,113,114,115,116,117,48,49,53']
    if tracking>=281:
        # W281 pool reclaim: derive TIMER/SPIM/DPPIC bases from
        # the SPIM base already in r5 (SPIM+0x500 at timer_check,
        # TIMER after it, SPIM again at the DPPIC probe) instead
        # of three more literal loads. Same values in r5.
        a=[op.replace(f'ldr r5,={TIMER:#x}','sub.w r5,r5,#0x2500')
             .replace(f'ldr r5,={DPPIC:#x}','sub.w r5,r5,#0x4000')
           for op in a]
        i=a.index(f'ldr r5,={SPIM:#x}',a.index('timer_check:'))
        a[i]='add.w r5,r5,#0x2000'
    if tracking>=280:
        # W280 pool reclaim: narrow the wide conditional branches
        # to the failure tails (all within narrow range of the
        # tails once the earlier slimming shrinks the block).
        a=[op.replace('bne.w mismatch','bne mismatch')
             .replace('bne.w hw_a_f1','bne hw_a_f1') for op in a]
    arm_a=b.code('hw_arm_a',a)
    a2=[
      'push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      # Claim the stock busy flag before touching shared DMA or CS.
      '.hword 0xf3ef,0x8710','cpsid i','ldr r2,=0x2300e1ec','ldrb r0,[r2]','cbnz r0,a_busy',
      'movs r0,#1','strb r0,[r2]','.hword 0xf387,0x8810','b a_claimed',
      'a_busy:',('subw r2,r2,#0x274' if gen>=282 else 'ldr r2,=0x2300df78'),'movs r0,#0','str r0,[r2]','.hword 0xf387,0x8810','pop {r3-r7,pc}','a_claimed:',
      f'ldr r3,={GPIO:#x}','movs r0,#0x80','str r0,[r3,#0x004]',
      ('add.w r5,r3,#0x6d000' if gen>=282 else f'ldr r5,={SPIM:#x}'),'movs r0,#1','str.w r0,[r5,#0x004]','movs r0,#0',
      *(['add.w r2,r5,#0x100','stmia r2!,{r0}','stmia r2!,{r0}',
         'stmia r2!,{r0}'] if tracking>=280 else
        ['str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]',
         'str.w r0,[r5,#0x108]']),'str.w r0,[r5,#0x500]',
      'ldr r0,=0xffffffff','str.w r0,[r5,#0x610]','movs r0,#7','str.w r0,[r5,#0x500]','movs r0,#0',
      *(['subs r2,#12','stmia r2!,{r0}','stmia r2!,{r0}',
         'stmia r2!,{r0}'] if gen>=284 else ['add.w r2,r5,#0x100','stmia r2!,{r0}','stmia r2!,{r0}',
         'stmia r2!,{r0}'] if tracking>=280 else
        ['str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]',
         'str.w r0,[r5,#0x108]']),
      'movs r0,#0x11','strb r0,[r4,#3]','movs r0,#1','pop {r3-r7,pc}','.ltorg']
    arm_a2=b.code('hw_arm_a2',a2)
    # W223: restore W216/W215 priority behavior. W223 raised TIMER130 and RF
    # above the factory BASEPRI 0x60 critical sections, which let stock
    # handlers preempt protected state and caused lift-time freezes. Only
    # SPI END is raised (0x20) and its original value is saved/restored.
    # ---- arm_b: TIMER131, buffers, routes, start ----
    bcode=[
      'push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      # HW+0x69 low 3 bits: latched transport state (0 wired, 1 RF, 4 transition);
      # bits 5..7: original SPI END IPR (low five priority bits are always zero).
      'ldr r1,=0x2300e707','ldrb r1,[r1]','and r1,r1,#7',
      *( ['ldr r3,=0xe000e5a5','ldrb r0,[r3]','movs r2,r0','orrs r2,r1','strb r2,[r4,#0x69]',
         'movs r2,#0x20','cmp r1,#1','it eq','moveq r2,r0','strb r2,[r3]'] if tracking==257 else
         ['ldr r3,=0xe000e5a5','ldrb r0,[r3]','orrs r0,r1','strb r0,[r4,#0x69]',
          'movs r0,#0x20','strb r0,[r3]'] ),
      'dsb sy','isb sy',
      'movs r0,#0','movs r2,#0x54','reset_diag:','str r0,[r4,r2]','subs r2,#4','cmp r2,#0x38','bhs reset_diag',
       'strb r0,[r4,#0x68]','strh r0,[r4,#0x6a]','str r0,[r4,#0x6c]','strb r0,[r4,#33]',* [f'str r0,[r4,#{n}]' for n in (20,24,36,40,44,100,120)],*(['str r0,[r4,#116]'] if extended in (236,237,238,239,240,241,242,243,244) else []),
      # W280 B5: counter epoch reset at arm (close/release/skip/
      # recovery/pending; HW+76 is in reset_diag, HW+136 merge
      # counter shares the HW+138 word store).
      *(['str r0,[r4,#116]','strh.w r0,[r4,#82]','addw r2,r4,#136','str r0,[r2]','strh r0,[r2,#6]']
        +(['strd r0,r0,[r2,#8]'] if gen>=284 else ['strh r0,[r2,#8]','strh r0,[r2,#10]','str r0,[r2,#12]'] if gen>=283 else ['strh r0,[r2,#10]','str r0,[r2,#12]']) if gen>=282 else
        ['str r0,[r4,#116]','strh.w r0,[r4,#82]','str.w r0,[r4,#136]','strh.w r0,[r4,#142]'] if tracking>=280 else []),
      *(['str.w r0,[r4,#148]'] if tracking>=281 and gen<282 else []),  # W281 skip buckets, same epoch
      # W226: reset only the watchdog byte, preserving page 8 at HW+125/126.
       ('strb r0,[r4,#124]' if extended else 'str r0,[r4,#124]'),
      'ldr r1,=0x2fc0e800',
      # W228 flag 0 sets a sham pulse. Only TX byte 1 differs between arms.
      *(recipe280.TX if tracking>=280 else recipe278.TX if tracking in (278,279) else recipe271.TX if tracking==271 else recipe270.TX if tracking==270 else recipe269.TX if tracking==269 else recipe268.TX if tracking==268 else recipe252.TX if tracking>=252 else recipe243.TX if tracking==251 else recipe244.TX if extended==244 else recipe243.TX if gated else recipe235.TX if r1 else ['movw r0,#0x40c0','str r0,[r1,#4]','ldrb r2,[r4,#125]',
         'lsls r2,#31','it pl','addpl r0,#256','str r0,[r1]']
        + (['bpl tx_done','movw r0,#0x0040','str r0,[r1]','str r0,[r1,#4]','tx_done:'] if extended in (230,231,232,233) else [])
        if extended in (228,229,230,231,232,233) else
        ['movw r0,#0x41c0','str r0,[r1]','movw r0,#0x40c0','str r0,[r1,#4]']),
      *([] if r1 else [
      'movs r0,#0xff','str r0,[r1,#8]',
      'movs r0,#0x16','str r0,[r1,#12]',
      'movs r0,#0','str r0,[r1,#16]',
      ]),
      'movw r0,#0x7ff','str r0,[r1,#0x1c]',
      'movs r0,#0','dsb sy','str r0,[r4,#0x34]','str r0,[r4,#0x58]','str r0,[r4,#0x5c]',
      f'ldr r5,={SPIM:#x}',*(['str.w r1,[r5,#0x73c]'] if extended in (228,229,230,231,232,233) else
         (['mov r0,r1','str.w r0,[r5,#0x73c]'] if gen>=282 else ['ldr r0,=0x2fc0e800','str.w r0,[r5,#0x73c]'])),('movs r0,#7' if r1 else 'movs r0,#2'),
      'str.w r0,[r5,#0x740]','str.w r0,[r5,#0x708]',('adds r0,r1,#20' if gen>=282 else 'ldr r0,=0x2fc0e814'),'str.w r0,[r5,#0x704]',
      *(['movs r0,#0','add.w r2,r5,#0x100','stmia r2!,{r0}',
         'stmia r2!,{r0}','stmia r2!,{r0}'] if tracking>=280 else
        ['movs r0,#0','str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]',
         'str.w r0,[r5,#0x108]']),
      'movs r0,#4','str.w r0,[r5,#0x304]',
      f'ldr r6,={TIMER:#x}','movs r0,#1','str.w r0,[r6,#0x004]','str.w r0,[r6,#0x00c]',
      'movs r0,#0','str.w r0,[r6,#0x200]','ldr r0,=0xffffffff','str.w r0,[r6,#0x308]',
      'movs r0,#3','str.w r0,[r6,#0x508]','movs r0,#0','str.w r0,[r6,#0x510]',
      *(['adr r2,cc_tab280','add.w r3,r6,#0x540','movs r1,#6',
         'cc_loop280:','ldrh r0,[r2],#2','str r0,[r3],#4',
         'subs r1,#1','bne cc_loop280','movs r0,#0']
        if tracking>=280 else
        ['movs r0,#32','str.w r0,[r6,#0x540]',
         ('movw r0,#800' if r1 else 'movw r0,#416'),
         'str.w r0,[r6,#0x544]','movw r0,#1997',
         'str.w r0,[r6,#0x548]','movw r0,#1120',
         'str.w r0,[r6,#0x54c]','movw r0,#768',
         'str.w r0,[r6,#0x550]','movw r0,#1616',
         'str.w r0,[r6,#0x554]','movs r0,#0'])]
    bcode+=['add r2,r6,#0x140','movs r1,#6','zero_cc:','str r0,[r2],#4','subs r1,#1','bne zero_cc']
    # arm_a verified all five publishers disabled. Start with CC0 only.
    bcode+=['ldr r0,=0x80000001','str.w r0,[r5,#0x188]','str.w r0,[r6,#0xd4]',
      'ldr r0,[r4,#0x10]','str.w r0,[r6,#0x1c0]',
      'movs r0,#0','str.w r0,[r6,#0x1c8]',
      'ldr r0,[r4,#0x10]','str.w r0,[r5,#0x080]','movs r0,#0','str.w r0,[r5,#0x08c]','str.w r0,[r5,#0x090]',
      f'ldr r3,={DPPIC:#x}','ldrb r1,[r4,#2]','str.w r1,[r3,#0x508]','str.w r1,[r3,#0x504]',
      'movs r0,#0','strb r0,[r4,#1]','str r0,[r4,#4]','str r0,[r4,#8]','str r0,[r4,#0xc]','str r0,[r4,#0x1c]','str r0,[r4,#0x60]',
      'movs r0,#3','strb r0,[r4]','movs r0,#4','str.w r0,[r6,#0x200]',
      ('sub.w r3,r5,#0x6d000' if gen>=282 else f'ldr r3,={GPIO:#x}'),'movs r0,#0x80','str r0,[r3,#0x008]',
      'movs r0,#1',*(['str r0,[r6]'] if extended in (228,229,230,231,232,233) else ['str.w r0,[r6,#0x000]','movs r0,#1']),'pop {r3-r7,pc}','.ltorg']
    if tracking>=281:
        # W281 pool reclaim, all equivalence-preserving: drop the
        # duplicate HW+116 zero store (the extended list and the
        # tracking>=280 epoch list both emit it), derive TIMER
        # and DPPIC from the SPIM base in r5, share the HW+16
        # load between its two publisher writes (r1 is dead
        # there), and drop the redundant final movs r0,#1
        # (r0 already holds 1 for the TIMER start write).
        i=bcode.index('str r0,[r4,#116]',
                      bcode.index('str r0,[r4,#116]')+1)
        del bcode[i]
        bcode=[op.replace(f'ldr r6,={TIMER:#x}','sub.w r6,r5,#0x2000')
                 .replace(f'ldr r3,={DPPIC:#x}','sub.w r3,r5,#0x4000')
               for op in bcode]
        i=bcode.index('ldr r0,[r4,#0x10]')
        assert bcode[i:i+6]==['ldr r0,[r4,#0x10]','str.w r0,[r6,#0x1c0]',
            'movs r0,#0','str.w r0,[r6,#0x1c8]',
            'ldr r0,[r4,#0x10]','str.w r0,[r5,#0x080]']
        bcode[i:i+6]=['ldr r1,[r4,#0x10]','str.w r1,[r6,#0x1c0]',
            'movs r0,#0','str.w r0,[r6,#0x1c8]','str.w r1,[r5,#0x080]']
        i=bcode.index('pop {r3-r7,pc}')
        assert bcode[i-2:i]==['str.w r0,[r6,#0x000]','movs r0,#1']
        del bcode[i-1]
    if tracking>=280:
        bcode+=['cc_tab280:','.hword 32,416,1997,1120,768,1616']
    arm_b=b.code('hw_arm_b',bcode)
    # ---- stop (timer part + SPI/GPIO/state part) ----
    # Stop new triggers before checking DMA ownership. A timeout retains
    # BUSY and both descriptors. A later explicit stop can finish teardown.
    quiet=b.code('quiesce',[
      f'ldr r1,={SPIM:#x}','movs r0,#0','str.w r0,[r1,#0x80]','dsb sy',
      'ldr.w r2,[r1,#0x100]','cbz r2,ok','ldr.w r2,[r1,#0x104]','cbnz r2,ok',
      'ldr.w r2,[r1,#0x108]','cbnz r2,ok','movs r2,#1','str r2,[r1,#4]',
      'movs r2,#128','wait:','ldr.w r3,[r1,#0x104]','cbnz r3,ok',
      'subs r2,#1','bne wait','movs r2,#2','strb r2,[r4]','movs r2,#4','str.w r2,[r1,#0x308]',
      'bx lr','ok:','movs r0,#1','bx lr','.ltorg'])
    st=['push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne.w hw_stop_a_ret',
      'ldrb r0,[r4]','cmp r0,#0','bne.w hw_stop_a_go',
      'hw_stop_a_ret:','movs r0,#1','pop {r3-r7,pc}','hw_stop_a_go:',f'ldr r6,={TIMER:#x}',
      'movs r0,#1','str r0,[r6,#4]',f'bl #{quiet:#x}','cbz r0,ret_stop','movs r0,#0','str.w r0,[r6,#0x200]',
      'ldr r0,=0xffffffff','str.w r0,[r6,#0x308]','movs r0,#1','str r0,[r6,#0x0c]','movs r0,#0']
    st+=['str.w r0,[r6,#0xd4]',f'ldr r1,={SPIM:#x}','str.w r0,[r1,#0x188]','dsb sy','str.w r0,[r6,#0x0c0]','str.w r0,[r6,#0x0c4]','str.w r0,[r6,#0x508]','str.w r0,[r6,#0x510]']
    if tracking>=280:
        # W280 pool reclaim: table-driven zero loops (r0=0 here;
        # r2/r3/r5/r7 are saved scratch in this block).
        st+=['adr r2,zero_tab280','movs r7,#3',
          'zero_outer280:','ldrh r3,[r2],#2','add r3,r6','movs r5,#6',
          'zero_inner280:','str r0,[r3],#4','subs r5,#1',
          'bne zero_inner280','subs r7,#1','bne zero_outer280']
    else:
        for offset in (0x140,0x1c0,0x540):
            st+=[f'add r2,r6,#{offset}','movs r1,#6',f'zero_{offset}:','str r0,[r2],#4','subs r1,#1',f'bne zero_{offset}']
    st+=['movs r0,#1','ret_stop:','pop {r3-r7,pc}','.ltorg']
    if tracking>=280:
        st+=['zero_tab280:','.hword 0x140,0x1c0,0x540']
    if tracking>=281:
        # W281 reclaim: SPIM = TIMER+0x2000 (r6 holds TIMER).
        st=[op.replace(f'ldr r1,={SPIM:#x}','add.w r1,r6,#0x2000')
            for op in st]
    stop_a=b.code('hw_stop_a',st)
    st_b2=['push {r3-r7,lr}',f'ldr r5,={SPIM:#x}',
      # PSEL, CONFIG, ORC, RXDELAY and CS settings remain untouched.
      'movs r0,#0','str.w r0,[r5,#0x740]','str.w r0,[r5,#0x708]',
      'movs r0,#4','str.w r0,[r5,#0x304]','movs r0,#7','str.w r0,[r5,#0x500]','movs r0,#0',
      *(['add.w r2,r5,#0x100','stmia r2!,{r0}','stmia r2!,{r0}',
         'stmia r2!,{r0}'] if tracking>=280 else
        ['str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]',
         'str.w r0,[r5,#0x108]']),
      'movs r0,#1','pop {r3-r7,pc}','.ltorg']
    stop_b2=b.code('hw_stop_b2',st_b2)
    st2=['push {r3-r7,lr}',f'ldr r4,={HW:#x}',
      'ldr r0,[r4,#0x30]','ldr r1,=0x57313637','cmp r0,r1','bne hw_stop_b_ret',
      'ldrb r0,[r4]','cbnz r0,hw_stop_b_go',
      'hw_stop_b_ret:','movs r0,#0','pop {r3-r7,pc}','hw_stop_b_go:',
      *([f'ldr r5,={SPIM:#x}','sub.w r3,r5,#0x3000'] if gen>=282 else ['ldr r3,=0x5f9a2000']),'movs r0,#1','str r0,[r3,#4]',
      'ldr r3,=0xe000e5a5','ldrb r0,[r4,#0x69]','and r0,r0,#0xe0','strb r0,[r3]',
      'movs r0,#0','strb r0,[r4,#0x68]',
      *([] if gen>=282 else [f'ldr r5,={SPIM:#x}']),
      'str.w r0,[r5,#0x08c]','str.w r0,[r5,#0x090]',
      *(['movs r1,#1','str r1,[r5,#4]','dsb sy'] if r1 else []),
      *(['add.w r2,r5,#0x100','stmia r2!,{r0}','stmia r2!,{r0}',
         'stmia r2!,{r0}'] if tracking>=280 else
        ['str.w r0,[r5,#0x100]','str.w r0,[r5,#0x104]',
         'str.w r0,[r5,#0x108]']),'str.w r0,[r5,#0x500]',
      'dsb sy','ldr r0,=0xffffffff','str.w r0,[r5,#0x610]',
      f'bl #{stop_b2:#x}','pop {r3-r7,pc}','.ltorg']
    stop_b=b.code('hw_stop_b',st2)
    st3=['push {r3-r7,lr}','.hword 0xf3ef,0x8710','cpsid i',f'ldr r4,={HW:#x}',
      f'ldr r3,={GPIO:#x}','movs r0,#0x80','str r0,[r3,#0x004]',
      f'ldr r3,={DPPIC:#x}','ldrb r0,[r4,#2]','str.w r0,[r3,#0x508]',
      'ldr r3,=0xe000e2b4','movs r0,#32','str r0,[r3]',
      'ldr r3,=0x2300e1ec','movs r0,#0','strb r0,[r3]'] + (
      ['subw r3,r3,#0x274','strb r0,[r3]'] if tracking in (277,278,279,280,281) else
      ['ldr r3,=0x2300df78','strb r0,[r3]']) + [
      'movs r2,#84','wipe_diag:','str r0,[r4,r2]','subs r2,#4','cmp r2,#56','bhs wipe_diag',
      'strb r0,[r4]','strb r0,[r4,#1]','.hword 0xf387,0x8810','movs r0,#1','pop {r3-r7,pc}','.ltorg']
    if tracking>=281:
        # W281 reclaim: DPPIC = GPIO+0x69000 (r3 holds GPIO).
        st3=[op.replace(f'ldr r3,={DPPIC:#x}','add.w r3,r3,#0x69000')
             for op in st3]
    stop_c=b.code('hw_stop_c',st3)
    # ---- stats filler (r4 = packet ptr) ----
    stats=['.hword 0xf3ef,0x8310','cpsid i',f'ldr r6,={HW:#x}','ldr r0,[r6]','str r0,[r4,#16]',
      'ldr r0,[r6,#4]','str r0,[r4,#20]','ldr r0,[r6,#8]','str r0,[r4,#24]','ldr r0,[r6,#0xc]','str r0,[r4,#28]',
      'ldr r0,[r6,#0x70]','cmp r0,#0','it eq','ldreq r0,[r6,#0x10]','str r0,[r4,#32]','ldr r0,[r6,#0x6c]','str r0,[r4,#36]','ldr r0,[r6,#0x68]','str r0,[r4,#40]',
      'ldr r0,[r6,#0x58]','str r0,[r4,#44]','ldr r0,[r6,#0x5c]','bic r0,#0xff000000','str r0,[r4,#48]',
      'ldr r0,[r6,#0x34]','str r0,[r4,#52]','ldr r0,[r6,#0x1c]','str r0,[r4,#56]',
      'ldr r0,[r6,#0x60]','str r0,[r4,#60]',
      *( ['ldr r0,[r6,#0x74]','str r0,[r4,#64]'] if tracking==250 else [] ),
      '.hword 0xf383,0x8810','bx lr','.ltorg']
    if extended:
        stats[3:11]=['add r1,r4,#16','ldm r6!,{r0,r2,r5,r7}','stm r1!,{r0,r2,r5,r7}','subs r6,#16']
    stats=b.code('hw_stats',stats) if extended not in (239,240,242,243,244) else 0
    return isr,arm_a,arm_a2,arm_b,stop_a,stop_b,stop_c,stats
