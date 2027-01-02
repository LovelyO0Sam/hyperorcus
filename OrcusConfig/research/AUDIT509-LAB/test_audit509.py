"""AUDIT509 pool reclaim re-eval + doc/index census 10.

Pool: exact free-fragment map of W293 (33B total,
8B max, one odd-address 5B fragment), allocation
census (95 allocs), identical 6-byte suffix pairs
(tail-share candidates: 4 pairs, sharing saves at
most 4B each after a redirect branch and never
grows the 8B max fragment -- not worth a new
generation, conclusion unchanged from AUDIT355/385).
Docs: every AUDIT363..494 lab has README+RESULTS,
CHANGELOG and RESEARCH-INDEX entries, no numbering
gaps; CFG184-CFG193 labs complete. No firmware change.
"""
import os
import sys
from collections import Counter
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87


def main():
    b, im = firmware87.build(extended=293)
    free = sorted((a, z - a) for a, z in b.pools if z > a)
    assert free == [
        (0xE0865A2, 2), (0xE0869FA, 2), (0xE086A30, 4),
        (0xE086C40, 2), (0xE086E52, 2), (0xE087095, 5),
        (0xE0872AA, 2), (0xE087B58, 8), (0xE087D20, 2),
        (0xE087D5E, 4)], [(hex(a), n) for a, n in free]
    assert sum(n for _, n in free) == 33
    assert max(n for _, n in free) == 8
    assert len(b.allocations) == 95
    suffix = Counter()
    for a in b.allocations:
        addr, n = int(a['address'], 16), a['bytes']
        if n >= 6:
            suffix[im.get(addr, n)[-6:]] += 1
    pairs = {k.hex(): v for k, v in suffix.items() if v > 1}
    assert pairs == {'70474ce00023': 2, '6db900f020bc': 2,
                     '0223e0721a00': 2, '00bf00509a5f': 2}, pairs
    print('PASS pool fragments 33B/8B exact, 95 allocs, '
          '4 tail-share pairs (<=4B each, max fragment '
          'unchanged) -- no reclaim')

    research = LAB.parent
    changelog = (research.parent / 'CHANGELOG.md').read_text()
    index = (research.parent / 'RESEARCH-INDEX.md').read_text()
    for num in range(363, 509):
        lab = research / f'AUDIT{num}-LAB'
        assert (lab / 'README.md').exists(), num
        assert (lab / 'RESULTS.md').exists(), num
        assert f'AUDIT{num}' in changelog, num
        assert f'AUDIT{num}' in index, num
    for cfg_name in ('CFG184-LAB', 'CFG185-LAB', 'CFG186-LAB', 'CFG187-LAB', 'CFG188-LAB', 'CFG189-LAB', 'CFG190-LAB', 'CFG191-LAB', 'CFG192-LAB', 'CFG193-LAB'):
        cfg = research / cfg_name
        assert (cfg / 'README.md').exists(), cfg_name
        assert (cfg / 'RESULTS.md').exists(), cfg_name
        assert cfg_name[:6] in changelog, cfg_name
        assert cfg_name[:6] in index, cfg_name
    labs = sorted(p.name for p in research.glob('AUDIT*-LAB'))
    print(f'PASS doc/index census AUDIT363-508 complete, '
          f'{len(labs)} AUDIT labs total, CFG184-CFG193 complete')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
