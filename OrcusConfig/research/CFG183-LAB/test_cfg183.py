"""CFG183 W273/W274/W276 merge-wild warning + refusal.

The producer depth>=2 merge branch (bhs.w #merge) is
mis-encoded on schema 0x255-0x257 in every mode (fixed
W277). Driver 1.82 warned only via the W276-W279
adaptive note; W273/W274 looked healthy and AutoRecovery
would re-apply on all three in gate/continuous.
"""
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
page = (LAB / 'h20-driver/SensorLockPage.cs').read_text(
    encoding='utf-8-sig')
auto = (LAB / 'h20-driver/AutoRecovery.cs').read_text(
    encoding='utf-8-sig')
build = (LAB / 'h20-driver/build_driver.py').read_text()
assert 'Schema>=0x255 && st.Cfg.Schema<=0x257' in page
assert '合并分支误编码跳野' in page
assert 'public bool FaultMerge' in auto
assert 'Schema >= 0x255 && Schema <= 0x257' in auto
assert 'desired.FaultMerge' in auto
assert "--v183" in build and '1.83.exe' in build
print('PASS CFG183 merge-wild warn + auto-restore refusal')
