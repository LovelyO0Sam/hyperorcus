"""AUDIT378 motion_completion exact Unicorn differential.

END completion gate (watchdog.py done ops): random
magic, suppress byte HW+32, callback pointer r3,
command byte at r4-1 and SPIM length registers;
compare tail (deliver/skip), suppress byte, exit r2
and discard call args against a model:

- magic ok + suppress set: clear suppress, discard
  (stock call 0xe087df4(0x2300df7c,0), skip tail)
- r3 null: skip tail, no discard call
- r3 not the native motion callback: deliver tail
  with r2=0x2300bb78
- native callback: command byte 6/8 validates both
  DMA lengths == cmd+1, mismatch discards; other
  command bytes deliver unchecked
No firmware change.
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
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R2

HW = 0x23024000
SPIM = 0x5F9A5000
BUF = 0x2300F000
TAILS = {0xE06D7FA: 'deliver', 0xE06D804: 'skip'}


def model(magic, suppress, cb, cmd, len_a, len_b):
    if magic and suppress:
        return 'skip', 0, True
    if cb == 0:
        return 'skip', suppress, False
    if cb != 0xE07EF19:
        return 'deliver', suppress, False
    if cmd in (6, 8) and (len_a != cmd + 1 or len_b != cmd + 1):
        return 'skip', suppress, True
    return 'deliver', suppress, False


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(378)
    tails, exit_r2 = [], []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(SPIM, 0x1000)
        m.stub(0xE087DF4, 0)

        def hook(uc, a, sz, d):
            if a in TAILS:
                tails.append(TAILS[a])
                exit_r2.append(uc.reg_read(UC_ARM_REG_R2))
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        for trial in range(30000):
            magic = rng.randrange(2)
            suppress = rng.choice([0, 1, 255])
            cb = rng.choice([0, 0xE07EF19, 0xE07EF19,
                             0x12345678])
            cmd = rng.choice([0, 6, 7, 8, 255])
            len_a = rng.choice([0, 6, 7, 8, 9])
            len_b = rng.choice([0, 6, 7, 8, 9])
            want_tail, want_sup, want_discard = model(
                magic, suppress, cb, cmd, len_a, len_b)
            m.uc.mem_write(HW, bytes(256))
            m.put32(HW + 48, 0x57313637 if magic else 0)
            m.uc.mem_write(HW + 32, bytes([suppress]))
            m.uc.mem_write(BUF, bytes([cmd, 0, 0, 0]))
            m.put32(SPIM + 0x70C, len_a)
            m.put32(SPIM + 0x744, len_b)
            tails.clear()
            exit_r2.clear()
            m.calls.clear()
            m.run(b.symbols['motion_completion'],
                  0, 0, 0, cb, BUF + 1)
            assert tails == [want_tail], (trial, magic,
                                           suppress, cb, cmd)
            assert m.byte(HW + 32) == want_sup
            discard_calls = [(a, r0, r1) for a, r0, r1
                             in m.calls if a == 0xE087DF4]
            assert discard_calls == (
                [(0xE087DF4, 0x2300DF7C, 0)]
                if want_discard else [])
            if want_tail == 'deliver':
                assert exit_r2 == [0x2300BB78]
    print('PASS 30000 motion_completion invocations exact '
          'vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
