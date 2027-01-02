"""AUDIT398 hw_arm_a gate/fault-code exact differential.

Valid baseline environment, then random mutations of
each sequential check; model walks the same check
list: magic/mode/ready/orient -> fault 1; busy,
descriptor ptrs, SPIM config words, TIMER words,
SPIM+0x188, DPPIC+0x500 -> mismatch fault code
0x17..0x38 with offending value at HW+100; DPPIC
grant != 3 -> fault 3; sync_enter rc != 1 -> fault
= rc; success fault 0x10, HW+2=3, HW+16=0x80000000,
rc 1. Failures rc 0.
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
from unicorn import UC_HOOK_MEM_WRITE

HW = 0x23024000
SPIM = 0x5F9A5000
TIMER = 0x5F9A3000
DPPIC = SPIM - 0x4000
MAGIC = 0x57313637
SPI_CHECKS = [(0, 7), (11, 2), (21, 6), (44, 2), (46, 0),
              (68, -1), (64, 3), (65, 5), (66, 6)]
TIMER_CHECKS = [193, 128, 112, 113, 114, 115, 116, 117,
                48, 49, 53]


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(398)
    with Arm(im, layout=S.LAYOUT) as m:
        for base in (SPIM, TIMER, DPPIC):
            try:
                m.uc.mem_map(base, 0x1000)
            except Exception:
                pass
        state = {}

        def dppic_hook(uc, access, addr, size, value, data):
            # Grant model: CHEN write (+504) makes +500
            # read back grant; second write (+508) clears.
            if addr == DPPIC + 0x504:
                uc.mem_write(DPPIC + 0x500,
                             struct.pack('<I', state['grant']))
            elif addr == DPPIC + 0x508:
                uc.mem_write(DPPIC + 0x500, bytes(4))
        m.uc.hook_add(UC_HOOK_MEM_WRITE, dppic_hook)
        m.stub(b.symbols['hw_sync_enter'] & ~1,
               effect=lambda mach: state['sync_rc'])

        for trial in range(8000):
            env = {
                'magic': MAGIC, 'mode': 0, 'ready': 1,
                'orient': 1, 'busy': 0,
                'desc_tx': 0x2FC0E800, 'desc_rx': 0x2FC0E814,
                'spim_ptr': SPIM,
                'spi': [v & 0xFFFFFFFF for _, v in SPI_CHECKS],
                'timer': [0] * len(TIMER_CHECKS),
                'spim188': 0, 'dppic500': 0, 'grant': 3,
                'sync_rc': 1,
            }
            # Random mutations (0..3 fields).
            for _ in range(rng.randrange(4)):
                field = rng.choice(list(env))
                if field == 'spi':
                    env['spi'][rng.randrange(9)] = rng.choice(
                        [0, 1, 7, 0xFFFFFFFF])
                elif field == 'timer':
                    env['timer'][rng.randrange(11)] = rng.choice(
                        [0, 1, 0xFFFFFFFF])
                elif field in ('magic', 'desc_tx', 'desc_rx',
                               'spim_ptr'):
                    env[field] = rng.choice(
                        [0, 0xDEADBEEF, env[field]])
                else:
                    env[field] = rng.choice([0, 1, 2, 3, 255])
            state['sync_rc'] = env['sync_rc']
            state['grant'] = env['grant']
            # Program environment.
            m.uc.mem_write(HW, bytes(256))
            m.put32(HW + 0x30, env['magic'])
            m.uc.mem_write(HW, bytes([env['mode']]))
            m.uc.mem_write(0x2300E1EC, bytes([env['busy'], 0,
                                              env['ready']]))
            m.uc.mem_write(0x2300F37D, bytes([env['orient']]))
            m.put32(0x2300BB78, env['desc_rx'])
            m.put32(0x2300BB7C, env['desc_tx'])
            m.put32(0x23006D04, env['spim_ptr'])
            for base, n in ((SPIM, 0x800), (TIMER, 0x600),
                            (DPPIC, 0x600)):
                m.uc.mem_write(base, bytes(n))
            for (word, _), val in zip(SPI_CHECKS, env['spi']):
                m.put32(SPIM + 0x500 + 4 * word, val)
            for word, val in zip(TIMER_CHECKS, env['timer']):
                m.put32(TIMER + 4 * word, val)
            m.put32(SPIM + 0x188, env['spim188'])
            m.put32(DPPIC + 0x500, env['dppic500'])
            # DPPIC grant readback: static harness word;
            # arm_a writes 3 to +504/+508 then reads +500
            # (must stay 0) and r1 = pre-write +500 value.
            # Grant check compares r1 (first +500 read).
            rc = m.run(b.symbols['hw_arm_a'])
            # Model.
            fault, want_rc, mismatch_val = None, 0, None
            if env['magic'] != MAGIC or env['mode'] != 0 or \
                    env['ready'] != 1 or env['orient'] != 1:
                fault = 1
            else:
                checks = [(0x17, env['busy'], 0),
                          (0x20, env['desc_tx'], 0x2FC0E800),
                          (0x21, env['desc_rx'], 0x2FC0E814),
                          (0x22, env['spim_ptr'], SPIM)]
                code = 0x23
                for (_, want), val in zip(SPI_CHECKS,
                                          env['spi']):
                    checks.append((code, val,
                                   want & 0xFFFFFFFF))
                    code += 1
                for val in env['timer']:
                    checks.append((code, val, 0))
                    code += 1
                checks.append((code, env['spim188'], 0))
                code += 1
                checks.append((code, env['dppic500'], 0))
                code += 1
                for c, val, want in checks:
                    if val != want:
                        fault, mismatch_val = c, val
                        break
                else:
                    if env['grant'] != 3:
                        fault = 3
                    elif env['sync_rc'] != 1:
                        fault = env['sync_rc'] & 0xFF
                    else:
                        fault, want_rc = 0x10, 1
            assert rc == want_rc, (trial, env, rc)
            assert m.byte(HW + 3) == fault, (trial, env,
                                             m.byte(HW + 3),
                                             fault)
            if mismatch_val is not None:
                assert m.u32(HW + 100) == mismatch_val, trial
    print('PASS 8000 hw_arm_a gate/mismatch/grant/sync '
          'faults exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
