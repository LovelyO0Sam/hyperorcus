"""AUDIT364 hw_isr randomized event interleaving.

AUDIT316 checked single-invocation routing cases. This
test carries HW + SPIM event/length registers across
long random sequences of ISR invocations (hardware
injects END/STOPPED/lengths, other code pokes mode/
phase/forced/config between invocations) and compares
each invocation against a routing model transcribed
from hw167 isr_ops (gen>=289 END/LENGTH):

- bad magic / mode 0 -> stock handler, regs untouched
- mode 2 -> kick only
- forced-stop flag: END register cleared and END
  ignored, falls into the STOPPED check
- no END + no STOPPED -> kick, regs untouched
- STOPPED: forced/STOPPED/0x100 cleared, wrap+recovery
- END: stamp iff phase 0, STOPPED/END/0x100 cleared,
  wrap, then expected length (phase0:7, adaptive
  phase2/3:1, else 2) checked on both length regs;
  mismatch or phase>5 -> recovery, phase 0 -> p3,
  else NEXT + advance

wrap/stamp are bx-lr recorder stubs (AUDIT328/316
model them); recovery/advance/p3/stock are hook-stop
tails; kick runs for real. NEXT runs for real on the
advance path. No firmware change.
"""
import os
import random
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from pair import Arm, S
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC

HW = 0x23024000
SPIM = 0x5F9A5000
STOCK = 0x0E06D7C4
BXLR = struct.pack('<H', 0x4770)
MAGIC = 0x57313637


def model(st):
    """st: dict magic/mode/phase/forced/end/stopped/
    len_a/len_b/adaptive/pend100. Returns (hits, st')."""
    st = dict(st)
    if st['magic'] != MAGIC or st['mode'] == 0:
        return ['stock'], st
    if st['mode'] == 2:
        return ['kick'], st
    if st['forced']:
        st['end'] = 0                # END ignored+cleared
    elif st['end']:
        hits = ['stamp'] if st['phase'] == 0 else []
        st['stopped'] = st['end'] = st['pend100'] = 0
        hits.append('wrap')
        exp = 7 if st['phase'] == 0 else \
            1 if st['adaptive'] and st['phase'] in (2, 3) \
            else 2
        if st['len_a'] != exp or st['len_b'] != exp:
            hits.append('recovery')
        elif st['phase'] == 0:
            hits.append('p3')
        elif st['phase'] > 5:
            hits.append('recovery')
        else:
            hits.append('advance')
        return hits, st
    if not st['stopped']:
        return ['kick'], st
    st['forced'] = st['stopped'] = st['pend100'] = 0
    return ['wrap', 'recovery'], st


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(364)
    hits = []
    routes = {}
    invocations = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5F9A3000, 0x3000)   # TIMER+SPIM
        m.uc.mem_map(0x5F938000, 0x1000)   # GPIO
        m.uc.mem_map(0x2FC0E000, 0x1000)   # DMA buf/NEXT
        m.uc.mem_map(0xE000E000, 0x1000)   # NVIC pend
        names = {STOCK: 'stock'}
        for sym, name in (('hw_wrap', 'wrap'),
                          ('stamp210', 'stamp'),
                          ('hw_realign', 'recovery'),
                          ('hw_advance', 'advance'),
                          ('hw_isr_p3', 'p3'),
                          ('hw_isr_kick', 'kick')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            if name in ('wrap', 'stamp'):
                m.uc.mem_write(addr, BXLR)

        def hook(uc, a, sz, d):
            if a in names:
                hits.append(names[a])
                if names[a] in ('recovery', 'advance',
                                'p3', 'stock'):
                    uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for _seq in range(600):
            # Sane carried HW: NEXT reads 112/121/123/124.
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW + 48, struct.pack('<I', MAGIC))
            m.uc.mem_write(HW + 112, struct.pack('<I', 1628))
            st = dict(magic=MAGIC, mode=3, phase=1, forced=0,
                      end=0, stopped=0, len_a=2, len_b=2,
                      adaptive=0, pend100=0)
            for _step in range(30):
                invocations += 1
                # Hardware / other-code injections.
                if rng.randrange(3):
                    st['end'] = rng.choice([0, 1, 1, 2])
                if rng.randrange(3):
                    st['stopped'] = rng.choice([0, 0, 1, 3])
                if rng.randrange(4) == 0:
                    st['forced'] = rng.choice([0, 1])
                if rng.randrange(3) == 0:
                    st['phase'] = rng.choice(
                        [0, 1, 2, 3, 4, 5, 6, 255])
                if rng.randrange(4) == 0:
                    st['mode'] = rng.choice([0, 1, 2, 3, 3, 3, 4])
                if rng.randrange(8) == 0:
                    st['magic'] = rng.choice([MAGIC, MAGIC, 0,
                                              MAGIC ^ 1])
                if st['magic'] != MAGIC and rng.randrange(2):
                    st['magic'] = MAGIC   # re-arm between seqs
                if rng.randrange(2):
                    exp = 7 if st['phase'] == 0 else \
                        1 if st['adaptive'] and \
                        st['phase'] in (2, 3) else 2
                    if rng.randrange(2):
                        st['len_a'] = st['len_b'] = exp
                    else:
                        st['len_a'] = rng.choice([0, 1, 2, 7])
                        st['len_b'] = rng.choice([0, 1, 2, 7])
                if rng.randrange(4) == 0:
                    st['adaptive'] = rng.randrange(2)
                st['pend100'] = rng.choice([0, 1, 0xFF])
                # Materialize state.
                m.uc.mem_write(HW + 48,
                               struct.pack('<I', st['magic']))
                m.uc.mem_write(HW, bytes([st['mode'],
                                          st['phase']]))
                m.uc.mem_write(HW + 33, bytes([st['forced']]))
                word = (91 << 16) | (st['adaptive'] << 23)
                m.uc.mem_write(HW + 124, struct.pack('<I', word))
                m.uc.mem_write(SPIM + 0x100,
                               struct.pack('<I', st['pend100']))
                m.uc.mem_write(SPIM + 0x104,
                               struct.pack('<I', st['stopped']))
                m.uc.mem_write(SPIM + 0x108,
                               struct.pack('<I', st['end']))
                m.uc.mem_write(SPIM + 0x70C,
                               struct.pack('<I', st['len_a']))
                m.uc.mem_write(SPIM + 0x744,
                               struct.pack('<I', st['len_b']))
                want, st = model(st)
                hits.clear()
                m.run(b.symbols['hw_isr'])
                got = list(hits)
                routes[tuple(want)] = routes.get(tuple(want), 0) + 1
                assert got == want, (invocations, got, want, st)
                assert m.u32(SPIM + 0x108) == st['end']
                assert m.u32(SPIM + 0x104) == st['stopped']
                assert m.u32(SPIM + 0x100) == st['pend100']
                assert m.byte(HW + 33) == st['forced']
                assert m.u32(SPIM + 0x70C) == st['len_a']
                assert m.u32(SPIM + 0x744) == st['len_b']
    print(f'PASS {invocations} hw_isr invocations in '
          f'600 interleaved sequences, {len(routes)} routes')
    for route, n in sorted(routes.items()):
        print(' ', '->'.join(route), n)
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
