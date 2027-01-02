"""W279: pool-space reclaim generation. Behavior identical to W278.

W278 left 32B of code pool with a 12B maximum contiguous fragment,
too little for the driver-adjustable gate lead. W279 changes no
behavior; it only reclaims pool space, targeting one contiguous
block of at least 64B for the next generation. Schema rises to
0x025a / configurator 1.60 following the per-generation convention
(W277 precedent) so the driver can name the image; the wire layout
and every mode (gate/adaptive/continuous) are W278 verbatim.

Reclaim sources, all equivalence-preserving and applied only to
the W279 build through the Builder.code wrapper below:

1. Branch narrowing with a fixed matcher. recipe277's _narrow
   matched decoded branch instructions by mnemonic, but its
   decoded list excluded cbz/cbnz (they do not start with 'b'),
   so every block containing a cbz/cbnz silently got no narrowing
   at all. W279 includes them, unlocking the in-range b.w/b<cond>.w
   sites W277/W278 left wide (hw_isr, hw_advance, control242,
   hw167_run, hw_stop_a, ...). Narrowing only ever shrinks, so a
   branch proven in range in the wide form stays in range.
2. Shared literal pool entries. Keystone emits one 4B literal per
   `ldr rX,=const` load and never deduplicates, so a constant
   loaded twice in one block wastes 4B. W279 rewrites repeated
   loads of the same constant to PC-relative loads of one shared
   `.word`. Same register, same value, no flags either way.
3. Narrow memory encodings where the offset fits (str.w/ldr.w
   with a small offset), `ldr rX,=0xffffffff` as `mov.w rX,#-1`
   (drops the literal), and `and rX,rY,#0xff/#0xffff` as
   uxtb/uxth (the non-flag-setting forms on both sides).
4. The dispatcher returns to the W277 merged form (body3 check +
   route head + feed tail in one block). W278 split it into three
   blocks only because no fragment fit the merged block; the
   reclaimed space fits it again, saving the two trampolines.
   Entry checks, register use and branch destinations are the
   same as the split form.
5. The W277 reclaim reserve is held to the end of the build again
   (W278 spent it on delivery), so the reclaimed bytes survive as
   one contiguous pool fragment instead of being nibbled by
   first-fit.

Every transformed block is verified at build time: the original
and rewritten op lists are assembled at a dummy address and their
normalized instruction sequences must match exactly (branch
targets mapped to instruction indices, literal loads mapped to
the loaded value, .w suffixes stripped, and the three intentional
substitutions above normalized back). A mismatch fails the build.
Historical images keep their exact bytes: nothing here runs for
extended != 279.
"""
import re
from collections import Counter

import recipe266
import recipe278

install = recipe278.install
guard = recipe278.guard
consumer = recipe278.consumer
delivery = recipe278.delivery
producer = recipe278.producer
NEXT = recipe278.NEXT
TX = recipe278.TX
AFTER_READ = []

_WIDE = re.compile(
    r'^(b|beq|bne|bhi|blo|bhs|bls|bmi|bpl|bcc|bcs|bvs|bvc|bgt|ble|bge|blt)'
    r'\.w(\s+.*)$')
_ABS = re.compile(r'^(?:bl|b(?:eq|ne|hi|lo|hs|ls|mi|pl|cc|cs|vs|vc|gt|le|ge|lt)?)'
                  r'(?:\.w)?\s+#(0x[0-9a-fA-F]+|\d+)\s*$')
_BRANCH = re.compile(
    r'^(bl|cbz|cbnz|b|beq|bne|bhi|blo|bhs|bls|bmi|bpl|bcc|bcs|bvs|bvc|'
    r'bgt|ble|bge|blt)(\.w)?\s+(\S+)$')
_MEMW = re.compile(
    r'^(str|ldr|strb|ldrb|strh|ldrh)\.w (r[0-7]),\[(r[0-7])'
    r'(?:,#(0x[0-9a-fA-F]+|\d+))?\]$')
_LIT = re.compile(r'^ldr (r\d+),=(0x[0-9a-fA-F]+|\d+)$')
_AND = re.compile(r'^and (r[0-7]),(r[0-7]),#(0xff|255|0xffff|65535)$')


def _narrow(ops, assemble, dis):
    """recipe277._narrow with cbz/cbnz included in the decoded list.

    The original decoded filter (`mnemonic.startswith('b')`) dropped
    cbz/cbnz, so the sequential match stalled at the first cbz op
    and the whole block was returned unnarrowed.
    """
    try:
        dummy = 0xE086000
        data = assemble(ops, dummy)
        decoded = [i for i in dis.disasm(data, dummy)
                   if (i.mnemonic.startswith('b')
                       and i.mnemonic not in ('bx', 'blx'))
                   or i.mnemonic in ('cbz', 'cbnz')]
        branch_ops = [op for op in ops
                      if isinstance(op, str) and _BRANCH.match(op)]
        matched, pos = [], 0
        for ins in decoded:
            if pos >= len(branch_ops):
                break
            want = _BRANCH.match(branch_ops[pos]).group(1)
            if ins.mnemonic.removesuffix('.w') == want:
                matched.append(ins)
                pos += 1
        if pos != len(branch_ops):
            return ops
        verdict = {}
        for op, ins in zip(branch_ops, matched):
            m = _BRANCH.match(op)
            if not m.group(2):
                continue
            cond, target = m.group(1), m.group(3)
            if target.startswith('#'):
                if cond == 'b':
                    verdict[id(op)] = True
                continue
            # cbz/cbnz operands decode as 'rX, #addr'.
            dist = int(ins.op_str.rsplit('#', 1)[1], 0) - (ins.address + 4)
            limit = 2040 if cond == 'b' else 248
            if abs(dist) <= limit:
                verdict[id(op)] = True
        return [_WIDE.sub(r'\1\2', op) if id(op) in verdict else op
                for op in ops]
    except Exception:
        return ops


def _generic(ops):
    """Encoding-level rewrites; see module docstring items 2 and 3."""
    out = []
    for op in ops:
        if isinstance(op, str):
            m = _MEMW.match(op)
            if m:
                imm = int(m.group(4), 0) if m.group(4) else 0
                mn = m.group(1)
                narrow = (imm <= 124 and imm % 4 == 0) if mn in ('str', 'ldr') \
                    else imm <= 31 if mn in ('strb', 'ldrb') \
                    else (imm <= 62 and imm % 2 == 0)
                if narrow:
                    op = op.replace('.w ', ' ', 1)
                    out.append(op)
                    continue
            m = _LIT.match(op)
            if m and int(m.group(2), 0) == 0xFFFFFFFF:
                out.append(f'mov.w {m.group(1)},#-1')
                continue
            if m and int(m.group(2), 0) == 0x80000000:
                out.append(f'mov.w {m.group(1)},#0x80000000')
                continue
            m = _AND.match(op)
            if m:
                kind = 'uxtb' if int(m.group(3), 0) == 0xFF else 'uxth'
                out.append(f'{kind} {m.group(1)},{m.group(2)}')
                continue
        out.append(op)
    # Shared literal entries for constants loaded more than once.
    counts = Counter(int(m.group(2), 0) for op in out
                     if isinstance(op, str) for m in [_LIT.match(op)] if m)
    shared = {v: f'slim279_lit_{i}' for i, (v, n) in
              enumerate(sorted(counts.items())) if n > 1}
    if not shared:
        return out
    out = [f'ldr {m.group(1)},{shared[int(m.group(2), 0)]}'
           if isinstance(op, str) and (m := _LIT.match(op))
           and int(m.group(2), 0) in shared else op
           for op in out]
    defs = ['.align 2']
    for value, label in sorted(shared.items(), key=lambda kv: kv[1]):
        defs += [f'{label}:', f'.word {value:#x}']
    if '.ltorg' in out:
        i = out.index('.ltorg')
        out[i + 1:i + 1] = defs
    else:
        out += defs
    return out


def _sequence(ops, assemble, dis, dummy=0xE086000):
    """Normalized instruction sequence of the code part of a block.

    Branch targets inside the block map to instruction indices,
    literal loads map to the loaded value, and the intentional
    substitutions of _generic are normalized back, so the original
    and rewritten sequences must be identical.
    """
    code = []
    for op in ops:
        if op == '.ltorg':
            break
        code.append(op)
    code_ops = [op for op in code
                if isinstance(op, str) and not op.endswith(':')
                and (not op.startswith('.') or op.startswith('.hword'))]
    count = len(code_ops)
    data = assemble(ops, dummy)
    ins = list(dis.disasm(data, dummy))[:count]
    assert len(ins) == count, (len(ins), count, ops[:3])
    index = {i.address: n for n, i in enumerate(ins)}
    seq = []
    for i, op in zip(ins, code_ops):
        mn = i.mnemonic.removesuffix('.w')
        operands = i.op_str
        if mn in ('bl', 'b', 'beq', 'bne', 'bhi', 'blo', 'bhs', 'bls',
                  'bmi', 'bpl', 'bcc', 'bcs', 'bvs', 'bvc', 'bgt', 'ble',
                  'bge', 'blt'):
            target = int(operands.lstrip('#'), 0) & ~1
            operands = f'@{index[target]}' if target in index else f'#{target:#x}'
        elif mn in ('cbz', 'cbnz'):
            reg, target = operands.split(', #')
            target = int(target, 0) & ~1
            operands = f'{reg}, @{index[target]}' if target in index \
                else f'{reg}, #{target:#x}'
        elif mn == 'ldr' and '[pc,' in operands:
            reg = operands.split(',')[0]
            imm = int(operands.rsplit('#', 1)[1].rstrip(']'), 0)
            at = ((i.address + 4) & ~3) + imm - dummy
            value = int.from_bytes(data[at:at + 4], 'little')
            # `ldr rX,=label` loads a data-table address whose value
            # legitimately shifts as the block shrinks.
            if re.fullmatch(r'ldr r\d+,=[A-Za-z_]\w*', op):
                value = '@data'
            mn, operands = 'ldr', f'{reg},={value}' if value == '@data' \
                else f'{reg},={value:#x}'
        elif mn == 'adr':
            reg = operands.split(',')[0]
            operands = f'{reg}, @data'
        elif mn == 'mov' and operands.endswith(', #-1'):
            mn, operands = 'ldr', f'{operands.split(",")[0]},=0xffffffff'
        elif mn == 'mov' and operands.endswith(', #0x80000000'):
            mn, operands = 'ldr', f'{operands.split(",")[0]},=0x80000000'
        elif mn in ('uxtb', 'uxth'):
            mask = 0xFF if mn == 'uxtb' else 0xFFFF
            mn, operands = 'and', f'{operands}, #{mask:#x}'
        seq.append((mn, operands))
    return seq


def share_tails(b, target):
    recipe266.share_tails(b, target)
    from pair import assemble
    from superlamzu.common import literal_addresses
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    orig_code = b.code
    b.slim279 = True
    b.slim279_savings = {}

    def size(source, addr):
        if isinstance(source, str):
            source = source.splitlines()
        data = assemble(source, addr)
        compact = assemble(literal_addresses(source), addr)
        return min(len(data), len(compact))

    def code(name, source):
        ops = source.splitlines() if isinstance(source, str) else list(source)
        ops = [op.strip() if isinstance(op, str) else op for op in ops]
        rewritten = _narrow(_generic(ops), assemble, dis)
        # The rewritten block must be instruction-for-instruction
        # equivalent to the original; fail the build otherwise.
        assert _sequence(ops, assemble, dis) == \
            _sequence(rewritten, assemble, dis), name
        if len(assemble(rewritten, 0xE086000)) > \
                len(assemble(ops, 0xE086000)):
            rewritten = _narrow(ops, assemble, dis)
        addr = orig_code(name, rewritten)
        got = [a['bytes'] for a in b.allocations if a['name'] == name][0]
        try:
            b.slim279_savings[name] = size(ops, addr) - got
        except Exception:
            b.slim279_savings[name] = 0
        # Verify every absolute branch/call target survived assembly.
        wanted = [int(m.group(1), 0) & ~1 for op in ops
                  if isinstance(op, str) for m in [_ABS.match(op.strip())]
                  if m]
        if wanted:
            data = b.output_image()[addr - b.image.base:
                                    addr - b.image.base + got]
            actual = [int(i.op_str[1:], 0) & ~1
                      for i in dis.disasm(data, addr)
                      if i.mnemonic.startswith('b')
                      and i.op_str.startswith('#')]
            for w in wanted:
                assert w in actual, (name, hex(w), [hex(a) for a in actual])
                actual.remove(w)
        return addr

    b.code = code
