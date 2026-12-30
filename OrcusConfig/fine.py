"""ZERO beta5 overlay. The custom sensor pair is not a general SPI write API."""
def install(edit,stage,orcus,checks):
    m=orcus/'mouse.py'
    shared=stage/'superlamzu'
    edit(m,('STATE_BYTES = 172','STATE_BYTES = 176'),
        ("""    custom = builder.code('orcus_fps_custom', A.without_diagnostic_counters(
        A._custom_fps_lines(target=target)))
    fps = builder.code('orcus_fps_apply', A.without_diagnostic_counters(
        A._fps_lines(table, custom, target=target)))""","""    fps = builder.code('orcus_fps_apply', zero.fps(table,target))"""),
        ("""'smooth_set:', 'cmp r0,#3', 'bne.w reject', 'ldrb r0,[r4,#8]', 'cmp r0,#6', 'bhi.w reject',
        *IRQ_MASK,""","""'smooth_set:', 'cmp r0,#4','beq fine','cmp r0,#3','bne.w reject',
        'ldrb r0,[r4,#8]','cmp r0,#6','bhi.w reject',*IRQ_MASK,'b accept',
        'fine:','ldrh r1,[r4,#8]','lsrs r0,r1,#8','cmp r0,#144','bhi.w reject','and r0,r1,#191','subs r0,#8','cmp r0,#32','bhi.w reject',
        *IRQ_MASK,'strh.w r1,[r7,#172]','movs r0,#7','accept:',"""),
        ("'and r0,r0,#127', 'b.w small_reply'", """'and r0,r0,#127','and r1,r0,#7','cmp r1,#7','bne small_reply',
        'strb r0,[r4,#8]','ldrh.w r0,[r7,#172]','strb r0,[r4,#9]','lsrs r0,#8','strb r0,[r4,#10]',
        'movs r0,#5','b.w success'"""),
        ("        IRQ_RESTORE, 'movs r0,#0', 'movw r1,#0x5a5a'", """        'ldrb r0,[r4,#5]','cmp r0,#7','bne packed',
        'ldrb.w r0,[r5,#172]','ldrb.w r1,[r5,#173]','and r2,r1,#128',
        'orrs r0,r2','strb r0,[r4,#5]','ldrb r0,[r4,#7]','orr r0,r0,r1,lsl #1','strb r0,[r4,#7]',
        'packed:',IRQ_RESTORE, 'movs r0,#0', 'movw r1,#0x5a5a'"""),
        ("'ldrb r1,[r4,#5]', 'orr r1,r1,r0,lsl #7'", """'ldrb r1,[r4,#5]','cmp r1,#7','blo preset',
        'and r2,r1,#127','strb.w r2,[r5,#172]','and r1,r1,#128',
        'ldrb r2,[r5,#2]','and r3,r2,#1','strb r3,[r5,#2]','orr r1,r1,r2,lsr #1',
        'strb.w r1,[r5,#173]','movs r1,#7','preset:','orr r1,r1,r0,lsl #7'"""))
    edit(shared/'settings.py',("'cmp r1,#6', 'bhi bad', 'ldrb r1,[r4,#7]', 'cmp r1,#1', 'bhi bad'",
        """'cmp r1,#6','bls preset','and r1,r1,#63','subs r1,#8','cmp r1,#32','bhi bad','b leads',
           'preset:','ldrb r1,[r4,#7]','cmp r1,#1','bhi bad','leads:'"""))
    edit(orcus/'wired.py',("'orr r0,r0,#128','strb r0,[r2,#25]'","'orr r0,r0,#192','strb r0,[r2,#25]'"))
    edit(orcus/'wired_checks.py',('bytes([128,0,0])','bytes([192,0,0])'),('2,128,0xa5','2,192,0xa5'))
    edit(checks,("129,'8K opt-in'","193,'8K opt-in'"),("129,'8K restored'","193,'8K restored'"))


    edit(m,("*[f'str r1,[r0,#{offset}]' for offset in range(0, STATE_BYTES, 4)]",
        "f'movs r2,#{STATE_BYTES}','clear:','subs r2,#4','str r1,[r0,r2]','bne clear'"))

    # 40 byte worker buffer ends exactly where the phase controller begins.
    edit(m,("STATE_BYTES = 176","STATE_BYTES = 176\nassert SNAPSHOT + 40 == STATE + native_lock.CONTROLLER"),
         ("IRQ_RESTORE, 'movs r0,#34'","'ldmia r5!,{r0,r1}','stmia r6!,{r0,r1}',IRQ_RESTORE, 'movs r0,#42'"))
    edit(shared/'protocol.py',('(24,0x62))','(24,0x62),(24,64),(24,65),(24,67),(24,70),(6,87),(0,0),(0,15),(0,16))'),
         ('SENSOR_SNAPSHOT_BYTES = 32','SENSOR_SNAPSHOT_BYTES = 40'))
    path=shared/'advanced.py'
    src=path.read_text(encoding='utf8')
    old=src[src.index("    layout = (addr('r4', target.SNAPSHOT_ADDRESS)"):src.index('def _snapshot_storage_lines')]
    new=old.replace('sp,#36','sp,#44').replace('range(0, 32, 4)','range(0, 40, 4)')
    new=new.replace("'str r0,[sp,#28]',","'str r0,[sp,#28]', 'str r0,[sp,#32]', 'str r0,[sp,#36]',")
    new=new.replace("r5,r6,r8,r9}',\n","r5,r6,r8,r9}', 'ldmia r7!,{r0,r1}', 'stmia r4!,{r0,r1}',\n")
    edit(path,(old,new))
    s=checks.read_text(encoding='utf8')
    edit(checks,(s,s.replace('reply[26:34]','reply[26:42]').replace('(3,0,bytes(16))','(3,0,bytes(24))').replace('==(24,0x62)','==(0,16)')))
    edit(checks,("    nvm[14] ^= 0x80","""    for code,value in ((8,0),(104,144),(25,39),(72,128)):
        xfer(P.SET,0,48,code,value)
        cpu.uc.mem_write(M.STATE+M.SMOOTHING,bytes([16|7]))
        _expect(xfer(P.SET,0,P.SAVE_ADVANCED,1)[1][2],1,'fine persist')
        cpu.run(init,2)
        _expect(xfer(P.GET,0,48)[1][2:],bytes([15,code,value]),'fine restored')
        _expect(xfer(P.GET,0,P.LOCK)[1][2:5],bytes([1,32,0]),'fine lock isolation')
    nvm[14] ^= 0x80"""),("stock path')\n    return 9","stock path')\n    return 13"))

    # IDs 38/39 derive an integer frame ratio at each sensor recipe dispatch.
    src=m.read_text(encoding='utf8')
    edit(m,(src,src.replace("len(A.PRESETS)","(len(A.PRESETS)+2)")))
    s=checks.read_text(encoding='utf8')
    edit(checks,(s,s.replace("len(A.PRESETS)","(len(A.PRESETS)+2)")))
    edit(checks,("    return cases + 2\n\n\ndef _lock_checks", """    failed=False
    for ident in (38,39):
        for ticks in (0,1,2,4,8,3,16):
            cpu.uc.mem_write(M.TICKS,bytes([ticks]))
            xfer(P.SET,0,P.FPS,ident)
            cpu.run(worker,4,2)
            ok=ticks in (1,2,4,8)
            _expect(xfer(P.GET,0,P.FPS)[1][4],int(not ok),'frame ratio pending')
            if ok:
                mult=(32 if ident==38 else 16)//ticks
                _expect(registers,{(7,66):25,(6,83):mult,(6,98):mult},'frame ratio SPI')
            else:
                _expect(registers,{},'invalid tick fallback')
            cases+=1
    return cases + 2


def _lock_checks"""))

    # Use the final small gap for the pop stubs before allocating SOF hooks.
    edit(m,("    install_abs(builder, target)","    builder.pools.reverse()\n    install_abs(builder, target)"),
         ("    builder.pools.reverse()\n    wired.install(builder,","    wired.install(builder,"))

    edit(m,("*[op for i in range(4) for op in (f'ldrb r0,[r7,#{24 + i}]', f'strb r0,[r4,#{14 + i}]')]",
            "'ldrh r0,[r7,#24]','strh r0,[r4,#14]','ldrh r0,[r7,#26]','strh r0,[r4,#16]'"))
