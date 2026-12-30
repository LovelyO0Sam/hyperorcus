"""W224/R44 fixed-channel experiment: exact byte diff plus emulated channel paths."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'W63-V3-DPLL-LAB'))
from pair import Image
import channel_lock as CL

C, A = CL.CHANNEL, CL.ANCHOR


def diff(old, new):
    assert old.mem.keys() == new.mem.keys()
    return [(a, old.mem[a], new.mem[a]) for a in sorted(old.mem) if old.mem[a] != new.mem[a]]


def expected_diff(spec):
    out = []
    rows = CL.lock_rows(C, spec['stride'])
    for i, b in enumerate(rows):
        out.append((spec['rows'] + i, b))
    for i, b in enumerate(CL.lock_pool(A)):
        out.append((spec['pool'] + i, b))
    for i, b in enumerate(CL.lock_tables(A)):
        out.append((spec['tables'] + i, b))
    return out


# Copy-path contracts: edited flash bytes land on the RAM tables the code reads.
assert CL._flash_to_ram(CL.RX, CL.RX['rows'], CL.RX['stride'] * CL.ROWS) == CL.RX_RAM_ROWS
assert CL._flash_to_ram(CL.RX, CL.RX['pool'], 39) == CL.RX_RAM_POOL
assert CL._flash_to_ram(CL.RX, CL.RX['tables'], 8) == CL.RX_RAM_ANCHOR_TABLE
assert CL._flash_to_ram(CL.MOUSE, CL.MOUSE['rows'], CL.MOUSE['stride'] * CL.ROWS) == 0x23000a08
assert CL._flash_to_ram(CL.MOUSE, CL.MOUSE['pool'], 39) == CL.MOUSE_RAM_POOL
assert CL._flash_to_ram(CL.MOUSE, CL.MOUSE['tables'], 8) == CL.MOUSE_RAM_ANCHORS

# Mouse: W224 vs W223.
m0, m1 = Image(HERE / 'W223.hex'), Image(HERE / 'W224.hex')
md = diff(m0, m1)
exp = dict(expected_diff(CL.MOUSE))
assert len(exp) == CL.MOUSE['stride'] * CL.ROWS + 39 + 8
assert all(a in exp and exp[a] == new for a, _, new in md), (len(md), len(exp))
assert all(old == m0.mem[a] for a, old, _ in md)
CL.verify_locked(m1, CL.MOUSE, C, A)

# Receiver: R44 vs R43.
r0, r1 = Image(HERE / 'rx/R43.hex'), Image(HERE / 'rx/R44.hex')
rd = diff(r0, r1)
exp = dict(expected_diff(CL.RX))
assert len(exp) == CL.RX['stride'] * CL.ROWS + 39 + 8
assert all(a in exp and exp[a] == new for a, _, new in rd), (len(rd), len(exp))
CL.verify_locked(r1, CL.RX, C, A)

meta = json.loads((HERE / 'rx/pair44.json').read_text())
assert meta['channel'] == C and meta['anchor'] == A
assert meta['mouse']['sha256'] == hashlib.sha256((HERE / 'W224.hex').read_bytes()).hexdigest()
assert meta['receiver']['sha256'] == hashlib.sha256((HERE / 'rx/R44.hex').read_bytes()).hexdigest()

# Receiver selector on R44 copied tables: every mode/seed returns [C]*5.
for mode in (0, 1):
    for seed in (0, 1, 2, 12345, 0xdeadbeef):
        out = CL.run_selector_locked(r1, mode=mode, seed=seed)
        assert out == [C] * 5, (mode, seed, out)
# Stock R43 selector still varies.
stock = CL.select(r0, r0.get(CL.RX['blob'], CL.RX['blob_len']), r0.get(CL.RX['pool'], 39),
                  0, (26, 46), 12345)
assert stock != [C] * 5 and len(set(stock)) > 1, stock

# Receiver hop state cycles five copies of C through the stock tune helper.
tuned, indices = CL.run_hop(r1, CL.run_selector_locked(r1, 0, 12345), steps=6)
assert tuned == [C] * 6 and indices == [1, 2, 3, 4, 0, 1], (tuned, indices)
# Anchor/static tune slices land on A.
paths = CL.run_tune_paths(r1)
assert paths == {'branch_a': A, 'branch_b': A}, paths

# Mouse anchor picker on W224 RAM tables: 4 anchor bytes and table B all A.
anchors, table_b = CL.run_mouse_anchors(m1)
assert list(anchors) == [A] * 4 and list(table_b) == [A] * 4, (list(anchors), list(table_b))

print('PASS W224/R44 fixed channel %d anchor %d: mouse %d bytes, receiver %d bytes; selector [C]*5, hop RADIO+0x708=C, anchor paths=A, mouse anchors=A'
      % (C, A, len(md), len(rd)))
