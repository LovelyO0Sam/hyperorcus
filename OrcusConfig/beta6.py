"""ZERO beta6 overlay. Cold-boot restore, bounded fine records and a read-only version tag."""


def install(edit, stage, orcus, checks):
    mouse = orcus / 'mouse.py'
    # The earlier queue-init hook restores the saved bytes before the sensor
    # worker is ready, so SET_SENSOR_MODE cannot be posted there. Hook the
    # stock sensor-startup call after SENSOR_READY is set and replay the
    # current requested recipe once. Keep the original call at this site.
    # The compact form is 20 bytes so it fits the remaining 22-byte code pool;
    # replaying on every sensor startup also covers wake/restart of the worker.
    edit(mouse,
         ("""    from .mouse_abs import install as install_abs
    builder.pools.reverse()
    install_abs(builder, target)
    import sys
    wired.install(builder,sys.modules[__name__])""",
          """    from .mouse_abs import install as install_abs
    builder.pools.reverse()
    install_abs(builder, target)
    import sys
    wired.install(builder,sys.modules[__name__])
    resume = builder.code('orcus_resume_saved', [
        'push {lr}', *A.call(0x0E087D66, target=target),
        *A.addr('r0', SENSOR_MODE), 'ldrb r0,[r0]', *A.call(SET_SENSOR_MODE, target=target),
        'pop {pc}',
    ])
    _check(builder, 0x0E07F876, '08f076fa40215b20')
    builder.bl(0x0E07F876, resume, 'resume current settings when the sensor worker is ready')"""))

    # A fine record uses record[7] bits 1..7 for the low seven smooth bits.
    # Validate the reconstructed smooth value, not just the deadzone code, so
    # a malformed record can never load a value outside the documented 0..144.
    # Equivalent shorter branches and checksum adds pay for that extra guard
    # without increasing the generated validator's 160-byte footprint.
    settings = stage / 'superlamzu' / 'settings.py'
    edit(settings,
         ("""           'ldrb r1,[r4,#5]', 'cmp r1,#6','bls preset','and r1,r1,#63','subs r1,#8','cmp r1,#32','bhi bad','b leads',
           'preset:','ldrb r1,[r4,#7]','cmp r1,#1','bhi bad','leads:',
           'ldrh r1,[r4,#12]', 'lsrs r2,r1,#9', 'beq nousb', 'subs r2,#16', 'cmp r2,#94', 'bhi bad', 'nousb:', 'ubfx r1,r1,#0,#9', 'movw r2,#499',
           'cmp r1,r2', 'bhi bad', 'ldrb r1,[r4,#6]', 'cmp r1,#255', 'beq custom',
           f'cmp r1,#{preset_count}', 'bhs bad', 'b checksum', 'custom:',
           'ldrb r1,[r4,#8]', 'cmp r1,#0', 'beq bad', 'ldrb r1,[r4,#10]', 'cmp r1,#0', 'beq bad',
           'ldrb r2,[r4,#9]', 'cmp r2,r1', 'blo bad', 'checksum:', 'movs r1,#0', 'movs r2,#0',
           'sum:', 'ldrb r3,[r4,r1]', 'adds r2,r3', 'adds r1,#1', 'cmp r1,#14', 'bne sum',
           'movw r3,#0x5a5a', 'adds r2,r3', 'uxth r2,r2', 'ldrh r3,[r4,#14]', 'cmp r2,r3',""",
          """           'ldrb r1,[r4,#5]', 'cmp r1,#6','bls preset','and r1,r1,#63','subs r1,#8','cmp r1,#32','bhi bad',
           'ldrb r2,[r4,#7]','lsrs r2,r2,#1','cmp r2,#16','bls leads','ldrb r2,[r4,#5]','lsls r2,r2,#24','bpl leads','b bad',
           'preset:','ldrb r1,[r4,#7]','cmp r1,#1','bhi bad','leads:',
           'ldrh r1,[r4,#12]', 'lsrs r2,r1,#9', 'beq nousb', 'subs r2,#16', 'cmp r2,#94', 'bhi bad', 'nousb:', 'ubfx r1,r1,#0,#9', 'movw r2,#499',
           'cmp r1,r2', 'bhi bad', 'ldrb r1,[r4,#6]', 'cmp r1,#255', 'beq custom',
           f'cmp r1,#{preset_count}', 'bhs bad', 'b checksum', 'custom:',
           'ldrb r1,[r4,#8]', 'cbz r1,bad', 'ldrb r1,[r4,#10]', 'cbz r1,bad',
           'ldrb r2,[r4,#9]', 'cmp r2,r1', 'blo bad', 'checksum:', 'movs r1,#0', 'movs r2,#0',
           'sum:', 'ldrb r3,[r4,r1]', 'add r2,r3', 'adds r1,#1', 'cmp r1,#14', 'bne sum',
           'movw r3,#0x5a5a', 'add r2,r3', 'uxth r2,r2', 'ldrh r3,[r4,#14]', 'cmp r2,r3',"""))
    # Version 0 wraps to 255 in the shorter unsigned 1..5 check.
    edit(settings,
         ("'ldrb r1,[r4,#4]', 'cmp r1,#1', 'blo bad', 'cmp r1,#5', 'bhi bad'",
          "'ldrb r1,[r4,#4]', 'subs r1,#1', 'cmp r1,#4', 'bhi bad'"))
    edit(settings,
         ("'ldrb r2,[r4,#11]', 'subs r1,#1', 'movs r3,#1', 'lsls r3,r1'",
          "'ldrb r2,[r4,#11]', 'movs r3,#1', 'lsls r3,r1'"))

    # wired response[25] already uses bits 6/7 for Beta4/Beta5 feature
    # detection and bit 0 is the live 8K LOCK opt-in. Bit 5 is a response-only
    # tag, ignored by beta5 clients. The snapshot register remains unchanged.
    wired = orcus / 'wired.py'
    edit(wired,
         ("'ldrb r0,[r2,#25]','orr r0,r0,#192','strb r0,[r2,#25]'",
          "'ldrb r0,[r2,#25]','orr r0,r0,#224','strb r0,[r2,#25]'"))
    wired_checks = orcus / 'wired_checks.py'
    edit(wired_checks,
         ('bytes([192,0,0])', 'bytes([224,0,0])'),
         ('bytes([2,192,0xa5,0xf9])', 'bytes([2,224,0xa5,0xf9])'))

    # Add independent cold-boot and record-bound checks to the same report.
    from pathlib import Path
    import shutil
    here = Path(__file__).resolve().parent
    shutil.copy(here / 'beta6_checks.py', orcus / 'beta6_checks.py')
    edit(checks,
         ("""    return dict(_mouse_checks(mouse), wired_sof_cases=wired_checks.verify(mouse), native_lock_cases=_native_lock_checks(mouse),
                native_motion_cases=_native_motion_checks(mouse),
                paired_abs_cases=_motion_checks(mouse, receiver))""",
          """    from . import beta6_checks
    return dict(_mouse_checks(mouse), wired_sof_cases=wired_checks.verify(mouse), native_lock_cases=_native_lock_checks(mouse),
                native_motion_cases=_native_motion_checks(mouse),
                paired_abs_cases=_motion_checks(mouse, receiver),
                cold_boot_resume_cases=beta6_checks.verify_boot_resume(mouse),
                fine_record_bounds_cases=beta6_checks.verify_fine_record_bounds(mouse))"""))
    # The live 8K LOCK opt-in is bit 0; Beta6's response-only tag adds bit 5.
    text = checks.read_text(encoding='utf8')
    for before, after in (("193,'8K opt-in'", "225,'8K opt-in'"),
                          ("193,'8K restored'", "225,'8K restored'")):
        if text.count(before) != 1:
            raise ValueError(f'Unexpected beta5 8K expectation: {before}')
        text = text.replace(before, after)
    checks.write_text(text, encoding='utf8')
