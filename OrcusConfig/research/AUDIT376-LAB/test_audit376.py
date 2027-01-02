"""AUDIT376 hw167_run dispatcher exact reply differential.

AUDIT338 stubbed the reply tails and checked routing.
This test executes the real okget/okctrl/fail reply
tails (stack frame prebuilt) over the full command x
page grid with handler return codes, comparing the
whole packet and handler call sequence:

- GET (r5=0x96) page4 delivery / page8 cfg_get ->
  okget: packet[0]=160, [3]=58, schema 0x0268 at
  [14..15]; other pages fail
- r7=8 (any non-GET cmd): cfg_set rc!=0 -> okctrl
  ([0]=160,[3]=10,schema), rc=0 -> fail
- r7=9/15: sensor_reinit rc==1 -> okctrl else fail
- else pass tail, packet untouched
- fail: [0]=163, [3]=0, schema bytes untouched
Handler stubs use the harness stub hook (no code
rewrite, cf. AUDIT358 JIT cache). No firmware change.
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
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC

PACKET = 0x2300E000
SCHEMA = 0x0268


def model(cmd, page, rc):
    """Returns (handler_or_None, reply_or_None)."""
    if cmd == 0x96:
        if page == 4:
            return 'delivery', 'okget'
        if page == 8:
            return 'cfg_get', 'okget'
        return None, 'fail'
    if page == 8:
        return 'cfg_set', 'okctrl' if rc else 'fail'
    if page in (9, 15):
        return 'reinit', 'okctrl' if rc == 1 else 'fail'
    return None, None        # pass


def main():
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    cases = 0
    with Arm(im, layout=S.LAYOUT) as m:
        names = {}
        for sym, name in (('delivery264', 'delivery'),
                          ('cfg_get8', 'cfg_get'),
                          ('cfg_set8', 'cfg_set'),
                          ('hw_sensor_reinit', 'reinit')):
            addr = b.symbols[sym] & ~1
            names[addr] = name
            m.stub(addr, 0)
        pass_addr = b.symbols['hw167_pass'] & ~1
        passed = []

        def hook(uc, a, sz, d):
            if a == pass_addr:
                passed.append(1)
                uc.reg_write(UC_ARM_REG_PC, m.stop)
        m.uc.hook_add(UC_HOOK_CODE, hook)
        stack = S.LAYOUT.stack
        frame = struct.pack('<10I', *([0] * 9), m.stop | 1)

        for cmd in (0x96, 0x16, 0x00, 0xFF):
            for page in range(256):
                for rc in ((0, 1, 2) if page in (8, 9, 15)
                           and cmd != 0x96 else (1,)):
                    cases += 1
                    want_handler, want_reply = model(cmd, page, rc)
                    for addr, name in names.items():
                        m.stub(addr, rc if name in
                               ('cfg_set', 'reinit') else 0)
                    packet = bytearray([0xA5] * 64)
                    m.uc.mem_write(PACKET, bytes(packet))
                    m.uc.mem_write(stack, frame)
                    m.calls.clear()
                    passed.clear()
                    m.run(b.symbols['hw167_run'],
                          0, 0, 0, 0, PACKET, cmd, 0, page)
                    got_calls = [names[a] for a, _, _ in m.calls
                                 if a in names]
                    assert got_calls == ([want_handler]
                                         if want_handler else []), \
                        (cmd, page, rc, got_calls)
                    assert bool(passed) == (want_reply is None)
                    if want_reply == 'okget':
                        packet[0], packet[3] = 160, 58
                        struct.pack_into('<H', packet, 14, SCHEMA)
                    elif want_reply == 'okctrl':
                        packet[0], packet[3] = 160, 10
                        struct.pack_into('<H', packet, 14, SCHEMA)
                    elif want_reply == 'fail':
                        packet[0], packet[3] = 163, 0
                    assert bytes(m.uc.mem_read(PACKET, 64)) == \
                        bytes(packet), (cmd, page, rc)
    print(f'PASS {cases} dispatcher cases exact packet+routing '
          '(full cmd x page grid x handler rc)')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
