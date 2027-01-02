"""AUDIT301 strict cbz/cbnz truncation guard.

HYPERORCUS_STRICT_CBZ=1 makes assemble() compare each
cbz/cbnz label target against a same-size 'b label'
variant; mismatch = Keystone truncation (W280-W292
occupied, W290 guard). Env-gated: historical rebuilds
without the flag stay byte-identical.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
PY = sys.executable
SNIP = """
import sys
sys.path.insert(0, 'research/W225-LAB')
sys.path.insert(0, 'bin/source')
import firmware87, hashlib
b, im = firmware87.build(extended=%d)
print('built', %d)
"""


def run(gen, strict):
    env = dict(os.environ)
    if strict:
        env['HYPERORCUS_STRICT_CBZ'] = '1'
    else:
        env.pop('HYPERORCUS_STRICT_CBZ', None)
    return subprocess.run([PY, '-c', SNIP % (gen, gen)],
                          cwd=LAB, env=env,
                          capture_output=True, text=True)


def main():
    r = run(293, strict=True)
    assert r.returncode == 0, r.stderr[-500:]
    print('PASS strict W293 build clean')
    r = run(292, strict=True)
    assert r.returncode != 0 and 'truncation' in r.stderr, \
        (r.returncode, r.stderr[-500:])
    print('PASS strict W292 build rejected (occupied truncation)')
    r = run(292, strict=False)
    assert r.returncode == 0, r.stderr[-500:]
    print('PASS non-strict historical W292 still builds')


if __name__ == '__main__':
    main()
