"""W223/R43: only the native global HSFLL boot selector changes (3 -> 0, 320 MHz)."""
import json, struct, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'W63-V3-DPLL-LAB'))
import clock320
from pair import Arm, S, Image, patched_image
import firmware


def boot_contract(image, spec, expected_arg):
    with Arm(image, layout=S.LAYOUT) as m:
        m.stub(spec['request'], value=0)
        m.ends.add(spec['boot'] + 6)
        m.run(spec['boot'], 0x55, 0x23025000)
        assert len(m.calls) == 1, m.calls
        addr, r0, r1 = m.calls[0]
        assert addr == spec['request'] and r1 == 0x23025000, m.calls
        assert r0 == expected_arg, (spec['role'], r0, expected_arg)
        assert m.reg('pc') == spec['boot'] + 6
        assert m.reg('sp') == S.LAYOUT.stack


# Mouse: W225 = W223 + W225 smoothing changes; the clock byte stays 0.
b, im = firmware.build()
prev = Image(HERE / 'previous/W222.hex')
w223 = Image(HERE / 'W223.hex')
assert prev.mem.keys() == im.mem.keys()
assert w223.mem.keys() == im.mem.keys()
diff = [(a, prev.mem[a], im.mem[a]) for a in prev.mem if prev.mem[a] != im.mem[a]]
assert (0xe079134, 3, 0) in diff and all(a != 0xe079134 or (o, n) == (3, 0) for a, o, n in diff)
w225_diff = [a for a in w223.mem if w223.mem[a] != im.mem[a]]
assert 0xe079134 not in w225_diff and w225_diff
assert Image(HERE / 'W225.hex').mem == im.mem
clock320.check_original(prev, clock320.MOUSE)
clock320.verify_patched(im, clock320.MOUSE)
boot_contract(prev, clock320.MOUSE, 3)
boot_contract(im, clock320.MOUSE, 0)

# Receiver: R43 artifact against R42, plus the published pair digest.
prev_rx = Image(HERE / 'previous/R42.hex')
rx = Image(HERE / 'rx/R43.hex')
assert prev_rx.mem.keys() == rx.mem.keys()
diff = [(a, prev_rx.mem[a], rx.mem[a]) for a in prev_rx.mem if prev_rx.mem[a] != rx.mem[a]]
assert diff == [(0xe0b84a4, 3, 0)], diff
assert json.loads((HERE / 'rx/pair.json').read_text())['sha256'] == \
    __import__('hashlib').sha256((HERE / 'rx/R43.hex').read_bytes()).hexdigest()
clock320.check_original(prev_rx, clock320.RECEIVER)
clock320.verify_patched(rx, clock320.RECEIVER)
boot_contract(prev_rx, clock320.RECEIVER, 3)
boot_contract(rx, clock320.RECEIVER, 0)

# Both native tables remain the stock 64/128/256/320 MHz words.
for image, spec in ((im, clock320.MOUSE), (rx, clock320.RECEIVER)):
    assert image.get(spec['table'], 16) == struct.pack('<4I', 64000000, 128000000, 256000000, 320000000)
print('PASS W223/R43 global clock boot request 320MHz: one byte each, native table and request wrapper unchanged')
