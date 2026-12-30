import sys, subprocess, os
from pathlib import Path
lab=Path(__file__).resolve().parent
old=lab.parent/'W235-LAB'
for label,pre in (('plain',None),('import_build236','import build236'),('import_regression','import regression')):
    code=pre+'\n' if pre else ''
    code+='import subprocess,sys\nr=subprocess.run([sys.executable,"-B","test_host235.py"],cwd=%r,capture_output=True,text=True)\nprint(r.returncode)\nprint(r.stderr[-600:])\n' % str(old)
    r=subprocess.run([sys.executable,'-B','-c',code],cwd=lab,capture_output=True,text=True)
    print('===',label,'==='); print(r.stdout); print(r.stderr[-300:])
