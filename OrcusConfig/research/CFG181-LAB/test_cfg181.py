"""CFG181 AutoRecovery FaultOccupied source assertions."""
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
src = (LAB / 'h20-driver/AutoRecovery.cs').read_text(
    encoding='utf-8-sig')
assert 'Schema >= 0x25b && Schema <= 0x267' in src
assert 'desired.FaultOccupied' in src
assert 'refusing auto-restore; upgrade to W293' in src
build = (LAB / 'h20-driver/build_driver.py').read_bytes().decode()
assert "--v181" in build
print('PASS CFG181 FaultOccupied refusal wired')
