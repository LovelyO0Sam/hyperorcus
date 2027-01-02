"""AUDIT412 documentation/index consistency census.

Every AUDITnnn-LAB (nnn>=363) has README.md and
RESULTS.md; CHANGELOG and RESEARCH-INDEX mention
each generation from AUDIT363 onward (the overnight
run); RESEARCH-INDEX keeps CRLF line endings;
generation numbers have no gaps from 363 to latest.
No firmware change.
"""
import re
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[1]
research = ROOT / 'research'
changelog = (ROOT / 'CHANGELOG.md').read_text()
index_bytes = (ROOT / 'RESEARCH-INDEX.md').read_bytes()
index = index_bytes.decode()


def main():
    labs = {}
    for d in research.iterdir():
        m = re.fullmatch(r'AUDIT(\d+)-LAB', d.name)
        if m:
            labs[int(m.group(1))] = d
    latest = max(labs)
    for n, d in sorted(labs.items()):
        if n >= 363:
            assert (d / 'README.md').exists(), d
            assert (d / 'RESULTS.md').exists(), d
    print(f'PASS {len(labs)} AUDIT labs, README/RESULTS '
          f'present (latest AUDIT{latest})')
    for n in range(363, latest + 1):
        assert n in labs, n
        assert f'AUDIT{n}' in changelog, n
        assert f'AUDIT{n}' in index, n
    print(f'PASS AUDIT363-{latest} contiguous, all in '
          'CHANGELOG + RESEARCH-INDEX')
    assert b'\r\n' in index_bytes
    assert index_bytes.count(b'\n') == \
        index_bytes.count(b'\r\n'), 'index not pure CRLF'
    print('PASS RESEARCH-INDEX pure CRLF')


if __name__ == '__main__':
    main()
