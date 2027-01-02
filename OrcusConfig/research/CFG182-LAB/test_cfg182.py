"""CFG182 SensorArm occupied retry source assertions."""
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
src = (LAB / 'h20-driver/OrcusDriver.cs').read_text(
    encoding='utf-8-sig')
assert 'current.Status != 0x16' in src
assert '0x14 || current.Status == 0x15' in src
print('PASS CFG182 occupied status retryable, sync fail stops')
