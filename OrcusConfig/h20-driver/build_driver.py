import subprocess, pathlib, sys
lab = pathlib.Path(__file__).resolve().parent
versions = {f'--w{n}': f'OrcusH20Config-W{n}.exe' for n in range(228,294)
            if n not in (234,235,236,249,275)}
versions['--v162'] = 'OrcusH20Config-1.62.exe'  # configurator-only, W280 firmware
versions['--v167'] = 'OrcusH20Config-1.67.exe'  # configurator-only, W284 firmware
versions['--v168'] = 'OrcusH20Config-1.68.exe'  # configurator-only, W284 firmware
versions['--v174'] = 'OrcusH20Config-1.74.exe'  # configurator-only, W289 firmware
versions['--v175'] = 'OrcusH20Config-1.75.exe'  # configurator-only, W291 firmware
versions['--v177'] = 'OrcusH20Config-1.77.exe'  # configurator-only, W292 firmware
versions['--v178'] = 'OrcusH20Config-1.78.exe'  # configurator-only, W292 firmware
versions['--v179'] = 'OrcusH20Config-1.79.exe'  # configurator-only, W292 firmware
versions['--v180'] = 'OrcusH20Config-1.80.exe'  # W293 firmware
versions['--v181'] = 'OrcusH20Config-1.81.exe'  # configurator-only, W293 firmware
versions['--v182'] = 'OrcusH20Config-1.82.exe'  # configurator-only, W293 firmware
versions['--v183'] = 'OrcusH20Config-1.83.exe'  # configurator-only, W293 firmware
versions['--v184'] = 'OrcusH20Config-1.84.exe'  # configurator-only, W293 firmware
versions['--v185'] = 'OrcusH20Config-1.85.exe'  # configurator-only, W293 firmware
versions['--v186'] = 'OrcusH20Config-1.86.exe'  # configurator-only, W293 firmware
versions['--v187'] = 'OrcusH20Config-1.87.exe'  # configurator-only, W293 firmware
versions['--v188'] = 'OrcusH20Config-1.88.exe'  # configurator-only, W293 firmware
versions['--v189'] = 'OrcusH20Config-1.89.exe'  # configurator-only, W293 firmware
versions['--v190'] = 'OrcusH20Config-1.90.exe'  # configurator-only, W293 firmware
versions['--v191'] = 'OrcusH20Config-1.91.exe'
versions['--v192'] = 'OrcusH20Config-1.92.exe'
versions['--v193'] = 'OrcusH20Config-1.93.exe'  # configurator-only, W293 firmware
if len(sys.argv)>2 or (len(sys.argv)==2 and sys.argv[1] not in versions):
    sys.exit('Specify one supported --wNNN output name or omit for OrcusH20Config.exe')
exe = lab / (versions[sys.argv[1]] if len(sys.argv)==2 else 'OrcusH20Config.exe')
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'
cmd = [csc, '/nologo', '/optimize+', '/platform:x64', '/target:winexe',
       '/r:System.dll', '/r:System.Drawing.dll', '/r:System.Windows.Forms.dll',
       '/out:' + str(exe), str(lab / 'OrcusDriver.cs'), str(lab / 'RadioPair.cs'), str(lab / 'RadioPage.cs'), str(lab / 'PulseStudy.cs'), str(lab / 'SensorLockPage.cs'), str(lab / 'AutoRecovery.cs')]
r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
print('rc', r.returncode)
print(r.stdout)
print(r.stderr)
sys.exit(r.returncode)
