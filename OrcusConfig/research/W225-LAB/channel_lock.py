"""ORCUS fixed-channel experiment (W224 mouse / R44 receiver), offline only.

Stock channel mechanism, confirmed by disassembly and emulation of 1.10:

Receiver CPURAD (base 0xe0b1000):
  * flash 0xe0b20dc (0x94 bytes) -> RAM 0x23000940 (memcpy at 0xe0bca60).
    8-byte header ``00 50 02 53 00 00 00 00`` then 5 rows, stride 0x15:
    length byte + channel offsets (MHz above 2400) + zero padding.
  * flash 0xe0c5cfc (0x2080 bytes) -> RAM 0x230039e0 (memcpy at 0xe0bc576).
    Covers the 39-byte anchor pool 0xe0c647a -> 0x2300415e and the 4+4 byte
    anchor/static tables 0xe0c64a1 -> 0x23004185 (table A: active anchor pair,
    table B: 0x23004189 used by the second tune branch).
  * selector 0xe0c4434: for each of the 5 rows picks one channel with an LCG
    seed (0x23004428) and rejects any channel within +-2 of the active anchor
    pair (table A at 0x23004185, mode 0 uses bytes 0/1, mode 1 uses 2/3).
    Output: 5 selected channels at 0x2300445c.
  * hop state machine 0xe0c467c (states 4 and 8) cycles those 5 selected
    channels through the tune helper 0xe0c4574, which writes r0 verbatim to
    RADIO+0x708 (and clears bit31 of RADIO+0x70c, sets RADIO+0x7c=1).
  * tune state machine 0xe0c4810 writes table B bytes (branch B, 0xe0c4866) or
    table A bytes (branch A, 0xe0c48ea) to RADIO+0x708.

Mouse CPURAD (base 0xe067000):
  * flash 0xe06819c (0x68 bytes) -> RAM 0x23000a00 (memcpy at 0xe07eb0c):
    same 8-byte header and 5-row table at 0xe0681a4.
  * flash 0xe08f3e8 (0x2b98 bytes) -> RAM 0x230069e0 (memcpy at 0xe07e610).
    Covers the 39-byte pool 0xe090329 -> 0x23007921 and tables
    0xe090351 -> 0x23007949 (4 anchor bytes + 4 static bytes).
  * 0xe067c24 picks 4 anchor bytes from the pool using a hash of the RF config
    (0x23007f60+0x18..0x1b): pool[h], pool[h+0x14], pool[h+0xa], pool[h+0x1e]
    modulo 0x27, written to 0x23007949..0x2300794c.

Data-only lock candidate (no code bytes changed):
  * every row becomes length 1 -> channel C, so the selector can only return C
    for all 5 slots;
  * the 39-byte pool on both sides becomes anchor A (|C-A| > 2, required by the
    selector's rejection rule), so table A and the mouse's 4 anchor bytes are
    fixed to A;
  * tables A/B (8 bytes each side) become A, so the anchor/static tune paths
    also land on A instead of the stock 2/30/50/80.

Result: no channel randomness remains; the receiver hops through five copies
of C and tunes A in anchor states, and the mouse's own tables are identical.
"""
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(HERE.parent.parent / 'bin/source'))
from superlamzu.emulation import Arm, MemoryLayout

ROWS = 5
STRIDE = 0x15
HEADER = bytes.fromhex('0050025300000000')
STOCK_ROWS = [
    [25, 15, 19, 14, 24, 20],
    [45, 54, 59, 55, 64, 60, 65],
    [75, 78, 69, 76, 70, 74, 77],
    [7, 4, 8, 5, 9, 6, 10],
    [29, 39, 35, 40, 34, 44, 49],
]
# The mouse blob stores the same five sets compactly (stride 0x0b, max 7
# channels, 3 zero bytes of padding) and in a different order.
MOUSE_STOCK_ROWS = [
    [25, 15, 19, 14, 24, 20],
    [45, 54, 59, 55, 64, 60, 65],
    [7, 4, 8, 5, 9, 6, 10],
    [29, 39, 35, 40, 34, 44, 49],
    [75, 78, 69, 76, 70, 74, 77],
]
STOCK_POOL = bytes.fromhex(
    '0b0c0d1011121516171a1b1c1f2021252627292a2b2e2f3033343538393a3d3e3f424344474849')
STOCK_TABLES = bytes.fromhex('021e3250021e3250')

CHANNEL = 40
ANCHOR = 10

RX = dict(
    role='receiver',
    blob=0xe0b20dc, blob_len=0x94,
    rows=0xe0b20e4, stride=0x15,
    stock_rows=STOCK_ROWS,
    pool=0xe0c647a,
    tables=0xe0c64a1,
    copies=((0xe0b20dc, 0x94, 0x23000940), (0xe0c3abc, 0x2240, 0x230017a0),
            (0xe0c5cfc, 0x2080, 0x230039e0)),
)
MOUSE = dict(
    role='mouse',
    blob=0xe06819c, blob_len=0x68,
    rows=0xe0681a4, stride=0x0b,
    stock_rows=MOUSE_STOCK_ROWS,
    pool=0xe090329,
    tables=0xe090351,
    copies=((0xe06819c, 0x68, 0x23000a00), (0xe08f3e8, 0x2b98, 0x230069e0)),
)

# RAM addresses used by the emulated stock routines.
RX_RAM_BLOB = 0x23000940
RX_RAM_ROWS = 0x23000948
RX_RAM_POOL = 0x2300415e
RX_RAM_ANCHOR_TABLE = 0x23004185
RX_RAM_STATIC = 0x23004189
RX_RAM_MODE = 0x230047a4 + 0xe
RX_RAM_SEED = 0x23004428
RX_RAM_SELECTED = 0x2300445c
RX_RAM_HOP_IDX = 0x23004456 + 2
RX_RAM_HOP_COUNTER = 0x23004438
RX_RAM_HOP_THRESHOLD = 0x23004434
RX_RAM_STATE = 0x23004260 + 0x189
RX_SELECTOR = 0xe0c4434
RX_HOP = 0xe0c467c
RX_TUNE_HELPER = 0xe0c4574
RX_TUNE_BRANCH_A = 0xe0c48ea
RX_TUNE_BRANCH_A_STOP = 0xe0c4918
RX_TUNE_BRANCH_B = 0xe0c4866
RX_TUNE_BRANCH_B_STOP = 0xe0c4888
MOUSE_ANCHOR_PICK = 0xe067c24
MOUSE_ANCHOR_STOP = 0xe067cb2
MOUSE_RAM_POOL = 0x23007921
MOUSE_RAM_ANCHORS = 0x23007949
RADIO = 0x5302c000
LAYOUT = MemoryLayout(ram_regions=((0x23000000, 0x40000), (0x53022000, 0x1000),
                                   (0x53028000, 0x1000), (RADIO, 0x1000)),
                      stack=0x23030000, stop=0x2303f000)


def rows_of(blob, stride=STRIDE):
    out = []
    for i in range(ROWS):
        row = blob[8 + i * stride:8 + (i + 1) * stride]
        n = row[0]
        assert 1 <= n < stride, (i, n)
        out.append(list(row[1:1 + n]))
    return out


def lock_rows(channel, stride=STRIDE):
    return b''.join(bytes([1, channel]) + bytes(stride - 2) for _ in range(ROWS))


def lock_pool(anchor):
    return bytes([anchor]) * 39


def lock_tables(anchor):
    return bytes([anchor]) * 8


def check_stock(image, spec):
    blob = image.get(spec['blob'], spec['blob_len'])
    assert blob[:8] == HEADER, (spec['role'], blob[:8].hex())
    assert rows_of(blob, spec['stride']) == spec['stock_rows'], (spec['role'], rows_of(blob, spec['stride']))
    assert image.get(spec['pool'], 39) == STOCK_POOL, spec['role']
    assert image.get(spec['tables'], 8) == STOCK_TABLES, spec['role']
    return blob


def _flash_to_ram(spec, address, size):
    for src, length, dst in spec['copies']:
        if src <= address and address + size <= src + length:
            return dst + (address - src)
    raise AssertionError((spec['role'], hex(address), size, 'outside copied flash'))


def lock_edits(spec, channel=CHANNEL, anchor=ANCHOR):
    assert 3 <= channel <= 80, channel
    assert 3 <= anchor <= 80, anchor
    assert abs(channel - anchor) > 2, (channel, anchor)
    edits = [(spec['rows'], lock_rows(channel, spec['stride'])),
             (spec['pool'], lock_pool(anchor)),
             (spec['tables'], lock_tables(anchor))]
    for address, data in edits:
        _flash_to_ram(spec, address, len(data))
    return edits


def verify_locked(image, spec, channel=CHANNEL, anchor=ANCHOR):
    blob = image.get(spec['blob'], spec['blob_len'])
    assert blob[:8] == HEADER, spec['role']
    assert rows_of(blob, spec['stride']) == [[channel]] * ROWS, (spec['role'], rows_of(blob, spec['stride']))
    assert image.get(spec['rows'], spec['stride'] * ROWS) == lock_rows(channel, spec['stride']), spec['role']
    assert image.get(spec['pool'], 39) == lock_pool(anchor), spec['role']
    assert image.get(spec['tables'], 8) == lock_tables(anchor), spec['role']


def patch_image(image, replace, spec, channel=CHANNEL, anchor=ANCHOR):
    check_stock(image, spec)
    out = replace(image, lock_edits(spec, channel, anchor))
    verify_locked(out, spec, channel, anchor)
    return out


def _load_rx_ram(m, image):
    """Reproduce the stock init copies of receiver CPURAD into RAM."""
    for src, length, dst in RX['copies']:
        m.uc.mem_write(dst, image.get(src, length))


def select(image, blob, pool, mode, anchor_pair, seed):
    """Run the real stock selector on supplied RAM tables; return 5 channels."""
    rows = rows_of(blob)
    for ch in anchor_pair:
        assert ch in pool
    with Arm(image, layout=LAYOUT) as m:
        m.uc.mem_write(RX_RAM_BLOB, blob)
        m.uc.mem_write(RX_RAM_POOL, pool)
        m.uc.mem_write(RX_RAM_MODE, bytes([mode]))
        m.uc.mem_write(RX_RAM_ANCHOR_TABLE + mode * 2, bytes(anchor_pair))
        m.put32(RX_RAM_SEED, seed)
        m.run(RX_SELECTOR)
        out = bytes(m.uc.mem_read(RX_RAM_SELECTED, 5))
        assert m.reg('sp') == LAYOUT.stack
    for i, ch in enumerate(out):
        assert ch in rows[i], (i, ch, rows[i])
        assert all(abs(ch - a) > 2 for a in anchor_pair), (i, ch, anchor_pair)
    return list(out)


def run_selector_locked(image, mode=0, seed=0, channel=CHANNEL, anchor=ANCHOR):
    """Selector on the patched image's copied tables; must return [C]*5."""
    blob = image.get(RX['blob'], RX['blob_len'])
    pool = image.get(RX['pool'], 39)
    return select(image, blob, pool, mode, (anchor, anchor), seed)


def run_hop(image, selected, steps=5):
    """Run the stock hop state (0xe0c467c state 4) ``steps`` times.

    Returns the RADIO+0x708 values written by the tune helper and the channel
    index sequence, proving the receiver cycles the 5 selected channels.
    """
    tuned, indices = [], []
    with Arm(image, layout=LAYOUT) as m:
        _load_rx_ram(m, image)
        m.uc.mem_write(RX_RAM_SELECTED, bytes(selected))
        m.put32(RX_RAM_HOP_COUNTER, 0)
        m.put32(RX_RAM_HOP_THRESHOLD, 1)
        m.uc.mem_write(0x23008b14, bytes(2))  # 0x23008b04 + 0x10 halfword counter
        for _ in range(steps):
            m.uc.mem_write(RX_RAM_STATE, bytes([4]))
            m.uc.mem_write(RX_RAM_HOP_IDX, bytes([m.byte(RX_RAM_HOP_IDX)]))
            m.uc.mem_write(0x2300425e, bytes([0]))
            m.run(RX_HOP)
            assert m.reg('sp') == LAYOUT.stack
            tuned.append(m.u32(RADIO + 0x708))
            indices.append(m.byte(RX_RAM_HOP_IDX))
            assert m.byte(0x2300442c) == tuned[-1]
    return tuned, indices


def run_tune_paths(image):
    """Run the two stock anchor/static tune slices; return their RADIO+0x708."""
    out = {}
    with Arm(image, layout=LAYOUT) as m:
        _load_rx_ram(m, image)
        # Branch B: 0xe0c4866 -> 0xe0c4884 (table B at 0x23004189).
        m.uc.mem_write(RADIO + 0x708, b'\x00' * 4)
        m.setreg('r4', RADIO)
        m.setreg('r5', 0x23004260)
        m.setreg('r6', 0)
        m.setreg('r2', 0x23004468)
        m.setreg('r8', 0x230044c7)
        m.ends.add(RX_TUNE_BRANCH_B_STOP)
        m.run(RX_TUNE_BRANCH_B)
        out['branch_b'] = m.u32(RADIO + 0x708)
        m.ends.clear()
        # Branch A: 0xe0c48ea -> 0xe0c4914 (table A at 0x23004185 + 0x23004450).
        m.uc.mem_write(RADIO + 0x708, b'\x00' * 4)
        m.uc.mem_write(0x23004450, b'\x00')
        m.uc.mem_write(0x230044c7, b'\x00')
        m.uc.mem_write(0x23004410, b'\x00' * 2)
        m.setreg('r4', RADIO)
        m.setreg('r7', 0x230047a4)
        m.setreg('r2', 0x23004468)
        m.setreg('r8', 0x230044c7)
        m.setreg('sb', 0x23004410)
        m.ends.add(RX_TUNE_BRANCH_A_STOP)
        m.run(RX_TUNE_BRANCH_A)
        out['branch_a'] = m.u32(RADIO + 0x708)
    return out


def run_mouse_anchors(image):
    """Run the stock mouse anchor picker 0xe067c24 on the copied RAM tables."""
    with Arm(image, layout=LAYOUT) as m:
        for src, length, dst in MOUSE['copies']:
            m.uc.mem_write(dst, image.get(src, length))
        m.uc.mem_write(0x23007a24, b'\x00')
        m.uc.mem_write(0x23007f60 + 0x18, bytes.fromhex('11223344'))
        m.setreg('r4', 0x23007f60)
        m.ends.add(MOUSE_ANCHOR_STOP)
        m.run(MOUSE_ANCHOR_PICK)
        anchors = bytes(m.uc.mem_read(MOUSE_RAM_ANCHORS, 4))
        table_b = bytes(m.uc.mem_read(0x2300794d, 4))
    return anchors, table_b
