"""Offline ORCUS receiver channel-selection lab (stock R43 image, no device writes).

Run with the Python that has unicorn/capstone (system Python 3.13):
    python channel_lab.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'W63-V3-DPLL-LAB'))
import channel_lock as CL
from superlamzu.hexfile import Image

if __name__ == '__main__':
    img = Image(HERE / 'rx/R43.hex')
    blob = img.get(CL.RX['blob'], CL.RX['blob_len'])
    assert blob[:8] == CL.HEADER
    assert CL.rows_of(blob) == CL.STOCK_ROWS
    pool = img.get(CL.RX['pool'], 39)
    assert pool == CL.STOCK_POOL
    assert img.get(CL.RX['tables'], 8) == CL.STOCK_TABLES

    stock = []
    for seed in (1, 2, 12345, 0xdeadbeef):
        stock.append(CL.select(img, blob, pool, 0, (26, 46), seed))
    print('stock selected samples:', stock)

    # Data-only lock candidate: channel 40, anchor 10 (|40-10| = 30 > 2).
    locked_blob = blob[:8] + CL.lock_rows(CL.CHANNEL)
    locked_pool = CL.lock_pool(CL.ANCHOR)
    for mode, pair in ((0, (CL.ANCHOR, CL.ANCHOR)), (1, (CL.ANCHOR, CL.ANCHOR))):
        for seed in (0, 1, 12345, 0xdeadbeef):
            assert CL.select(img, locked_blob, locked_pool, mode, pair, seed) == [CL.CHANNEL] * 5
    print('lock candidate: selector always returns [%d, %d, %d, %d, %d] (mode 0/1, multiple seeds)'
          % ((CL.CHANNEL,) * 5))

    # Real hop state (0xe0c467c state 4) on the locked tables.
    tuned, indices = CL.run_hop(img, [CL.CHANNEL] * 5, steps=6)
    assert tuned == [CL.CHANNEL] * 6 and indices == [1, 2, 3, 4, 0, 1], (tuned, indices)
    print('hop state: RADIO+0x708 =', tuned, 'index cycle =', indices)

    # Real anchor/static tune slices.
    paths = CL.run_tune_paths(img)
    print('tune slices (stock tables):', paths)
    assert paths == {'branch_b': 2, 'branch_a': 2}, paths

    # Mouse anchor picker on stock pool.
    mouse = Image(HERE.parent / 'DEEPSEEK-STOCK-LAB/v1.10/inputs/mouse_cpurad.hex')
    anchors, table_b = CL.run_mouse_anchors(mouse)
    assert list(table_b) == [2, 30, 50, 80], list(table_b)
    assert all(a in CL.STOCK_POOL for a in anchors), list(anchors)
    print('mouse anchors (stock):', list(anchors), 'table B:', list(table_b))
