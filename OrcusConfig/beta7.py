"""ZERO beta7 overlay: restore the receiver SOF capture-pair contract."""


def install(edit, stage, orcus, checks):
    receiver = orcus / 'receiver.py'
    # Stock CPURAD stores STATE+13=current and STATE+14=previous. The IRQ
    # helper leaves CC1=current and CC2=previous; beta6 accidentally wrote
    # them in the opposite order. The swap adds no bytes, RAM or registers.
    edit(receiver,
         ("""        ldr r3,[r0,#0x548]
        strb r3,[r2,#13]
        ldr r3,[r0,#0x544]
        strb r3,[r2,#14]""",
          """        ldr r3,[r0,#0x544]
        strb r3,[r2,#13]
        ldr r3,[r0,#0x548]
        strb r3,[r2,#14]"""))

    edit(receiver,
         ("""def _compare_callbacks(stock, patched):
    capture = 0

    def capture_on_write(uc, access, address, size, value, _):
        if value == 1:
            uc.mem_write(TIMER + 0x540, struct.pack('<I', capture))

    for arm in (stock, patched):
        arm.uc.mem_map(TIMER, 4096)
        arm.add_hook(UC_HOOK_MEM_WRITE, capture_on_write, begin=TIMER + 0x40, end=TIMER + 0x40)

    cases = 0
    for enabled, state, acquiring, counter, capture in itertools.product(
            (0, 1), range(6), (0, 1), (0, 63, 64, 65, 65535),
            (0, 122, 123, 127, 128, 997, 998, 1002, 1003)):
        results = []
        for arm in (stock, patched):
            arm.uc.mem_write(0x23004000, b'\\xa5' * 4096)
            arm.uc.mem_write(ENABLE, bytes([enabled]))
            arm.uc.mem_write(STATE - 4, struct.pack('<HBBBB', counter, acquiring, 0, state, 0))
            arm.uc.mem_write(TIMER, bytes(4096))
            arm.uc.mem_write(TIMER + 0x544, struct.pack('<II', 0x1234, 0x5678))
            arm.setreg('r4', 0x12345678)
            arm.run(VENEER)
            if arm.reg('r4') != 0x12345678 or arm.reg('sp') != LAYOUT.stack:
                raise ValueError('ORCUS receiver callback changed the ABI')
            results.append((arm.uc.mem_read(0x23004000, 4096), arm.uc.mem_read(TIMER, 4096)))
        (stock_ram, stock_mmio), (patched_ram, patched_mmio) = results
        if enabled and state == 3:
            offset = STATE - 0x23004000
            if patched_ram[offset + 13:offset + 15] != b'\\x78\\x34' or any(patched_mmio[0x40:0x44]):
                raise ValueError('ORCUS receiver callback did not consume the IRQ capture pair')
            stock_ram[offset + 13:offset + 15] = b'\\x78\\x34'
            stock_mmio[0x40:0x44] = bytes(4)
            stock_mmio[0x540:0x544] = bytes(4)
        if (stock_ram, stock_mmio) != (patched_ram, patched_mmio):
            raise ValueError(f'ORCUS receiver acquisition differs at {enabled, state, acquiring, counter, capture}')
        cases += 1
    return cases""",
          """def _compare_callbacks(stock, patched):
    capture = 0

    def capture_on_write(uc, access, address, size, value, _):
        if value == 1:
            uc.mem_write(TIMER + 0x540, struct.pack('<I', capture))

    for arm in (stock, patched):
        arm.uc.mem_map(TIMER, 4096)
        arm.add_hook(UC_HOOK_MEM_WRITE, capture_on_write, begin=TIMER + 0x40, end=TIMER + 0x40)

    cases = 0
    for enabled, state, acquiring, counter, capture in itertools.product(
            (0, 1), range(6), (0, 1), (0, 63, 64, 65, 65535),
            (0, 122, 123, 127, 128, 997, 998, 1002, 1003)):
        results = []
        for arm in (stock, patched):
            arm.uc.mem_write(0x23004000, b'\\xa5' * 4096)
            arm.uc.mem_write(ENABLE, bytes([enabled]))
            arm.uc.mem_write(STATE - 4, struct.pack('<HBBBB', counter, acquiring, 0, state, 0))
            arm.uc.mem_write(TIMER, bytes(4096))
            arm.uc.mem_write(TIMER + 0x544, struct.pack('<II', 0x1234, 0x5678))
            arm.setreg('r4', 0x12345678)
            arm.run(VENEER)
            if arm.reg('r4') != 0x12345678 or arm.reg('sp') != LAYOUT.stack:
                raise ValueError('ORCUS receiver callback changed the ABI')
            results.append((arm.uc.mem_read(0x23004000, 4096), arm.uc.mem_read(TIMER, 4096)))
        (stock_ram, stock_mmio), (patched_ram, patched_mmio) = results
        if enabled and state == 3:
            offset = STATE - 0x23004000
            # IRQ helper: CC1=current, CC2=previous. Stock contract:
            # STATE+13=current, STATE+14=previous. Do not hide this behind
            # a rewritten stock expectation.
            if patched_ram[offset + 13:offset + 15] != b'\\x34\\x78':
                raise ValueError('ORCUS receiver callback did not preserve current/previous SOF capture order')
            if any(patched_mmio[0x40:0x44]):
                raise ValueError('ORCUS receiver callback unexpectedly touched the stock CC0 capture task')
            if (stock_ram[:offset + 13] != patched_ram[:offset + 13] or
                    stock_ram[offset + 15:] != patched_ram[offset + 15:]):
                raise ValueError('ORCUS receiver callback changed unrelated memory in steady state')
        elif (stock_ram, stock_mmio) != (patched_ram, patched_mmio):
            raise ValueError(f'ORCUS receiver acquisition differs at {enabled, state, acquiring, counter, capture}')
        cases += 1
    return cases"""))

    edit(receiver,
         ("""def verify(builder):
    with Arm(builder.image, layout=LAYOUT) as stock, Arm(patched_image(builder), layout=LAYOUT) as patched:
        return dict(sof_callback_cases=_compare_callbacks(stock, patched), sof_irq_cases=_verify_irq(patched))""",
          """def verify(builder):
    from . import beta7_checks
    with Arm(builder.image, layout=LAYOUT) as stock, Arm(patched_image(builder), layout=LAYOUT) as patched:
        return dict(sof_callback_cases=_compare_callbacks(stock, patched),
                    sof_irq_cases=_verify_irq(patched),
                    sof_pair_cases=beta7_checks.verify_sof_pair(builder))"""))
    from pathlib import Path
    import shutil
    here = Path(__file__).resolve().parent
    shutil.copy(here / 'beta7_checks.py', orcus / 'beta7_checks.py')

    # Beta7 uses response-only bit 4 in addition to the Beta6 bit 5. Old
    # clients ignore both; the bit 0 live LOCK8 indicator is unchanged.
    wired = orcus / 'wired.py'
    edit(wired,
         ("'ldrb r0,[r2,#25]','orr r0,r0,#224','strb r0,[r2,#25]'",
          "'ldrb r0,[r2,#25]','orr r0,r0,#240','strb r0,[r2,#25]'"))
    edit(orcus / 'wired_checks.py',
         ('bytes([224,0,0])', 'bytes([240,0,0])'),
         ('bytes([2,224,0xa5,0xf9])', 'bytes([2,240,0xa5,0xf9])'))
    text = checks.read_text(encoding='utf8')
    for before, after in (("225,'8K opt-in'", "241,'8K opt-in'"),
                          ("225,'8K restored'", "241,'8K restored'")):
        if text.count(before) != 1:
            raise ValueError(f'Unexpected beta6 8K expectation: {before}')
        text = text.replace(before, after)
    checks.write_text(text, encoding='utf8')
    edit(orcus / 'build.py',
         ("'receiver_cpurad': ['USB SOF IRQ capture', 'ABS decoding']",
          "'receiver_cpurad': ['USB SOF IRQ capture', 'ABS decoding', 'SOF capture pair ordering fix']"))
