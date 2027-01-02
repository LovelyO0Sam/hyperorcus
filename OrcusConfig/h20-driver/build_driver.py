import subprocess, pathlib, sys
lab = pathlib.Path(__file__).resolve().parent
versions = {f'--w{n}': f'OrcusH20Config-W{n}.exe' for n in range(228,278)
            if n not in (234,235,236,249,275)}
if len(sys.argv)>2 or (len(sys.argv)==2 and sys.argv[1] not in versions):
    sys.exit('Specify one supported --wNNN output name or omit for OrcusH20Config.exe')
exe = lab / (versions[sys.argv[1]] if len(sys.argv)==2 else 'OrcusH20Config.exe')
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
cmd = [csc, '/nologo', '/optimize+', '/platform:x64', '/target:winexe',
       '/r:System.dll', '/r:System.Drawing.dll', '/r:System.Windows.Forms.dll',
       '/out:' + str(exe), str(lab / 'OrcusDriver.cs'), str(lab / 'RadioPair.cs'), str(lab / 'RadioPage.cs'), str(lab / 'PulseStudy.cs'), str(lab / 'SensorLockPage.cs')]
r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
print('rc', r.returncode)
print(r.stdout)
print(r.stderr)
sys.exit(r.returncode)
