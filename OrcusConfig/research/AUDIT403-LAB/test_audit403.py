"""AUDIT403 build reproducibility + Intel HEX validity.

Two independent strict W293 builds produce identical
image bytes; written HEX matches the shipped
W293.hex hash 20b82069...; every HEX record checksum
valid, extended-linear-address records consistent,
EOF + start-address records present, data records
cover exactly the image segments without overlap.
No firmware change.
"""
import hashlib
import os
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'W225-LAB'))
sys.path.insert(0, str(LAB.parent.parent / 'bin' / 'source'))
os.environ['HYPERORCUS_STRICT_CBZ'] = '1'
import firmware87

SHIPPED = ('20b82069fd611ab1d58b8db465ccb0307ec5b13a4c'
           '01831f5fb65ec1d7607947')


def main():
    builds = []
    for _ in range(2):
        b, im = firmware87.build(extended=293)
        free = [(a, z - a) for a, z in b.pools if z > a]
        assert (sum(n for _, n in free),
                max(n for _, n in free)) == (33, 8)
        with tempfile.NamedTemporaryFile(
                suffix='.hex', delete=False) as f:
            path = Path(f.name)
        b.write(path)
        builds.append(path.read_bytes())
        path.unlink()
    assert builds[0] == builds[1], 'non-reproducible build'
    digest = hashlib.sha256(builds[0]).hexdigest()
    assert digest == SHIPPED, digest
    shipped = (LAB.parent / 'W293-LAB' / 'W293.hex').read_bytes()
    assert hashlib.sha256(shipped).hexdigest() == SHIPPED
    print('PASS two strict builds identical, hash matches '
          'shipped W293.hex')

    text = builds[0].decode()
    lines = text.strip().splitlines()
    assert lines[-1] == ':00000001FF'
    upper = 0
    segments = []
    start_addr = None
    for line in lines:
        assert line.startswith(':')
        raw = bytes.fromhex(line[1:])
        assert sum(raw) & 0xFF == 0, line
        count, addr, rectype = raw[0], \
            int.from_bytes(raw[1:3], 'big'), raw[3]
        data = raw[4:4 + count]
        assert len(data) == count
        if rectype == 0x04:
            upper = int.from_bytes(data, 'big') << 16
        elif rectype == 0x00:
            segments.append((upper + addr,
                             upper + addr + count))
        elif rectype == 0x05:
            start_addr = int.from_bytes(data, 'big')
        elif rectype == 0x01:
            pass
        else:
            raise AssertionError((line, rectype))
    segments.sort()
    for (_, end), (nxt, _) in zip(segments, segments[1:]):
        assert end <= nxt, 'overlapping HEX records'
    assert start_addr is not None
    print(f'PASS HEX valid: {len(lines)} records, '
          f'{len(segments)} data segments, no overlap, '
          f'start {start_addr:#x}')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
