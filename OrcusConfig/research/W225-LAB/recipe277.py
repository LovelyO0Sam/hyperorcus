"""W277: pool-space reclaim generation. Behavior identical to W276.

W276 left 10B of code pool in 2/4/2/2 fragments, too little for the
pending stall208 threshold change or the sensor-progress watchdog
(W275 decision criteria still await field data). W277 changes no
behavior; it only reclaims pool space, targeting one contiguous
block of at least 64B for the next generation.

Reclaim sources, all equivalence-preserving:
1. Branch narrowing (this module): every b.w / b<cond>.w emitted
   through Builder.code is rewritten to the plain form. Keystone
   encodes plain `b #addr` and plain conditional label branches in
   the narrow encoding when the target is in range and the wide
   encoding otherwise, so the rewrite is size-monotonic and target
   preserving. Earlier generations forced .w unconditionally, which
   wasted 2B at every in-range site (hw_arm_a alone had 13). The
   wrapper re-decodes each emitted block and asserts every absolute
   branch/call target still matches the source operand, covering
   Keystone's forward-label widening quirk. Per-block savings are
   recorded in b.narrow277 for the build report.
2. Manual slimming gated on slim277 in watchdog.py (motion_completion
   HW base kept in r2, cbnz suppress test; motion_hard contiguous
   zero stores via stmia, mov.w #-1) and fifo.py (getXY latch through
   the r7 nibble base it already loads).
3. A reclaim reserve allocated in fifo.patch next to the W276 body
   reserve and released only after the last allocation, so the
   reclaimed bytes survive as one contiguous pool fragment instead
   of being nibbled by first-fit.

Guard/install/consumer/delivery are W276's verbatim (recipe276).
Producer is W276's with one encoding fix: its `bhs.w #merge`
conditional absolute branch is mis-encoded by Keystone (the operand
is emitted as a raw offset, landing at 0xE10DC72 in W276 instead of
merge276), so the depth>=2 merge path in W273/W274/W276 branches
wild instead of merging. W277 uses the inverted-skip form hw167's
jcond already uses for this Keystone quirk (+2B). This restores the
intended, modeled semantics; it is the one deliberate behavior
difference from the W276 image bytes. Schema rises to 0x0258 / configurator 1.58 following
the per-generation convention so the driver can name the image,
even though the wire layout is unchanged from W276.
"""
import re

import recipe266
import recipe276

install = recipe276.install
guard = recipe276.guard
consumer = recipe276.consumer
delivery = recipe276.delivery
NEXT = recipe276.NEXT
TX = recipe276.TX
AFTER_READ = []

_WIDE = re.compile(
    r'^(b|beq|bne|bhi|blo|bhs|bls|bmi|bpl|bcc|bcs|bvs|bvc|bgt|ble|bge|blt)'
    r'\.w(\s+.*)$')
_ABS = re.compile(r'^(?:bl|b(?:eq|ne|hi|lo|hs|ls|mi|pl|cc|cs|vs|vc|gt|le|ge|lt)?)'
                  r'(?:\.w)?\s+#(0x[0-9a-fA-F]+|\d+)\s*$')

_BRANCH = re.compile(
    r'^(bl|cbz|cbnz|b|beq|bne|bhi|blo|bhs|bls|bmi|bpl|bcc|bcs|bvs|bvc|'
    r'bgt|ble|bge|blt)(\.w)?\s+(\S+)$')


def _narrow(ops, assemble, dis):
    """Rewrite .w branches to plain only where narrow is certain.

    Plain conditional label branches widen in Keystone when the
    target turns out far, and that widening mis-resolves earlier
    absolute BL operands (see assemble's guard). So first assemble
    the original at a dummy address (intra-block distances are
    address independent) and rewrite only branches whose target is
    already in narrow range in the wide form; narrowing elsewhere
    only shrinks distances, so they stay narrow and no branch ever
    widens during the real assembly. Unconditional absolute `b`
    auto-widens deterministically and is always rewritten.
    """
    try:
        dummy = 0xE086000
        data = assemble(ops, dummy)
        decoded = [i for i in dis.disasm(data, dummy)
                   if i.mnemonic.startswith('b')
                   and i.mnemonic not in ('bx', 'blx')]
        branch_ops = [op for op in ops
                      if isinstance(op, str) and _BRANCH.match(op)]
        # Literal pools/tables after .ltorg decode as garbage
        # branches; match real branch ops sequentially by mnemonic
        # and ignore anything after the last one is consumed.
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
            dist = int(ins.op_str[1:], 0) - (ins.address + 4)
            limit = 2040 if cond == 'b' else 248
            if abs(dist) <= limit:
                verdict[id(op)] = True
        return [_WIDE.sub(r'\1\2', op) if id(op) in verdict else op
                for op in ops]
    except Exception:
        return ops


def share_tails(b, target):
    recipe266.share_tails(b, target)
    from pair import assemble
    from superlamzu.common import literal_addresses
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    dis = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    orig_code = b.code
    b.narrow277 = {}

    def size(source, addr):
        if isinstance(source, str):
            source = source.splitlines()
        data = assemble(source, addr)
        compact = assemble(literal_addresses(source), addr)
        return min(len(data), len(compact))

    def code(name, source):
        ops = source.splitlines() if isinstance(source, str) else list(source)
        ops = [op.strip() if isinstance(op, str) else op for op in ops]
        narrow = _narrow(ops, assemble, dis)
        addr = orig_code(name, narrow)
        got = [a['bytes'] for a in b.allocations if a['name'] == name][0]
        # Savings versus the unrewritten source at the same address.
        # Address-dependent literal alignment can make this differ by
        # a couple of bytes from the true counterfactual; it is an
        # accounting aid, the pool totals are the ground truth.
        try:
            b.narrow277[name] = size(ops, addr) - got
        except Exception:
            b.narrow277[name] = 0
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


def producer(b):
    # recipe276.producer with the merge branch encoding fixed
    # (see module docstring). Merge block itself is unchanged.
    pend = recipe276._pend(b)
    merge = b.code('merge276', [
        'ldrb r0,[r5,#1]', 'ands r0,#8', 'bne done',
        'adds r5,#3', 'adds r1,r4,#131', 'adds r0,r5,#4',
        'merge_loop:', 'ldrsh.w r2,[r5]', 'ldrsh.w r3,[r1]',
        'adds r2,r3', 'ssat r2,#16,r2', 'strh r2,[r1]',
        'adds r5,#2', 'adds r1,#2', 'cmp r5,r0', 'bne merge_loop',
        'adds r1,#1', 'ldrh r2,[r1]', 'adds r2,#1', 'strh r2,[r1]',
        'done:', 'bx lr'])
    return b.code('enqueue276', [
        'cmp r6,#2', 'blo enqueue277', f'b.w #{merge:#x}', 'enqueue277:',
        'ldrd r0,r1,[r5]',
        'cbz r6,first', 'tst r0,#0x800', 'bne done',
        'strd r0,r1,[r4,#128]', 'b pend',
        'first:', 'strd r0,r1,[r4,#88]',
        'uxtb r0,r0', 'lsls r0,#16', 'movw r2,#0x707', 'orrs r0,r2',
        'str r0,[r4,#12]',
        'pend:', 'adds r6,#1', 'strb r6,[r4,#104]',
        f'b.w #{pend:#x}',
        'done:', 'bx lr', '.ltorg'])
