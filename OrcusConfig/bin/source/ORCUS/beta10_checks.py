"""Crystal 8K radio state-6 schedule equivalence and phase-chain evidence.

All checks are offline: stock/patched Thumb images are executed in Unicorn with
a stubbed radio timer. No device, firmware write or timing measurement.
"""
import struct

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE

from superlamzu.common import assemble
from superlamzu.emulation import Arm
from superlamzu.verify import patched_image

from . import receiver

# Flash source of the RAM alias 0x23002C12 (LAYOUT.copies region 1).
SITE, END = 0x0E0C4F2E, 0x0E0C4F7A
RADIO = 0x53028000
LITERALS = {'radio': 0x0E0C5168, 'cc0': 0x0E0C5170,
            'period': 0x0E0C5174, 'twoperiod': 0x0E0C5178}
BRANCHES = {0x0E0C4EE0, 0x0E0C4EEE, 0x0E0C4EF6, 0x0E0C4F7A}

ORIGINAL = bytes.fromhex(
    '062ae1d18d4b8e4ed3f8402591b231808d4e3788bfb2b94218d2'
    '113904295d650ad8d3f85415328892b2273a9142c7d2328892b21'
    '33abce78449d3f854050a8892b2273a9042bbd20a88f2e7')
STOCK_DECODE = 0x0E0B2B78


def _literal(pc, name):
    imm = LITERALS[name] - ((pc + 4) & ~3)
    if not (0 <= imm <= 4095 and imm % 4 == 0):
        raise ValueError(f'literal out of range at {pc:#x}: {name}')
    return imm


def _code():
    """Equivalent, shorter state-6 dispatch inside the original 76-byte block.

    The stock code reloads P/2P several times and re-zero-extends ldrh results.
    ldrh already zero-extends, so those uxth instructions are dead. Keep every
    external branch, literal address and peripheral write identical; pad with
    nop so all following code keeps its address.
    """
    lines = [
        'cmp r2,#6', 'bne #0xe0c4ef6',
        f'ldr r3,[pc,#{_literal(SITE + 4, "radio")}]',
        f'ldr r6,[pc,#{_literal(SITE + 6, "cc0")}]',
        'ldr.w r2,[r3,#0x540]', 'uxth r1,r2', 'strh r1,[r6]',
        f'ldr r6,[pc,#{_literal(SITE + 16, "period")}]',
        'ldrh r7,[r6]', 'cmp r1,r7', 'bhs #0xe0c4f7a',
        'subs r1,#0x11', 'cmp r1,#4', 'str r5,[r3,#0x54]', 'bhi twoP',
        'ldr.w r1,[r3,#0x554]', 'subs r2,r7,#0x27',
        'cmp r1,r2', 'bhs #0xe0c4eee',
        'subs r2,r7,#0x13', 'b #0xe0c4ee0',
        'twoP:', 'ldr r1,[pc,#0]',
        'ldr.w r0,[r3,#0x554]', 'ldrh r2,[r1]', 'subs r2,#0x27',
        'cmp r0,r2', 'bhs #0xe0c4eee',
        'ldrh r2,[r1]', 'subs r2,#0x13', 'b #0xe0c4ee0',
    ]
    first = assemble(lines, SITE)
    cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    two = next(pc for pc, size, op, args in cs.disasm_lite(first, SITE)
               if op == 'ldr' and args == 'r1, [pc, #0]')
    lines[lines.index('ldr r1,[pc,#0]')] = f'ldr r1,[pc,#{_literal(two, "twoperiod")}]'
    data = assemble(lines, SITE)
    if len(data) > END - SITE:
        raise ValueError('state-6 dispatch exceeds the stock block')
    data += b'\x00\xbf' * ((END - SITE - len(data)) // 2)

    # Guard the generated encoding: no unexpected branch or literal target.
    for pc, size, op, args in cs.disasm_lite(data, SITE):
        if op.startswith(('b', 'cb')) and args.startswith('#'):
            target = int(args[1:], 0)
            if target not in BRANCHES and not (SITE <= target < END):
                raise ValueError(f'unexpected branch at {pc:#x}: {args}')
        if op == 'ldr' and '[pc, #' in args:
            lit = (pc + 4 & ~3) + int(args.split('#')[1].split(']')[0], 0)
            if lit not in LITERALS.values():
                raise ValueError(f'unexpected literal at {pc:#x}: {lit:#x}')
    return data


def install(builder):
    if builder.image.get(SITE, END - SITE) != ORIGINAL:
        raise ValueError('Unexpected Crystal state-6 dispatch preimage')
    builder.edit(SITE, _code(), 'Shorten radio state-6 phase dispatch')


def _cases():
    cases = []
    for rate in (16, 32, 64, 128):
        p = 125 if rate == 128 else 250
        for cc0 in (0, 1, 16, 17, 18, 19, 20, 21, 22,
                    p - 1, p, p + 1, 2 * p - 1, 2 * p, 0xffff):
            for now in (0, p - 40, p - 39, p - 38, p - 20, p - 19,
                        p - 1, p, 2 * p - 40, 2 * p - 39, 2 * p - 20):
                cases.append((rate, cc0, now))
    return cases


def _run(image, cases):
    out = []
    with Arm(image, layout=receiver.LAYOUT) as cpu:
        cpu.uc.mem_map(RADIO, 4096)
        cpu.ends.add(0x23002BD2)
        writes, count = [], [0]
        now = 0

        def timer(uc, access, address, size, value, data):
            writes.append((address - RADIO, value))
            if address == RADIO + 0x54:
                cpu.put32(RADIO + 0x554, now)

        cpu.add_hook(UC_HOOK_MEM_WRITE, timer, begin=RADIO, end=RADIO + 4095)
        cpu.add_hook(UC_HOOK_CODE, lambda uc, pc, size, data: count.__setitem__(0, count[0] + 1))
        for rate, cc0, now in cases:
            cpu.run(0x230029AC, rate)
            cpu.put32(RADIO + 0x540, cc0)
            cpu.setreg('r4', 0x23004260)
            cpu.setreg('r5', 1)
            for reg in ('r0', 'r1', 'r3', 'r6', 'r7', 'r8'):
                cpu.setreg(reg, 0)
            writes.clear()
            count[0] = 0
            cpu.run(0x23002C12, 0, 0, 6)
            out.append((
                tuple(writes), count[0], cpu.reg('pc'),
                *[cpu.reg(reg) for reg in ('r0', 'r1', 'r2', 'r3', 'r6', 'r7')],
            ))
    return out


def verify(builder):
    cases = _cases()
    stock, patched = _run(builder.image, cases), _run(patched_image(builder), cases)
    saved = []
    for case, a, b in zip(cases, stock, patched):
        # index 1 is the instruction count: the only intended difference.
        if a[:1] + a[2:] != b[:1] + b[2:]:
            raise ValueError(f'Crystal state-6 behaviour changed: {case}')
        if b[1] > a[1]:
            raise ValueError(f'Crystal state-6 path got longer: {case}')
        saved.append(a[1] - b[1])
    if max(saved) < 4 or sum(saved) / len(saved) < 2:
        raise ValueError('state-6 dispatch did not shorten the hot path')
    return dict(cases=len(cases), rate_codes=4,
                instructions_saved=dict(min=min(saved), max=max(saved),
                                        mean=round(sum(saved) / len(saved), 3)))


def word_at(image, address):
    return int.from_bytes(image.get(address, 4), 'little')


def evidence_probe(builder, mouse_builder):
    """Pin the read-only phase-chain facts used by SENSORLOCK_GAP.md.

    `builder` is the CPURAD image (SOF path), `mouse_builder` the mouse image
    (sensor burst feedback chain). Both are stock sparse images.
    """
    img, mouse = builder.image, mouse_builder.image

    def word(address):
        return int.from_bytes(img.get(address, 4), 'little')

    facts = {
        # Sensor config struct (unaligned): +9 registers the motion callback.
        'config': 0x0E089FA7,
        'motion_callback': int.from_bytes(mouse.get(0x0E089FA7 + 9, 4), 'little'),
        'decoder_notifies_msgq': (mouse.get(0x0E07EF20, 4) == bytes.fromhex('0e4b1b68')
                                 and word_at(mouse, 0x0E07EF5C) == 0x2300DF70),
        'consumer_loop': (mouse.get(0x0E07EF64, 4) == bytes.fromhex('73b5084e')
                          and word_at(mouse, 0x0E07EF88) == 0x2300DE70
                          and word_at(mouse, 0x0E07EF8C) == 0x2300DF70
                          and word_at(mouse, 0x0E07EF90) == 0x2300E04E),
    }
    if facts['motion_callback'] != 0x0E072D65:
        raise ValueError('sensor motion callback changed')
    if not (facts['decoder_notifies_msgq'] and facts['consumer_loop']):
        raise ValueError('sensor burst feedback chain changed')

    # The SOF init routine is called from USB setup; START has no static xref.
    data, base = bytes(img.data), img.base
    pointers = []
    for needle in (struct.pack('<I', 0x0E0B1B90), struct.pack('<I', 0x0E0B1B91)):
        offset = 0
        while True:
            offset = data.find(needle, offset)
            if offset < 0:
                break
            pointers.append(base + offset)
            offset += 1
    cs = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    cs.skipdata = True          # Flash contains literal/data islands.
    branches = []
    for pc, size, op, args in cs.disasm_lite(data, base):
        if op.startswith(('bl', 'b.w', 'b')) and args.startswith('#'):
            if int(args[1:], 0) in (0x0E0B1B90, 0x0E0B1B50):
                branches.append((pc, int(args[1:], 0)))
    if pointers or [b for b in branches if b[1] == 0x0E0B1B90]:
        raise ValueError('SOF START now has a static caller; re-evaluate the phase gap')
    if (0x0E0B1D96, 0x0E0B1B50) not in branches:
        raise ValueError('SOF init caller changed')
    return dict(motion_callback=hex(facts['motion_callback']),
                burst_decoder=hex(0x0E07EEE0), consumer_loop=hex(0x0E07EF64),
                sof_init_caller=hex(0x0E0B1D96), sof_start_static_xrefs=0,
                sof_start_flag=hex(0x23004568), sof_state=hex(receiver.STATE))
