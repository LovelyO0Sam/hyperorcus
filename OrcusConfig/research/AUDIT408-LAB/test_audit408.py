"""AUDIT408 post-index offset truncation guard.

Keystone silently wraps post-indexed load/store
offsets modulo 256 (ldr r0,[r1],#256 encodes #0;
#-256 encodes #-0). assemble() now rejects offsets
outside -255..255. In-range forms still assemble;
W293 HEX hash unchanged; AUDIT351/352/360/383 guard
regressions rerun by their own tests.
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
from superlamzu.common import assemble
import firmware87


def main():
    for bad in ('ldr r0,[r1],#256', 'ldr r0,[r1],#4096',
                'ldr r0,[r1],#-256', 'ldrb r0,[r1],#256',
                'strh r0,[r1],#-256', 'str r0,[r1],#0x100'):
        try:
            assemble([bad], 0xE086000)
        except ValueError as e:
            assert 'post-index' in str(e), (bad, e)
        else:
            raise AssertionError(bad)
    for good in ('ldr r0,[r1],#255', 'ldr r0,[r1],#-255',
                 'ldrb r0,[r5],#1', 'str r0,[r1,#4]!',
                 'ldr r0,[r1,#4095]'):
        assert assemble([good], 0xE086000), good
    print('PASS post-index guard rejects wrap, accepts range')
    b, im = firmware87.build(extended=293)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (33, 8)
    with tempfile.NamedTemporaryFile(suffix='.hex',
                                     delete=False) as f:
        path = Path(f.name)
    b.write(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    path.unlink()
    assert digest.startswith('20b82069'), digest
    print('PASS W293 HEX hash unchanged under new guard')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
