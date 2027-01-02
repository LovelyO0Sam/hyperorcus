"""AUDIT352 literal-pool / alignment guards.

A literal pool beyond PC-relative ldr range makes Keystone
print an error to stderr yet return bytes with a wrong
register/offset; assembling at an odd address silently
misaligns the pool and branch targets. assemble() now
verifies each `ldr rN,=value` loads that value from the
emitted pool (Align(PC+4,4) base, narrow and wide) and
rejects odd assembly addresses. Bytes never change.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / 'bin' / 'source'))
from superlamzu.common import assemble

A = 0xe080000
OK = ['ldr r0,=0x12345678\nbx lr\n.ltorg',
      'ldr r0,=0x23024000\nldr r1,=0x23024000\nbx lr\n.ltorg',
      'ldr r12,=0x23024000\nbx lr\n.ltorg',
      'ldr r0,=0x1\n.byte 1,2,3\n.ltorg',
      'ldr r0,=0x12345678\n.space 4000\n.ltorg']
BAD = ['ldr r0,=0x12345678\n.space 4200\n.ltorg',
       'ldr r0,=0x12345678\n.space 5000\n.ltorg']


def main():
    for s in OK:
        assemble(s, A)
    print(f'PASS {len(OK)} literal loads verified')
    for s in BAD:
        try:
            assemble(s, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {s!r}')
    try:
        assemble('bx lr', A + 1)
        raise AssertionError('odd address accepted')
    except ValueError:
        pass
    print(f'PASS {len(BAD)} out-of-range pools + odd address rejected')


if __name__ == '__main__':
    main()
