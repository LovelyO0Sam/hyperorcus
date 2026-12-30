"""ZERO beta8. Keep all patches local to the staged ORCUS build."""


def install(edit, stage, orcus, checks):
    # r2 and r3 are both overwritten by the displaced instructions. Keep
    # previous CC1 in r2 so the CC2 bus write no longer delays CAPTURE1.
    edit(orcus/'receiver.py',
         ('from superlamzu.receiver import sof_capture_lines', ''),
         ('sof_capture_lines(TIMER)', """[
        f'movw ip,#{TIMER & 65535}', f'movt ip,#{TIMER >> 16}',
        'ldr r2,[ip,#0x544]', 'movs r3,#1', 'str r3,[ip,#0x44]',
        'str r2,[ip,#0x548]', 'movs r3,#5', 'ldr r2,[r4,#0x10]', 'bx lr'
    ]"""),
         ('    arm.ends.add(IRQ_PATCH + 4)', """    writes = []
    def trace(uc, access, address, size, value, _):
        writes.append((address - TIMER, size, value))
    arm.add_hook(UC_HOOK_MEM_WRITE, trace, begin=TIMER, end=TIMER + 4095)
    arm.ends.add(IRQ_PATCH + 4)"""),
         ('        arm.run(IRQ_PATCH)', """        writes.clear()
        arm.run(IRQ_PATCH)
        if writes != [(0x44, 4, 1), (0x548, 4, previous)]:
            raise ValueError(f'Unexpected IRQ timer writes: {writes}')"""))

    # ORCUS has its own slot wrapper. Both legacy and split phase control consume
    # r6. Read the pre-IRQ radio/queue snapshot only on phase checks.
    snapshot = """        *A.addr('r5', RADIO_STATE),
        'ldrb.w r6,[r5,#0x186]', 'orr r6,r6,#0x100', 'ldrb r1,[r5,#1]',
        'cmp r1,#0', 'it ne', 'orrne r6,r6,#0x200', *A.addr('r1', QUEUE2),
        'ldrb r1,[r1,#1]', 'cmp r1,#0', 'it eq', 'orreq r6,r6,#0x400',"""
    edit(orcus/'mouse.py',
         (snapshot, ''),
         ("'cmp r1,#0', 'beq capture'", "'cbz r1,consider'"),
         ("        'consider:', *A.addr('r1', STATE + native_lock.CLOCK_BASE + FLL.OFFSET),",
          "        'consider:',\n" + snapshot.replace(
              "*A.addr('r1', QUEUE2)", "f'sub.w r1,r4,#{STATE-QUEUE2}'") +
          "\n        f'ldrb r1,[r7,#{PLOCK.FLAGS}]', f'tst r1,#{PLOCK.SPLIT}', 'bne capture',"
          "\n        f'add.w r1,r4,#{native_lock.CLOCK_BASE + FLL.OFFSET}',"),
         ("        *A.addr('r7', STATE + native_lock.CONTROLLER),",
          "        f'add.w r7,r4,#{native_lock.CONTROLLER}',"))
    edit(orcus/'wired.py', ('orr r0,r0,#240', 'orr r0,r0,#248'))
    edit(orcus/'wired_checks.py',
         ('bytes([240,0,0])', 'bytes([248,0,0])'),
         ('bytes([2,240,0xa5,0xf9])', 'bytes([2,248,0xa5,0xf9])'))
    edit(checks, ("241,'8K opt-in'", "249,'8K opt-in'"),
         ("241,'8K restored'", "249,'8K restored'"),
         ("            cpu.uc.mem_write(NL.TRANSPORT,bytes([0]))\n            cpu.run(M.SLOT)\n            _expect(layout(1,115,115)",
          """            cpu.uc.mem_write(ctrl+PLOCK.COUNTDOWN,bytes([2]))
            for remaining in (1,0):
                _expect(cpu.run(M.SLOT,0),0x81,'8K native countdown return')
                _expect(cpu.byte(ctrl+PLOCK.COUNTDOWN),remaining,'8K IRQ countdown')
                _expect(layout(2,125-advance,125),True,'8K stable compare')
            cpu.uc.mem_write(NL.TRANSPORT,bytes([0]))
            cpu.run(M.SLOT)
            _expect(layout(1,115,115)"""))
