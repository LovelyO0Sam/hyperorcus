"""CFG193 strict R1 preset parse.

LoadR1Preset ignored extra trailing lines
and TryParse accepted signed/padded integers,
so a tampered w239-preset.txt could replay
parameters nobody saved. Require exactly the
8 saved lines (one trailing empty allowed)
with canonical unsigned integers.
Configurator 1.93. Driver exe cannot be
compiled locally (no csc); static census.
"""
from pathlib import Path

DRIVER = Path(__file__).resolve().parent.parent.parent / 'h20-driver'


def main():
    src = (DRIVER / 'OrcusDriver.cs').read_text(encoding='utf-8-sig')
    assert 'CFG193: strict preset parse' in src
    assert 's.Length!=8' in src
    assert 's.Length<8' not in src
    for name in ('OrcusDriver.cs', 'AutoRecovery.cs',
                 'SensorLockPage.cs'):
        t = (DRIVER / name).read_text(encoding='utf-8-sig')
        assert t.count('{') == t.count('}'), name
    build = (DRIVER / 'build_driver.py').read_text()
    assert "'--v193'" in build and 'OrcusH20Config-1.93.exe' in build
    ps1 = (DRIVER / 'test_r1_v193.ps1').read_bytes()
    assert b'OrcusH20Config-1.93.exe' in ps1
    print('PASS CFG193 strict R1 preset parse census')


if __name__ == '__main__':
    main()
