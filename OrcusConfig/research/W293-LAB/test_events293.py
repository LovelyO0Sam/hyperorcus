"""W293 sync_enter occupied cbnz truncation fix.

W280-W292: occupied label 138B from cbnz (range +126),
Keystone truncated into not_ready check; arm ignored
occupied SPI BUSY. W293 cmp/bne. Historical rebuilds."""
import os
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S, assemble

HW = 0x23024000
LOG = 0x2300F000
# Log header: [0]=write offset, [4]=fail_at (0=never,
# else 1-based write index to fail), [8]=axis read value.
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
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_write(0xE06DAE0, WR)
        m.uc.mem_write(0xE06DB50, RD)
        # Stub stock replay 0xe07f348 -> return 1.
        m.uc.mem_write(0xE07F348, struct.pack('<HH', 0x2001, 0x4770))

        def run(gate=0, adaptive=0, period=91, legacy=0,
                fail_at=0, axis_val=64, occupied=0,
                not_ready=0):
            m.uc.mem_write(LOG, struct.pack('<III', 12, fail_at,
                                            axis_val))
            m.uc.mem_write(HW, bytes(256))
            word = (20 << 8 | gate << 15 | period << 16
                    | adaptive << 23)
            m.uc.mem_write(HW + 124, struct.pack('<I', word))
            m.uc.mem_write(HW + 160, struct.pack('<H', legacy))
            m.uc.mem_write(0x2300DF78,
                           struct.pack('<I', occupied))
            m.uc.mem_write(0x2300DF78 + 628,
                           bytes([not_ready]))
            m.uc.mem_write(0x2300DF78 - 160,
                           struct.pack('<I', 0))
            m.uc.mem_write(0x2300BB80, struct.pack('<II', 1, 1))
            m.setreg('r4', HW)
            m.run(b.symbols['hw_sync_enter'])
            n = m.u32(LOG)
            log = m.uc.mem_read(LOG + 12, n - 12)
            writes = [(log[i], log[i + 1])
                      for i in range(0, len(log), 2)]
            return m.reg('r0'), writes, m.u32(0x2300DF78)

        # Mode U selection at 07:42.
        for gate, adaptive, period, want in (
                (0, 0, 91, 25), (1, 0, 80, 91), (1, 0, 105, 91),
                (1, 1, 80, 80), (1, 1, 91, 91), (1, 1, 105, 105)):
            rc, writes, busy = run(gate, adaptive, period)
            assert rc == 1 and busy == 1  # BUSY held on success
            assert (0x42, want) in writes, (gate, adaptive, writes)
        print('PASS sync_enter 07:42 U: continuous table 25, '
              'gate forced 91, adaptive seed period')
        # Legacy combinations write sequences.
        rc, writes, _ = run(legacy=0)
        assert writes[-3:] == [(0x7F, 0), (0x5B, 64), (0x7F, 7)]
        rc, writes, _ = run(legacy=(1 << 2))
        assert (0x4E, 3) in writes and (0x52, 31) in writes
        rc, writes, _ = run(legacy=(2 << 2) | 0x20 | (1 << 6)
                            | 4 << 8)
        for pair in ((0x44, 0x45), (0x4D, 2), (0x54, 2),
                     (0x6B, 0), (0x4F, 130), (0x47, 1)):
            assert pair in writes, pair
        assert writes[-1] == (0x7F, 7)  # resting bank 7
        print('PASS legacy_apply downshift/smooth/deadzone/'
              'highDpi sequences, resting bank 7')
        # Occupied / not-ready gates: no writes, status.
        rc, writes, _ = run(occupied=1)
        assert rc == 0x16 and writes == [], (rc, writes)
        rc, writes, busy = run(not_ready=1)
        assert rc == 0x13 and writes == [] and busy == 0
        # Failure injection at every write: never rc=1,
        # BUSY released, rollback bank0 attempted unless
        # the very first write failed (0x12).
        rc, writes, _ = run(legacy=0x20 | 3 << 8)
        total = len(writes)
        for fail_at in range(1, total + 1):
            rc, writes, busy = run(legacy=0x20 | 3 << 8,
                                   fail_at=fail_at)
            if fail_at in (11, 12):
                # Axis bank/data write: guard retries once
                # and succeeds; BUSY stays held.
                assert rc == 1 and busy == 1, (fail_at, rc)
                continue
            assert rc in (0x12, 0x14, 0x15), (fail_at, rc)
            assert busy == 0, fail_at
        print(f'PASS failure injection at all {total} writes: '
              'status 0x12/0x14/0x15, BUSY released')
        # Axis verify: wrong readback retries then fails.
        rc, writes, busy = run(axis_val=0)
        assert rc != 1 and busy == 0
        assert writes.count((0x5B, 64)) == 2  # retry once
        print('PASS axis guard retry+verify, failure releases')
    print('pools 33B/8B')
    # Historical rebuilds byte-identical.
    import hashlib
    for ext in (253, 269, 274, 276, 277, 278, 279, 280, 281,
                282, 283, 284, 285, 286, 287, 288, 289, 290,
                291, 292):
        # AUDIT353: W274/W276 known bhs.w fault opt-out.
        if ext in (274, 276):
            os.environ['HYPERORCUS_ALLOW_KNOWN_ABS_COND'] = '1'
        else:
            os.environ.pop('HYPERORCUS_ALLOW_KNOWN_ABS_COND', None)
        bb, _ = firmware87.build(extended=ext)
        tmp = LAB / f'.rebuild{ext}.hex'
        bb.write(tmp)
        got = hashlib.sha256(tmp.read_bytes()).hexdigest()
        want = hashlib.sha256(
            (LAB.parent / f'W{ext}-LAB' / f'W{ext}.hex'
             ).read_bytes()).hexdigest()
        tmp.unlink()
        assert got == want, (ext, got, want)
    print('PASS historical W253-W292 rebuilds byte-identical')


if __name__ == '__main__':
    main()
