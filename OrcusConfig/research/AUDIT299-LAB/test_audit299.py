"""AUDIT299 stall208 watchdog model. No firmware change."""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S

HW = 0x23024000
SPIM = 0x5F9A5000
TIMER = 0x5F9A3000
NVIC_PEND = 0xE000E234


def main():
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        for base, size in ((0x5F900000, 0x100000),
                           (0xE000E000, 0x10000)):
            try:
                m.uc.mem_map(base, size)
            except Exception:
                pass

        def run(mode=3, reads=100, last=100, streak=15,
                end108=0, stopped104=0, started100=0,
                hw33=0, timer_mode=4, wd=7):
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(HW, bytes([mode]))
            m.uc.mem_write(HW + 4, struct.pack('<I', reads))
            m.uc.mem_write(HW + 44, struct.pack('<I', last))
            m.uc.mem_write(HW + 120, bytes([streak]))
            m.uc.mem_write(HW + 33, bytes([hw33]))
            m.uc.mem_write(HW + 36, struct.pack('<I', 0xAAAA))
            m.uc.mem_write(HW + 124, struct.pack(
                '<I', wd | 20 << 8 | 91 << 16))
            for off, v in ((0x100, started100), (0x104, stopped104),
                           (0x108, end108), (4, 0)):
                m.uc.mem_write(SPIM + off, struct.pack('<I', v))
            m.uc.mem_write(TIMER + 0x200, struct.pack('<I', timer_mode))
            m.uc.mem_write(TIMER, struct.pack('<I', 0))
            m.uc.mem_write(TIMER + 4, struct.pack('<I', 0))
            m.uc.mem_write(NVIC_PEND, struct.pack('<I', 0))
            m.setreg('r2', HW)
            m.run(b.symbols['stall208'])
            return {
                'streak': m.byte(HW + 120), 'wd': m.byte(HW + 124),
                'cfg': m.u32(HW + 124) >> 8, 'hw33': m.byte(HW + 33),
                'hw36': m.u32(HW + 36), 'pend': m.u32(NVIC_PEND),
                'timer0': m.u32(TIMER), 'timer4': m.u32(TIMER + 4),
                'spim4': m.u32(SPIM + 4), 'last': m.u32(HW + 44),
            }

        # Not armed: untouched.
        r = run(mode=0)
        assert r['streak'] == 15 and r['wd'] == 7
        # Progress: streak reset, last updated.
        r = run(reads=101)
        assert r['streak'] == 0 and r['last'] == 101 and r['wd'] == 7
        # Below threshold: streak increments only.
        r = run(streak=3)
        assert r['streak'] == 4 and r['wd'] == 7
        # END pending: pend421, record watchdog, streak reset,
        # config bytes preserved (no carry into phase/period).
        r = run(end108=1, wd=255)
        assert r['pend'] == 32 and r['wd'] == 0
        assert r['cfg'] == (20 | 91 << 8) and r['streak'] == 0
        # STOPPED pending: same pend path.
        r = run(stopped104=1)
        assert r['pend'] == 32 and r['wd'] == 8
        # Forced-stop handshake already in flight: reset only.
        r = run(hw33=1)
        assert r['wd'] == 7 and r['streak'] == 0 and r['hw36'] == 0
        # STARTED no END: force STOP, mark HW33, record.
        r = run(started100=1)
        assert r['timer4'] == 1 and r['hw33'] == 1
        assert r['spim4'] == 1 and r['wd'] == 8
        # Idle DMA + timer counting: restart START, record.
        r = run(timer_mode=4)
        assert r['timer0'] == 1 and r['wd'] == 8
        # Idle DMA + timer not counting: reset only, no record.
        r = run(timer_mode=0)
        assert r['timer0'] == 0 and r['wd'] == 7 and r['streak'] == 0
        cases = 9
        # Long silence: action every 16 ticks, watchdog
        # increments once per action, never wraps streak.
        m.uc.mem_write(HW, bytes(256))
        m.uc.mem_write(HW, bytes([3]))
        m.uc.mem_write(HW + 4, struct.pack('<I', 100))
        m.uc.mem_write(HW + 44, struct.pack('<I', 100))
        m.uc.mem_write(HW + 124, struct.pack('<I', 20 << 8 | 91 << 16))
        m.uc.mem_write(SPIM + 0x108, struct.pack('<I', 1))
        for i in range(1600):
            m.setreg('r2', HW)
            m.run(b.symbols['stall208'])
            assert m.byte(HW + 120) < 16
        assert m.byte(HW + 124) == 100, m.byte(HW + 124)
        print('long silence 1600 ticks: 100 watchdog records, '
              'streak bounded <16')
    print(f'PASS stall208 watchdog model {cases} paths + '
          'long-silence cadence')
    print('pools 37B/8B unchanged')


if __name__ == '__main__':
    main()
