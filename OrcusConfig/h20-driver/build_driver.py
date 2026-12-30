import subprocess, pathlib, sys
lab = pathlib.Path(__file__).resolve().parent
exe = lab / ('OrcusH20Config-W240.exe' if '--w240' in sys.argv else 'OrcusH20Config-W239.exe' if '--w239' in sys.argv else 'OrcusH20Config-W238.exe' if '--w238' in sys.argv else 'OrcusH20Config-W237.exe' if '--w237' in sys.argv else 'OrcusH20Config-W233.exe' if '--w233' in sys.argv else 'OrcusH20Config-W232.exe' if '--w232' in sys.argv else 'OrcusH20Config-W231.exe' if '--w231' in sys.argv else 'OrcusH20Config-W230.exe' if '--w230' in sys.argv else 'OrcusH20Config-W229.exe' if '--w229' in sys.argv else 'OrcusH20Config-W228.exe' if '--w228' in sys.argv else 'OrcusH20Config.exe')
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
cmd = [csc, '/nologo', '/optimize+', '/platform:x64', '/target:winexe',
       '/r:System.dll', '/r:System.Drawing.dll', '/r:System.Windows.Forms.dll',
       '/out:' + str(exe), str(lab / 'OrcusDriver.cs'), str(lab / 'RadioPair.cs'), str(lab / 'RadioPage.cs'), str(lab / 'PulseStudy.cs'), str(lab / 'SensorLockPage.cs')]
r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
print('rc', r.returncode)
print(r.stdout)
print(r.stderr)
sys.exit(r.returncode)
