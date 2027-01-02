"""AUDIT354 sync_enter randomized invariant scan (Unicorn).

Random gate/adaptive/period/legacy/occupied/not-ready/
fail-at matrix against the real W293 hw_sync_enter:
- occupied BUSY: rc 0x16, zero sensor writes, BUSY kept
  (other owner's gate never released)
- not-ready: rc 0x13, zero writes, BUSY released
- success: rc 1, BUSY held, 07:42 U matches mode rule
  (continuous 25, gate 91, adaptive period), resting
  bank 7 is the last write
- injected write failure: never rc 1 except the axis
  retry pair, BUSY released, rc in {0x12,0x14,0x15}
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
from pair import Arm, S, assemble

HW = 0x23024000
LOG = 0x2300F000
WR = assemble([
    'ldr r12,=0x2300f000', 'ldr r3,[r12]', 'strb r0,[r12,r3]',
    'adds r3,#1', 'strb r1,[r12,r3]', 'adds r3,#1',
    'str r3,[r12]', 'ldr r3,[r12,#4]', 'cbz r3,ok',
    'ldr r2,[r12]', 'subs r2,#12', 'lsrs r2,#1', 'cmp r2,r3',
    'beq fail', 'ok:', 'movs r0,#1', 'bx lr',
    'fail:', 'movs r0,#0', 'bx lr', '.ltorg'], 0xE06DAE0)
RD = assemble([
    'ldr r2,=0x2300f008', 'ldrb r0,[r2]', 'strb r0,[r1]',
    'movs r0,#1', 'bx lr', '.ltorg'], 0xE06DB50)


def main():
    b, im = firmware87.build(extended=293)
    rng = random.Random(354)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_write(0xE06DAE0, WR)
        m.uc.mem_write(0xE06DB50, RD)
        m.uc.mem_write(0xE07F348, struct.pack('<HH', 0x2001, 0x4770))

        def run(gate, adaptive, period, legacy, fail_at=0,
                occupied=0, not_ready=0):
            m.uc.mem_write(LOG, struct.pack('<III', 12, fail_at, 64))
            m.uc.mem_write(HW, bytes(256))
            word = (20 << 8 | gate << 15 | period << 16
                    | adaptive << 23)
            m.uc.mem_write(HW + 124, struct.pack('<I', word))
            m.uc.mem_write(HW + 160, struct.pack('<H', legacy))
            m.uc.mem_write(0x2300DF78, struct.pack('<I', occupied))
            m.uc.mem_write(0x2300DF78 + 628, bytes([not_ready]))
            m.uc.mem_write(0x2300DF78 - 160, struct.pack('<I', 0))
            m.uc.mem_write(0x2300BB80, struct.pack('<II', 1, 1))
            m.setreg('r4', HW)
            m.run(b.symbols['hw_sync_enter'])
            n = m.u32(LOG)
            log = m.uc.mem_read(LOG + 12, n - 12)
            writes = [(log[i], log[i + 1])
                      for i in range(0, len(log), 2)]
            return m.reg('r0'), writes, m.u32(0x2300DF78)

        for _ in range(600):
            gate = rng.randrange(2)
            adaptive = gate and rng.randrange(2)
            period = rng.randrange(80, 106)
            legacy = rng.randrange(0x10000) & 0x7FF
            mode = rng.randrange(4)
            cases += 1
            if mode == 0:
                rc, writes, busy = run(gate, adaptive, period,
                                       legacy, occupied=1)
                assert rc == 0x16 and writes == [] and busy == 1, \
                    (rc, writes, busy)
            elif mode == 1:
                rc, writes, busy = run(gate, adaptive, period,
                                       legacy, not_ready=1)
                assert rc == 0x13 and writes == [] and busy == 0, \
                    (rc, writes, busy)
            elif mode == 2:
                rc, writes, busy = run(gate, adaptive, period, legacy)
                assert rc == 1 and busy == 1, (rc, busy)
                want_u = period if adaptive else 91 if gate else 25
                assert (0x42, want_u) in writes, (gate, adaptive,
                                                  period, writes)
                assert writes[-1] == (0x7F, 7), writes[-3:]
            else:
                rc, writes, busy = run(gate, adaptive, period, legacy)
                total = len(writes)
                fail_at = rng.randrange(1, total + 1)
                rc, writes, busy = run(gate, adaptive, period,
                                       legacy, fail_at=fail_at)
                if rc == 1:
                    # Only the axis retry pair may recover.
                    assert busy == 1
                    assert writes.count((0x5B, 64)) >= 1
                else:
                    assert rc in (0x12, 0x14, 0x15), (fail_at, rc)
                    assert busy == 0, (fail_at, busy)
    print(f'PASS {cases} randomized sync_enter cases: occupied/'
          'not-ready/success/failure invariants hold')


if __name__ == '__main__':
    main()
