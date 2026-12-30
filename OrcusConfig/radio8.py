"""Beta4 overlay. Only the isolated ORCUS source tree is modified."""
def install(edit,stage,orcus,checks):
    shared=stage/'superlamzu'
    edit(orcus/'native_lock.py',
        ("'ldrb r5,[r5]', 'mul r5,r5,r0'", """'ldrb r5,[r5]',
        # Keep PERIOD=115 for radio-off, non-native fallback and wired SOF.
        'cmp r0,#115','bne regular','ldrb.w r1,[r3,#153]','cmp r1,#1',
        'mov.w r1,#0','bne apply','movs r0,#125','regular:','mul r5,r5,r0'"""))
    edit(shared/'native_plock.py',
        ("'cmp r4,#250', 'beq rate'", "'cmp r4,#125', 'beq rate', 'cmp r4,#250', 'beq rate'"),
        ("'movs r2,#2', 'native:'", """'movs r2,#2', 'native:',
           'cmp r2,#1','bne layout','cmp r4,#125','bne layout',
           'movs r4,#115','movs r1,#115','layout:'"""))
    edit(orcus/'mouse.py',
        ("'lock_set:', 'cmp r0,#5', 'bne.w reject', 'ldrb r0,[r4,#8]', 'cmp r0,#1'",
         "'lock_set:', 'cmp r0,#5', 'bne.w reject', 'ldrb r0,[r4,#8]', 'cmp r0,#2'"),
        ("'movw r2,#499', 'cmp r1,r2', 'bhi.w reject', *IRQ_MASK, 'strb r0,[r7,#2]'",
         """'movw r2,#499','cmp r1,r2','bhi.w reject','movs r2,#0','cmp r0,#2','bne lock_valid',
        'cmp r1,#16','blo.w reject','cmp r1,#54','bhi.w reject','movs r2,#1','movs r0,#1',
        'lock_valid:', *IRQ_MASK, 'strb.w r2,[r7,#153]', 'strb r0,[r7,#2]'"""),
        ("'orr r1,r1,r0,lsl #1', 'strb r1,[r4,#11]'",
         "'orr r1,r1,r0,lsl #1','ldrb.w r0,[r5,#153]','orr r1,r1,r0,lsl #3','strb r1,[r4,#11]'"),
        ("'ldrb r0,[r4,#11]', 'ubfx r1,r0,#2,#1'",
         "'ldrb r0,[r4,#11]','ubfx r1,r0,#3,#1','strb.w r1,[r5,#153]','ubfx r1,r0,#2,#1'"),
        ('SAVED = STATE + 72','SAVED = STATE + 156'),
        ('STATE_BYTES = wired.OFFSET + wired.SIZE','STATE_BYTES = 172'),
        ('range(0, 24, 4)','range(0, 32, 4)'),
        ("IRQ_RESTORE, 'movs r0,#26'","IRQ_RESTORE, 'movs r0,#34'"))
    # Response byte 27 advertises the extended snapshot and opt-in bit.
    edit(orcus/'wired.py',("'blo usbc','.hword", """'blo usbc','ldrb r0,[r2,#25]','orr r0,r0,#128','strb r0,[r2,#25]','.hword"""))
    edit(orcus/'wired_checks.py',('bytes(W.SIZE)','bytes(25)+bytes([128,0,0])'),
        ('bytes([2,0,0xa5,0xf9])','bytes([2,128,0xa5,0xf9])'))
    edit(shared/'protocol.py',
        ('(7, 0x43), (0, 0x40))','''(7, 0x43), (0, 0x40),
                    (5,0x44),(5,0x4A),(5,0x60),(6,0x54),(6,0x6D),(6,0x6E),(24,0x61),(24,0x62))'''),
        ('SENSOR_SNAPSHOT_BYTES = 24','SENSOR_SNAPSHOT_BYTES = 32'))
    # Leave the original DPI offsets in place; the extra eight reads follow DPI.
    path=shared/'advanced.py'
    src=path.read_text(encoding='utf8')
    old=src[src.index("    layout = (addr('r4', target.SNAPSHOT_ADDRESS)"):src.index('def _snapshot_storage_lines')]
    new=old.replace('sp,#28','sp,#36').replace('range(0, 24, 4)','range(0, 32, 4)').replace('12+i]', '12+i if i<8 else 16+i]')
    new=new.replace("'str r0,[sp,#16]',","'str r0,[sp,#16]', 'str r0,[sp,#24]', 'str r0,[sp,#28]',")
    new=new.replace('r0,r1,r2,r3,r5,r6}', 'r0,r1,r2,r3,r5,r6,r8,r9}')
    # Preserve high registers when publishing the expanded snapshot.
    new=new.replace("'push {r4,r5,r6,r7,lr}'","'push.w {r4-r9,lr}'").replace("'pop {r4,r5,r6,r7,pc}'","'pop.w {r4-r9,pc}'")
    edit(path,(old,new))
    edit(checks,('reply[14:22], bytes(reg','reply[14:22]+reply[26:34], bytes(reg'))
    edit(orcus/'mouse.py',("'beq fps_set'","'beq.w fps_set'"),("'beq custom_set'","'beq.w custom_set'"))

    edit(orcus/'mouse.py',
         ("    cap = builder.alloc", "    usb = builder.code('usb_control', wired.helper())\n    cap = builder.alloc"),
         ('*wired.commands(),', "'cmp r6,#50','bne standard',*call(usb),'cmp r0,#0','beq.w reject','b.w success','standard:',"))
    edit(orcus/'mouse.py',
        ("*[op for i in range(0, 32, 4) for op in (f'ldr r0,[r5,#{i}]', f'str r0,[r4,#{8 + i}]')]", """'add r6,r4,#8','ldmia r5!,{r0-r3}','stmia r6!,{r0-r3}',
        'ldmia r5!,{r0-r3}','stmia r6!,{r0-r3}'"""))
    # The final 102-byte gap holds one timestamp hook. Keep the larger
    # contiguous region for the phase controller without expanding flash.
    edit(orcus/'mouse.py',('    wired.install(builder,','    builder.pools.reverse()\n    wired.install(builder,'))
    edit(checks,
        ("        _expect(layout(1, 115, 0), True, '8 kHz preserves stock compare')", """        _expect(layout(1, 115, 0), True, '8 kHz preserves stock compare')
        for invalid in (0,1,15,55,80,255):
            _expect(request(cpu,P.SET,(0,P.LOCK,2,invalid,0),target=M)[0],0xa2,'8K lead bounds')
        for advance in (16,32,48,54):
            lock(2,advance)
            _expect(layout(2,125-advance,125),True,'8K native layout')
            _expect(request(cpu,P.GET,(0,50),target=M)[1][27],129,'8K opt-in')
            timeline.now=timeline.origin=timeline.count=0
            timeline.reads.clear()
            timeline.fired=None
            timeline.advance(1000)
            _expect(timeline.reads,[125*n-advance for n in range(1,9)],'8K eight reports per ms')
            for moment in (1010,1135):
                timeline.advance(moment)
                cpu.put32(timer+0x140,0)
                cpu.uc.mem_write(M.RADIO_STATE+0x186,bytes([8]))
                cpu.run(M.SLOT,0)
            _expect(bool(cpu.byte(ctrl+PLOCK.FLAGS)&PLOCK.CALIBRATED),True,'8K calibrated')
            cpu.uc.mem_write(NL.TRANSPORT,bytes([0]))
            cpu.run(M.SLOT)
            _expect(layout(1,115,115),True,'wired fallback restores stock')
            cpu.uc.mem_write(NL.TRANSPORT,bytes([1]))
            cpu.run(M.SLOT)
            _expect(layout(2,125-advance,125),True,'8K resumes')
            lock(1,advance)
            _expect(layout(1,115,115),True,'8K opt-out')
        lock(1,80)"""),
        ("    nvm[14] ^= 0x80","""    xfer(P.SET,0,P.LOCK,2,32,0)
    cpu.uc.mem_write(M.STATE+M.SMOOTHING,bytes([16|5]))
    _expect(xfer(P.SET,0,P.SAVE_ADVANCED,1)[1][2],1,'8K persist')
    cpu.run(init,2)
    _expect(xfer(P.GET,0,50)[1][27],129,'8K restored')
    _expect(xfer(P.GET,0,P.LOCK)[1][2:5],bytes([1,32,0]),'8K restored lead')
    nvm[14] ^= 0x80"""))

    edit(checks,("    return 16\n","    return 16 + 6 + 4\n"),
         ("    cpu.stub(M.SENSOR_POST, value=1)","""    def fail_last(arm):
        return 0 if (page,arm.reg('r0'))==(24,0x62) else read(arm)
    cpu.stub(sensor.READ,effect=fail_last)
    xfer(P.SET,0,P.SENSOR_SNAPSHOT,3,0)
    cpu.uc.mem_write(sensor.LAYOUT.stack + 4,struct.pack('<I',11))
    cpu.ends.add(0x0E07F4F0)
    cpu.run(0x0E07F3DE)
    cpu.ends.remove(0x0E07F4F0)
    reply=xfer(P.GET,0,P.SENSOR_SNAPSHOT)[1]
    _expect((reply[3],page,reply[14:22]+reply[26:34]),(3,0,bytes(16)),'no partial snapshot')
    cpu.stub(M.SENSOR_POST, value=1)"""),
        ("'snapshot queue failure')\n    return 4","'snapshot queue failure')\n    return 5"))
