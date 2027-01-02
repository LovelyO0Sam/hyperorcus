"""CFG192 strict auto-options parse.

LoadAutoState scanned auto-options.txt
ignoring unknown lines with duplicate keys
last-wins, so a truncated/tampered file could
silently enable auto-restore and drift
auto-apply. Require exactly enabled/driftAuto
once each with 0/1; anything else keeps both
off and logs. Configurator 1.92. Driver exe
cannot be compiled locally (no csc); static
census only.
"""
import re
from pathlib import Path

DRIVER = Path(__file__).resolve().parent.parent.parent / 'h20-driver'


def main():
    ar = (DRIVER / 'AutoRecovery.cs').read_text(encoding='utf-8-sig')
    assert 'CFG192: strict options parse' in ar
    assert 'auto options invalid, auto-restore off' in ar
    assert 'enabled >= 0 && driftAuto >= 0' in ar
    assert 'line == "enabled=1"' not in ar
    for name in ('AutoRecovery.cs', 'OrcusDriver.cs',
                 'SensorLockPage.cs'):
        src = (DRIVER / name).read_text(encoding='utf-8-sig')
        assert src.count('{') == src.count('}'), name
    build = (DRIVER / 'build_driver.py').read_text()
    assert "'--v192'" in build and 'OrcusH20Config-1.92.exe' in build
    ps1 = (DRIVER / 'test_r1_v192.ps1').read_bytes()
    assert b'OrcusH20Config-1.92.exe' in ps1
    print('PASS CFG192 strict auto-options parse census')


if __name__ == '__main__':
    main()
