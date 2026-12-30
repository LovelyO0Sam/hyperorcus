"""Execute both offline verification phases. Does not open hardware."""
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
if not __debug__: raise SystemExit("do not use -O: runtime checks required")
for name in ('test_wired.py','replay_w15.py'):
    subprocess.run([sys.executable,'-B',str(root/name)],cwd=root,check=True)
