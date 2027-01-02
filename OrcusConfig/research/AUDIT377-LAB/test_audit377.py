"""AUDIT377 motion_watch exact Unicorn differential.

AUDIT350 was a note audit. This test transcribes the
watchdog state machine (watchdog.py guard_ops,
slim280/284 forms) into a model and compares tail
(exit/stock/release), failure byte, SPIM writes,
stock-state byte and stock calls over randomized
gate inputs (mostly-pass bias) and miss counts:

- armed (magic ok, mode!=0): exit immediately
- bench gates (stock state 6,1, DMA descriptor words,
  command byte 0x16, callback pointer check) fail ->
  stock tail with failure byte cleared
- miss<32: failure=miss, exit
- inspect gates (SPIM regs, NVIC enable/pending)
- END present -> pend: failure=192 (miss<=192) or
  min(miss,240->208), NVIC pend write unless pending
- miss==32 STOP handshake start; 33..192 wait
  STOPPED (retry at 48/192, hard reset at 64,
  stopped recovery calls + release); miss>192
  failure=31 reset of the count
motion_hard and stock calls are recorders; tails are
hook-stop. No firmware change.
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
FAIL = 0x2300F000
TAILS = {0xE07F068: 'exit', 0xE07F06E: 'stock',
         0xE07F07C: 'release'}


def model(s):
    """s: input dict. Returns (tail, failure, spim_writes,
    e1ec_write_or_None, calls)."""
    if s['magic'] and s['mode']:
        return 'exit', None, {}, None, []
    gates = (s['state'] == 0x0106 and s['dma_src'] == 0x2FC0E800
             and s['cmd'] == 0x16 and s['dma_end'] == 0x2FC0E814
             and s['dma_one'] == 1 and s['dma_foreign'] == 0
             and s['cb_ptr'] and s['cb_word'] == 0xE07EF19)
    if not gates:
        return 'stock', 0, {}, None, []
    miss = s['miss']
    if miss < 32:
        return 'exit', miss, {}, None, []
    inspect = (s['spim_ptr'] == SPIM and s['r500'] == 7
               and s['r304'] == 4 and s['r73c'] == 0x2FC0E800
               and s['r704'] == 0x2FC0E814 and s['r708'] == 7
               and s['r740'] == 7)
    if not inspect:
        return 'stock', 0, {}, None, []
    if not s['nvic_en'] & 32 or s['nvic_pend'] & 32:
        return 'exit', None, {}, None, []

    def pend(failure):
        if s['nvic_ispr'] & 32:
            return 'exit', failure, {}, None, []
        return 'exit', failure, {'ispr': 32}, None, []

    def pend_path():
        if miss <= 192:
            return pend(192)
        m = 208 if miss >= 240 else miss
        if m != 208:
            return 'exit', m, {}, None, []
        return pend(208)

    def stopped(failure):
        if s['end']:
            return pend_path()
        return ('release', 0, {}, 0,
                ['call47e', 'call4da'])

    def retry(failure):
        if s['end']:
            return pend_path()
        if s['stopped']:
            return stopped(failure)
        return 'exit', failure, {4: 1}, None, []

    if s['end']:
        return pend_path()
    if miss == 32:
        if s['end2']:
            s = dict(s, end=s['end2'])
            tail, failure, w, e, calls = pend_path()
            return tail, failure, {0x104: 0, **w}, e, calls
        return 'exit', 32, {0x104: 0, 4: 1}, None, []
    if miss > 192:
        return 'exit', 31, {}, None, []
    if s['stopped']:
        return stopped(None)
    if miss == 192:
        return retry(64)
    if miss == 48:
        return retry(48)
    if miss == 64:
        return 'release', 64, {}, None, ['hard']
    return 'exit', miss, {}, None, []


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    rng = random.Random(377)
    tails, calls = [], []
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_map(SPIM, 0x1000)
        m.uc.mem_map(0xE000E000, 0x1000)
        m.uc.mem_map(0x2FC0E000, 0x1000)
        hard = b.symbols['motion_hard'] & ~1
        m.stub(hard, 1)
        for addr, name in ((0xE08047E, 'call47e'),
                           (0xE0804DA, 'call4da')):
            m.stub(addr, 0)
        stub_names = {hard: 'hard', 0xE08047E: 'call47e',
                      0xE0804DA: 'call4da'}

        def hook(uc, a, sz, d):
            if a in TAILS:
                tails.append(TAILS[a])
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)

        def maybe(val, bad):
            return val if rng.randrange(8) else bad

        for trial in range(30000):
            s = dict(
                magic=maybe(1, 0), mode=rng.choice([0, 0, 3]),
                state=maybe(0x0106, 0x0107),
                dma_src=maybe(0x2FC0E800, 0),
                cmd=maybe(0x16, 0x17),
                dma_end=maybe(0x2FC0E814, 0),
                dma_one=maybe(1, 2),
                dma_foreign=maybe(0, 1),
                cb_ptr=maybe(0x2300F200, 0),
                cb_word=maybe(0xE07EF19, 0),
                miss=rng.choice([0, 1, 31, 32, 33, 47, 48,
                                 63, 64, 65, 100, 191, 192,
                                 193, 207, 208, 209, 239,
                                 240, 255, 256, 1000]),
                spim_ptr=maybe(SPIM, 0),
                r500=maybe(7, 0), r304=maybe(4, 0),
                r73c=maybe(0x2FC0E800, 0),
                r704=maybe(0x2FC0E814, 0),
                r708=maybe(7, 0), r740=maybe(7, 0),
                nvic_en=maybe(32, 0), nvic_pend=maybe(0, 32),
                end=rng.choice([0, 0, 1]), end2=0,
                stopped=rng.choice([0, 0, 1]),
                nvic_ispr=rng.choice([0, 32]))
            # end2 (END appearing during miss==32 handshake)
            # needs a live hook; static scan keeps end2=end
            # covered by the end branch above.
            want_tail, want_fail, want_w, want_e, want_calls \
                = model(s)
            # Materialize.
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW, bytes([s['mode']]))
            m.put32(HW + 48, 0x57313637 if s['magic'] else 0)
            m.uc.mem_write(0x2300E1EB,
                           struct.pack('<H', s['state']))
            m.put32(0x2300BB78, s['dma_end'])
            m.put32(0x2300BB78 + 4, s['dma_src'])
            m.put32(0x2300BB78 + 8, s['dma_one'])
            m.put32(0x2300BB78 + 12, s['dma_foreign'])
            m.uc.mem_write(0x2FC0E800, bytes([s['cmd']]))
            m.put32(0x2300D390, s['cb_ptr'])
            if s['cb_ptr']:
                m.put32(s['cb_ptr'] + 71, s['cb_word'])
            m.put32(0x23006D04, s['spim_ptr'])
            m.uc.mem_write(SPIM, b'\xA5' * 0x800)
            for off, val in ((0x500, s['r500']),
                             (0x304, s['r304']),
                             (0x73C, s['r73c']),
                             (0x704, s['r704']),
                             (0x708, s['r708']),
                             (0x740, s['r740']),
                             (0x108, s['end']),
                             (0x104, s['stopped'])):
                m.put32(SPIM + off, val)
            m.put32(0xE000E134, s['nvic_en'])
            m.put32(0xE000E334, s['nvic_pend'])
            m.put32(0xE000E234, s['nvic_ispr'])
            m.uc.mem_write(FAIL, b'\xA5')
            tails.clear()
            m.calls.clear()
            m.run(b.symbols['motion_watch'], 0, 0, FAIL,
                  s['miss'])
            got_calls = [stub_names[a] for a, _, _ in m.calls
                         if a in stub_names]
            assert tails == [want_tail], (trial, s, tails)
            assert got_calls == want_calls, (trial, s, got_calls)
            if want_fail is not None:
                assert m.byte(FAIL) == want_fail, (trial, s)
            else:
                assert m.byte(FAIL) == 0xA5, (trial, s)
            assert m.byte(0x2300E1EC) == \
                ((s['state'] >> 8) & 0xFF
                 if want_e is None else want_e)
            assert m.u32(SPIM + 4) == want_w.get(4, 0xA5A5A5A5)
            assert m.u32(SPIM + 0x104) == \
                want_w.get(0x104, s['stopped'])
            if 'ispr' in want_w:
                assert m.u32(0xE000E234) == 32
            else:
                assert m.u32(0xE000E234) == s['nvic_ispr']
    print('PASS 30000 motion_watch invocations exact vs model')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
