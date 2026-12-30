"""Run every FLASH-MOTION-LAB evidence generator and offline test."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = [
    'hexmap.py',
    'static_scan.py',
    'gppi_evidence.py',
    'spi_grtc_evidence.py',
    'capture_contract.py',
]
for script in STEPS:
    r = subprocess.run([sys.executable, '-B', str(HERE / script)],
                       cwd=HERE, capture_output=True, text=True)
    if r.returncode:
        print(script, 'FAILED', r.stderr[-2000:])
        sys.exit(r.returncode)
    print(script, 'OK')
r = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'test_flash_motion_lab', '-v'],
                   cwd=HERE, capture_output=True, text=True)
print(r.stdout[-2500:], r.stderr[-1000:])
sys.exit(r.returncode)
