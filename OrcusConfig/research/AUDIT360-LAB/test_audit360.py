"""AUDIT360 register-list duplicate guard.

Keystone silently deduplicates push {r0,r0} (stderr
warning only), changing frame size versus the written
list. assemble() rejects duplicated registers in any
{...} list; order and ranges stay allowed. IT-block
condition mismatches already error in Keystone.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / 'bin' / 'source'))
from superlamzu.common import assemble

A = 0xE080000
OK = ['push {r0-r7,lr}', 'pop {r0-r7,pc}', 'push {r3,r0}',
      'push.w {r4-r8,lr}', 'ldm r0!,{r1-r3}',
      'it eq\nmoveq r0,#1']
BAD = ['push {r0,r0}', 'push {r0-r3,r2}', 'pop {r1,r1,pc}',
       'ldm r0!,{r2,r2}', 'push {lr,lr}']


def main():
    for s in OK:
        assemble(s, A)
    print(f'PASS {len(OK)} register lists assemble')
    for s in BAD:
        try:
            assemble(s, A)
        except ValueError:
            continue
        raise AssertionError(f'silently accepted: {s}')
    print(f'PASS {len(BAD)} duplicated lists rejected')


if __name__ == '__main__':
    main()
