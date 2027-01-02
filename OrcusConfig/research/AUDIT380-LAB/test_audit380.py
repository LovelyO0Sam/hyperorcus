"""AUDIT380 producer/consumer preemption census.

Standalone dequeue276 vs idle282 instruction-boundary
preemption (pair.preempt) at every boundary, depth
1 and 2, both directions:

- producer preempted by consumer: every outcome is
  a valid serialization (consume-then-produce or
  produce-then-consume), no sample lost/duplicated
- consumer preempted by producer: two anomalous
  outcomes exist standalone (depth read-modify-write
  clobbers the producer's depth store, orphaning the
  spare sample; merge into spare after the consumer
  promoted it, losing the merged delta)
- but the only consumer call site, hw_deferred,
  wraps dequeue276 in primask save/cpsid/restore, so the anomalous
  direction is unreachable: verified by disassembly
  order and by preempt() refusing a masked boundary
  inside hw_deferred
No firmware change.
"""
import os
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87
from pair import Arm, S
from capstone import (Cs, CS_ARCH_ARM, CS_MODE_THUMB,
                      CS_MODE_MCLASS)

HW = 0x23024000
SAMPLE = 0x2300F100
A = struct.pack('<BBBh hB'.replace(' ', ''), 1, 0x80, 0, 10, 20, 0)
B = struct.pack('<BBBh hB'.replace(' ', ''), 2, 0x80, 0, 30, 40, 0)
C = struct.pack('<BBBh hB'.replace(' ', ''), 3, 0x80, 0, 50, 60, 0)
MERGED = struct.pack('<BBBh hB'.replace(' ', ''),
                     2, 0x80, 0, 80, 100, 0)


def boundaries(b, im, name):
    alloc = [x for x in b.allocations if x['name'] == name][0]
    addr, n = int(alloc['address'], 16), alloc['bytes']
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    return [i.address for i in md.disasm(im.get(addr, n), addr)]


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)

    # cpsid guard around the only dequeue call site.
    alloc = [x for x in b.allocations
             if x['name'] == 'hw_deferred'][0]
    addr, n = int(alloc['address'], 16), alloc['bytes']
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    insns = list(md.disasm(im.get(addr, n), addr))
    text = [f'{i.mnemonic} {i.op_str}' for i in insns]
    cpsid = next(i for i, t in enumerate(text)
                 if t.startswith('cpsid'))
    call = next(i for i, t in enumerate(text)
                if t.startswith('bl')
                and str(hex(b.symbols['dequeue276'] & ~1))
                in t)
    cpsie = next(i for i, t in enumerate(text)
                 if t.startswith('msr primask'))
    assert cpsid < call < cpsie, text
    print('PASS hw_deferred cpsid < bl dequeue276 < msr primask')

    def setup(m, depth):
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW + 88, A)
        m.uc.mem_write(HW + 128, B)
        m.uc.mem_write(HW + 104, bytes([depth]))
        m.put32(HW + 12, (1 << 16) | 0x707)
        m.uc.mem_write(SAMPLE, C if depth == 2 else B)

    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(0xE000E000, 0x1000)
        prod_addrs = (boundaries(b, im, 'idle282')
                      + boundaries(b, im, 'enqueue289'))
        cons_addrs = boundaries(b, im, 'dequeue276')
        for depth in (1, 2):
            for first_name, addrs in (('prod', prod_addrs),
                                      ('cons', cons_addrs)):
                outcomes = set()
                for at in addrs:
                    setup(m, depth)
                    prod = (b.symbols['idle282'],
                            (0, 0, 0, 0, HW, SAMPLE, depth))
                    cons = (b.symbols['dequeue276'],
                            (0, 0, 0, 0, HW))
                    first, second = (prod, cons) \
                        if first_name == 'prod' else (cons, prod)
                    hit = m.preempt(first, second, at)
                    dest = S.LAYOUT.stack - 0x8000 \
                        if first_name == 'prod' else S.LAYOUT.stack
                    outcomes.add((
                        m.byte(HW + 104),
                        bytes(m.uc.mem_read(HW + 88, 8)),
                        bytes(m.uc.mem_read(HW + 128, 8)),
                        bytes(m.uc.mem_read(dest, 8))))
                if depth == 1 and first_name == 'prod':
                    # Serializations only: depth2 A/B or
                    # depth1 B (consumed A after produce).
                    assert outcomes <= {
                        (2, A, B, A), (1, B, B, A)}, outcomes
                if depth == 2 and first_name == 'prod':
                    assert outcomes <= {
                        (2, A, MERGED, A),
                        (1, B, MERGED, A)}, outcomes
                if depth == 1 and first_name == 'cons':
                    # Anomalous standalone: depth0, B orphan.
                    assert (0, A, B, A) in outcomes
                    assert outcomes <= {
                        (1, B, B, A), (0, A, B, A),
                        (2, A, B, A)}, outcomes
                if depth == 2 and first_name == 'cons':
                    # Anomalous standalone: merged spare lost.
                    assert (1, B, MERGED, A) in outcomes
                    assert outcomes <= {
                        (1, MERGED, MERGED, A),
                        (1, B, B, A),
                        (1, B, MERGED, A)}, outcomes
                print(f'PASS depth{depth} {first_name}-first '
                      f'{len(outcomes)} outcomes censused')

        # Masked boundary inside hw_deferred refuses
        # preemption (primask set at dequeue entry).
        setup(m, 1)
        m.uc.mem_write(HW, bytes([3]))
        m.put32(HW + 48, 0x57313637)
        m.uc.mem_write(HW + 104, bytes([1]))
        try:
            m.preempt((b.symbols['hw_deferred'], ()),
                      (b.symbols['idle282'],
                       (0, 0, 0, 0, HW, SAMPLE, 1)),
                      b.symbols['dequeue276'] & ~1)
            raise AssertionError('preempt inside cpsid ran')
        except AssertionError as e:
            assert 'masked' in str(e), e
        print('PASS preempt refused at masked dequeue entry')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
